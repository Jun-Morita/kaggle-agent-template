# 実験・記録の進め方

実験を作る・再開する・採否を決めるときに該当節だけ読む。コンペ固有の例外は`competition/overview.md`に置く。

## 実行と比較

- `templates/experiment/`を`workspace/expNNN_name/`へコピーする。同じコードのパラメータ違いは`configs/*.yaml`、方針変更は新しい実験に分ける。再実行する処理はnotebookから`.py`へ移す。
- 最小baselineで評価から提出物の生成・検証まで通す。group・時間・重複に応じたfoldを`workspace/folds/`にversion付きで保存し、変更時は理由を記録してanchorも再評価する。
- seed・fold・metric・主要パラメータはconfigに置く。`repro.set_seed()`でseedを適用し、`write_run_metadata()`でgit SHA・dirty state・config hash・ライブラリversionを記録する。
- 小さなsmokeからfull評価へ進む。fold別score・平均と標準偏差・overall OOF・実行時間・重要subgroupを区別し、anchorと同じ条件で比較する。
- runごとの予測保存・対象行の対応は`workspace/README.md`に従う。失敗・中断もRun Logへ残し、不完全な予測をensembleに使わない。anchor・比較・提出再現に必要な成果物は保持する。

## 次の実験と判断

- 再開時は対象実験のNext action・未完了run・anchorを確認する。baseline確立後は関連する公開解法から転用条件を調べ、期待効果・根拠・コストで候補を絞る。
- 特徴量はfamily単位で効果を切り分け、HPOは試行数・時間を制限する。停滞時は同系統の微調整を続けず、誤り分析・異なるモデル系統を検討する。
- 自作評価器は本番の最初の信号と比較可能なsubgroup・相手・時期ごとに照合し、ずれ・不確実性・適用範囲を全体レポートに残す。照合前はその評価だけで大枠を確定しない。
- 大枠の変更を棄却する前に現行案に有利な条件・外部証拠と出典・矛盾と理由を記録する。予算不足はGPU・CPU・I/Oの計測や工数の見積根拠から律速を調べ、保留案には再検討条件を残す。
- ensembleはbest single・単純平均に対する改善、安定性、推論コストで判断し、OOF対応とstackingのリークを監査する。
- CV/LBの順位・相関が安定していても水準のずれを確認する。偏り・自作評価の仮定・時間変化を調べ、矛盾があれば件数を待たずに監査する。実測・著者の解釈・今回の仮説は区別する。

## 別モデルで選択肢を増やす（必要時のみ）

停滞時・大枠の案を棄却する前・評価方法の変更時に使う。Haikuの`quick-reader`は事実抽出、Codex等の別モデルは独立した仮説・前提の検討を担当する。毎実験の相互レビューは必須にしない。

1. **先に独立案を得る**：仕様・anchorの実測・失敗実験・予算を渡す。主担当の推奨案と結論は先に渡さず、異なる仕組みで効く案を少数求める。新しいセッション／threadを使うが、共有ファイルやモデルの学習知識まで独立するわけではない。
2. **案を照合する**：両者の案を出した後に、根拠・成立条件・誤り方・計算コストを比較する。無理に反対案を作らせず、既存案で十分ならその理由を認める。
3. **違いを実験にする**：結果が分かれる理由を一つ選び、同じfold・metric・予算で最小の比較を行う。評価自体への疑義は先に監査する。採否の根拠は実測とし、モデル間の合意で置き換えない。

候補と提案元は既存の`docs/competition_report.md`の候補欄へ、実験した結果・採否・学びは`SESSION_NOTES.md`へ残す。新しい討論ログや全会話の転記は不要。

### codex-plugin-ccを使う例

導入済みなら[公式README](https://github.com/openai/codex-plugin-cc)のコマンドを使える。未導入なら別のCodexセッション等へ同じ依頼を渡す。

独立案の依頼例（`rescue`は編集も可能な機能なので、今回は調査のみと明示する）：

```text
/codex:rescue --fresh CLAUDE.mdとcompetition/overview.mdを読み、指定したanchorのSESSION_NOTES.mdと関連する失敗実験から、次の実験候補を最大3件提案してください。編集・学習・提出は行わないでください。主担当の推奨案は参照せず、根拠・現行案との仕組みの違い・最小の比較実験・コスト・棄却条件を示してください。不足する情報は不明としてください。
```

実装後に評価の前提を問い直す例（未コミット差分を対象にする読み取り専用レビュー）：

```text
/codex:adversarial-review この差分の分割・前処理・OOF・採否基準について、CVが本番より良く見える条件と、候補の棄却が現行案に有利になっていないかを調べてください。指摘ごとにコード上の根拠と最小の確認方法を示し、判断できない点は明記してください。
```

`/codex:review`は通常のコードレビュー用で、追加の観点指定には対応しない。変更前の別案探索と変更後のレビューを区別し、ブランチ差分を対象にする場合は`--base <ref>`を指定する。バックグラウンド実行時は`/codex:result`で結果を受け取り、指摘を検証してから採用する。

## 記録の正本

| 内容 | 保存先 |
|---|---|
| 仕様・形式の読み替え | `competition/overview.md` |
| 仮説・run・失敗・結果・採否・学び | 実験の`SESSION_NOTES.md` |
| CV・LB・提出物hash | `submit/submissions.csv`。重要な採否理由だけ`submit/SUBMISSIONS.md` |
| 全体の発見・戦略・未実験候補 | `docs/competition_report.md`。実験値は転記せず元へリンク |
| 外部知識 | `references/knowledge/`へURL・取得日・作者・要点・適用条件・リスクを要約しINDEXを更新。rawは`references/raw/` |
| 引き継ぎ | 必要時に`daily_reports/YYYYMMDD.md`。判断・未解決事項・次アクションのみ |

## 環境・外部情報・提出

- `uv sync`で準備し依存追加は必要時だけ行う。GPUが必要なら`scripts/check_gpu.py`で確認し、ライブラリ導入は公式手順を使う。
- skillは必要なworkflowだけ読み、外部スクリプトは内容を確認して実行する。Kaggle API利用前にtoken設定を確認し、未設定なら`.env.example`とKaggle設定画面を案内する。環境変数や`.env`のtokenは表示・ログ出力しない。
- 提出用READMEへ元実験・config・環境・入力・checkpoint・推論設定・再現コマンドを残す。CSVは再生成・形式を検証する。コード提出は提出環境で梱包した資産を最初から実行し、出力・時間・メモリを確認する。ローカル実行だけでは提出環境で検証済みとしない。
- 提出で確認する仮説を明確にする。最終選択の期限と基準をoverviewへ先に記録し、Public LBだけで選ばない。複数枠では異なる弱点を持つ検証済み候補を検討する。
- `scripts/record_submission.py`で提出記録を更新し、LB判明時に`scripts/plot_cv_lb.py`で関係を確認する。少数点の相関だけで採否を決めない。skillの`data/submissions.jsonl`は操作履歴として区別する。
