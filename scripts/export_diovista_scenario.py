#!/usr/bin/env python3
"""
洪水シナリオ YAML を DioVISTA で取り込み可能な成果物に変換する（DioVISTA は計算しない）。

出力:
  - breach_info.csv … 河川データ「破堤情報」→「インポート」用（列は公式エクスポート形式に準拠した最小セット）
  - simulation_params.json … [洪水シミュレーション]→[開始] ダイアログへの転記用
  - apply_in_diovista_ja.md … GUI 手順（3ステップ向け）
  - run_dfsCalc.cmd.example … Pro 版 + dfsCalc64 バッチ用テンプレート
"""
from __future__ import annotations

import argparse
import csv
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


def load_scenario(project_dir: Path, scenario_id: str) -> tuple[Path, dict]:
    for path in sorted((project_dir / "scenarios").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if data.get("id") == scenario_id:
            return path, data
    raise FileNotFoundError(scenario_id)


def write_breach_csv(out_dir: Path, scenario: dict) -> Path:
    """破堤情報エクスポート CSV（DioVISTA インポート用の骨格）。"""
    breach = scenario.get("breach", {})
    dam = scenario.get("dam", {})
    path = out_dir / "breach_info.csv"
    rows = [
        {
            "name": f"{dam.get('name', 'ダム')}_決壊",
            "river_name": scenario.get("hydrology", {}).get("mainRiver", "石手川"),
            "breach_pattern": breach.get("pattern", ""),
            "breach_start_offset_hours": breach.get("breachStartOffsetHours", 0),
            "breach_width_m": breach.get("breachWidthM", ""),
            "breach_formation_time_hours": breach.get("breachFormationTimeHours", ""),
            "notes": "YAMLから自動生成。距離・水位・幅時系列はGUIまたはマスターfsxprojで補完",
        }
    ]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path


def write_simulation_params(out_dir: Path, scenario: dict) -> Path:
    sim = scenario.get("simulation", {})
    rainfall = scenario.get("rainfall", {})
    params = {
        "scenarioId": scenario.get("id"),
        "scenarioName": scenario.get("name"),
        "meshSizeM": sim.get("meshSizeM"),
        "durationHours": sim.get("durationHours"),
        "timeStepSeconds": sim.get("timeStepSeconds"),
        "rainfallEnabled": rainfall.get("enabled", False),
        "freeEditionLimits": {
            "maxDurationHours": 6,
            "minMeshSizeM": 25,
            "note": "Free Edition は公式制限あり。超える場合は製品版またはパラメータを調整",
        },
        "diovistaGui": {
            "menu": "[洪水シミュレーション] → [シミュレーション開始]",
            "fields": {
                "計算メッシュサイズ": sim.get("meshSizeM"),
                "計算時間": f"{sim.get('durationHours', 6)}時間0分（Freeは6時間以内）",
            },
        },
    }
    path = out_dir / "simulation_params.json"
    path.write_text(json.dumps(params, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def write_apply_md(out_dir: Path, scenario_id: str) -> Path:
    text = f"""# DioVISTA 3ステップ適用手順 — {scenario_id}

## 前提

- マスタープロジェクト `matsuyama_master.fszproj`（または `.fsxproj`）を **1回だけ** 用意していること（地図・河川・計算領域を含む）。
- 本フォルダは `export_diovista_scenario.py` の出力物です。**YAML の代替インポート**ではなく、**DioVISTA が読める形式への変換結果**です。

## ステップ1 — 地図（＝マスターを開く）

1. DioVISTA を起動
2. **[ファイル] → [プロジェクトを開く]**
3. `matsuyama_master.fszproj` を選択

（地図データはマスターに紐づく `dataset.ini` で既に参照されている想定）

## ステップ2 — シナリオ（＝条件をインポート）

**方法A（推奨）: シナリオ別プロジェクト断片**

1. **[ファイル] → [プロジェクトのインポート]**
2. `scenario_fragment_{scenario_id}.fszproj` を選択（事前にマスターから S01 条件だけ保存した断片）
3. 取り込む項目に **防災ダム・破堤・降雨** 等をチェック → **[インポート]**

**方法B: 破堤情報 CSV**

1. 左ツリー **[シミュレーション条件] → [河川] → （石手川）→ [破堤情報]**
2. **[インポート]** → 本フォルダの `breach_info.csv`
3. `simulation_params.json` の値を **[シミュレーション開始]** ダイアログに入力

## ステップ3 — シミュレーション

1. **[洪水シミュレーション] → [シミュレーション開始]**
2. `simulation_params.json` を参照して **計算メッシュ・計算時間** を設定
3. **[開始]**

---

### 製品版のみ: GUI の代わりにバッチ

`run_dfsCalc.cmd.example` を編集し、コマンドプロンプトで実行（[バッチ処理入門](https://diovista-ja.hitachi-power-solutions.com/faq/faq_2_8-batch-processing-101.html)）。
"""
    path = out_dir / "apply_in_diovista_ja.md"
    path.write_text(text, encoding="utf-8")
    return path


def write_dfs_calc_example(out_dir: Path, scenario: dict) -> Path:
    sim = scenario.get("simulation", {})
    mesh = sim.get("meshSizeM", 25)
    hours = min(int(sim.get("durationHours", 6)), 6)
    seconds = hours * 3600
    lines = [
        "@echo off",
        "REM DioVISTA Pro + dfsCalc64.exe 用テンプレート（パスを環境に合わせて編集）",
        "set EXE=C:\\Program Files\\Hitachi\\DioVISTA Flood\\bin\\dfsCalc64.exe",
        "set DATASET=%LOCALAPPDATA%\\Hitachi\\DioVISTA\\...\\dataset.ini",
        "set PROJECT=matsuyama_master.fsxproj",
        f"REM シナリオ: {scenario.get('id')}",
        f"\"%EXE%\" -d \"%DATASET%\" -m {mesh} -o {scenario.get('id')} -O . -I 60 -t {seconds} \"%PROJECT%\"",
    ]
    path = out_dir / "run_dfsCalc.cmd.example"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def export_one(project_dir: Path, scenario_id: str, out_dir: Path | None) -> dict:
    _, scenario = load_scenario(project_dir, scenario_id)
    target = out_dir or (project_dir / "diovista_bundles" / scenario_id)
    target.mkdir(parents=True, exist_ok=True)

    paths = {
        "breach_csv": write_breach_csv(target, scenario),
        "simulation_params": write_simulation_params(target, scenario),
        "apply_md": write_apply_md(target, scenario_id),
        "dfs_calc": write_dfs_calc_example(target, scenario),
    }
    try:
        import subprocess

        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts/diovista_apply_scenario.py"),
                "official-csv",
                "--scenario",
                scenario_id,
                "--out",
                str(target / "river_breach_official.csv"),
            ],
            check=True,
            capture_output=True,
        )
        paths["river_breach_official_csv"] = target / "river_breach_official.csv"
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    manifest = {
        "scenarioId": scenario_id,
        "sourceYaml": f"scenarios/{scenario_id}.yaml",
        "outputs": {k: str(v.relative_to(project_dir)) for k, v in paths.items()},
        "limitation": "DioVISTAはYAMLを直接読み込まない。本バンドル＋マスタープロジェクトで3ステップ運用",
    }
    (target / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="YAMLシナリオ→DioVISTA取込用バンドル")
    parser.add_argument("--project", type=Path, default=DEFAULT_PROJECT)
    parser.add_argument("--scenario", help="シナリオ ID（--all と排他）")
    parser.add_argument("--all", action="store_true", help="scenarios/*.yaml をすべて出力")
    parser.add_argument(
        "--out",
        type=Path,
        help="出力先（既定: project/diovista_bundles/<scenario_id>）",
    )
    args = parser.parse_args()
    project_dir = args.project.resolve()
    if args.all:
        manifests = []
        for path in sorted((project_dir / "scenarios").glob("*.yaml")):
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            sid = data.get("id") or path.stem
            manifests.append(export_one(project_dir, sid, args.out))
        print(json.dumps({"exported": manifests}, ensure_ascii=False, indent=2))
        return 0
    if not args.scenario:
        print("--scenario または --all を指定してください", file=sys.stderr)
        return 2
    manifest = export_one(project_dir, args.scenario, args.out)
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())