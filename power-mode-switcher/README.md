# Windows Power Mode Switcher

A local Windows utility with a web dashboard for switching between **already-installed** Windows power plans.

## Dashboard

1. Run `Start.bat` (or `Start_Power_Mode.bat`).
2. Open **http://127.0.0.1:8765** in your browser.
3. Select Performance, Balanced, or Low Power and confirm the change.
4. The dashboard verifies the active plan after switching.

The dashboard is served by Python on loopback only. The browser UI does not change Windows settings directly; the local Python backend calls the built-in `powercfg.exe`.

## Modes

- **Performance:** prefers an installed plan whose name contains `Chris`; otherwise Ultimate Performance, then High Performance.
- **Balanced:** standard Windows Balanced plan.
- **Low Power:** standard Windows Power Saver plan.
- If a requested plan is not installed, the utility reports this and does not create one.

## Requirements

- Windows 10 or Windows 11
- Python 3.9+
- A modern browser

## Safety

- Uses only Windows' built-in `powercfg.exe`.
- HTTP server binds to `127.0.0.1` (not your LAN or public interfaces).
- No cloud service, telemetry, external API, downloads, registry edits, service/startup changes, CPU/GPU tuning, or plan creation/deletion.
- Does not require administrator privileges for ordinary power-plan switching.
- A confirmation is required before a plan is changed.
- If the selected plan is missing, no change is made.

## Project structure

```text
power-mode-switcher/
├── power_mode.py
├── Start.bat
├── README.md
├── tests/
│   └── test_power_mode.py
└── ui/
    ├── index.html
    ├── styles.css
    └── app.js
```

## Run tests

The unit tests mock `powercfg`; they do not change the computer's actual power plan:

```powershell
py -3 -m unittest discover -s tests -v
```

The automated tests cover core plan selection and parsing. Test a real switch on the target Windows machine before relying on it.
