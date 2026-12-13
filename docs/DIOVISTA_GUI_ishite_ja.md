# DioVISTA/Flood GUI 操作手順 — 石手川ダム決壊（松山市域）

リポジトリのシナリオ `S01_dam_breach_instant_full_pool.yaml` を横に置き、**手で DioVISTA に転記**して計算するための手順です。

**出典（操作名・メニュー構成）**: [DioVISTA Flood オンラインヘルプ](https://diovista-ja.hitachi-power-solutions.com/index.html)  
**注意**: 本リポジトリの YAML / `run_manifest.json` は **DioVISTA が自動読み込みしない**。破堤流量 CSV など、DioVISTA がサポートする形式だけ別途インポート可能。

---

## 0. 事前準備

| 項目 | 内容 |
|------|------|
| OS | Windows 10/11 64bit（[Free Edition](https://diovista-ja.hitachi-power-solutions.com/cover/cover_download.html) 可） |
| 標高 | 国土地理院 DEM5A または基盤地図情報数値標高モデル → [地図コンバータ](https://diovista-ja.hitachi-power-solutions.com/mapconverter/mapconverter-supported.html) で DioVISTA 用地形データに変換 |
| 河川 | 河道縦横断・河川基盤地図が望ましい（松山河川国道事務所） |
| 学習 | [サンプル Kinugawa_2015](https://diovista-ja.hitachi-power-solutions.com/cover/cover_sample-project.html)（堤防決壊・6時間）で操作に慣れる |
| Free 制限 | **計算 6時間超不可**、**メッシュ 25m より細かく不可**（[FAQ](https://diovista-ja.hitachi-power-solutions.com/cover/cover_download.html)） |

松山市域の中心緯度はおおよそ **33.84°N**（[ファイル]→テンプレート新規→緯度経度の中心緯度に使用）。

---

## 1. 起動とプロジェクトフォルダ

1. `DioVISTA\bin\DioVISTA64.exe` を起動（[チュートリアル/起動](https://diovista-ja.hitachi-power-solutions.com/tut/tut_1_1-start.html)）。
2. 初回は「プロジェクトフォルダを指定」→ 保存用フォルダ（例: `Documents\DioVISTAProjects\matsuyama-ishite`）を選ぶ。

---

## 2. 新規プロジェクト（松山市・緯度経度）

1. メニュー **[ファイル] → [テンプレートから新規作成] → [緯度経度座標]**（[プロジェクト操作](https://diovista-ja.hitachi-power-solutions.com/tut/tut_3_1-operate-project-file.html)）。
2. **[緯度経度座標の新規作成]** で **中心緯度: 33.84**（松山市付近）→ **[OK]**。  
   ※ 30秒単位に丸められる。確定値は後で **[プロジェクト] → プロパティ → 中心緯度** で確認。
3. 地図を **石手川ダム（白鷺湖・松山市湯山柳／宿野町付近）** まで移動・ズーム。
4. **[ファイル] → [プロジェクトを保存]** → 例: `matsuyama_ishite_dam_break.fszproj`（Free 版は独自形式）。

### プロジェクトプロパティ（推奨）

左ツリー **[プロジェクト] → プロパティ**（[プロパティ一覧](https://diovista-ja.hitachi-power-solutions.com/man/man_6_2-project-propaty.html)）:

| 項目 | 松山市・石手川向けの目安 |
|------|-------------------------|
| シミュレーション日時 | 決壊想定日時（例: 台風期の仮想日） |
| 対象とする地形データ | **5m**（DEM5A 変換済みがある場合） |
| 氾濫方程式 | ハザードマップ比較なら **マニュアル第4版準拠**（Free は **線形式のみ** の制限あり） |
| 家屋倒壊危険ゾーン（氾濫）を計算する | 必要なら **True** |

---

## 3. 地形（DEM）の読み込み

### 3a. 標準搭載の確認

メニュー **[地図]**（または地図種別切替）で **国土地理院数値地図 5m/50m メッシュ（標高）** が使えるか確認（[機能/地図](https://www.hitachi-power-solutions.com/service/digital/diovista/flood/function/index.html)）。  
愛媛・松山は **5m CD-ROM 地域外**のことが多い（[FAQ 地形](https://diovista-ja.hitachi-power-solutions.com/faq/faq_7_1-data-source-of-elevation-data.html)）→ **自前 DEM 変換が必要**な場合がほとんどです。

### 3b. 自前 DEM（推奨）

1. [FGD](https://fgd.gsi.go.jp/download/menu.php) 等から **DEM5A**（`*.lem` + `header*.csv`）と **50m メッシュ** を取得。
2. 付属 **地図コンバータ** の `conf\config.cmd` と `GSI5\*.cmd` を設定（[5m 変換手順](https://diovista-ja.hitachi-power-solutions.com/mapconverter/convert-5mdem-steps.html)）。  
   - `zone`: 愛媛（19座標系）の該当番号  
   - `src` / `dst`: 入出力フォルダ  
3. バッチ実行後、DioVISTA の地図データフォルダに **5mメッシュ標高**（`dem1`〜`dem3`）ができる（[フォルダ構成](https://diovista-ja.hitachi-power-solutions.com/mapconverter/mapdata-sub-directory-tree.html)）。
4. DioVISTA で該当地図レイヤを有効化し、**松山市域＋石手川ダム〜幹川合流付近〜下流**が標高付きで表示されることを確認。

### 3c. 計算領域（氾濫メッシュ）

プロジェクトツリー **[計算領域] → 地形・粗度…** で対象範囲をカバー（市域全域は広いため、まず **石手川廊状＋主要市街**、段階的に拡大）。  
**[洪水シミュレーション] → 表示の詳細 → シミュレーション形状表示** でメッシュ境界を確認（[シミュレーションメニュー](https://diovista-ja.hitachi-power-solutions.com/man/man_5_5-simulation-menu.html)）。

---

## 4. 河川（石手川）の設定

1. ツリー **[シミュレーション条件] → [河川] → 右クリック → [河川の新規作成]**（[河川](https://diovista-ja.hitachi-power-solutions.com/man/man_6_13-river.html)）。
2. 名称: `石手川`。
3. データがある場合: **[河川縦横断データのインポート]** または **[河川形状データのインポート]**。
4. 無い場合（簡易）:
   - 子メニューで **左岸線・右岸線・河心線** を地図上クリックで定義（チュートリアル「河川を新規作成」を参照）。
   - **[横断線]** を配置し、**[横断図の確認・編集]** で地形取得（プロパティの **対象とする地形データ: 5m**）。
5. ダム下流側は **重信川合流点** まで延長（公表浸水想定の河川区間に合わせる）。
6. プロパティ例（S01・降雨なし）:
   - **上流端流量**: 決壊流入を使う場合は **0** または低流量で開始（後段で破堤流量を足す構成なら調整）。
   - **下流端水位**: 幹川重信川側の境界条件（潮位影響が小さい内陸なら等流・段落ちで設定）。

---

## 5. 防災ダム（石手川ダム・白鷺湖）の設定

ダム湖を表現する場合（[防災ダム](https://diovista-ja.hitachi-power-solutions.com/man/man_6_15-flood-control-dam.html)）:

1. プロジェクトツリー該当カテゴリ（チュートリアル「防災ダムを新規作成」参照）で **[防災ダムの新規作成]**。
2. 地図上で **白鷺湖（湛水面）** をポリゴン指定 → Enter 確定。
3. プロパティ:
   - **名称**: `石手川ダム`
   - **最高水位 / 初期水位**: YAML の `dam.storage.initialWaterLevelM`（容量配分図から転記）
   - **H-V式**: 水位–貯水量曲線（[...] で表入力）
4. **[シミュレーション条件] → [防災ダム] → 右クリック → [下流の河川を追加]**（[チュートリアル](https://diovista-ja.hitachi-power-solutions.com/tut/tut_5_12-flood-control-dam.html)）→ 石手川の岸線をクリック → Enter。
5. 同様に **上流河川**（ダム直上流）を接続。

**決壊時**は通常、放流ゲート制御は無効化し、**破堤・水柱崩壊**で一気に放出する想定（S01 の `dam.regulation.enabled: false` に相当する運用）。

---

## 6. ダム決壊（破堤・流出）の入力

日立機能一覧の **「ダム/ため池決壊シミュレーション」**（[機能](https://www.hitachi-power-solutions.com/service/digital/diovista/flood/function/index.html)）が製品版 GUI にある場合は、そのメニューに従う。  
手順が見つからない場合は、次の **公式ドキュメント上の代替**を使う（いずれも YAML を手転記）。

### 方法 A: 堤防への「破堤」＋流量時系列（決壊波を直接指定）

ダム体／ダム急降下堤を **構造物の堤防** として置き、**破堤流量**を与える（[堤防/破堤](https://diovista-ja.hitachi-power-solutions.com/man/man_6_5_-structure-levee-data.html)）。

1. **[シミュレーション条件] → [構造物] → [堤防]** でダム軸近傍に堤防線を作成。
2. 堤防を右クリック → **[破堤の新規作成]**。
3. 地図上で破堤幅の **始点・終点** → Enter。
4. プロパティ:
   - **発生日時**: 決壊時刻（S01 の `breach.breachStartOffsetHours`）
   - **流量 […]**: 時間(s)–流量(m³/s)（決壊流出ヒュードログラフ）
   - **破堤長**: 堤頂長 278m など（YAML `crestLengthM` を参照）
5. S01 の `pattern: instantaneous_full_width` は、**短時間で流量ピーク**する時系列で近似。

### 方法 B: 河川上の破堤箇所（水位起因）

河川モデル上のダム直下を破堤点とする（[河川/破堤箇所](https://diovista-ja.hitachi-power-solutions.com/man/man_6_13_-river-data.html)）。

1. **[河川] → 対象河川 → 右クリック → [新規作成] → [破堤箇所の新規作成]**。
2. 左右岸線上のダム直下をクリック → Enter。
3. プロパティ:
   - **破堤水位（m）**: 即時決壊なら **初期水位以下**に設定する等、開始条件を調整
   - **破堤幅（m） […]**: 時系列（[チュートリアル](https://diovista-ja.hitachi-power-solutions.com/tut/tut_5_10_-breach.html)）
   - **破堤敷高（m） […]**: 河床からの時系列
   - **破堤開始時刻（s）**: 0 またはシナリオ指定
4. 破堤幅の既定挙動（60分で最大幅等）は [FAQ](https://diovista-ja.hitachi-power-solutions.com/faq/faq_5_3-breach-width.html) 参照。

### 方法 C: 水柱崩壊（貯水の一括放出・検証用）

[水柱崩壊](https://diovista-ja.hitachi-power-solutions.com/man/man_6_3-collapse-water-column.html): 指定範囲に **一様な高さの水柱**が崩れる（質量保存検証用途もある）。

1. **[水柱崩壊の新規作成]**（プロジェクトツリー、チュートリアル「水柱崩壊を新規作成」参照）。
2. 白鷺湖を Ctrl+矩形 または折れ線で囲む → Enter。
3. **高さ（m）**: 貯水相当の代表水深（H-V 式から換算）。**発生日時**: 決壊時刻。
4. 下流は事前に **河川＋氾濫原メッシュ** がつながっていること。

**注意（事実）**: 方法 C は物理的な「堤体破壊」とは異なる近似。石手川ダムの公式決壊想定図が無い場合は、**方法 A/B と公表の放流量想定図**を突合して妥当性を検討すること。

### 破堤情報 CSV のインポート（任意）

複数破堤点がある場合: 河川データの **[破堤情報] → [インポート]** で CSV（[河川/データ](https://diovista-ja.hitachi-power-solutions.com/man/man_6_13_-river-data.html)）。  
リポジトリ YAML から Excel で CSV を作り、DioVISTA 形式に合わせる。

---

## 7. 降雨（S03 のみ）

S01 は `rainfall.enabled: false`。S03 では:

1. プロジェクトツリー **[降雨]**（または降雨シナリオ）を新規作成（チュートリアル「降雨を新規作成」）。
2. **24h 705mm** 等、YAML の `rainfall.hyetograph` を反映。
3. Free 版は **6時間以内** に計算時間を収める必要あり。

---

## 8. シミュレーション実行

1. **[洪水シミュレーション] → [シミュレーション開始]**（[メニュー](https://diovista-ja.hitachi-power-solutions.com/man/man_5_5-simulation-menu.html)）。
2. ダイアログ:
   | 項目 | S01 推奨 |
   |------|----------|
   | 計算時間 | **6時間以内**（Free）。`durationHours: 48` は製品版向け |
   | 計算メッシュサイズ | **25m**（Free 上限）。市域全域は計算負荷大 → 域を分けて実行も可 |
   | 流域解析精度 | 25m〜50m |
   | 保存間隔 | 60s など |
   | ログファイル名 | 例: `ishite_S01` |
3. **[開始]** → 進捗・ **[計算結果の表示]** でリアルタイム表示。
4. 中断: **[シミュレーション終了]**。

---

## 9. 結果表示・エクスポート

| 目的 | メニュー操作 |
|------|----------------|
| 最大浸水深 | **[洪水シミュレーション] → [最大浸水深] → [表示]** |
| KML（Free 可） | 同上 → **[KMLで出力]** → `outputs/S01_.../depth.kmz` |
| テキスト | **[最大浸水深] → [テキスト出力]** |
| 動画（製品版など） | **[エクスポート] → [計算結果を動画で出力]** |
| ガイドライン準拠 CSV/netCDF | 製品版・**[最大包絡のエクスポート]**（Free は制限、[ダウンロード FAQ](https://diovista-ja.hitachi-power-solutions.com/cover/cover_download.html)） |
| 危険度 | **[危険度表示]** / **[最大危険度表示]** |
| 家屋倒壊ゾーン | プロパティで有効化後 **[家屋倒壊ゾーン表示]** |

結果はリポジトリ `projects/matsuyama-ishite-dam-breach/outputs/S01_dam_breach_instant_full_pool/` にコピーして管理。

---

## 10. リポジトリ側との対応表

| YAML（S01） | DioVISTA で触る場所 |
|-------------|---------------------|
| `dam.storage.initialWaterLevelM` | 防災ダム → 初期水位 / H-V式 |
| `dam.crestLengthM` | 破堤長 |
| `breach.breachFormationTimeHours` | 破堤幅・流量の時系列 |
| `breach.breachStartOffsetHours` | 破堤開始時刻 / 発生日時 |
| `simulation.meshSizeM` | シミュレーション開始 → 計算メッシュサイズ |
| `simulation.durationHours` | シミュレーション開始 → 計算時間 |

事前に:

```bash
python3 scripts/run_simulation.py --scenario S01_dam_breach_instant_full_pool --execute
```

で `run_manifest.json` を印刷し、転記チェックリストとして使う（計算は DioVISTA のみ）。

---

## 11. 公表資料との位置づけ

- 松山河川国道事務所: **ダム放流量想定**の浸水想定図（堤体全決壊とは別想定）  
  https://www.skr.mlit.go.jp/matsuyam/river/sinsuisouteikuikizu.html  
- 石手川 **想定最大規模降雨 705mm/24h** の浸水想定区域図（ダム調節あり）— 同 URL  

DioVISTA 結果は **ユーザー定義の決壊シナリオ**であり、上記公表図の代替ではない。