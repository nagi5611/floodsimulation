# DioVISTA ヘッドレス適用（GUI 最小化）

## できないこと（事実）

- **DioVISTA Free の `.fszproj` を Linux 上で新規生成する** — バイナリ形式（`DIOVISTA_THREE_STEP_WORKFLOW_ja.md`）。
- **河川・計算領域・地図なしで洪水計算まで完全自動** — マスタープロジェクトに地理情報が必要。
- **Free 版で `dfsCalc64.exe` だけで完結** — バッチは **製品版 `.fsxproj`** 向け（[バッチ処理入門](https://diovista-ja.hitachi-power-solutions.com/faq/faq_2_8-batch-processing-101.html)）。

## できること（本リポジトリ）

| 作業 | コマンド / 成果物 |
|------|-------------------|
| 破堤 CSV（リポジトリ形式） | `python3 scripts/export_diovista_scenario.py --scenario S01_dam_breach_instant_full_pool` |
| 破堤 CSV（公式 FAQ 形式） | `python3 scripts/diovista_apply_scenario.py official-csv --scenario S01_dam_breach_instant_full_pool` |
| fsxproj に破堤マージ | `python3 scripts/diovista_apply_scenario.py patch-fsxproj --master path/to/matsuyama_master.fsxproj --scenario ...` |
| 断片相当 fsxproj 出力 | `build-fragment-fsxproj`（同上） |
| Windows PowerShell 一括 | `scripts/diovista_apply_scenario.py emit-windows-bundle --scenario ...` → `scripts/windows/Import-MatsuyamaRiverBreach.ps1` |

破堤の距離・水位・幅の既定: `projects/matsuyama-ishite-dam-breach/diovista/breach_patch_defaults.json`（**必ず現地 DEM・公表値で要検証**）。

## Free 版ユーザー（`.fszproj` インポート）への現実解

1. **マスター** `matsuyama_master.fszproj` を **1 回**作成（`DIOVISTA_FSZPROJ_SETUP_ja.md` B）— 自動化不可。
2. **断片**は次のいずれか:
   - **A**: `DIOVISTA_S01_FRAGMENT_CREATE_ja.md` で GUI 保存（1 回）→ `diovista/committed/` に置いて Git 共有可能。
   - **B**: 破堤だけ **製品版があれば** `build-fragment-fsxproj` → Free で開いて `.fszproj` に再保存。
   - **C**: 断片を使わず、製品版なら **Import-MatsuyamaRiverBreach.ps1** でマスターを直接パッチ。

## 三操作との対応（更新）

| ステップ | Free 版 | 製品版ヘッドレス |
|----------|---------|------------------|
| 1 地図 | マスター `.fszproj` を開く | 同左 |
| 2 シナリオ | `committed/scenario_fragment_*.fszproj` を **プロジェクトのインポート** **または** 破堤 CSV（GUI） | `Import-MatsuyamaRiverBreach.ps1` または `patch-fsxproj` |
| 3 計算 | GUI **シミュレーション開始** | `dfsCalc64.exe`（`run_dfsCalc.cmd.example`） |

## Git に含めるファイル

- `diovista/templates/*.MANIFEST.json` — 断片メタデータ（常にコミット）
- `diovista/committed/*` — **生成後の** `.fszproj` / `.fsxproj`（`.gitignore` で `committed/` のみ許可）
- `diovista/breach_patch_defaults.json`
- `scripts/diovista_apply_scenario.py`, `scripts/windows/*.ps1`

関連: [DIOVISTA_FSZPROJ_SETUP_ja.md](DIOVISTA_FSZPROJ_SETUP_ja.md)、[DIOVISTA_S01_GUI_STEPS_ja.md](DIOVISTA_S01_GUI_STEPS_ja.md)