# マスター・シナリオ断片 `.fszproj` の初回作成手順（Windows）

リポジトリは **YAML と取込バンドル**を管理します。**`.fszproj` は DioVISTA Free が生成するバイナリ形式**のため **Linux では生成不可**。  
**既定の保存先**: `projects/matsuyama-ishite-dam-breach/diovista/committed/`（**ここだけ Git コミット可**）。  
**GUI なし**（製品版 `.fsxproj`）: [DIOVISTA_HEADLESS_ja.md](DIOVISTA_HEADLESS_ja.md) と `scripts/diovista_apply_scenario.py`。

```
projects/matsuyama-ishite-dam-breach/diovista/
```

| ファイル名（固定） | 用途 |
|-------------------|------|
| `matsuyama_master.fszproj` | 三操作の **1**: 地図（dataset.ini 参照）・河川・計算領域・防災ダムの土台 |
| `scenario_fragment_S01_dam_breach_instant_full_pool.fszproj` | **2**: S01 条件のインポート用 |
| `scenario_fragment_S02_dam_breach_progressive_partial.fszproj` | S02 |
| `scenario_fragment_S03_combined_max_rainfall_and_dam_breach.fszproj` | S03 |

**出典**: [プロジェクトファイルの操作](https://diovista-ja.hitachi-power-solutions.com/tut/tut_3_1-operate-project-file.html)、詳細 GUI は [DIOVISTA_GUI_ishite_ja.md](DIOVISTA_GUI_ishite_ja.md)

---

## A. 地図が未登録の場合（先に1回だけ）

[地図パイプライン](DIOVISTA_MAPCONVERTER_matsuyama_gsi5_ja.md) または一括手順:

```bat
python scripts\diovista_map_pipeline.py plan --mapdata-data D:\mapdata\data
```

`patch-gsi5` → 変換 → `install-layer --execute` まで完了し、DioVISTA 再起動で **matsuyama_ishite_dem5** が表示されること。

---

## B. マスター `matsuyama_master.fszproj`

1. DioVISTA 起動 → **[ファイル] → [テンプレートから新規作成] → [緯度経度座標]**、中心緯度 **33.84**。
2. **[プロジェクト] → プロパティ** → **対象とする地形データ: 5m**（自前 DEM 登録済みの名称）。
3. [DIOVISTA_GUI_ishite_ja.md](DIOVISTA_GUI_ishite_ja.md) に従い **河川（石手川）・計算領域・石手川ダム** を最低限構築。  
   **破堤・降雨はまだ設定しない**（マスターは中性状態）。
4. **[ファイル] → [プロジェクトを保存]** → 上表の `matsuyama_master.fszproj` へ保存（リポジトリ clone 先の `diovista` フォルダ推奨）。

---

## C. シナリオ断片 `scenario_fragment_<id>.fszproj`

各シナリオ ID ごとに **1ファイル**。手順は S01 例。

1. マスターを開いた状態で、[GUI 手順](DIOVISTA_GUI_ishite_ja.md) または `diovista_bundles/S01_.../apply_in_diovista_ja.md` に従い **S01 の破堤・計算条件**だけを設定。
2. または `export_diovista_scenario.py` 出力の `breach_info.csv` を **[破堤情報] → [インポート]**。
3. **[ファイル] → [名前を付けて保存]** → `scenario_fragment_S01_dam_breach_instant_full_pool.fszproj`  
   **注意**: 「プロジェクトのインポート」用に **シミュレーション条件のみが変わったコピー**であること。地図・河川形状はマスターと一致させる。
4. S02・S03 も同様（YAML 変更後は export 再実行 → 断片を作り直す）。

**代替（方法A）**: マスター上で条件変更後 **[ファイル] → [プロジェクトを保存]** し、差分だけを別名保存するのではなく、公式の **[プロジェクトのインポート]** が期待する **別プロジェクトファイル**として保存（チュートリアル「プロジェクトのインポート」参照）。

---

## D. リポジトリへの同梱について

| 方式 | 可否 |
|------|------|
| `.fszproj` を Git にコミット | **技術的には可能**だが、DEM・河川データパスは **マシン依存**、Free 版ファイルは **再配布・ライセンス**に注意 |
| 推奨 | **手順書（本ファイル）+ ファイル名規約 + `verify_three_step_readiness.py`** で揃え、`.fszproj` は各 PC の `diovista/` にローカル保持 |

`.fszproj` をチーム共有する場合は、**相対パスで動くプロジェクトフォルダ**を DioVISTA に指定し、同じ `mapdata` 構成を再現すること。

---

## E. 三操作との対応

| 操作 | 使うファイル |
|------|----------------|
| 1 地図 | `matsuyama_master.fszproj` を **開く**（地図は dataset.ini 経由で既に有効） |
| 2 シナリオ | `scenario_fragment_<id>.fszproj` を **プロジェクトのインポート** |
| 3 計算 | **[シミュレーション開始]**（`simulation_params.json` 参照） |