import shutil
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
TARGET = ROOT / "packaging" / "capacitor" / "www"

def copy_tree(src: Path, dst: Path):
    if not src.exists():
        print(f"Source not found: {src}")
        return
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)

def main():
    print(f"Exporting web UI to: {TARGET}")
    TARGET.mkdir(parents=True, exist_ok=True)
    # Copy templates (index.html) and static assets
    copy_tree(TEMPLATES, TARGET)
    static_target = TARGET / "static"
    copy_tree(STATIC, static_target)
    print("Export complete. Open packaging/capacitor in Android Studio after adding Capacitor files.")

if __name__ == '__main__':
    main()
