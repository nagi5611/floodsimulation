# 三操作ワークフロー検証手順（Windows 実機）

**事実**: クラウドエージェント環境には **DioVISTA/Flood（Windows）が無い**ため、GUI の実計算検証は **ユーザーの Windows PC** で実施する。リポジトリ側では `verify_three_step_readiness.py` で **ファイル整合のみ**自動検証する。

---

## 1. リポジトリ側の自動検証（任意 OS）

```bash
python3 scripts/validate_scenario.py
python3 scripts/export_diovista_scenario.py --all
python3 scripts/verify_three_step_readiness.py
```

- 終了コード **0**: ドキュメント・S01〜S03 バンドル・スクリプトが揃っている。  
- **非0**: 不足ファイルあり（表示 JSON の `issues` を確認）。  
- `readyForGuiThreeStepOnWindows` が **true** になるには、ローカル `diovista/*.fszproj` も必要（初回作成後）。

---

## 2. Windows 実機チェックリスト（記録用）

実施日・DioVISTA バージョン（Free/Pro）を記入し、各項目を **OK / NG** で記録する。

| # | 手順 | 期待結果 | OK |
|---|------|----------|-----|
| V1 | `diovista_map_pipeline.py install-layer --execute` 済み、DioVISTA 再起動 | 松山付近で **5m 標高**が表示 | |
| V2 | **[ファイル] → [プロジェクトを開く]** → `matsuyama_master.fszproj` | 河川・計算領域・ダムが読み込まれる | |
| V3 | **[ファイル] → [プロジェクトのインポート]** → `scenario_fragment_S01_....fszproj` | 破堤／計算条件が上書き・追加される | |
| V4 | **[洪水シミュレーション] → [シミュレーション開始]** → `simulation_params.json` どおり設定 → **[開始]** | 計算が開始（Free は 6h・25m 制限内） | |
| V5 | S02・S03 断片でも V3〜V4 を繰り返し | シナリオごとに計算開始できる | |

**NG 時**: `docs/DIOVISTA_GUI_ishite_ja.md`、該当 `apply_in_diovista_ja.md` を参照。破堤 CSV の列不足は **GUI で距離・水位を補完**（export 出力の注記どおり）。

---

## 3. 検証結果のリポジトリへの記録（任意）

`projects/matsuyama-ishite-dam-breach/diovista/verification_log.json` をローカルで作成可能（Git 忽略推奨）:

```json
{
  "date": "2026-12-14",
  "diovistaEdition": "Flood Free Edition",
  "version": "（ヘルプ→バージョン情報）",
  "checks": { "V1": true, "V2": true, "V3": true, "V4": true, "V5": true },
  "notes": ""
}
```

実機で全項目 OK になるまで、**三操作ワークフローの「完了」は未達**とする（リポジトリ自動検証だけでは GUI 完了を保証しない）。