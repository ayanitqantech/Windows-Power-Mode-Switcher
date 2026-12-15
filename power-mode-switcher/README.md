# Windows Power Mode Switcher

A small Windows-only Python utility for switching between **already-installed** Windows power plans.

## Features

- **Performance:** prefers an installed plan whose name contains `Chris`; otherwise uses Windows Ultimate Performance, then High Performance.
- **Balanced:** selects the standard Windows Balanced plan.
- **Low Power:** selects the standard Windows Power Saver plan.
- Lists installed plans and marks the active plan.
- Asks for confirmation before changing plans and verifies the result afterward.

## Safety boundaries

- Uses only Windows' built-in `powercfg.exe`.
- Does not require administrator privileges for ordinary plan switching.
- Does not download files, access the network, edit the registry, change services/startup, alter CPU/GPU limits, create/delete plans, or change advanced plan settings.
- If a requested plan is not installed, it reports that and makes no change.
- Uses `subprocess` with an argument list and `shell=False`.

## Requirements

- Windows 10/11
- Python 3.9+

## Run

Double-click `Start_Power_Mode.bat`, or run:

```powershell
py -3 .\power_mode.py
```

## Tests

Run the safe unit tests (they mock `powercfg`; they do not change the computer's power plan):

```powershell
py -3 -m unittest discover -s tests -v
```

The automated unit tests validate plan selection and output parsing. A real hardware power-plan switch should still be verified on the target Windows PC.
