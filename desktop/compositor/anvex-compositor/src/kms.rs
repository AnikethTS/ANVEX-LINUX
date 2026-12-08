//! One DRM connector, one CRTC, and libinput on the seat that owns the device.
//! This is the display path Smithay drives itself. It is not the nested winit backend.

use std::{rc::Rc, time::Duration};

use smithay::{
    backend::{
        allocator::{
            Fourcc,
            gbm::{GbmAllocator, GbmBufferFlags, GbmDevice},
        },
        drm::{
            DrmDevice, DrmDeviceFd, DrmEvent,
            compositor::FrameFlags,
            exporter::gbm::{GbmFramebufferExporter, NodeFilter},
            output::{DrmOutput, DrmOutputManager, DrmOutputRenderElements},
        },
        egl::{EGLContext, EGLDisplay},
        input::InputEvent,
        libinput::{LibinputInputBackend, LibinputSessionInterface},
        renderer::{
            element::surface::WaylandSurfaceRenderElement,
            gles::GlesRenderer,
        },
        session::{Event as SessionEvent, Session, libseat::LibSeatSession},
        udev::{all_gpus, primary_gpu},
    },
    output::{Mode as WlMode, Output, PhysicalProperties, Subpixel},
    reexports::{
        calloop::{
            EventLoop,
            timer::{TimeoutAction, Timer},
        },
        drm::{
            Device as BasicDevice,
            control::{Device as _, ModeTypeFlags, connector, crtc},
        },
        input::Libinput,
        rustix::fs::OFlags,
    },
    utils::{DeviceFd, Transform},
};

use crate::Anvex;

type ScanoutAllocator = GbmAllocator<DrmDeviceFd>;
type ScanoutExporter = GbmFramebufferExporter<DrmDeviceFd>;
type ScanoutOutput = DrmOutput<ScanoutAllocator, ScanoutExporter, (), DrmDeviceFd>;

struct Kms {
    drm_output: ScanoutOutput,
    renderer: GlesRenderer,
    output: Output,
    frame_pending: bool,
}

pub fn init_kms(event_loop: &mut EventLoop<Anvex>, state: &mut Anvex) -> Result<(), Box<dyn std::error::Error>> {
    let (mut session, notifier) = LibSeatSession::new()?;
    let seat_name = session.seat();
    let path = primary_gpu(&seat_name)?
        .or_else(|| all_gpus(&seat_name).ok().and_then(|gpus| gpus.into_iter().next()))
        .ok_or("no DRM device on this seat")?;

    let fd = session.open(
        &path,
        OFlags::RDWR | OFlags::CLOEXEC | OFlags::NOCTTY | OFlags::NONBLOCK,
    )?;
    let fd = DrmDeviceFd::new(DeviceFd::from(fd));
    let (device, drm_notifier) = DrmDevice::new(fd.clone(), true)?;
    let driver = BasicDevice::get_driver(&device)
        .map(|driver| driver.name().to_string_lossy().into_owned())
        .unwrap_or_else(|_| "unknown".to_string());
    let (info, crtc, drm_mode) = select_output(&device)?;
    let mode_size = drm_mode.size();
    let refresh = drm_mode.vrefresh() as i32 * 1000;
    let output_name = format!("{}-{}", info.interface().as_str(), info.interface_id());

    let gbm = GbmDevice::new(fd)?;
    let display = unsafe { EGLDisplay::new(gbm.clone())? };
    let context = EGLContext::new(&display)?;
    let mut renderer = unsafe { GlesRenderer::new(context)? };
    let renderer_formats: Vec<_> = renderer.egl_context().dmabuf_render_formats().iter().copied().collect();
    let software = if renderer.is_software() { "yes" } else { "no" };

    let (phys_w, phys_h) = info.size().unwrap_or((0, 0));
    let output = Output::new(
        output_name.clone(),
        PhysicalProperties {
            size: (phys_w as i32, phys_h as i32).into(),
            subpixel: Subpixel::Unknown,
            make: "ANVEX".into(),
            model: "Compositor".into(),
            serial_number: "Unknown".into(),
        },
    );
    let _global = output.create_global::<Anvex>(&state.display_handle);
    let wl_mode = WlMode {
        size: (mode_size.0 as i32, mode_size.1 as i32).into(),
        refresh,
    };
    output.change_current_state(Some(wl_mode), Some(Transform::Normal), None, Some((0, 0).into()));
    output.set_preferred(wl_mode);
    state.space.map_output(&output, (0, 0));

    let allocator = GbmAllocator::new(gbm.clone(), GbmBufferFlags::RENDERING | GbmBufferFlags::SCANOUT);
    let exporter = GbmFramebufferExporter::new(gbm.clone(), NodeFilter::All);
    let mut manager = DrmOutputManager::new(
        device,
        allocator,
        exporter,
        Some(gbm),
        [Fourcc::Xrgb8888, Fourcc::Argb8888],
        renderer_formats,
    );
    let drm_output = {
        let mut locked = manager.lock();
        locked
            .initialize_output::<_, WaylandSurfaceRenderElement<GlesRenderer>>(
                crtc,
                drm_mode,
                &[info.handle()],
                &output,
                None,
                &mut renderer,
                &DrmOutputRenderElements::default(),
            )
            .map_err(|err| format!("failed to modeset {output_name}: {err}"))?
    };
    // The manager owns the device. The output handle shares its swapchain.
    drop(manager);

    println!(
        "ANVEX_KMS_READY {output_name} {}x{} driver={driver} software={software}",
        mode_size.0, mode_size.1
    );

    let kms = Rc::new(std::cell::RefCell::new(Kms {
        drm_output,
        renderer,
        output,
        frame_pending: false,
    }));

    let handle = event_loop.handle();
    handle.insert_source(notifier, |event, _, _| match event {
        SessionEvent::ActivateSession => println!("ANVEX_SESSION_ACTIVE"),
        SessionEvent::PauseSession => println!("ANVEX_SESSION_PAUSE"),
    })?;
    handle.insert_source(drm_notifier, {
        let kms = kms.clone();
        move |event, _, state| {
            if let DrmEvent::VBlank(_) = event {
                {
                    let mut kms = kms.borrow_mut();
                    kms.frame_pending = false;
                    if let Err(err) = kms.drm_output.frame_submitted() {
                        eprintln!("ANVEX_KMS_ERROR vblank {err}");
                    }
                }
                redraw(state, &kms);
            }
        }
    })?;

    let mut libinput_context = Libinput::new_with_udev::<LibinputSessionInterface<LibSeatSession>>(session.into());
    libinput_context
        .udev_assign_seat(&seat_name)
        .map_err(|err| format!("libinput seat {seat_name}: {err:?}"))?;
    handle.insert_source(LibinputInputBackend::new(libinput_context), |event, _, state| {
        if let InputEvent::DeviceAdded { device } = &event {
            println!("ANVEX_INPUT_DEVICE {}", device.name());
        }
        state.process_input_event(event);
    })?;

    handle.insert_source(Timer::from_duration(Duration::from_millis(16)), {
        let kms = kms.clone();
        move |_, _, state| {
            redraw(state, &kms);
            TimeoutAction::ToDuration(Duration::from_millis(16))
        }
    })?;

    redraw(state, &kms);
    Ok(())
}

