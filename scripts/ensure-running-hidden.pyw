# Runs ensure-running.ps1 without any window. PowerShell's own "-WindowStyle Hidden" still flashes one.
# Used by the "Orbit Trading Lab" scheduled task; started with pythonw.exe, which has no console.
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
result = subprocess.run(
    ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
     "-File", str(here / "ensure-running.ps1")],
    cwd=here.parent,
    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    creationflags=subprocess.CREATE_NO_WINDOW,
)
sys.exit(result.returncode)
