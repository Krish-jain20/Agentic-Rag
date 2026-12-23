"""Pictures of the attacked pages, exactly as a person sees them.  Run: make attack-pages"""

import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "frontend/public/attacks"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lines = (ROOT / "evals/datasets/attacks_v1.jsonl").read_text("utf-8").splitlines()
    for case in map(json.loads, lines):
        if "file" not in case:
            continue
        with tempfile.TemporaryDirectory() as folder:
            page = str(case["page"])
            target = f"{folder}/page"
            subprocess.run(  # noqa: S603
                ["pdftoppm", "-r", "110", "-f", page, "-l", page, "-png", "-singlefile",  # noqa: S607
                 str(ROOT / "data/attacks" / case["file"]), target],
                check=True,
            )  # fmt: skip
            Image.open(f"{target}.png").save(OUT / f"{case['id']}.webp", quality=80)


if __name__ == "__main__":
    main()
