# kaggle-agent-template

Claude Code や Codex と一緒に、Kaggle などのデータ分析コンペを進めるための軽量テンプレートです。

エージェントは速く大量に実験できますが、評価がずれていたり記録が残っていなかったりすると、その速さは成果につながりません。
このテンプレートは、次の流れを崩さないための最小限のルールと道具をまとめたものです。

**仕様と評価を固める → 最小のbaselineを作る → 根拠のある実験を重ねる → 提出を再現・検証する**

含まれるもの:

- エージェント共通の作業ルール（[AGENTS.md](AGENTS.md)）と、必要なときだけ読む手順書（[docs/](docs/README.md)）
- 実験のひな形（config・seed・実行情報の記録）と実験メモ
- 提出ファイルの検証、提出の記録、CV / LB の可視化
- Kaggle の調査・操作用 skill

学習済みモデルやコンペ固有の学習コードは含みません。

## はじめる

Git、[uv](https://docs.astral.sh/uv/getting-started/installation/)、Claude Code または Codex を用意します。Python は 3.12 を使います。

### 1. リポジトリと環境を準備する

GitHub の **Use this template** でコンペ用リポジトリを作って clone するか、次を実行します。
`<competition-name>` は自分のコンペ名に置き換えてください。

```bash
git clone https://github.com/Jun-Morita/kaggle-agent-template.git <competition-name>
cd <competition-name>
uv sync
uv run pytest
```

直接 clone した場合は、`git remote set-url origin <your-repository-url>` で保存先を自分のリポジトリに変更します。
`uv sync` が仮想環境と依存関係を用意するので、以後の Python コマンドは `uv run ...` で実行します。

### 2. Kaggle 認証を設定する

Kaggle の[API設定](https://www.kaggle.com/settings/api)でトークンを発行します。
初回だけ次を実行し、作成された `.env` の `KAGGLE_API_TOKEN` を実際の値に書き換えます。

```bash
cp .env.example .env
uv run --env-file .env kaggle competitions list
```

`.env` は Git 管理外です。トークンをログや commit に含めないでください。
データを取得する前に、Kaggle のコンペページで参加とルールへの同意を済ませます。Kaggle 以外のコンペでは、この手順は不要です。

### 3. エージェントに最初の作業を頼む

リポジトリのルートで `claude` または `codex` を起動し、次を渡します。
作業ルールはどちらのエージェントも自動で読み込むので、依頼文で指定する必要はありません。

```text
このコンペの準備をしてください。
コンペURL: <competition-url>
公式情報を確認して competition/overview.md を埋めてください。
Kaggle なら同梱の nvidia-kaggle-skill を使い、認証は .env から読み込んでください。
評価指標、提出形式、validation、外部データ等のルールを整理し、
取得できない情報だけ質問してください。
```

### 既存リポジトリに導入する場合

既存の変更を commit してから、テンプレートを別ディレクトリへ clone し、エージェントに統合を依頼します。
既存のコード・データ・README・LICENSE は残し、`AGENTS.md`、`CLAUDE.md`、`pyproject.toml`、`.gitignore` は既存の設定とマージします。
`.git` や `.venv` はコピーせず、導入後に `uv sync` とテストを実行してください。

## 実験を進める

課題ごとの手順や検査は[文書一覧](docs/README.md)から必要な節だけ参照してください。

まず [competition/overview.md](competition/overview.md) に評価指標・提出形式・fold 方針・ルールを整理します。
**CV** は手元での検証スコア、**fold** は学習・検証の分割単位、**LB** はコンペ側のスコアです。

実験のひな形をコピーします。

```bash
cp -r templates/experiment workspace/exp001_baseline
```

エージェントへの依頼例:

```text
competition/overview.md に沿って workspace/exp001_baseline に最小baselineを実装してください。
同じfoldで比較できるようにし、仮説、計算予算、採択条件、結果を SESSION_NOTES.md に残してください。
まず提出ファイルを生成・検証できるところまで進めてください。
```

`train.py` は config の読み込み、seed の設定、実行情報の保存だけを行うひな形です。
コンペに合わせて実装した後、ルートから次で実行できます。

```bash
bash workspace/exp001_baseline/run.sh
```

実験は小規模なsmoke testから固定foldのfull CVへ進め、失敗・中断も `SESSION_NOTES.md` に残します。
完了したfull CVではID付きのOOF・test予測をrunごとに保存し、後から誤り分析やensembleに再利用します。

同じコードのパラメータ違いは `configs/*.yaml`、方針が変わる実験は新しいディレクトリに分けます。
モデル・図表・予測は実験内の `results/` に保存します。詳細は [workspace/README.md](workspace/README.md) を参照してください。

GPU が必要な場合だけ `uv run python scripts/check_gpu.py` で確認し、モデルに合ったライブラリを追加します。PyTorch などの GPU 依存は同梱していません。

## 提出を検証・記録する

提出用のひな形は [CSV提出](templates/submit_csv/README.md) と [Kaggle kernel提出](templates/submit_kernel/README.md) から選び、`submit/v001_exp001_baseline/` にコピーします。

CSV を作成したら、公式の sample submission と比較します。

```bash
uv run python scripts/validate_submission.py \
  --sample data/raw/sample_submission.csv \
  --submission submit/v001_exp001_baseline/submission.csv
```

行数、列名、ID の重複・順序、欠損、予測の無限値を検証します。既定では先頭列を ID とみなします。
`--no-check-id-order`で順序検査を省く場合も、ID集合の一致は検査します。
複合 ID は `--id-columns id1,id2`、数値予測は `--require-numeric`、値域は `--min-value` / `--max-value` で指定します。
ラベルの許容値は `--allowed-values True False` のように指定できます。CSV以外は `competition/overview.md` の `Format Mapping` に検証方法を記録します。

提出用READMEに環境・入力・再現コマンドを記録します。CSVは再生成・形式を検証し、コード提出は提出環境で梱包済みのコード・資産を最初から実行して出力・時間・メモリを確認します。未検証ならその状態を明記します（[kernel提出チェック](templates/submit_kernel/README.md)）。
実提出・データアップロードはユーザーの承認後に行います。提出後は次の例の CV / LB を実測値に置き換えて記録します。
LB が未確定なら `--public-lb` を省略し、確定後に同じ version で更新します。

```bash
uv run python scripts/record_submission.py \
  --version v001 \
  --source-experiment exp001_baseline \
  --fold-version v001 \
  --cv 0.1234 \
  --public-lb 0.1200 \
  --file submit/v001_exp001_baseline/submission.csv \
  --config workspace/exp001_baseline/config.yaml

uv run python scripts/plot_cv_lb.py
```

提出値とファイルの SHA-256 は `submit/submissions.csv`、図は `docs/figures/cv_lb_correlation.png` に保存されます。
CV と LB がずれたら、[validation checklist](docs/validation_checklist.md) で fold・metric・リーク・分布差を確認します。

## 何をどこに残すか

数値や実験ログを複数の文書へ転記せず、詳細は元の記録を参照します。

| 保存先 | 内容 |
|---|---|
| [AGENTS.md](AGENTS.md) | エージェント共通の作業ルール（[CLAUDE.md](CLAUDE.md) はこれを読み込み、Claude Code 固有の指示だけを足す） |
| [competition/overview.md](competition/overview.md) | コンペ仕様・評価指標・ルール |
| [data/](data/README.md) | 公式データ・加工データ（データ本体は Git 管理外） |
| [workspace/](workspace/README.md) | 実験コード・config・`SESSION_NOTES.md`、固定した fold |
| [references/knowledge/](references/knowledge/README.md) | notebook・discussion 等の出典付き要約 |
| [submit/submissions.csv](submit/submissions.csv) | CV・LB・提出物の記録 |
| [submit/SUBMISSIONS.md](submit/SUBMISSIONS.md) | 重要な提出の採否理由 |
| [docs/competition_report.md](docs/competition_report.md) | コンペ理解・発見・次の実験候補 |
| [daily_reports/](daily_reports/README.md) | その日の判断・未解決事項・次アクション |

生の取得物は `references/raw/`、実験の生成物は `results/` に置き、Git に入れません。

## 同梱の skill

skill の本体は `.claude/skills/` にあり、追加インストールなしで使えます。Claude Code はここから、Codex は同じ場所を指す `.agents/skills` から自動で認識します。

| skill | 用途 |
|---|---|
| [nvidia-kaggle-skill](.claude/skills/nvidia-kaggle-skill/SKILL.md) | コンペ概要・ルールの取得、公開 notebook・discussion・writeup の調査、kernel の再現・提出、dataset のアップロード。NVIDIA の [nvidia-kaggle](https://github.com/NVIDIA/nvidia-kaggle) を同梱したもので、Kaggle 以外のコンペには使いません |
| [kaggle-knowledge-research](.claude/skills/kaggle-knowledge-research/SKILL.md) | [Everyday Kaggle News](https://upura.github.io/everyday-kaggle-news/) の原資料や公式モデルカードを調べ、コンペの条件に合う実験候補を絞る |
| [pdf](.claude/skills/pdf/SKILL.md) | PDF の抽出・画像化・OCR（Anthropic 製）。処理用ライブラリや OCR ツールは必要なときだけ追加します |

依頼例：「kaggle-knowledge-research を使い、現在の課題に近い解法から、出典と適用条件付きで実験候補を3件以内に絞ってください。」

調査結果は `competition/overview.md` や `references/knowledge/` に要約します。
kernel 提出の操作履歴 `data/submissions.jsonl` と、CV / LB をまとめる `submit/submissions.csv` は役割が異なります。
同梱版の revision と更新手順は [skill の管理情報](.claude/skills/README.md) を参照してください。

## Claude Code と Codex で使う

どちらのエージェントでも、同じルール・同じ skill・同じ記録先で作業できます。

| | Claude Code | Codex |
|---|---|---|
| 作業ルール | `CLAUDE.md`（`AGENTS.md` を読み込む） | `AGENTS.md` |
| skill | `.claude/skills/` | `.agents/skills`（`.claude/skills` への symlink） |
| 定型作業の委譲 | Haiku の `quick-reader` | なし（必要なら各自で追加） |

symlink を扱えない環境（設定によっては Windows）では、Codex に必要な skill の `SKILL.md` を読むよう依頼してください。

### モデルと推論量を選ぶ

まずは標準設定で始め、作業に応じて選びます。下表は2026-12-18時点の例です。契約や接続先で選択肢が変わるため、両CLIとも `/model` で確認してください。

| 作業 | [Claude Code](https://code.claude.com/docs/en/model-config) | [Codex CLI](https://learn.chatgpt.com/docs/models) |
|---|---|---|
| baseline の実装・テスト | Sonnet 5.5 | GPT-6.2 Sol |
| 分割の設計・リーク監査・採否 | Opus 5.5 / Fable 5.2 | GPT-6.3 Astra |
| ログからの事実抽出 | Haiku 5.5（`quick-reader`） | GPT-6.1 Terra |

推論量は Claude Code の `/effort`、Codex CLI の `/model` で調整できます。複数の実験をまたぐ監査では、まず比較対象と判断基準を明示し、必要なら推論量を上げます。[Claude Code の設定と費用](docs/claude_code.md)

### 2つを併用する

実験が停滞したときや大きな方針を変える前に、もう一方のモデルから独立した実験案や反証をもらうと、アプローチの幅が広がります。
採否はモデル同士の合意ではなく、同じ評価条件での実測で決めます。依頼例と比較方法は[別モデルを使う手順](docs/experiment_workflow.md#別モデルで選択肢を増やす必要時のみ)にあります。

並行して作業させる場合は、編集対象・実験名・出力先を分けます。同じコードを同時に変更するなら、git worktree などで作業場所を分けてください。

Claude Code の中から Codex にレビューや作業を頼みたい場合は、[OpenAI の codex-plugin-cc](https://github.com/openai/codex-plugin-cc) を使えます（任意。別々に起動するだけなら不要）。
Node.js 18.18 以降と Codex の認証が必要で、テンプレートには同梱していません。Claude Code 内で次を実行します。

```text
/plugin marketplace add openai/codex-plugin-cc
/plugin install codex@openai-codex
/reload-plugins
/codex:setup
```

最初は `/codex:review` で読み取り専用のレビューを試せます。レビューにも Codex の利用枠を使います。詳細は[公式README](https://github.com/openai/codex-plugin-cc/blob/main/README.md)を参照してください。

## 開発時の確認

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

commit 時にも lint・format を実行したい場合は、`uv run pre-commit install` で有効にします。
コード・設定・要約・`uv.lock` を Git に残し、データ・モデル・実トークンは含めません。

## License

[MIT](LICENSE)。同梱の外部skillはそれぞれ [NVIDIA の MIT License](.claude/skills/nvidia-kaggle-skill/LICENSE)、[Anthropic の Apache-2.0 License](.claude/skills/pdf/LICENSE.txt) に従います。
