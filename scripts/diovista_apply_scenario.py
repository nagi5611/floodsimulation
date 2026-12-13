#!/usr/bin/env python3
"""
DioVISTA シナリオを GUI なしで適用するための補助（Linux/Windows 共通）。

- 製品版 .fsxproj（XML）へ riverBreach をマージ
- 公式 FAQ 形式の破堤 CSV を生成
- 断片相当の .fsxproj をマスターから書き出し（プロジェクトのインポート用に手元で使う）

注意: DioVISTA Free の .fszproj はバイナリのため本スクリプトでは生成できない。
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROJECT = ROOT / "projects/matsuyama-ishite-dam-breach"
DEFAULTS_PATH = DEFAULT_PROJECT / "diovista/breach_patch_defaults.json"

OFFICIAL_CSV_FIELDS = [
    "Name",
    "河川",
    "追加距離(m)",
    "左右岸",
    "破堤開始水位(TPm)",
    "破堤敷高(TPm)",
    "破堤幅",
    "合流点付近",
]


def load_defaults(scenario_id: str) -> dict:
    data = json.loads(DEFAULTS_PATH.read_text(encoding="utf-8"))
    if scenario_id not in data:
        raise KeyError(f"breach_patch_defaults.json に {scenario_id} がありません")
    return data[scenario_id]


def load_project_json() -> dict:
    return json.loads((DEFAULT_PROJECT / "project.json").read_text(encoding="utf-8"))


def formation_length_attr(width_m: float, formation_seconds: int) -> str:
    """DioVISTA riverBreach length 属性（時系列・幅）の簡易表現。"""
    half = round(width_m * 0.5, 3)
    full = round(width_m, 3)
    t = max(int(formation_seconds), 1)
    return f"2 0 {half} {t} {full}"


def levee_glev_attr(elevation_tp_m: float) -> str:
    return f"1 0 {elevation_tp_m}"


def bank_to_direction(bank: str) -> str:
    return "True" if bank.strip() == "右岸" else "False"


def write_official_breach_csv(out_path: Path, patch: dict) -> Path:
    row = {
        "Name": patch["breachName"],
        "河川": patch["riverName"],
        "追加距離(m)": patch["distanceM"],
        "左右岸": patch["bank"],
        "破堤開始水位(TPm)": patch["wlevTpM"],
        "破堤敷高(TPm)": patch["leveeGlevTpM"],
        "破堤幅": patch["widthM"],
        "合流点付近": "TRUE" if patch.get("isConfluenceZone") else "FALSE",
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OFFICIAL_CSV_FIELDS)
        writer.writeheader()
        writer.writerow(row)
    return out_path


def find_river(root: ET.Element, river_name: str) -> ET.Element:
    for river in root.findall(".//diffusionalRiver"):
        if river.get("name") == river_name:
            return river
    raise LookupError(f"fsxproj 内に河川 name={river_name!r} がありません")


def ensure_river_breaches(river: ET.Element) -> ET.Element:
    parent = river.find("riverBreaches")
    if parent is None:
        parent = ET.SubElement(river, "riverBreaches")
    return parent


def upsert_river_breach(river: ET.Element, patch: dict) -> None:
    breaches = ensure_river_breaches(river)
    name = patch["breachName"]
    existing = None
    for child in breaches.findall("riverBreach"):
        if child.get("name") == name:
            existing = child
            break
    breach = existing if existing is not None else ET.SubElement(breaches, "riverBreach")

    width = float(patch["widthM"])
    formation_s = int(patch["formationTimeSeconds"])
    attrs = {
        "name": name,
        "distance": str(patch["distanceM"]),
        "length": formation_length_attr(width, formation_s),
        "isConfluenceZone": "True" if patch.get("isConfluenceZone") else "False",
        "wlev": str(patch["wlevTpM"]),
        "leveeGlev": levee_glev_attr(float(patch["leveeGlevTpM"])),
        "direction": bank_to_direction(patch["bank"]),
        "planeGlev": "",
        "notOneway": "True",
        "reverseBreach": "False",
        "dischargeCoefAlpha": "1",
        "dischargeCoefTheta": "",
        "valid": "True",
    }
    start_s = patch.get("breachStartTimeSeconds")
    if start_s is not None and str(start_s) != "":
        attrs["breachStartTime"] = str(start_s)

    for key, value in attrs.items():
        breach.set(key, value)


def patch_fsxproj(master: Path, scenario_id: str, out: Path) -> Path:
    patch = load_defaults(scenario_id)
    tree = ET.parse(master)
    root = tree.getroot()
    river = find_river(root, patch["riverName"])
    upsert_river_breach(river, patch)
    out.parent.mkdir(parents=True, exist_ok=True)
    tree.write(out, encoding="utf-8", xml_declaration=True)
    return out


def build_fragment_fsxproj(master: Path, scenario_id: str, out: Path) -> Path:
    """マスターを複製し破堤だけ差し替えた断片相当ファイル（製品版 XML）。"""
    tmp = out.with_suffix(out.suffix + ".tmp")
    shutil.copy2(master, tmp)
    try:
        patch_fsxproj(tmp, scenario_id, out)
    finally:
        if tmp.exists():
            tmp.unlink()
    return out


def write_import_ps1(out_path: Path, scenario_id: str, csv_path: Path, proj_path: Path) -> Path:
    script = f"""# 公式 FAQ Import-Bp 相当（PowerShell 7+）
