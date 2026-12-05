import os
import shutil
from pathlib import Path


def main():
    image_bytes = Path(__file__).resolve().with_name("entry.png").read_bytes()
    output_directory = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_directory.mkdir(parents=True, exist_ok=True)

    for stale_path in list(output_directory.iterdir()):
        if stale_path.is_symlink() or not stale_path.is_dir():
            stale_path.unlink()
        else:
            shutil.rmtree(stale_path)

    (output_directory / "entry.png").write_bytes(image_bytes)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
