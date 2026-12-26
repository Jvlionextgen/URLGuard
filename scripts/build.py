"""Build URLGuard executable and optionally the Windows installer."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "URLGuard.spec"
ISS = ROOT / "installer" / "urlguard.iss"


def _get_version() -> str:
    for line in (ROOT / "pyproject.toml").read_text().splitlines():
        if line.startswith("version"):
            return line.split('"')[1]
    return "0.0.0"


def _run(cmd: list[str], label: str) -> None:
    print(f"\n{'=' * 60}")
    print(f"  {label}")
    print(f"{'=' * 60}\n")
    result = subprocess.run(cmd, cwd=str(ROOT))
    if result.returncode != 0:
        print(f"\nERROR: {label} failed (exit {result.returncode})")
        sys.exit(result.returncode)


def _find_iscc() -> Path | None:
    on_path = shutil.which("ISCC")
    if on_path:
        return Path(on_path)
    candidates = [
        Path(r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe"),
        Path(r"C:\Program Files\Inno Setup 6\ISCC.exe"),
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def main() -> None:
    _run(
        [sys.executable, "-m", "PyInstaller", str(SPEC), "--clean"],
        "Building EXE with PyInstaller",
    )

    exe = ROOT / "dist" / "URLGuard.exe"
    if not exe.exists():
        print(f"ERROR: Expected output not found: {exe}")
        sys.exit(1)

    print(f"\nEXE built: {exe} ({exe.stat().st_size / 1024 / 1024:.1f} MB)")

    if "--installer" in sys.argv:
        iscc = _find_iscc()
        if iscc is None:
            print("\nWARN: Inno Setup not found. Skipping installer build.")
            print("Install from: https://jrsoftware.org/isdl.php")
            return
        version = _get_version()
        _run(
            [str(iscc), f"/DAppVer={version}", str(ISS)],
            "Building installer with Inno Setup",
        )
        setup = ROOT / "dist" / "URLGuard-Setup.exe"
        if setup.exists():
            print(f"\nInstaller built: {setup} ({setup.stat().st_size / 1024 / 1024:.1f} MB)")
        else:
            print(f"\nWARN: Installer not found at {setup}")


if __name__ == "__main__":
    main()
