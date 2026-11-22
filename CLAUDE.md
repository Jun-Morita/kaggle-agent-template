# Kaggle Agent Template

## 常に守ること

- 作業前に`git status --short`を確認し、既存の変更を保持する。依頼に必要なファイル・該当節だけ読み、ログやデータの全量を会話へ出さない。
- コンペの分析・実装前に`competition/overview.md`で公式metric・提出形式・validation・ルールを確認する。CSV / fold以外は同ファイルの`Format Mapping`に読み替えを集約する。
- 最小baseline → smoke → 固定条件での評価 → 記録・採否の順に進める。前処理は学習側だけでfitし、Public LBをチューニングの主要基準にしない。
- 実験前に仮説・予算・停止条件・採択条件を決める。anchorと同じ評価条件で比較し、選別に使った結果を独立した確認と混同しない。
- 自作評価器は本番の最初の信号と照合する。大枠の案を棄却する際も外部証拠と評価の偏りを確認し、証拠不足・予算不足は保留として残す。
- `uv run`で実行する。変更に合った検証を行い、未実施・失敗を明記する。metric変更時は手計算ケース等でテストする。フォールバックは意図した経路と発生件数を検査する。
- 実提出・dataset upload・public dataset作成はユーザー承認後に行う。token・実データ・モデル・生成物はcommitしない。
- 説明は簡潔な日本語で、変更・理由・検証を具体的に示す。事実と推測を分け、誇張・定型句・繰り返しを避ける。
- commitはユーザーが実行する。区切りでstaging対象と短い英文1行のmessage案を示す。例：`docs: clarify validation checks`。

## 必要なときだけ読む

| 作業 | 参照先 |
|---|---|
| 実験・再開・採否・記録先 | `docs/experiment_workflow.md`、対象実験の`SESSION_NOTES.md` |
| 課題別の評価・提出 | `docs/task_workflows.md`。表形式の前処理は`docs/tabular_workflow.md` |
| リーク・推論・ensemble・評価の監査 | `docs/validation_checklist.md`の該当節 |
| Kaggle情報取得・操作 | `.claude/skills/nvidia-kaggle-skill/SKILL.md` |
| 外部ノウハウ・類似解法探索 | `.claude/skills/kaggle-knowledge-research/SKILL.md` |
| CSV提出 / コード提出 | `templates/submit_csv/README.md` / `templates/submit_kernel/README.md` |

## コストと並行作業

- 定型的なファイル検索・既存ログの要約は`quick-reader`へ委譲できる。入力範囲と返す情報を絞り、モデルはagent定義のHaikuを使う。数行で済む作業は直接処理する。
- 実験設計・metric・リーク・採否の最終判断はメインで行う。停滞・方針転換時は別モデルの独立案や反証を求め、同じ評価条件で検証する（`docs/experiment_workflow.md`）。合意やモデル数を改善の証拠にしない。
- 複数agentやCodexと並行する場合は編集対象・実験名・出力先を分ける。同じファイルを並行変更するならgit worktree等で分離する。
