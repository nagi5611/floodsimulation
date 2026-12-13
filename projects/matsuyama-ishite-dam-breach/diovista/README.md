# DioVISTA マスター／シナリオ断片（ユーザー作成）

このフォルダにマスター／断片を置きます。**Git コミットは `committed/`・`templates/` のみ**（詳細は下表）。

| ファイル | 用途 |
|----------|------|
| `matsuyama_master.fszproj` | **3ステップの1**: 地図・河川・計算領域入りマスター |
| `scenario_fragment_S01_dam_breach_instant_full_pool.fszproj` | **3ステップの2**: S01 条件のインポート用断片 |
| `scenario_fragment_S02_....fszproj` | S02 用 |
| `scenario_fragment_S03_....fszproj` | S03 用 |

作成手順: [docs/DIOVISTA_FSZPROJ_SETUP_ja.md](../../../docs/DIOVISTA_FSZPROJ_SETUP_ja.md)  
GUI 最小化: [docs/DIOVISTA_HEADLESS_ja.md](../../../docs/DIOVISTA_HEADLESS_ja.md)  
実機検証: [docs/DIOVISTA_THREE_STEP_VERIFICATION_ja.md](../../../docs/DIOVISTA_THREE_STEP_VERIFICATION_ja.md)  

| 場所 | Git |
|------|-----|
| `committed/` | `.fszproj` / `.fsxproj` を **コミット可**（生成後） |
| `templates/` | 断片メタデータ（MANIFEST） |
| ルート直下 `*.fszproj` | 無視（`.gitignore`） |

YAML から取込用 CSV/JSON を生成:

```bash
python3 ../../../scripts/export_diovista_scenario.py --scenario S01_dam_breach_instant_full_pool
```