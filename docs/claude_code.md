# Claude Codeのモデルとコンテキスト

2026-12-18に[モデル設定](https://code.claude.com/docs/en/model-config)、[subagents](https://code.claude.com/docs/en/sub-agents)、[memory](https://code.claude.com/docs/en/memory)を確認した。費用は[コスト管理](https://code.claude.com/docs/en/costs)を参照。利用可能なモデルはアカウント・provider・組織設定による。

## モデルの選び方

- モデルはalias（`fable`・`opus`・`sonnet`・`haiku`）で指定し、特定のバージョンに固定しない。確認時点のAnthropic APIではOpus 5.5・Sonnet 5.5・Haiku 5.5・Fable 5.2を指すが、対応はproviderで異なるため`/model`で確認する。
- 実験設計・リーク監査・採否など判断の重い作業は上位モデルで行う。セッション全体を軽くするなら`/model`または`claude --model haiku`でHaikuを選び、実装・設計へ戻る際に切り替える。
- 推論量は`/effort`（`low`〜`max`）で調整する。定型作業では下げ、評価設計・監査では上げる。上げるほど時間と利用量も増える。
- メインのモデルを維持したまま定型作業を分ける場合は、同梱の`quick-reader`を使う。例：「quick-readerでexp003のSESSION_NOTES.mdから失敗理由とNext actionだけを抽出して」。モデルは定義の`model: haiku`を使う。
- `quick-reader`のツールはRead・Glob・Grepのみ。ファイル編集やコマンド実行はせず、実験設計・metric・リーク・採否はメインへ返す。単純な編集は手動でモデルを切り替えて行える。
- 別モデルでアプローチを増やす場合は[独立案・反証の手順](experiment_workflow.md#別モデルで選択肢を増やす必要時のみ)を使う。Codexへの依頼は、Haikuによる定型作業の省コスト化とは目的が異なる。
- 全タスクの難易度を判定してメインのモデルを自動切替する設定は、このテンプレートにはない。subagentへの委譲はClaudeの判断に依存し、指示文だけでは実行やモデル選択を保証できない。

## 設定と費用の確認

- `.claude/agents/quick-reader.md`が読み込まれない場合はセッションを再起動する。`claude agents`はバックグラウンド実行の管理用であり、カスタムagentの定義一覧とは区別する。
- 起動中のsubagentは`/tasks`でモデルを確認する（v2.1.242以降）。呼び出し時のモデル指定や組織設定等で、定義のHaikuと異なるモデルになる場合がある。
- subagentも利用枠・料金を消費し、委譲には入力・結果の往復が増える。数行で済む作業は直接処理し、大量のログを要約する等の場面に絞る。無料化や一定割合の節約を保証するものではない。
- `/usage`で使用状況、`/context`でコンテキスト使用量を確認する。モデル別の実際の利用量で効果を判断する。

## 指示を増やさない

ルールの正本は`AGENTS.md`で、`CLAUDE.md`は`@AGENTS.md`でそれを読み込み、Claude Code固有の指示だけを足す。どちらも常時必要なルールと参照先に限定する。詳細な手順は`docs/`やskillの必要な節だけ読む。
`@file`による文書の一括importや、pathsのない`.claude/rules/`への単純移動は常時読み込み量を減らさない。長いログ・データは保存して必要箇所だけ取り出し、無関係なタスクは新しいセッションで始める。
