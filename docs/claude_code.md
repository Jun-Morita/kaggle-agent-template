# Claude Codeのモデルとコンテキスト

[作業別のモデル選択](../README.md#モデルと推論量を選ぶ)を参考に、`/model` でモデル、`/effort` で推論量を選ぶ。起動時は `claude --model sonnet` のように指定できる。`sonnet` などの別名が指すバージョンや選べる推論量は[接続先や設定](https://code.claude.com/docs/en/model-config)によって変わる。

## ログの確認を任せる

メインのモデルを保ったまま、大量のログから事実を拾うときに [quick-reader](../.claude/agents/quick-reader.md) を使う。数行なら直接読む。

> quick-reader で exp003 の SESSION_NOTES.md から、失敗理由と次の作業を根拠の行番号付きで抽出して。

- `quick-reader` は `model: haiku` で、Read・Glob・Grep のみ使える。評価設計や採否はメインで判断する。[独立案や反証](experiment_workflow.md#別モデルで選択肢を増やす必要時のみ)は別モデルに依頼する。
- [subagent](https://code.claude.com/docs/en/sub-agents) の定義が読み込まれない場合は再起動する。呼び出し時の指定などでモデルが変わるため、実行中は `/tasks` で確認する。
- 委譲先も利用枠を消費する。`/usage` で[利用状況](https://code.claude.com/docs/en/costs)、`/context` でコンテキスト使用量を確認する。

## 指示を増やさない

ルールの正本は`AGENTS.md`で、`CLAUDE.md`は`@AGENTS.md`でそれを読み込み、Claude Code固有の指示だけを足す。どちらも常時必要なルールと参照先に限定する。詳細な手順は`docs/`やskillの必要な節だけ読む。
`@file`による文書の一括importや、pathsのない`.claude/rules/`への単純移動は常時読み込み量を減らさない。長いログ・データは保存して必要箇所だけ取り出し、無関係なタスクは新しいセッションで始める。
