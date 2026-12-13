# 地図コンバータ — 松山市・石手川向け GSI5（5m 標高）手順

国土地理院 **数値地図 5m メッシュ（標高）**（`*.lem` + `header*.csv`）を、DioVISTA が表示・計算に使えるタイル形式に変換し、`dataset.ini` に登録するまでの **コマンドプロンプト実行手順**です。

**出典**: [5m 変換手順](https://diovista-ja.hitachi-power-solutions.com/mapconverter/convert-5mdem-steps.html)、[変換手順概要](https://diovista-ja.hitachi-power-solutions.com/mapconverter/mapconverter-steps.html)

**対象範囲（リポジトリ `project.json`）**: 経度 132.65–133.05、緯度 33.72–33.98（松山市域＋石手川ダム〜下流）

---

## 0. パス例（環境に合わせて置換）

| 変数 | 例 |
|------|-----|
| `DIOVISTA` | `C:\Program Files\Hitachi\DioVISTA Flood` |
| `MAPCONV` | `%DIOVISTA%\01_地図コンバータ` |
| `MAPDATA` | `D:\mapdata` |
| `WORK` | `D:\geo\matsuyama_ishite` |

---

## 1. 国土地理院から 5m 標高を取得

1. [基盤地図情報ダウンロード](https://fgd.gsi.go.jp/download/menu.php) にログイン  
2. **数値地図 5m メッシュ（標高）** を選択  
3. 地図上で **松山市全域＋石手川上流（白鷺湖付近）** を含むタイルを選択してダウンロード  
4. 解凍し、次の構造に整理:

```text
D:\geo\matsuyama_ishite\gsi5_src\
  DATA\
    *.lem
  HEADER\
    *.csv
```

5. **50m メッシュ（標高）** も別途ダウンロード（`config.cmd` 用）:

```text
D:\geo\gsi50\DATA\
  （50m 標高ファイル一式）
```

> **基盤地図 DEM5A を GeoTIFF/JPGIS で持っている場合**は GSI5 ではなく **03_基盤地図情報コンバータ**（`JPS5` / `jpgis`）を使用（[手順](https://diovista-ja.hitachi-power-solutions.com/mapconverter/convert-nationalbasemap-steps-5mdem.html)）。本書は **LEM 形式の GSI5** 前提。

---

## 2. `conf\config.cmd` を編集

```bat
notepad "%MAPCONV%\conf\config.cmd"
```

| 項目 | 設定例 |
|------|--------|
| `gsi50` | `D:\geo\gsi50\DATA` |

パス末尾に **`\` を付けない**（[公式注意](https://diovista-ja.hitachi-power-solutions.com/mapconverter/convert-5mdem-steps.html)）。

---

## 3. バッチ `matsuyama_ishite_gsi5.cmd` を作成（sample.cmd 自動パッチ）

製品付属 `sample.cmd` の **呼び出し行はそのまま**、先頭の `set src` 等だけを松山向けに差し替えます。

```bat
cd /d %WORK%\floodsimulation
python scripts\diovista_map_pipeline.py patch-gsi5 ^
  --sample-cmd "%MAPCONV%\GSI5\sample.cmd" ^
  --output "%MAPCONV%\GSI5\matsuyama_ishite_gsi5.cmd"
```

既定値は `projects/matsuyama-ishite-dam-breach/converter/gsi5_matsuyama.defaults.json`。パスだけ変える場合:

```bat
python scripts\diovista_map_pipeline.py patch-gsi5 ^
  --sample-cmd "%MAPCONV%\GSI5\sample.cmd" ^
  --output "%MAPCONV%\GSI5\matsuyama_ishite_gsi5.cmd" ^
  --overrides "{\"src\":\"D:\\\\geo\\\\matsuyama_ishite\\\\gsi5_src\"}"
```

リポジトリ内ドライラン（参照 `sample_gsi5_reference.cmd`）:

```bash
python3 scripts/diovista_map_pipeline.py patch-gsi5 \
  --sample-cmd projects/matsuyama-ishite-dam-breach/converter/sample_gsi5_reference.cmd \
  --output /tmp/matsuyama_ishite_gsi5.cmd
```

**パラメータの要点**:

| パラメータ | 松山・石手川向け値 | 説明 |
|------------|-------------------|------|
| `src` | `D:\geo\matsuyama_ishite\gsi5_src` | 直下に `DATA` と `HEADER` |
| `dst` | `D:\geo\matsuyama_ishite\gsi5_out\matsuyama_ishite_dem5` | 変換出力先（空フォルダ推奨） |
| `zone` | **`4`** | **平面直角座標系 第IV系**（愛媛県・松山市は第4系。[国土地理院告示](https://www.gsi.go.jp/LAW/heimencho.html)） |
| `minLevel` | `10` | 表示レベル下限 |
| `maxLevel` | `16` | 表示レベル上限 |

`sample.cmd` の変数名に合わせ、雛形ファイル内の `set src=...` 等を書き換えてください。

---

## 4. 変換実行（コマンドプロンプト）

```bat
cd /d "%MAPCONV%\GSI5"
matsuyama_ishite_gsi5.cmd
```

- コマンドプロンプトが開き、終了したら `dst` に **`dem1` / `dem2` / `dem3`** 等ができる（[フォルダ構成](https://diovista-ja.hitachi-power-solutions.com/mapconverter/mapdata-sub-directory-tree.html)）。  
- 既存出力は **上書き**される。

---

## 5. `mapdata\data` へ配置

```bat
mkdir "%MAPDATA%\data\matsuyama_ishite_dem5"
xcopy /E /I /Y "D:\geo\matsuyama_ishite\gsi5_out\matsuyama_ishite_dem5\*" ^
              "%MAPDATA%\data\matsuyama_ishite_dem5\"
```

`GSI5\template` にある `dataset.ini` が出力に無い場合:

```bat
copy "%MAPCONV%\GSI5\template\dataset.ini" "%MAPDATA%\data\matsuyama_ishite_dem5\dataset.ini"
```

（テンプレート名は製品バージョンで異なる場合あり。`dst` 出力を確認すること。）

---

## 6. ルート `dataset.ini` に追記（自動）

**一括（変換出力のコピー + ini 追記）**:

```bat
python scripts\diovista_map_pipeline.py install-layer ^
  --mapdata-data "%MAPDATA%\data" ^
  --execute
```

**ini のみ追記**:

```bat
python scripts\diovista_map_pipeline.py register-dataset ^
  --dataset-ini "%MAPDATA%\data\dataset.ini" ^
  --execute
```

手動の場合は `[dataset]` に `matsuyama_ishite_dem5/dataset.ini` を **1行追加**（既存行は削除しない）。[地図定義の設定](https://diovista-ja.hitachi-power-solutions.com/mapconverter/mapsettings-files.html)

`dataset.ini` の場所は `%LocalAppData%\Hitachi\DioVISTA\DioVISTA.xml` の `<dataset>` で確認（[FAQ](https://diovista-ja.hitachi-power-solutions.com/faq/faq_10_1-path-of-mapdata.html)）。

---

## 7. DioVISTA で確認

1. DioVISTA 再起動  
2. 地図を松山市へ移動し、**5m 標高**レイヤ（または追加した地図名）が有効なことを確認  
3. **[プロジェクト] → プロパティ → 対象とする地形データ** を **5m** に  

以降、マスタープロジェクト保存 → [3ステップ運用](DIOVISTA_THREE_STEP_WORKFLOW_ja.md) の「ステップ1」に進む。

---

## トラブルシュート

| 現象 | 確認 |
|------|------|
| 位置ずれ | `zone=4` が正しいか。タイルが第4系外に無いか |
| 起動エラー dataset.ini | 追記パス typo。問題行を `;` でコメントアウト（[FAQ](https://diovista-ja.hitachi-power-solutions.com/faq/faq_10_2-error-when-loading-mapdata.html)） |
| Free で 5m 不可 | メッシュ 25m 制限は **計算**側。地形表示 5m とは別（[Free FAQ](https://diovista-ja.hitachi-power-solutions.com/cover/cover_download.html)） |