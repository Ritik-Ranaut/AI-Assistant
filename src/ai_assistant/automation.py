from __future__ import annotations

import os
import subprocess
from datetime import datetime
from pathlib import Path


class AutomationController:
    def __init__(self, screenshot_dir: Path):
        self.screenshot_dir = screenshot_dir
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)

    def open_app(self, command: str) -> str:
        try:
            subprocess.Popen(command, shell=False)
            return f"Opening {command}."
        except FileNotFoundError:
            return f"I could not find {command}. Check that it is installed or on PATH."
        except OSError as exc:
            return f"I could not open {command}: {exc}"

    def close_app(self, process_name: str) -> str:
        if not process_name.endswith(".exe"):
            process_name = f"{process_name}.exe"
        completed = subprocess.run(
            ["taskkill", "/IM", process_name, "/F"],
            capture_output=True,
            text=True,
            check=False,
        )
        if completed.returncode == 0:
            return f"Closed {process_name}."
        return f"I could not close {process_name}: {completed.stderr.strip() or completed.stdout.strip()}"

    def create_folder(self, folder_name: str) -> str:
        safe_name = folder_name.strip().strip("\"'")
        if not safe_name:
            return "Please provide a folder name."
        target = Path.cwd() / safe_name
        target.mkdir(parents=True, exist_ok=True)
        return f"Created folder {target}."

    def screenshot(self) -> str:
        try:
            import pyautogui
        except ImportError:
            return "Screenshot support needs pyautogui. Install dependencies from requirements.txt."

        filename = f"screenshot-{datetime.now().strftime('%Y%m%d-%H%M%S')}.png"
        path = self.screenshot_dir / filename
        image = pyautogui.screenshot()
        image.save(path)
        return f"Screenshot saved to {path}."

    def type_text(self, text: str) -> str:
        try:
            import pyautogui
        except ImportError:
            return "Typing automation needs pyautogui. Install dependencies from requirements.txt."
        pyautogui.write(text, interval=0.01)
        return "Typed the requested text."

    def system(self, action: str) -> str:
        actions = {
            "shutdown": ["shutdown", "/s", "/t", "5"],
            "restart": ["shutdown", "/r", "/t", "5"],
            "lock": ["rundll32.exe", "user32.dll,LockWorkStation"],
            "sleep": ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
        }
        if action == "mute":
            return self._press_key("volumemute", "Muted volume.")
        if action == "volume_up":
            return self._press_key("volumeup", "Increased volume.")
        if action == "volume_down":
            return self._press_key("volumedown", "Decreased volume.")
        if action == "battery":
            return self._battery_status()
        if action == "system_info":
            return self._system_info()
        command = actions.get(action)
        if not command:
            return f"Unknown system action: {action}."
        subprocess.Popen(command, shell=False)
        return f"Running system action: {action}."

    def _press_key(self, key: str, message: str) -> str:
        try:
            import pyautogui
        except ImportError:
            return "Volume control needs pyautogui. Install dependencies from requirements.txt."
        pyautogui.press(key)
        return message

    def _battery_status(self) -> str:
        command = [
            "powershell",
            "-NoProfile",
            "-Command",
            "$b=Get-CimInstance Win32_Battery; if($b){$s=@{1='Discharging';2='Charging';3='Fully charged'}[$b.BatteryStatus]; \"Battery $($b.EstimatedChargeRemaining)% - $s\"} else {'No battery detected.'}",
        ]
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        output = (completed.stdout or completed.stderr).strip()
        return output or "I could not read the battery status."

    def _system_info(self) -> str:
        command = [
            "powershell",
            "-NoProfile",
            "-Command",
            "$os=Get-CimInstance Win32_OperatingSystem; $cpu=Get-CimInstance Win32_Processor | Select-Object -First 1; $ram=[math]::Round($os.TotalVisibleMemorySize/1MB,1); \"OS: $($os.Caption). CPU: $($cpu.Name). RAM: $ram GB.\"",
        ]
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        output = (completed.stdout or completed.stderr).strip()
        return output or "I could not read system information."
