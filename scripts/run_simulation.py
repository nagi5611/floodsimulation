#!/usr/bin/env python3
"""
洪水シミュレーション起動ラッパー。

既定: ドライランのみ（計算しない）。
実計算: --execute を明示した場合のみ、外部エンジンへの起動手順を表示する。
       本リポジトリ内で数値計算ライブラリによる求解は行わない。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML が必要です: pip install pyyaml", file=sys.stderr)
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECT = ROOT / "projects/matsuyama-ishite-dam-breach"


def load_project(project_dir: Path) -> dict:
    with (project_dir / "project.json").open(encoding="utf-8") as f:
        return json.load(f)


def load_scenario(project_dir: Path, scenario_id: str) -> tuple[Path, dict]:
    scenarios_dir = project_dir / "scenarios"
    for path in sorted(scenarios_dir.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if data.get("id") == scenario_id:
            return path, data
    raise FileNotFoundError(f"シナリオ id={scenario_id} が見つかりません")


def engine_instructions(engine: str, project_dir: Path, scenario: dict) -> str:
    run_manifest = {
        "project": project_dir.name,
        "scenarioId": scenario.get("id"),
        "engine": engine,
        "meshSizeM": scenario.get("simulation", {}).get("meshSizeM"),
        "durationHours": scenario.get("simulation", {}).get("durationHours"),
        "hazardType": scenario.get("hazardType"),
        "dam": scenario.get("dam", {}),
        "breach": scenario.get("breach", {}),
        "rainfall": scenario.get("rainfall", {}),
        "dataCatalog": str(project_dir / "data/catalog.yaml"),
        "outputsDir": str(project_dir / "outputs" / scenario.get("id", "unknown")),
    }
    lines = [
        "=== 手動実行チェックリスト ===",
        json.dumps(run_manifest, ensure_ascii=False, indent=2),
        "",
    ]
    if "DioVISTA" in engine:
        lines.extend(
            [
                "【DioVISTA/Flood 手順（Windows）】",
                "1. DioVISTA/Flood Free Edition または製品版をインストール",
                "   https://diovista-ja.hitachi-power-solutions.com/cover/cover_download.html",
                "2. 国土地理院 DEM5A・河道データを data/catalog.yaml に従い取得",
                "3. GUI: 新規プロジェクト → 計算メッシュ・流域を松山市域に設定",
                "4. ダム/破堤: メニュー「ダム/ため池決壊シミュレーション」で石手川ダムを設定",
                "5. 本リポジトリのシナリオYAML（breach/rainfall）を入力値として転記",
                "6. 結果を projects/.../outputs/<scenario_id>/ にエクスポート",
                "",
                "Free Edition 制限: 6時間超・25m細メッシュ不可（公式FAQ参照）",
            ]
        )
    elif "HEC-RAS" in engine:
        lines.extend(
            [
                "【HEC-RAS 2D 手順】",
                "1. HEC-RAS 6.x をインストール（USACE）",
                "2. 地形（GeoTIFF）・河道中心線・横断面をインポート",
                "3. 2D Flow Area を松山市域＋石手川廊状に設定",
                "4. Dam Break / Lateral Structure で破堤条件を設定",
                "5. 本シナリオの breach / dam.storage を境界条件に反映",
                "6. 計算後、Max Water Surface を GeoTIFF 出力",
            ]
        )
    else:
        lines.append(f"エンジン '{engine}' は手順を docs/MANUAL_RUN_ja.md に追記してください。")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="洪水シミュレーション起動（既定: ドライラン）")
    parser.add_argument(
        "--project",
        type=Path,
        default=DEFAULT_PROJECT,
        help="プロジェクトディレクトリ",
    )
    parser.add_argument(
        "--scenario",
        required=True,
        help="シナリオID（例: S01_dam_breach_instant_full_pool）",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="外部エンジン向けの実行手順・マニフェストを出力（リポジトリ内求解はしない）",
    )
    parser.add_argument(
        "--write-manifest",
        type=Path,
        help="run_manifest.json の出力先（任意）",
    )
    args = parser.parse_args()

    project_dir = args.project.resolve()
    project = load_project(project_dir)
    scenario_path, scenario = load_scenario(project_dir, args.scenario)
    engine = scenario.get("simulation", {}).get("engine", "unknown")

    print(f"プロジェクト: {project.get('title')}")
    print(f"シナリオ: {scenario.get('id')} ({scenario_path.name})")
    print(f"エンジン: {engine}")
    print(f"モード: {'execute（手順出力）' if args.execute else 'dry-run（計算なし）'}")

    if not args.execute:
        print(
            "\n計算は実行していません。手動実行するには同じコマンドに --execute を付けてください。"
        )
        return 0

    text = engine_instructions(engine, project_dir, scenario)
    print("\n" + text)

    if args.write_manifest:
        out = Path(args.write_manifest)
        out.parent.mkdir(parents=True, exist_ok=True)
        manifest = json.loads(text.split("=== 手動実行チェックリスト ===\n")[1].split("\n\n")[0])
        out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nマニフェスト保存: {out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())