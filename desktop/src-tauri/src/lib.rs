use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use tauri::Manager;

struct BridgeProcess(Mutex<Option<Child>>);

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .and_then(|path| path.parent())
        .expect("src-tauri should live under desktop/src-tauri")
        .to_path_buf()
}

fn python_command() -> &'static str {
    if cfg!(target_os = "windows") {
        "python"
    } else {
        "python3"
    }
}

fn start_bridge() -> Result<Child, String> {
    let root = repo_root();
    let script = root.join("desktop_bridge.py");
    Command::new(python_command())
        .arg(script)
        .arg("--host")
        .arg("127.0.0.1")
        .arg("--port")
        .arg("8765")
        .current_dir(root)
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|err| format!("Could not start Python bridge: {err}"))
}

#[tauri::command]
fn bridge_url() -> &'static str {
    "http://127.0.0.1:8765"
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .manage(BridgeProcess(Mutex::new(None)))
        .invoke_handler(tauri::generate_handler![bridge_url])
        .setup(|app| {
            let process = start_bridge()?;
            let state = app.state::<BridgeProcess>();
            *state.0.lock().expect("bridge mutex poisoned") = Some(process);
            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::CloseRequested { .. } = event {
                let state = window.state::<BridgeProcess>();
                let child = {
                    let mut guard = state.0.lock().expect("bridge mutex poisoned");
                    guard.take()
                };
                if let Some(mut child) = child {
                    let _ = child.kill();
                    let _ = child.wait();
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
