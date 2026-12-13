#!/usr/bin/env python3
"""
シナリオYAMLの構文チェックと必須キー確認（計算は行わない）。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML が必要です: pip install pyyaml", file=sys.stderr)
    sys.exit(1)

REQUIRED_TOP = ("id", "name", "hazardType", "simulation")


def load_yaml(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: ルートはマッピングである必要があります")
    return data


def validate_scenario(data: dict, path: Path) -> list[str]:
    errors: list[str] = []
    for key in REQUIRED_TOP:
        if key not in data:
            errors.append(f"{path}: 必須キー '{key}' がありません")
    sim = data.get("simulation")
    if isinstance(sim, dict):
        if "engine" not in sim:
            errors.append(f"{path}: simulation.engine がありません")
        if "meshSizeM" not in sim:
            errors.append(f"{path}: simulation.meshSizeM がありません")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="洪水シナリオYAMLを検証（非計算）")
    parser.add_argument(
        "paths",
        nargs="*",
        help="シナリオYAML（未指定時は matsuyama プロジェクト内の scenarios/*.yaml）",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    if args.paths:
        paths = [Path(p) for p in args.paths]
    else:
        paths = sorted(
            (root / "projects/matsuyama-ishite-dam-breach/scenarios").glob("*.yaml")
        )

    if not paths:
        print("検証対象のYAMLがありません", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    for path in paths:
        try:
            data = load_yaml(path)
            all_errors.extend(validate_scenario(data, path))
            print(f"OK (syntax): {path} — id={data.get('id')}")
        except Exception as e:
            all_errors.append(f"{path}: {e}")

    if all_errors:
        print("\n--- エラー ---", file=sys.stderr)
        for err in all_errors:
            print(err, file=sys.stderr)
        return 1
    print("\nすべてのシナリオが検証を通過しました。")
    return 0


if __name__ == "__main__":
    sys.exit(main())