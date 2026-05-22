# Desktop Client

This folder contains a Tauri + Vite desktop client for the Adaptive IR Study Secretary.

The desktop app starts the Python bridge at:

```text
http://127.0.0.1:8765
```

The bridge calls the existing Python skill-native agent. The Tauri UI calls the bridge through `/task`.

## Prerequisites

Install:

- Python 3.11+
- Node.js 20+
- Rust stable
- Platform Tauri dependencies

On Linux, follow the Tauri system dependency guide for your distribution.

## Run In Development

From this folder:

```bash
npm install
npm run tauri:dev
```

The Tauri process starts `../desktop_bridge.py` automatically.

If you want to test the bridge separately from Tauri:

```bash
cd ..
python desktop_bridge.py
```

Then open another terminal and send a task:

```bash
python -c 'import json,urllib.request; req=urllib.request.Request("http://127.0.0.1:8765/task",data=json.dumps({"task":"skills"}).encode(),headers={"Content-Type":"application/json"},method="POST"); print(urllib.request.urlopen(req).read().decode())'
```

## Build

```bash
npm run tauri:build
```

Tauri can build installers or app bundles for Windows, Linux, and macOS from the matching host platform.

## Current UI

- Ask questions with retrieved context.
- Inspect returned sources and context.
- List concrete agent skills.
- Run daily plan, pending updates, review plan, and concept inspection.
- Keep Python as the source of truth for retrieval, memory, note updates, and planning.
