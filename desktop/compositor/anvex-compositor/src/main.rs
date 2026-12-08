#![allow(irrefutable_let_patterns)]

mod handlers;

mod grabs;
mod input;
mod kms;
mod state;
mod winit;

use smithay::reexports::{calloop::EventLoop, wayland_server::Display};
pub use state::Anvex;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    init_logging();

    let mut event_loop: EventLoop<Anvex> = EventLoop::try_new()?;

    let display: Display<Anvex> = Display::new()?;

    let mut state = Anvex::new(&mut event_loop, display);

    if std::env::args().any(|arg| arg == "--kms") {
        crate::kms::init_kms(&mut event_loop, &mut state)?;
    } else {
        crate::winit::init_winit(&mut event_loop, &mut state)?;
    }

    // Set WAYLAND_DISPLAY to our socket name, so child processes connect to Anvex rather
    // than the host compositor
    unsafe { std::env::set_var("WAYLAND_DISPLAY", &state.socket_name) };
    println!("ANVEX_COMPOSITOR_READY {}", state.socket_name.to_string_lossy());

    // Spawn a test client, that will run under Anvex
    spawn_client();

    event_loop.run(None, &mut state, move |_| {
        // Anvex is running
    })?;

    Ok(())
}

fn init_logging() {
    if let Ok(env_filter) = tracing_subscriber::EnvFilter::try_from_default_env() {
        tracing_subscriber::fmt().with_env_filter(env_filter).init();
    } else {
        tracing_subscriber::fmt().init();
    }
}

fn spawn_client() {
    let mut args = std::env::args().skip(1).filter(|arg| arg != "--kms");
    let flag = args.next();
    let arg = args.next();

    match (flag.as_deref(), arg) {
        (Some("-c") | Some("--command"), Some(command)) => {
            std::process::Command::new(command).spawn().ok();
        }
        _ => {
            std::process::Command::new("weston-terminal").spawn().ok();
        }
    }
}
