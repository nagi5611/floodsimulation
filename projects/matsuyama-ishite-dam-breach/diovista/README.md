# DioVISTA マスター／シナリオ断片（ユーザー作成）

このフォルダに、初回セットアップで作成したファイルを置きます（Git にはコミットしない想定）。

| ファイル | 用途 |
|----------|------|
| `matsuyama_master.fszproj` | **3ステップの1**: 地図・河川・計算領域入りマスター |
| `scenario_fragment_S01_dam_breach_instant_full_pool.fszproj` | **3ステップの2**: S01 条件のインポート用断片 |
| `scenario_fragment_S02_....fszproj` | S02 用 |
| `scenario_fragment_S03_....fszproj` | S03 用 |

作成手順: [docs/DIOVISTA_FSZPROJ_SETUP_ja.md](../../../docs/DIOVISTA_FSZPROJ_SETUP_ja.md)  
実機検証: [docs/DIOVISTA_THREE_STEP_VERIFICATION_ja.md](../../../docs/DIOVISTA_THREE_STEP_VERIFICATION_ja.md)  
`.fszproj` は `.gitignore` 対象（ローカル生成物）

YAML から取込用 CSV/JSON を生成:

```bash
python3 ../../../scripts/export_diovista_scenario.py --scenario S01_dam_breach_instant_full_pool
```