# 用法: .\\{out_path.name} -Project "{proj_path}" -Csv "{csv_path}"
param(
  [Parameter(Mandatory=$true)][string]$Project,
  [Parameter(Mandatory=$true)][string]$Csv
)
$ErrorActionPreference = "Stop"
[xml]$xml = Get-Content -LiteralPath $Project -Encoding UTF8
$table = Import-Csv -LiteralPath $Csv -Encoding UTF8
foreach ($bp in $table) {{
  $river = $xml.SelectSingleNode("floodSim/conditions/diffusionalRivers/diffusionalRiver [@name='$($bp.'河川')']")
  if ($null -eq $river) {{ throw "river $($bp.'河川') not found in $Project" }}
  $attributes = @{{
    name               = $bp.Name
    distance           = $bp."追加距離(m)"
    length             = "2 0 $([double]$bp."破堤幅" * 0.5) 900 $($bp."破堤幅")"
    isConfluenceZone   = if ($bp."合流点付近" -eq "TRUE") {{ "True" }} else {{ "False" }}
    wlev               = $bp."破堤開始水位(TPm)"
    leveeGlev          = "1 0 $($bp.'破堤敷高(TPm)')"
    direction          = if ($bp."左右岸" -eq "右岸") {{ "True" }} else {{ "False" }}
    planeGlev          = ""
    notOneway          = "True"
    reverseBreach      = "False"
    dischargeCoefAlpha = "1"
    dischargeCoefTheta = ""
    valid              = "True"
  }}
  $xRiverBreaches = $river.SelectSingleNode("riverBreaches")
  if ($null -eq $xRiverBreaches) {{
    $xRiverBreaches = $xml.CreateElement("riverBreaches")
    [void]$river.AppendChild($xRiverBreaches)
  }}
  $xRiverBreach = $xRiverBreaches.SelectSingleNode("riverBreach [@name='$($bp.Name)']")
  if ($null -eq $xRiverBreach) {{
    $xRiverBreach = $xml.CreateElement("riverBreach")
    [void]$xRiverBreaches.AppendChild($xRiverBreach)
  }}
  foreach ($key in $attributes.Keys) {{
    $xRiverBreach.SetAttribute($key, $attributes[$key])
  }}
}}
$dir = Split-Path -Parent $Project
$base = [System.IO.Path]::GetFileNameWithoutExtension($Project)
$out = Join-Path $dir ("$base" + "_scenario_{scenario_id}.fsxproj")
$xml.Save($out)
Write-Host "Wrote $out"
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(script, encoding="utf-8")
    return out_path


def cmd_official_csv(args: argparse.Namespace) -> int:
    patch = load_defaults(args.scenario)
    out = args.out or (
        DEFAULT_PROJECT / "diovista_bundles" / args.scenario / "river_breach_official.csv"
    )
    write_official_breach_csv(out, patch)
    print(json.dumps({"written": str(out)}, ensure_ascii=False))
    return 0


