# 石手川ダム決壊シナリオ — 手動実行手順

## 方針

- **クラウドエージェントは数値シミュレーションを実行しない**（`simulation.policy.yaml` 参照）。
- ユーザーが手元の PC で、シナリオ定義（YAML）を読みながら **DioVISTA/Flood** または **HEC-RAS 2D** 等で計算する。

## 前提

```bash
cd /path/to/floodsimulation
python3 -m pip install pyyaml   # 初回のみ
```

## 1. シナリオの検証（計算なし）

```bash
python3 scripts/validate_scenario.py
```

個別ファイル:

```bash
python3 scripts/validate_scenario.py \
  projects/matsuyama-ishite-dam-breach/scenarios/S01_dam_breach_instant_full_pool.yaml
```

## 2. ドライラン（既定・計算なし）

```bash
python3 scripts/run_simulation.py \
  --scenario S01_dam_breach_instant_full_pool
```

## 3. DioVISTA 3ステップ運用（YAML→取込バンドル）

```bash
python3 scripts/export_diovista_scenario.py --scenario S01_dam_breach_instant_full_pool
```

詳細: [DIOVISTA_THREE_STEP_WORKFLOW_ja.md](DIOVISTA_THREE_STEP_WORKFLOW_ja.md)

地図コンバータ（GSI5）: [DIOVISTA_MAPCONVERTER_matsuyama_gsi5_ja.md](DIOVISTA_MAPCONVERTER_matsuyama_gsi5_ja.md)

## 4. 手動実行用マニフェスト出力（計算は外部エンジン）

```bash
python3 scripts/run_simulation.py \
  --scenario S01_dam_breach_instant_full_pool \
  --execute \
  --write-manifest projects/matsuyama-ishite-dam-breach/outputs/S01_dam_breach_instant_full_pool/run_manifest.json
```

他シナリオ例:

```bash
# 部分決壊・感度分析
python3 scripts/run_simulation.py --scenario S02_dam_breach_progressive_partial --execute

# 想定最大降雨＋ダム決壊（複合）
python3 scripts/run_simulation.py --scenario S03_combined_max_rainfall_and_dam_breach --execute
```

## 5. 編集する設定ファイル

| ファイル | 役割 |
|----------|------|
| `projects/matsuyama-ishite-dam-breach/project.json` | 対象地域・デフォルトシナリオ |
| `projects/matsuyama-ishite-dam-breach/scenarios/*.yaml` | 降雨量・貯水量・決壊パターン |
| `projects/matsuyama-ishite-dam-breach/data/catalog.yaml` | DEM・河川・公表図の取得先 |
| `projects/matsuyama-ishite-dam-breach/simulation.policy.yaml` | 自動実行禁止ポリシー |

### 主なシナリオ ID

- `S01_dam_breach_instant_full_pool` — 満水付近・瞬時全決壊相当（基準）
- `S02_dam_breach_progressive_partial` — 部分・進展型（感度）
- `S03_combined_max_rainfall_and_dam_breach` — 705mm/24h 降雨併用（仮定）

YAML 内で典型的に変更する項目:

- `dam.storage.initialWaterLevelM` / `initialStorageM3` — 決壊時貯水
- `breach.breachWidthM` / `breachFormationTimeHours` — 決壊パターン
- `rainfall.hyetograph.total24hMm` — 降雨量
- `simulation.meshSizeM` / `durationHours` — 計算条件

## 6. DioVISTA/Flood での実行（Windows 推奨）

**画面操作の詳細**: [DIOVISTA_GUI_ishite_ja.md](DIOVISTA_GUI_ishite_ja.md)（プロジェクト作成〜結果出力までステップバイステップ）。

1. [Free Edition ダウンロード](https://diovista-ja.hitachi-power-solutions.com/cover/cover_download.html) または製品版
2. `data/catalog.yaml` に従い **DEM5A（5m）** を地図コンバータで DioVISTA 形式に変換
3. GUI でプロジェクト作成 → 防災ダム・河川・破堤／水柱崩壊で S01 YAML を転記
4. 計算後、最大浸水深を `outputs/<scenario_id>/` に出力

Free Edition の制限（公式）: **6時間超の現象不可**、**25m より細いメッシュ不可**。

## 7. 公表結果との比較（参考・計算代替ではない）

ダム堤体決壊専用の公表浸水図は見当たらない場合がある。比較用の**公式浸水想定**:

- [松山河川国道事務所 浸水想定区域図・ダム放流量想定図](https://www.skr.mlit.go.jp/matsuyam/river/sinsuisouteikuikizu.html)
- [まつやま洪水ハザードマップ 石手川版](https://www.city.matsuyama.ehime.jp/kurashi/bosai/bousai/keihatu/20-kozui_hazard_map.html)
- [重ねるハザードマップ](https://disaportal.gsi.go.jp/)

## 8. データ取得（手動）

- **DEM**: [基盤地図情報ダウンロード](https://fgd.gsi.go.jp/download/menu.php)（DEM5A）
- **河川**: 松山河川国道事務所に河道GIS・縦横断の利用可否を確認
- **境界**: 国土数値情報の行政区域または松山市オープンデータ