# DioVISTA 3ステップ適用手順 — S03_combined_max_rainfall_and_dam_breach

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
2. `scenario_fragment_S03_combined_max_rainfall_and_dam_breach.fszproj` を選択（事前にマスターから S01 条件だけ保存した断片）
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
