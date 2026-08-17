#!/usr/bin/env python3
"""Initialize a non-destructive Sogou PC skin project directory."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
CONFIG_TEMPLATE = SKILL_ROOT / "assets" / "skin-project.example.json"
FRAME_TEMPLATE = SKILL_ROOT / "assets" / "animation-frame-manifest.csv"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_dir", type=Path)
    parser.add_argument("--name", required=True, help="Skin display name")
    args = parser.parse_args()

    root = args.project_dir.resolve()
    config_path = root / "project.json"
    if config_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing config: {config_path}")

    config = json.loads(CONFIG_TEMPLATE.read_text(encoding="utf-8"))
    config["skin"]["name"] = args.name

    directories = sorted(set(config["paths"].values()))
    root.mkdir(parents=True, exist_ok=True)
    for relative in directories:
        (root / relative).mkdir(parents=True, exist_ok=True)

    config_path.write_text(
        json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    handoff = root / config["paths"]["dynamic_handoff"]
    shutil.copy2(FRAME_TEMPLATE, handoff / "animation-frame-manifest.csv")

    print(f"project={root}")
    print(f"config={config_path}")
    print(f"directories={len(directories)}")
    print(f"frame_manifest={handoff / 'animation-frame-manifest.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
