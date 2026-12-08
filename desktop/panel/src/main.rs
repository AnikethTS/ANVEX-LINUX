//! Top panel. A separate process from the compositor, drawn as an xdg toplevel
//! until a layer-shell protocol exists. Colors come from the design tokens.

use std::time::Duration;

use smithay_client_toolkit::reexports::{
    calloop,
    calloop_wayland_source::WaylandSource,
    client::{
        Connection, QueueHandle,
        globals::registry_queue_init,
        protocol::{
            wl_output::{self, WlOutput},
            wl_shm,
            wl_surface::WlSurface,
        },
    },
};
use smithay_client_toolkit::{
    compositor::{CompositorHandler, CompositorState},
    delegate_compositor, delegate_output, delegate_registry, delegate_shm, delegate_xdg_shell,
    delegate_xdg_window,
    output::{OutputHandler, OutputState},
    registry::{ProvidesRegistryState, RegistryState},
    registry_handlers,
    shell::{
        WaylandSurface,
        xdg::{
            XdgShell,
            window::{Window, WindowConfigure, WindowDecorations, WindowHandler},
        },
    },
    shm::{
        Shm, ShmHandler,
        slot::{Buffer, SlotPool},
    },
};

/// Dark surface from `desktop/themes/tokens.toml` (`color.dark.surface`).
const SURFACE: &str = "#1B1F27";
/// Accent from `desktop/themes/tokens.toml` (`color.accent`).
const ACCENT: &str = "#438BFF";
/// `radius.small` in the same token file.
const ACCENT_WIDTH: u32 = 8;

fn argb(hex: &str) -> [u8; 4] {
    let value = u32::from_str_radix(hex.trim_start_matches('#'), 16).expect("color token");
    [(value & 0xFF) as u8, ((value >> 8) & 0xFF) as u8, ((value >> 16) & 0xFF) as u8, 0xFF]
}

fn main() {
    println!("ANVEX_PANEL_THEME surface={SURFACE} accent={ACCENT}");

    let conn = Connection::connect_to_env().expect("WAYLAND_DISPLAY");
    let (globals, event_queue) = registry_queue_init(&conn).unwrap();
    let qh = event_queue.handle();
    let mut event_loop: calloop::EventLoop<App> = calloop::EventLoop::try_new().unwrap();
    WaylandSource::new(conn.clone(), event_queue)
        .insert(event_loop.handle())
        .unwrap();

    let compositor = CompositorState::bind(&globals, &qh).unwrap();
    let xdg_shell = XdgShell::bind(&globals, &qh).unwrap();
    let surface = compositor.create_surface(&qh);
    let window = xdg_shell.create_window(surface, WindowDecorations::RequestServer, &qh);
    window.set_title("ANVEX panel");
    window.set_app_id("anvex-panel");
    let shm = Shm::bind(&globals, &qh).unwrap();
    let pool = SlotPool::new(1920 * 32 * 4, &shm).unwrap();

    let mut app = App {
        registry_state: RegistryState::new(&globals),
        output_state: OutputState::new(&globals, &qh),
        shm,
        pool,
        window,
        buffer: None,
        configured: false,
        loop_signal: event_loop.get_signal(),
    };
    app.window.commit();

    event_loop
        .handle()
        .insert_source(calloop::timer::Timer::from_duration(Duration::from_secs(30)), |_, _, app| {
            app.loop_signal.stop();
            calloop::timer::TimeoutAction::Drop
        })
        .unwrap();

    event_loop.run(None, &mut app, |_| {}).unwrap();
}

struct App {
    registry_state: RegistryState,
    output_state: OutputState,
    shm: Shm,
    pool: SlotPool,
    window: Window,
    buffer: Option<Buffer>,
    configured: bool,
    loop_signal: calloop::LoopSignal,
}

impl CompositorHandler for App {
    fn frame(&mut self, _: &Connection, _: &QueueHandle<Self>, _: &WlSurface, _: u32) {}
    fn surface_enter(&mut self, _: &Connection, _: &QueueHandle<Self>, _: &WlSurface, _: &WlOutput) {}
    fn surface_leave(&mut self, _: &Connection, _: &QueueHandle<Self>, _: &WlSurface, _: &WlOutput) {}
    fn scale_factor_changed(&mut self, _: &Connection, _: &QueueHandle<Self>, _: &WlSurface, _: i32) {}
    fn transform_changed(
        &mut self,
        _: &Connection,
        _: &QueueHandle<Self>,
        _: &WlSurface,
        _: wl_output::Transform,
    ) {
    }
}

impl WindowHandler for App {
    fn request_close(&mut self, _: &Connection, _: &QueueHandle<Self>, _: &Window) {
        self.loop_signal.stop();
    }

    fn configure(
        &mut self,
        _: &Connection,
        _: &QueueHandle<Self>,
        _: &Window,
        configure: WindowConfigure,
        _: u32,
    ) {
        let width = configure.new_size.0.map(|v| v.get()).unwrap_or(1280);
        let height = configure.new_size.1.map(|v| v.get()).unwrap_or(32);
        self.draw(width, height);
        if !self.configured {
            self.configured = true;
            println!("ANVEX_PANEL_CONFIGURED {width}x{height}");
        }
    }
}

impl App {
    fn draw(&mut self, width: u32, height: u32) {
        let stride = width as i32 * 4;
        let buffer = self.buffer.get_or_insert_with(|| {
            self.pool
                .create_buffer(width as i32, height as i32, stride, wl_shm::Format::Argb8888)
                .unwrap()
                .0
        });
        let canvas = self.pool.canvas(buffer).expect("shm buffer");
        let surface = argb(SURFACE);
        let accent = argb(ACCENT);
        for (index, pixel) in canvas.chunks_exact_mut(4).enumerate() {
            let column = (index as u32) % width;
            pixel.copy_from_slice(if column < ACCENT_WIDTH { &accent } else { &surface });
        }
        let surface = self.window.wl_surface();
        surface.damage_buffer(0, 0, width as i32, height as i32);
        buffer.attach_to(surface).unwrap();
        surface.commit();
    }
}

delegate_compositor!(App);
delegate_output!(App);
delegate_shm!(App);
delegate_xdg_shell!(App);
delegate_xdg_window!(App);
delegate_registry!(App);

impl OutputHandler for App {
    fn output_state(&mut self) -> &mut OutputState {
        &mut self.output_state
    }
    fn new_output(&mut self, _: &Connection, _: &QueueHandle<Self>, _: WlOutput) {}
    fn update_output(&mut self, _: &Connection, _: &QueueHandle<Self>, _: WlOutput) {}
    fn output_destroyed(&mut self, _: &Connection, _: &QueueHandle<Self>, _: WlOutput) {}
}

impl ShmHandler for App {
    fn shm_state(&mut self) -> &mut Shm {
        &mut self.shm
    }
}

impl ProvidesRegistryState for App {
    fn registry(&mut self) -> &mut RegistryState {
        &mut self.registry_state
    }
    registry_handlers![OutputState,];
}
