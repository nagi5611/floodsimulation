# 松山市・石手川ダム決壊 シナリオプロジェクト

愛媛県松山市を対象範囲とし、**石手川ダム（石手川）の堤体決壊**を前提にした洪水シミュレーション条件を YAML で管理します。

## 重要

- **エージェント・CI による自動計算は禁止**（`simulation.policy.yaml`）。
- 計算はユーザーの手元 PC で外部エンジン（DioVISTA/Flood、HEC-RAS 等）を用いて実行してください。

## クイックスタート（手動）

リポジトリルートで:

```bash
python3 -m pip install pyyaml
python3 scripts/validate_scenario.py
python3 scripts/run_simulation.py --scenario S01_dam_breach_instant_full_pool
python3 scripts/run_simulation.py --scenario S01_dam_breach_instant_full_pool --execute
```

詳細は [docs/MANUAL_RUN_ja.md](../../docs/MANUAL_RUN_ja.md)。

## ディレクトリ

```
matsuyama-ishite-dam-breach/
  project.json          # プロジェクトメタデータ
  simulation.policy.yaml
  scenarios/            # シナリオ定義（編集ここ）
  data/catalog.yaml     # 入力データ一覧
  outputs/              # 手動実行結果の置き場（gitignore 推奨）
```

## 公式参考資料

石手川ダム概要（高さ 87m、流域 72.6 km² 等）:  
https://www.skr.mlit.go.jp/matsuyam/river/ishitegawa/gaiyo.html

洪水調節（550 m³/s 想定、放流上限 300 m³/s）:  
https://www.skr.mlit.go.jp/matsuyam/river/ishitegawa/chosetu.html