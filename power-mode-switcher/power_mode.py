"""Safe Windows power-plan switcher. Uses only the built-in powercfg utility."""
from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass

BALANCED_GUID = "381b4222-f694-41f0-9685-ff5bb260df2e"
POWER_SAVER_GUID = "a1841308-3541-4fab-bc81-f71556f20b4a"
HIGH_PERFORMANCE_GUID = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"
ULTIMATE_PERFORMANCE_GUID = "e9a42b02-d5df-448d-aa00-03f14749eb61"
GUID_RE = re.compile(
    r"(?P<guid>[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12})\s+\((?P<name>.*?)\)"
)


@dataclass(frozen=True)
class PowerPlan:
    guid: str
    name: str


class PowerCfgError(RuntimeError):
    pass


def run_powercfg(args: list[str]) -> str:
    """Run powercfg without a shell; return stdout or raise a readable error."""
    try:
        result = subprocess.run(
            ["powercfg", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            check=False,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise PowerCfgError("powercfg.exe was not found. This program requires Windows.") from exc
    except subprocess.TimeoutExpired as exc:
        raise PowerCfgError("powercfg did not respond within 15 seconds.") from exc
    except OSError as exc:
        raise PowerCfgError(f"Could not start powercfg: {exc}") from exc

    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise PowerCfgError(detail or f"powercfg exited with code {result.returncode}.")
    return result.stdout


def get_power_plans() -> list[PowerPlan]:
    output = run_powercfg(["/list"])
    return [
        PowerPlan(match.group("guid").lower(), match.group("name").strip().rstrip("* "))
        for match in GUID_RE.finditer(output)
    ]


def get_active_guid() -> str | None:
    output = run_powercfg(["/getactivescheme"])
    match = re.search(
        r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
        r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}",
        output,
    )
    return match.group(0).lower() if match else None


def choose_plan(plans: list[PowerPlan], mode: str) -> PowerPlan | None:
    """Select only an already-installed plan. Never creates or edits a plan."""
    by_guid = {plan.guid: plan for plan in plans}

    if mode == "balanced":
        return by_guid.get(BALANCED_GUID)
    if mode == "low":
        return by_guid.get(POWER_SAVER_GUID)
    if mode == "performance":
        custom = next((p for p in plans if "chris" in p.name.casefold()), None)
        return (
            custom
            or by_guid.get(ULTIMATE_PERFORMANCE_GUID)
            or by_guid.get(HIGH_PERFORMANCE_GUID)
        )
    raise ValueError(f"Unsupported mode: {mode}")


def switch_mode(mode: str, confirm=input) -> bool:
    plans = get_power_plans()
    if not plans:
        print("No installed power plans were detected. No changes made.")
        return False

    selected = choose_plan(plans, mode)
    if selected is None:
        print(f"The requested '{mode}' plan is not installed. No changes made.")
        return False

    current_guid = get_active_guid()
    if current_guid == selected.guid:
        print(f"Already active: {selected.name}")
        return True

    print(f"Target plan: {selected.name}")
    answer = confirm("Apply this power plan? [y/N]: ").strip().casefold()
    if answer not in {"y", "yes"}:
        print("Cancelled. No changes made.")
        return False

    run_powercfg(["/setactive", selected.guid])
    verified_guid = get_active_guid()
    if verified_guid != selected.guid:
        print("Windows did not confirm the requested plan. Please check Power Options.")
        return False

    print(f"Successfully activated: {selected.name}")
    return True


def show_plans() -> None:
    plans = get_power_plans()
    active = get_active_guid()
    print("\nInstalled Windows power plans:")
    for plan in plans:
        marker = "[ACTIVE]" if plan.guid == active else "         "
        print(f"{marker} {plan.name} ({plan.guid})")
    if not plans:
        print("No plans found.")


def main() -> int:
    if sys.platform != "win32":
        print("This utility runs on Windows only.")
        return 1

    while True:
        try:
            active = get_active_guid()
            plans = get_power_plans()
            active_plan = next((p.name for p in plans if p.guid == active), "Unknown")
            print("\n=== Windows Power Mode Switcher ===")
            print(f"Current plan: {active_plan}")
            print("1. Performance")
            print("2. Balanced")
            print("3. Low Power (Power Saver)")
            print("4. Show installed plans")
            print("0. Exit")
            choice = input("Select: ").strip()

            if choice == "1":
                switch_mode("performance")
            elif choice == "2":
                switch_mode("balanced")
            elif choice == "3":
                switch_mode("low")
            elif choice == "4":
                show_plans()
            elif choice == "0":
                return 0
            else:
                print("Invalid selection.")
        except (PowerCfgError, ValueError) as exc:
            print(f"\nError: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting without further changes.")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