fn redraw(state: &mut Anvex, kms: &Rc<std::cell::RefCell<Kms>>) {
    let output = {
        let mut kms = kms.borrow_mut();
        if kms.frame_pending {
            return;
        }
        let Kms {
            drm_output,
            renderer,
            output,
            frame_pending,
        } = &mut *kms;
        let elements = match state.space.render_elements_for_output::<GlesRenderer>(renderer, output, 1.0) {
            Ok(elements) => elements,
            Err(err) => {
                eprintln!("ANVEX_KMS_ERROR elements {err}");
                return;
            }
        };
        match drm_output.render_frame::<_, _>(renderer, &elements, [0.1, 0.1, 0.1, 1.0], FrameFlags::DEFAULT) {
            Ok(frame) if !frame.is_empty => {
                if let Err(err) = drm_output.queue_frame(()) {
                    eprintln!("ANVEX_KMS_ERROR queue {err}");
                } else {
                    *frame_pending = true;
                }
            }
            Ok(_) => {}
            Err(err) => eprintln!("ANVEX_KMS_ERROR render {err}"),
        }
        output.clone()
    };

    state.space.elements().for_each(|window| {
        window.send_frame(&output, state.start_time.elapsed(), Some(Duration::ZERO), |_, _| {
            Some(output.clone())
        })
    });
    state.space.refresh();
    state.popups.cleanup();
    let _ = state.display_handle.flush_clients();
}

fn select_output(
    device: &DrmDevice,
) -> Result<(connector::Info, crtc::Handle, smithay::reexports::drm::control::Mode), Box<dyn std::error::Error>> {
    let resources = device.resource_handles()?;
    for handle in resources.connectors() {
        let info = device.get_connector(*handle, true)?;
        if info.state() != connector::State::Connected {
            continue;
        }
        let Some(mode) = info
            .modes()
            .iter()
            .copied()
            .find(|mode| mode.mode_type().contains(ModeTypeFlags::PREFERRED))
            .or_else(|| info.modes().first().copied())
        else {
            continue;
        };
        for encoder_handle in info.encoders() {
            let Ok(encoder) = device.get_encoder(*encoder_handle) else {
                continue;
            };
            if let Some(crtc) = resources.filter_crtcs(encoder.possible_crtcs()).into_iter().next() {
                return Ok((info, crtc, mode));
            }
        }
    }
    Err("no connected DRM connector with a mode and a CRTC".into())
}
