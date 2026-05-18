"""
Consolidate shared modules from Hunyuan3D-2.1 to shared/ directory,
then update Hunyuan3D-2 to import from shared/.

Usage: python shared_setup.py [--dry-run]
"""
import os
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).parent
SHARED = BASE / "shared"
SOURCE = BASE / "Hunyuan3D-2.1"  # Canonical source
TARGETS = [BASE / "Hunyuan3D-2"]

MODULES = [
    "error_handler.py",
    "validators.py",
    "memory_manager.py",
    "cache_manager.py",
    "presets_manager.py",
    "api_auth.py",
]

def main():
    dry_run = "--dry-run" in sys.argv

    # Create shared directory
    if not dry_run:
        SHARED.mkdir(exist_ok=True)
        (SHARED / "__init__.py").write_text(
            '"""Shared modules for OneClick3D."""\n'
        )

    print(f"Source: {SOURCE}")
    print(f"Shared: {SHARED}")
    print(f"Targets: {[str(t) for t in TARGETS]}")
    print()

    for module in MODULES:
        src = SOURCE / module
        dst = SHARED / module

        if not src.exists():
            print(f"  SKIP {module} (not found in source)")
            continue

        print(f"  COPY {module} -> shared/")
        if not dry_run:
            shutil.copy2(str(src), str(dst))

        # Create re-export stubs in targets
        for target in TARGETS:
            target_file = target / module
            if target_file.exists():
                # Create backup
                backup = target / f"{module}.bak"
                if not dry_run:
                    if not backup.exists():
                        shutil.copy2(str(target_file), str(backup))

                # Replace with import redirect
                module_name = module.replace(".py", "")
                stub_content = (
                    f'"""Auto-generated stub — imports from shared/{module}"""\n'
                    f'import sys, os\n'
                    f'sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "shared"))\n'
                    f'from {module_name} import *\n'
                )
                print(f"  STUB {target.name}/{module}")
                if not dry_run:
                    target_file.write_text(stub_content)

    print()
    if dry_run:
        print("DRY RUN — no files were modified. Run without --dry-run to apply.")
    else:
        print("Done! Shared modules consolidated.")
        print("Hunyuan3D-2.1/ keeps the original files (canonical).")
        print("Hunyuan3D-2/ now imports from shared/ via stubs.")
        print("Backups saved as *.bak files.")


if __name__ == "__main__":
    main()
