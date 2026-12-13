# floodsimulation

松山市・石手川ダム決壊など、洪水シナリオの**定義と手動実行手順**を管理するリポジトリです。

**自動の数値シミュレーションは行いません**（クラウドエージェント含む）。

## プロジェクト

- [松山市・石手川ダム決壊シナリオ](projects/matsuyama-ishite-dam-breach/README.md)

## 手動実行

[docs/MANUAL_RUN_ja.md](docs/MANUAL_RUN_ja.md)

```bash
python3 -m pip install pyyaml
python3 scripts/validate_scenario.py
python3 scripts/run_simulation.py --scenario S01_dam_breach_instant_full_pool --execute
```