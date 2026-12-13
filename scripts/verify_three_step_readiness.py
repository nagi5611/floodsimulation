#!/usr/bin/env python3
"""三操作ワークフロー用の成果物が揃っているか検証（DioVISTA GUI は実行しない）。"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "projects/matsuyama-ishite-dam-breach"
SCENARIOS = (
    "S01_dam_breach_instant_full_pool",
    "S02_dam_breach_progressive_partial",
    "S03_combined_max_rainfall_and_dam_breach",
)
REQUIRED_BUNDLE_FILES = (
    "breach_info.csv",
    "simulation_params.json",
    "apply_in_diovista_ja.md",
    "manifest.json",
    "run_dfsCalc.cmd.example",
)
DOCS = (
    "docs/DIOVISTA_THREE_STEP_WORKFLOW_ja.md",
    "docs/DIOVISTA_MAPCONVERTER_matsuyama_gsi5_ja.md",
    "docs/DIOVISTA_FSZPROJ_SETUP_ja.md",
    "docs/DIOVISTA_THREE_STEP_VERIFICATION_ja.md",
)
SCRIPTS = (
    "scripts/export_diovista_scenario.py",
    "scripts/diovista_map_pipeline.py",
)


def check(project: Path) -> dict:
    issues: list[str] = []
    ok: list[str] = []

    for rel in DOCS + SCRIPTS:
        if (ROOT / rel).is_file():
            ok.append(rel)
        else:
            issues.append(f"missing: {rel}")

    for scenario_id in SCENARIOS:
        bundle = project / "diovista_bundles" / scenario_id
        if not bundle.is_dir():
            issues.append(f"missing bundle dir: {bundle.relative_to(ROOT)}")
            continue
        for name in REQUIRED_BUNDLE_FILES:
            if not (bundle / name).is_file():
                issues.append(f"missing: {bundle.relative_to(ROOT)}/{name}")
            else:
                ok.append(f"{bundle.relative_to(ROOT)}/{name}")

    diovista = project / "diovista"
    for name in (
        "matsuyama_master.fszproj",
        "scenario_fragment_S01_dam_breach_instant_full_pool.fszproj",
        "scenario_fragment_S02_dam_breach_progressive_partial.fszproj",
        "scenario_fragment_S03_combined_max_rainfall_and_dam_breach.fszproj",
    ):
        p = diovista / name
        if p.is_file():
            ok.append(str(p.relative_to(ROOT)))
        else:
            issues.append(
                f"missing (Windows初回作成): {p.relative_to(ROOT)} — see DIOVISTA_FSZPROJ_SETUP_ja.md"
            )

    return {
        "readyForRepoAutomation": len([i for i in issues if "Windows初回" not in i]) == 0,
        "readyForGuiThreeStepOnWindows": len(issues) == 0,
        "issueCount": len(issues),
        "issues": issues,
        "checkedOkCount": len(ok),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=PROJECT)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = check(args.project.resolve())
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["readyForRepoAutomation"] else 1


if __name__ == "__main__":
    sys.exit(main())