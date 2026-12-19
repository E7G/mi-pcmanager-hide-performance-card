"""Toggle the Xiaomi PC Manager Control Center performance card offline."""
import argparse
import os
import tempfile
import hashlib
from pathlib import Path

NAME = "XiaomiPCManager.dll"
VERSION_DIR = "6.0.2.47"
VISIBLE_SHA256 = "41847FA615AA241B1912A2B5C78DB653167E7F5F825C776ABAA30259C2C241A0"
HIDDEN_SHA256 = "525E2372C07EB71DEB5D6A2BCB629587325EF0C9689E0B1013AAF3B6F291C91A"
SUPPORTED_SHA256 = {VISIBLE_SHA256, HIDDEN_SHA256}
# A WPF BAML visibility binding. Keep the record length and surrounding offsets.
VISIBLE = (bytes.fromhex("07 79 ff 03 ec ff 00 2a 10 0b 09") + b"IsEditing"
           + bytes.fromhex("2b 23 0f 00 5b 02 0a 00 04 08"))
HIDDEN = bytes.fromhex("24 1d 79 ff 17") + b"Collapsed".ljust(23) + bytes.fromhex("3d ff")


def locate(data):
    matches = []
    for state, marker in (("visible", VISIBLE), ("hidden", HIDDEN)):
        pos = data.find(marker)
        while pos >= 0:
            before = data[max(0, pos - 512):pos]
            after = data[pos:pos + 2048]
            title = after.find(b"BatteryPerformanceMode")
            options = after.find(b"PerformanceModeOptions")
            devices = after.find(b"DevicePanel")
            if b"GlassCardBorder" in before and 0 < title < options < devices:
                matches.append((state, pos))
            pos = data.find(marker, pos + 1)
    if len(matches) != 1:
        raise ValueError("Unsupported or ambiguous layout. No changes made.")
    return matches[0]


def backup(path):
    return path.with_name(path.name + ".performance-card.bak")


def is_supported_identity(data, version_dir, sha256):
    return (version_dir == VERSION_DIR and sha256.upper() in SUPPORTED_SHA256 and
            hashlib.sha256(data).hexdigest().upper() == sha256.upper())


def is_installed_path(path):
    root = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "MI" / "XiaomiPCManager"
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def run(path, action):
    if path.name.lower() != NAME.lower() or path.is_symlink():
        raise ValueError("Expected a regular XiaomiPCManager.dll file.")
    data = path.read_bytes()
    if is_installed_path(path) and not is_supported_identity(
            data, path.parent.name, hashlib.sha256(data).hexdigest()):
        raise ValueError("Unsupported Xiaomi PC Manager version or checksum.")
    state, pos = locate(data)
    if action == "check" or (action == "hide" and state == "hidden") or (
            action == "restore" and state == "visible"):
        return state
    target, marker = {"hide": ("hidden", HIDDEN), "restore": ("visible", VISIBLE)}[action]
    output = data[:pos] + marker + data[pos + len(VISIBLE):]
    if len(output) != len(data) or locate(output) != (target, pos):
        raise ValueError("Layout validation failed.")
    saved = backup(path)
    if action == "hide" and not saved.exists():
        with saved.open("xb") as stream:
            stream.write(data)
    if saved.is_symlink() or saved.read_bytes() != (data if action == "hide" else output):
        raise ValueError("Backup mismatch. Check your installed version.")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
    try:
        temp.write_bytes(output)
        if temp.read_bytes() != output or path.read_bytes() != data:
            raise ValueError("File changed during operation.")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["check", "hide", "restore"], nargs="?", default="check")
    parser.add_argument("--dll", type=Path)
    args = parser.parse_args()
    path = args.dll
    if path is None:
        root = Path(os.environ.get("ProgramFiles", r"C:Program Files")) / "MI" / "XiaomiPCManager"
        files = list(root.glob("*/" + NAME))
        if len(files) != 1:
            parser.error("Specify exactly one file with --dll.")
        path = files[0]
    try:
        print(run(path, args.action))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