def cmd_patch(args: argparse.Namespace) -> int:
    out = args.out or args.master.with_name(
        args.master.stem + f"_with_{args.scenario}.fsxproj"
    )
    patch_fsxproj(args.master, args.scenario, out)
    print(json.dumps({"patched": str(out)}, ensure_ascii=False))
    return 0


def cmd_build_fragment(args: argparse.Namespace) -> int:
    committed = DEFAULT_PROJECT / "diovista/committed"
    out = args.out or committed / f"scenario_fragment_{args.scenario}.fsxproj"
    build_fragment_fsxproj(args.master, args.scenario, out)
    print(json.dumps({"fragment": str(out)}, ensure_ascii=False))
    return 0


def cmd_emit_windows_bundle(args: argparse.Namespace) -> int:
    bundle = DEFAULT_PROJECT / "diovista_bundles" / args.scenario
    csv_path = bundle / "river_breach_official.csv"
    write_official_breach_csv(csv_path, load_defaults(args.scenario))
    ps1 = ROOT / "scripts/windows/Import-MatsuyamaRiverBreach.ps1"
    write_import_ps1(ps1, args.scenario, csv_path, Path("%PROJECT%"))
    headless = ROOT / "scripts/windows/Apply-ScenarioHeadless.ps1.example"
    headless.parent.mkdir(parents=True, exist_ok=True)
    headless.write_text(
        f"""# DioVISTA 製品版: GUI なしで破堤を fsxproj に書き込み → dfsCalc64
# 1) matsuyama_master.fsxproj を diovista/committed/ に配置
# 2) PowerShell 7 で実行

$Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$Project = Join-Path $Repo "projects/matsuyama-ishite-dam-breach/diovista/committed/matsuyama_master.fsxproj"
$Csv = Join-Path $Repo "projects/matsuyama-ishite-dam-breach/diovista_bundles/{args.scenario}/river_breach_official.csv"
& (Join-Path $Repo "scripts/windows/Import-MatsuyamaRiverBreach.ps1") -Project $Project -Csv $Csv
$Patched = Join-Path (Split-Path $Project) "matsuyama_master_scenario_{args.scenario}.fsxproj"
$Exe = "C:\\Program Files\\Hitachi\\DioVISTA Flood\\bin\\dfsCalc64.exe"
# dataset.ini パスは環境に合わせて設定
$Dataset = "$env:LOCALAPPDATA\\Hitachi\\DioVISTA\\dataset.ini"
& $Exe -d $Dataset -m 25 -o {args.scenario} -O . -I 60 -t 21600 $Patched
""",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {"csv": str(csv_path), "ps1": str(ps1), "example": str(headless)},
            ensure_ascii=False,
        )
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="DioVISTA ヘッドレス適用（fsxproj/XML）")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_csv = sub.add_parser("official-csv", help="公式 FAQ 形式の破堤 CSV を出力")
    p_csv.add_argument("--scenario", required=True)
    p_csv.add_argument("--out", type=Path)
    p_csv.set_defaults(func=cmd_official_csv)

    p_patch = sub.add_parser("patch-fsxproj", help="マスター fsxproj に破堤をマージ")
    p_patch.add_argument("--master", type=Path, required=True)
    p_patch.add_argument("--scenario", required=True)
    p_patch.add_argument("--out", type=Path)
    p_patch.set_defaults(func=cmd_patch)

    p_frag = sub.add_parser("build-fragment-fsxproj", help="断片相当 fsxproj を生成")
    p_frag.add_argument("--master", type=Path, required=True)
    p_frag.add_argument("--scenario", required=True)
    p_frag.add_argument("--out", type=Path)
    p_frag.set_defaults(func=cmd_build_fragment)

    p_win = sub.add_parser("emit-windows-bundle", help="Windows 用 PS1/CSV を更新")
    p_win.add_argument("--scenario", required=True)
    p_win.set_defaults(func=cmd_emit_windows_bundle)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())