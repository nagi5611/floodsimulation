# diovista/committed — Git 管理するプロジェクト断片

## 事実（制約）

| 形式 | Linux/クラウドで生成 | 説明 |
|------|---------------------|------|
| `.fszproj`（Free 版） | **不可** | DioVISTA Free が出力する**バイナリ**（`DIOVISTA_FSZPROJ_SETUP_ja.md`） |
| `.fsxproj`（製品版） | **条件付き可** | XML。マスター `matsuyama_master.fsxproj` があり、河川名が一致するとき `scripts/diovista_apply_scenario.py` で破堤をマージできる |

リポジトリに **そのままインポート可能な `.fszproj` をクラウドだけで用意することはできない**。  
ここには **テンプレート／生成物／説明** を置き、手元の DioVISTA を最小にする。

## 推奨: GUI なし（製品版 + スクリプト）

```bash
# Linux/Mac/Windows（Python 3）
python3 scripts/diovista_apply_scenario.py official-csv --scenario S01_dam_breach_instant_full_pool
python3 scripts/diovista_apply_scenario.py emit-windows-bundle --scenario S01_dam_breach_instant_full_pool
```

製品版マスター `matsuyama_master.fsxproj` をこのフォルダに置いたうえで:

```bash
python3 scripts/diovista_apply_scenario.py build-fragment-fsxproj \
  --master projects/matsuyama-ishite-dam-breach/diovista/committed/matsuyama_master.fsxproj \
  --scenario S01_dam_breach_instant_full_pool \
  --out projects/matsuyama-ishite-dam-breach/diovista/committed/scenario_fragment_S01_dam_breach_instant_full_pool.fsxproj
```

Windows PowerShell 7（FAQ [破堤箇所CSVのインポート](https://diovista-ja.hitachi-power-solutions.com/faq/faq_5_13-import-csv-and-create-levee-breach.html) 相当）:

```powershell
.\scripts\windows\Import-MatsuyamaRiverBreach.ps1 `
  -Project "...\diovista\committed\matsuyama_master.fsxproj" `
  -Csv "...\diovista_bundles\S01_dam_breach_instant_full_pool\river_breach_official.csv"
```

## Free 版 `.fszproj` 断片をここに置く場合

1. `docs/DIOVISTA_S01_FRAGMENT_CREATE_ja.md` で DioVISTA GUI から **1 回だけ** 作成する、**または**
2. 製品版で `build-fragment-fsxproj` したあと、DioVISTA Free で開き **名前を付けて `.fszproj` 保存**し、次のファイル名で本フォルダへコピー:

- `scenario_fragment_S01_dam_breach_instant_full_pool.fszproj`

作成後は `git add committed/*.fszproj` でコミット可能（`.gitignore` で `committed/` のみ許可）。

## ファイル一覧（目標）

| ファイル | 状態 |
|----------|------|
| `matsuyama_master.fszproj` / `.fsxproj` | ユーザー環境依存（河川・計算領域入り） |
| `scenario_fragment_S01_dam_breach_instant_full_pool.fszproj` | 上記手順で生成後コミット可 |
| `scenario_fragment_S01_dam_breach_instant_full_pool.fsxproj` | `build-fragment-fsxproj` で生成可 |

破堤の数値既定値: `../breach_patch_defaults.json`