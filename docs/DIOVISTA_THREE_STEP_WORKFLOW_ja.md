# DioVISTA 3ステップ運用 — 調査結果と実装方針

ユーザー要望:

1. 地図をインポート  
2. 設定ファイル（シナリオ）をインポート  
3. シミュレーションボタンを押す  

だけで洪水計算を回したい。

---

## 調査結論（事実）

| 項目 | 結果 |
|------|------|
| リポジトリの **YAML を DioVISTA が直接読む** | **できない**（公式ドキュメントにその機能なし） |
| **プラグイン API** | 公開ドキュメント上は **なし** |
| **シナリオの取り込み** | **[ファイル] → [プロジェクトのインポート]** で **別 `.fsxproj` / `.fszproj` のシミュレーション条件**を取り込む（[チュートリアル](https://diovista-ja.hitachi-power-solutions.com/tut/tut_3_1-operate-project-file.html)） |
| **破堤条件 CSV** | 河川 **[破堤情報] → [インポート]**（[河川/データ](https://diovista-ja.hitachi-power-solutions.com/man/man_6_13_-river-data.html)） |
| **降雨** | **NetCDF** のインポート（[降雨シナリオ](https://diovista-ja.hitachi-power-solutions.com/tut/tut_5_15-rainfall-scenrio.html)） |
| **地図（標高）** | 地図コンバータで事前変換 + `dataset.ini` 登録（GUI「インポート」1ボタンではない） |
| **計算の自動化** | **`dfsCalc64.exe`** コマンドライン（**製品版 `.fsxproj`** 向け、[バッチ入門](https://diovista-ja.hitachi-power-solutions.com/faq/faq_2_8-batch-processing-101.html)） |
| **クラウド** | **DioVISTA/Flood Web API**（プロジェクトファイル + APIキー。GUI 3クリックとは別経路） |

**推論**: 純粋に「YAML ファイルを DioVISTA にドラッグして実行」は **製品仕様上不可能**。  
**現実解**は「**マスタープロジェクト + シナリオバンドル + 公式インポート**」で **GUI 3操作に近づける**こと。

---

## 目指す3ステップ（GUI）

| ステップ | ユーザー操作 | 裏側の準備（1回／シナリオ更新時） |
|----------|--------------|-----------------------------------|
| **1. 地図** | **[ファイル] → [プロジェクトを開く]** → `matsuyama_master.fszproj` | 地図コンバータで DEM 配置 + `dataset.ini`（[地図コンバータ手順](DIOVISTA_MAPCONVERTER_matsuyama_gsi5_ja.md)） |
| **2. シナリオ** | **[ファイル] → [プロジェクトのインポート]** → `scenario_fragment_S01.fszproj` **または** 破堤 **CSV インポート** | `python scripts/export_diovista_scenario.py --scenario S01` |
| **3. 計算** | **[洪水シミュレーション] → [シミュレーション開始] → [開始]** | `simulation_params.json` がダイアログ値を記載 |

### マスタープロジェクトの作り方（初回のみ）

1. DioVISTA で松山・石手川の **河川・計算領域・防災ダム（石手川ダム）** を構築（[DIOVISTA_GUI_ishite_ja.md](DIOVISTA_GUI_ishite_ja.md)）。  
2. **[ファイル] → [プロジェクトを保存]** → `projects/matsuyama-ishite-dam-breach/diovista/matsuyama_master.fszproj`  
3. S01 用に条件だけ変えた断片を **[名前を付けて保存]** → `scenario_fragment_S01.fszproj`（同フォルダ）

YAML を変更したら **手順2の断片を作り直す**か、**export スクリプト + 破堤 CSV** で差分反映。

---

## リポジトリ実装（YAML → 取込用バンドル）

```bash
cd /path/to/floodsimulation
python3 -m pip install pyyaml
python3 scripts/export_diovista_scenario.py --all
python3 scripts/verify_three_step_readiness.py
```

出力先: `projects/matsuyama-ishite-dam-breach/diovista_bundles/<scenario_id>/`

| ファイル | 用途 |
|----------|------|
| `breach_info.csv` | 河川 **破堤情報インポート** |
| `simulation_params.json` | **シミュレーション開始** のパラメータ |
| `apply_in_diovista_ja.md` | 当該シナリオの GUI 手順 |
| `run_dfsCalc.cmd.example` | Pro + `dfsCalc64.exe` 用 |
| `manifest.json` | 生成物一覧 |

**クラウドエージェントは `dfsCalc64` を実行しない**（`simulation.policy.yaml`）。

---

## ステップ3だけコマンドにする場合（製品版）

GUI の **[開始]** の代わりに:

```bat
cd projects\matsuyama-ishite-dam-breach\diovista_bundles\S01_dam_breach_instant_full_pool
REM run_dfsCalc.cmd.example を編集後に実行
```

PowerShell で `.fsxproj` を YAML から書き換える高度な例は [バッチ FAQ](https://diovista-ja.hitachi-power-solutions.com/faq/faq_2_8-batch-processing-101.html)（鶴見川サンプル）。

Free Edition は **`.fszproj` が XML 編集不可**のため、**フル自動パッチは製品版 `.fsxproj` 前提**。

---

## 実装済み（リポジトリ）

- `scripts/diovista_map_pipeline.py` … GSI5 `sample.cmd` パッチ、`dataset.ini` 追記、mapdata 配置  
- `scripts/export_diovista_scenario.py --all` … S01〜S03 バンドル一括生成  
- `scripts/verify_three_step_readiness.py` … 成果物整合チェック  
- [DIOVISTA_FSZPROJ_SETUP_ja.md](DIOVISTA_FSZPROJ_SETUP_ja.md) … マスター／断片 `.fszproj` 作成  
- [DIOVISTA_THREE_STEP_VERIFICATION_ja.md](DIOVISTA_THREE_STEP_VERIFICATION_ja.md) … Windows 実機チェックリスト  

## 今後の拡張（未実装）

- 製品版 `.fsxproj` 向け **PowerShell 自動パッチ**（`riverBreach` XML）  
- S03 用 **降雨 NetCDF** 生成パイプライン  
- **Windows 実機で V1〜V5 全 OK**（検証ログは各 PC の `diovista/verification_log.json`）  

---

## 関連ドキュメント

- **[S01 GUI 操作手順表（一枚）](DIOVISTA_S01_GUI_STEPS_ja.md)**  
- [MANUAL_RUN_ja.md](MANUAL_RUN_ja.md)  
- [DIOVISTA_GUI_ishite_ja.md](DIOVISTA_GUI_ishite_ja.md)  
- [DIOVISTA_MAPCONVERTER_matsuyama_gsi5_ja.md](DIOVISTA_MAPCONVERTER_matsuyama_gsi5_ja.md)