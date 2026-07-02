import os
import shutil
import sys

import UnityPy

from translate import TRANSLATIONS

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def resolve_game_path():
    """Resolve the installed Dust Front RTS Demo data directory."""
    env_game_path = os.environ.get("DUST_FRONT_RTS_DATA_PATH", "").strip()
    candidate_paths = []

    if env_game_path:
        candidate_paths.append(env_game_path)

    candidate_paths.append(os.path.normpath(os.path.join(SCRIPT_DIR, "..", "Dust Front RTS_Data")))

    game_relative_paths = [
        os.path.join("SteamLibrary", "steamapps", "common", "Dust Front RTS Demo", "Dust Front RTS_Data"),
        os.path.join("Program Files (x86)", "Steam", "steamapps", "common", "Dust Front RTS Demo", "Dust Front RTS_Data"),
        os.path.join("LenovoSoftstore", "Install", "steamapps", "common", "Dust Front RTS Demo", "Dust Front RTS_Data"),
    ]

    for drive in ("C:\\", "D:\\", "E:\\"):
        for relative_path in game_relative_paths:
            candidate_paths.append(os.path.join(drive, relative_path))

    for path in candidate_paths:
        assets_file = os.path.join(path, "resources.assets")
        if os.path.exists(assets_file):
            return path

    return candidate_paths[0]


GAME_PATH = resolve_game_path()
ASSETS_FILE = os.path.join(GAME_PATH, "resources.assets")
BACKUP_FILE = os.path.join(GAME_PATH, "resources.assets.bak")
PATCHED_FILE = os.path.join(GAME_PATH, "resources.assets.patched")
ORIG_FILE = os.path.join(GAME_PATH, "resources.assets.orig")


def print_missing_assets_error():
    """Print a clear error when the game assets file cannot be found."""
    print(f"[ERROR] {ASSETS_FILE} not found")
    print(f"Resolved game path: {GAME_PATH}")
    print("Tip: set DUST_FRONT_RTS_DATA_PATH if your game is installed elsewhere.")


def patch():
    """Generate the localized resources.assets patch file."""
    if not os.path.exists(ASSETS_FILE):
        print_missing_assets_error()
        return False

    if not os.path.exists(BACKUP_FILE):
        print("Creating backup...")
        shutil.copy2(ASSETS_FILE, BACKUP_FILE)

    print(f"Loading {ASSETS_FILE}...")
    env = UnityPy.load(ASSETS_FILE)

    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue

        data = obj.read()
        text = str(getattr(data, "m_Script", ""))
        if not text or len(text) < 100:
            continue

        # Detect the localization CSV by its header.
        if "Keys,Russian" not in text[:100]:
            continue

        print(f"\nProcessing TextAsset path_id={obj.path_id}...")

        if "\r\n" in text:
            lines = text.split("\r\n")
            line_ending = "\r\n"
        else:
            lines = text.split("\n")
            line_ending = "\n"

        new_lines = []
        translated = 0

        for line in lines:
            stripped = line.strip()

            if not stripped:
                new_lines.append(line)
                continue

            if stripped.startswith("Keys,"):
                new_lines.append(line + ",Chinese")
                continue

            comma_pos = line.find(",")
            if comma_pos == -1:
                new_lines.append(line)
                continue

            key = line[:comma_pos].strip()
            if not key:
                new_lines.append(line)
                continue

            cn_text = TRANSLATIONS.get(key, "")
            if cn_text:
                translated += 1

            if "," in cn_text or '"' in cn_text or "\n" in cn_text:
                cn_text = '"' + cn_text.replace('"', '""') + '"'

            new_lines.append(line + "," + cn_text)

        new_text = line_ending.join(new_lines)
        print(f"  Translated: {translated}, Size: {len(text)} -> {len(new_text)}")

        data.m_Script = new_text
        data.save()

    print(f"\nSaving to {PATCHED_FILE}...")
    with open(PATCHED_FILE, "wb") as file_handle:
        file_handle.write(env.file.save())

    print("[OK] Patch generated")
    return True


def apply():
    """Apply the generated patch by swapping resources.assets."""
    if not os.path.exists(PATCHED_FILE):
        print(f"[ERROR] {PATCHED_FILE} not found. Run 'patch' first.")
        return False

    if os.path.exists(ORIG_FILE):
        os.remove(ORIG_FILE)

    if os.path.exists(ASSETS_FILE):
        os.rename(ASSETS_FILE, ORIG_FILE)

    os.rename(PATCHED_FILE, ASSETS_FILE)
    print("[OK] Patch applied")
    return True


def translate():
    """Generate and apply the localization patch in one step."""
    if not patch():
        return False
    return apply()


def restore():
    """Restore the original resources.assets file."""
    if not os.path.exists(ORIG_FILE):
        print(f"[ERROR] {ORIG_FILE} not found. No backup to restore.")
        return False

    if os.path.exists(ASSETS_FILE):
        os.remove(ASSETS_FILE)

    os.rename(ORIG_FILE, ASSETS_FILE)
    print("[OK] Original restored")
    return True


def status():
    """Print the current file state for the target game directory."""
    files = {
        "resources.assets": ASSETS_FILE,
        "resources.assets.bak": BACKUP_FILE,
        "resources.assets.orig": ORIG_FILE,
        "resources.assets.patched": PATCHED_FILE,
    }

    print(f"Resolved game path: {GAME_PATH}")
    print("File status:")
    for name, path in files.items():
        exists = os.path.exists(path)
        size = os.path.getsize(path) if exists else 0
        file_status = f"{size:,} bytes" if exists else "not found"
        print(f"  {name}: {file_status}")

    return True


def main():
    """Dispatch the CLI command and return a process exit code."""
    if len(sys.argv) < 2:
        print("Usage: python run.py <command>")
        print("  patch      - Generate Chinese localization patch")
        print("  apply      - Apply patch (replace resources.assets)")
        print("  translate  - Generate and apply patch in one step")
        print("  restore    - Restore original files")
        print("  status     - Show current file status")
        return 1

    command = sys.argv[1].lower().strip()
    command_map = {
        "patch": patch,
        "apply": apply,
        "translate": translate,
        "restore": restore,
        "status": status,
    }

    action = command_map.get(command)
    if action is None:
        print(f"Unknown command: {command}")
        return 1

    try:
        return 0 if action() else 1
    except PermissionError:
        print("[ERROR] Access denied while modifying game files.")
        print("Please close the game and run the tool again.")
        return 1
    except Exception as exc:
        print(f"[ERROR] {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
