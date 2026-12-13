#!/usr/bin/env python3
"""
DioVISTA 地図コンバータ後処理: GSI5 sample.cmd のパラメータ差し替え、dataset.ini 追記、変換成果物の mapdata 配置手順生成。

DioVISTA 本体は実行しない（クラウド／Linux でもドライラン可）。
Windows で --execute を付けるとファイルコピー・dataset.ini 更新を実施する。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DEFAULTS = (
    ROOT / "projects/matsuyama-ishite-dam-breach/converter/gsi5_matsuyama.defaults.json"
)
GSI5_VARS = ("src", "dst", "zone", "minLevel", "maxLevel")


def load_defaults(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def patch_set_lines(content: str, values: dict[str, str]) -> str:
    """sample.cmd 内の set var= 行を置換。無ければ @echo off の直後に挿入。"""
    lines = content.splitlines()
    existing = {k: False for k in GSI5_VARS}
    out: list[str] = []
    for line in lines:
        matched = False
        for key in GSI5_VARS:
            if key not in values:
                continue
            if re.match(rf"^\s*set\s+{key}\s*=", line, re.IGNORECASE):
                out.append(f"set {key}={values[key]}")
                existing[key] = True
                matched = True
                break
        if not matched:
            out.append(line)

    missing = [k for k in GSI5_VARS if k in values and not existing[k]]
    if missing:
        insert_at = 0
        for i, line in enumerate(out):
            if line.strip().lower().startswith("@echo"):
                insert_at = i + 1
                break
        block = [f"set {k}={values[k]}" for k in missing]
        out = out[:insert_at] + block + out[insert_at:]
    return "\n".join(out) + ("\n" if content.endswith("\n") else "")


def register_dataset_ini(ini_path: Path, entry: str, execute: bool) -> dict:
    """ルート dataset.ini の [dataset] に entry を1行追加（重複時はスキップ）。"""
    entry = entry.strip().replace("\\", "/")
    if not ini_path.is_file():
        if not execute:
            return {
                "action": "would_create",
                "path": str(ini_path),
                "entry": entry,
            }
        ini_path.parent.mkdir(parents=True, exist_ok=True)
        ini_path.write_text(f"[dataset]\n{entry}\n", encoding="utf-8")
        return {"action": "created", "path": str(ini_path), "entry": entry}

    text = ini_path.read_text(encoding="utf-8-sig")
    if entry in text:
        return {"action": "skipped_duplicate", "path": str(ini_path), "entry": entry}

    if not execute:
        return {"action": "would_append", "path": str(ini_path), "entry": entry}

    if "[dataset]" in text.lower():
        new_text = re.sub(
            r"(\[dataset\]\s*\r?\n)",
            rf"\1{entry}\n",
            text,
            count=1,
            flags=re.IGNORECASE,
        )
    else:
        new_text = text.rstrip() + f"\n\n[dataset]\n{entry}\n"
    ini_path.write_text(new_text, encoding="utf-8")
    return {"action": "appended", "path": str(ini_path), "entry": entry}


def cmd_patch_gsi5(args: argparse.Namespace) -> int:
    defaults = load_defaults(args.defaults)
    gsi5 = {**defaults["gsi5"], **(json.loads(args.overrides) if args.overrides else {})}
    values = {k: str(gsi5[k]) for k in GSI5_VARS if k in gsi5}

    sample = Path(args.sample_cmd)
    if not sample.is_file():
        print(f"sample.cmd が見つかりません: {sample}", file=sys.stderr)
        print(
            "DioVISTA 付属の 01_地図コンバータ\\GSI5\\sample.cmd を --sample-cmd に指定してください。",
            file=sys.stderr,
        )
        return 1

    patched = patch_set_lines(sample.read_text(encoding="utf-8"), values)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(patched, encoding="utf-8")
    print(json.dumps({"output": str(out_path), "patchedVars": values}, ensure_ascii=False, indent=2))
    return 0


def cmd_register_dataset(args: argparse.Namespace) -> int:
    defaults = load_defaults(args.defaults)
    ini_path = Path(args.dataset_ini)
    entry = args.entry or defaults["datasetIniEntry"]
    result = register_dataset_ini(ini_path, entry, args.execute)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_install_layer(args: argparse.Namespace) -> int:
    defaults = load_defaults(args.defaults)
    src = Path(args.converted_dir or defaults["gsi5"]["dst"])
    folder = args.folder or defaults["datasetFolderName"]
    mapdata_data = Path(args.mapdata_data)
    dest = mapdata_data / folder

    if not args.execute:
        print(
            json.dumps(
                {
                    "action": "would_copy",
                    "from": str(src),
                    "to": str(dest),
                    "then": "register dataset.ini",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if not src.is_dir():
        print(f"変換出力がありません: {src}", file=sys.stderr)
        return 1
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    ini_root = mapdata_data / "dataset.ini"
    entry = f"{folder}/dataset.ini"
    reg = register_dataset_ini(ini_root, entry, True)
    print(json.dumps({"copyTo": str(dest), "datasetIni": reg}, ensure_ascii=False, indent=2))
    return 0


def cmd_one_shot_plan(args: argparse.Namespace) -> int:
    """Windows 一括手順（コマンド列）を JSON で出力。"""
    defaults = load_defaults(args.defaults)
    gsi5_dir = args.gsi5_dir or r"%DIOVISTA%\01_地図コンバータ\GSI5"
    steps = [
        {
            "step": 1,
            "title": "config.cmd に gsi50",
            "cmd": f'notepad "%DIOVISTA%\\01_地図コンバータ\\conf\\config.cmd"',
            "set": defaults["configCmd"],
        },
        {
            "step": 2,
            "title": "sample.cmd から松山 GSI5 バッチ生成",
            "cmd": (
                f'python scripts\\diovista_map_pipeline.py patch-gsi5 '
                f'--sample-cmd "{gsi5_dir}\\sample.cmd" '
                f'--output "{gsi5_dir}\\matsuyama_ishite_gsi5.cmd"'
            ),
        },
        {
            "step": 3,
            "title": "GSI5 変換実行",
            "cmd": f'cd /d "{gsi5_dir}" && matsuyama_ishite_gsi5.cmd',
        },
        {
            "step": 4,
            "title": "mapdata へ配置 + dataset.ini",
            "cmd": (
                "python scripts\\diovista_map_pipeline.py install-layer "
                f"--mapdata-data \"{args.mapdata_data}\" --execute"
            ),
        },
        {
            "step": 5,
            "title": "DioVISTA 再起動後マスター fszproj を開く",
            "doc": "docs/DIOVISTA_FSZPROJ_SETUP_ja.md",
        },
    ]
    print(json.dumps({"defaults": defaults, "steps": steps}, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="DioVISTA 地図レイヤ登録パイプライン")
    p.add_argument("--defaults", type=Path, default=DEFAULT_DEFAULTS)
    sub = p.add_subparsers(dest="command", required=True)

    pp = sub.add_parser("patch-gsi5", help="sample.cmd を松山パラメータに差し替え")
    pp.add_argument("--sample-cmd", required=True)
    pp.add_argument("--output", required=True)
    pp.add_argument("--overrides", help='JSON 例: {"src":"D:\\\\a"}')
    pp.set_defaults(func=cmd_patch_gsi5)

    pr = sub.add_parser("register-dataset", help="dataset.ini に1行追加")
    pr.add_argument("--dataset-ini", required=True)
    pr.add_argument("--entry", help="既定: matsuyama_ishite_dem5/dataset.ini")
    pr.add_argument("--execute", action="store_true")
    pr.set_defaults(func=cmd_register_dataset)

    pi = sub.add_parser("install-layer", help="変換成果物を mapdata/data にコピー")
    pi.add_argument("--mapdata-data", required=True, help="例: D:\\mapdata\\data")
    pi.add_argument("--converted-dir")
    pi.add_argument("--folder")
    pi.add_argument("--execute", action="store_true")
    pi.set_defaults(func=cmd_install_layer)

    po = sub.add_parser("plan", help="Windows 一括手順を JSON 出力")
    po.add_argument("--gsi5-dir")
    po.add_argument("--mapdata-data", default=r"D:\mapdata\data")
    po.set_defaults(func=cmd_one_shot_plan)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())