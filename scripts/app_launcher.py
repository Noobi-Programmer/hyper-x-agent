#!/usr/bin/env python3
"""
Local launcher utility for agentic Chrome (CDP port 9222) and DaVinci Resolve attachment.
Uses direct process launching and official APIs (no fragile mouse-click macros).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    str(Path(os.environ.get("LOCALAPPDATA", "")) / r"Google\Chrome\Application\chrome.exe"),
]

RESOLVE_EXE = r"C:\Program Files\Blackmagic Design\DaVinci Resolve\Resolve.exe"
RESOLVE_MODULES = r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules"
RESOLVE_LIB = r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll"


def _find_chrome_exe() -> str | None:
    for path in CHROME_CANDIDATES:
        if path and Path(path).is_file():
            return path
    return None


def _probe_cdp(port: int = 9222, timeout: float = 2.0) -> dict[str, Any] | None:
    url = f"http://127.0.0.1:{port}/json/version"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return None
    return None


def launch_chrome(
    port: int = 9222,
    user_data_dir: str = r"C:\agent_chrome_profile",
    wait_seconds: int = 20,
    check_only: bool = False,
) -> dict[str, Any]:
    """Ensure Chrome is running with remote debugging on `port` and return its /json/version payload."""
    info = _probe_cdp(port)
    if info:
        print(f"[OK] Chrome CDP already live on port {port}: {info.get('webSocketDebuggerUrl', '')}")
        return info

    if check_only:
        raise SystemExit(f"[DOWN] Chrome CDP not responding on http://127.0.0.1:{port}/json/version")

    chrome_exe = _find_chrome_exe()
    if not chrome_exe:
        raise SystemExit("Chrome executable not found in standard Windows installation paths.")

    Path(user_data_dir).mkdir(parents=True, exist_ok=True)
    subprocess.Popen(
        [
            chrome_exe,
            f"--remote-debugging-port={port}",
            f"--user-data-dir={user_data_dir}",
            "--no-first-run",
            "--no-default-browser-check",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
    )

    deadline = time.monotonic() + wait_seconds
    while time.monotonic() < deadline:
        info = _probe_cdp(port)
        if info:
            print(f"[OK] Chrome CDP ready on port {port}: {info.get('webSocketDebuggerUrl', '')}")
            return info
        time.sleep(0.5)

    raise SystemExit(f"Chrome launched but CDP port {port} did not respond within {wait_seconds}s.")


def _import_dvr_script() -> Any:
    if RESOLVE_MODULES not in sys.path and Path(RESOLVE_MODULES).is_dir():
        sys.path.insert(0, RESOLVE_MODULES)
    os.environ.setdefault("RESOLVE_SCRIPT_API", str(Path(RESOLVE_MODULES).parent))
    os.environ.setdefault("RESOLVE_SCRIPT_LIB", RESOLVE_LIB)
    import DaVinciResolveScript as dvr_script  # type: ignore[import-not-found]
    return dvr_script


def ensure_resolve(
    project_name: str = "Yugaantar26",
    nogui: bool = False,
    wait_seconds: int = 60,
    check_only: bool = False,
) -> Any:
    """Connect to DaVinci Resolve via external scripting API, launching Resolve.exe if needed."""
    try:
        dvr_script = _import_dvr_script()
    except ImportError as exc:
        raise SystemExit(
            f"DaVinciResolveScript module not available (check Resolve installation & {RESOLVE_MODULES})."
        ) from exc

    resolve = dvr_script.scriptapp("Resolve")
    if not resolve:
        if check_only:
            raise SystemExit("[DOWN] DaVinci Resolve scripting API returned None (not running or Free build).")
        if not Path(RESOLVE_EXE).is_file():
            raise SystemExit(f"DaVinci Resolve executable not found at {RESOLVE_EXE}")

        cmd = [RESOLVE_EXE]
        if nogui:
            cmd.append("-nogui")
        subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
        )
        attempts = max(1, wait_seconds // 2)
        for _ in range(attempts):
            time.sleep(2)
            resolve = dvr_script.scriptapp("Resolve")
            if resolve:
                break

    if not resolve:
        raise SystemExit(f"Could not connect to DaVinci Resolve within {wait_seconds}s.")

    pm = resolve.GetProjectManager()
    if project_name and pm:
        if not pm.LoadProject(project_name):
            pm.CreateProject(project_name)
    print(f"[OK] Ready: DaVinci Resolve {resolve.GetVersionString()} (project={project_name})")
    return resolve


def main() -> None:
    parser = argparse.ArgumentParser(description="Auto-launch and verify local Chrome CDP and DaVinci Resolve.")
    parser.add_argument("--app", choices=["chrome", "resolve", "both"], default="chrome")
    parser.add_argument("--port", type=int, default=9222, help="Chrome CDP remote debugging port.")
    parser.add_argument("--profile", default=r"C:\agent_chrome_profile", help="Chrome persistent user-data-dir.")
    parser.add_argument("--project", default="Yugaantar26", help="DaVinci Resolve project name.")
    parser.add_argument("--nogui", action="store_true", help="Pass -nogui when launching Resolve Studio.")
    parser.add_argument("--check-only", action="store_true", help="Only probe existing instances without launching.")
    args = parser.parse_args()

    if args.app in ("chrome", "both"):
        launch_chrome(port=args.port, user_data_dir=args.profile, check_only=args.check_only)
    if args.app in ("resolve", "both"):
        ensure_resolve(project_name=args.project, nogui=args.nogui, check_only=args.check_only)


if __name__ == "__main__":
    main()
