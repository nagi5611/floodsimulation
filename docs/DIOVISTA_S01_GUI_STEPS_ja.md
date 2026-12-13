# DioVISTA GUI 操作手順表 — S01（松山・石手川ダム決壊）

**対象シナリオ ID**: `S01_dam_breach_instant_full_pool`  
**環境**: Windows 上の DioVISTA/Flood（Free Edition 可）  
**前提**: 次のファイルが **あなたの PC 上に実在**すること（Git には含まれない）。断片の作り方（クリック単位）は **[DIOVISTA_S01_FRAGMENT_CREATE_ja.md](DIOVISTA_S01_FRAGMENT_CREATE_ja.md)**。マスターは [DIOVISTA_FSZPROJ_SETUP_ja.md](DIOVISTA_FSZPROJ_SETUP_ja.md)。

| 必須ファイル | フルパス（リポジトリ clone 先を `REPO` とする） |
|--------------|--------------------------------------------------|
| マスター | `REPO\projects\matsuyama-ishite-dam-breach\diovista\matsuyama_master.fszproj` |
| S01 断片 | `REPO\projects\matsuyama-ishite-dam-breach\diovista\scenario_fragment_S01_dam_breach_instant_full_pool.fszproj` |

参照用（DioVISTA は **自動では読まない**。画面で手入力するときのメモ）:

| ファイル | フルパス |
|----------|----------|
| 計算パラメータ参照 | `REPO\projects\matsuyama-ishite-dam-breach\diovista_bundles\S01_dam_breach_instant_full_pool\simulation_params.json` |
| 破堤 CSV（代替手順のみ） | `REPO\projects\matsuyama-ishite-dam-breach\diovista_bundles\S01_dam_breach_instant_full_pool\breach_info.csv` |

---

## 手順表（推奨: プロジェクトのインポート）

| 順番 | 操作 | 画面上のメニュー名／ボタン名 | 使うファイル（正確な名前とパス） | 備考 |
|:---:|------|------------------------------|----------------------------------|------|
| 0 | DioVISTA を起動する | スタートメニューまたは `DioVISTA\bin\DioVISTA64.exe` | （なし） | 初回のみ「プロジェクトフォルダ」選択が出たら任意の作業用フォルダを指定 |
| 1 | マスタープロジェクトを開く | **[ファイル]** → **[プロジェクトを開く]** → ダイアログで **開く** | **ファイル名**: `matsuyama_master.fszproj`<br>**パス**: `REPO\projects\matsuyama-ishite-dam-breach\diovista\matsuyama_master.fszproj` | 地図・河川・計算領域はマスターに含まれる想定。ファイルが無い場合は [DIOVISTA_FSZPROJ_SETUP_ja.md](DIOVISTA_FSZPROJ_SETUP_ja.md) の **B** を先に実施 |
| 2 | S01 のシミュレーション条件を取り込む | **[ファイル]** → **[プロジェクトのインポート]** → ファイルを選択 → インポート項目にチェック → ダイアログの **[インポート]** | **ファイル名**: `scenario_fragment_S01_dam_breach_instant_full_pool.fszproj`<br>**拡張子**: `.fszproj`<br>**パス**: `REPO\projects\matsuyama-ishite-dam-breach\diovista\scenario_fragment_S01_dam_breach_instant_full_pool.fszproj` | チェック例: **防災ダム**、**破堤**（S01 は降雨なしのため **降雨** はオフまたは未選択で可）。ファイルが無い場合は [DIOVISTA_FSZPROJ_SETUP_ja.md](DIOVISTA_FSZPROJ_SETUP_ja.md) の **C** を先に実施 |
| 3 | 取り込み結果を確認する | 左ツリー **[シミュレーション条件]** → **[河川]** → **石手川** → **[破堤情報]**（または破堤箇所） | （なし） | S01 の破堤条件が表示されていれば OK |
| 4 | シミュレーション設定ダイアログを開く | **[洪水シミュレーション]** → **[シミュレーション開始]** | 参照のみ: `REPO\projects\matsuyama-ishite-dam-breach\diovista_bundles\S01_dam_breach_instant_full_pool\simulation_params.json` | **この JSON は DioVISTA が読み込まない**。メモ帳等で開き、次の行の値を **ダイアログに手で入力**する |
| 5 | 計算メッシュを設定する | **シミュレーション開始** ダイアログ内の **計算メッシュサイズ**（または同等の項目） | （なし） | **25**（m）。Free Edition は **25m より細かく設定不可** |
| 6 | 計算時間を設定する | 同ダイアログ内の **計算時間** | （なし） | `simulation_params.json` には 48 時間とあるが、**Free Edition は 6 時間以内**（例: **6 時間 0 分**） |
| 7 | 計算を開始する | 同ダイアログの **[開始]** | （なし） | 進捗が動けば計算開始。中断は **[洪水シミュレーション]** → **[シミュレーション終了]** |

`REPO` の例: `D:\マイプロジェクト\floodsimulation`

---

## 手順表（代替: 断片が無く破堤 CSV のみ使う場合）

| 順番 | 操作 | 画面上のメニュー名／ボタン名 | 使うファイル（正確な名前とパス） | 備考 |
|:---:|------|------------------------------|----------------------------------|------|
| 1 | マスターを開く | **[ファイル]** → **[プロジェクトを開く]** → **開く** | `REPO\projects\matsuyama-ishite-dam-breach\diovista\matsuyama_master.fszproj` | 上表の順番 1 と同じ |
| 2 | 破堤情報 CSV を読み込む | 左ツリー **[シミュレーション条件]** → **[河川]** → **石手川** → **[破堤情報]** → **[インポート]** | **ファイル名**: `breach_info.csv`<br>**パス**: `REPO\projects\matsuyama-ishite-dam-breach\diovista_bundles\S01_dam_breach_instant_full_pool\breach_info.csv` | **プロジェクトのインポートではない**。距離・水位が足りなければ GUI で補完 |
| 3〜7 | 計算開始 | 上表の順番 4〜7 と同じ | `simulation_params.json` は参照のみ | 同じ |

---

## 関連

- [DIOVISTA_THREE_STEP_WORKFLOW_ja.md](DIOVISTA_THREE_STEP_WORKFLOW_ja.md)
- [DIOVISTA_FSZPROJ_SETUP_ja.md](DIOVISTA_FSZPROJ_SETUP_ja.md)
- シナリオ定義: `REPO\projects\matsuyama-ishite-dam-breach\scenarios\S01_dam_breach_instant_full_pool.yaml`（**DioVISTA は読まない**）