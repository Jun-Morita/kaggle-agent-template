# クラウドとローカルの併用

Claude Project（claude.ai/code）のクラウドthreadとローカルPCを併用するときだけ読む。片方だけで進めるなら不要。
環境の仕様は2026-12-30時点の公式文書（[Projects](https://code.claude.com/docs/en/claude-projects)・[cloud environments](https://code.claude.com/docs/en/cloud-environments)・[Remote Control](https://code.claude.com/docs/en/remote-control)）による。betaのため、食い違ったら実際の挙動を優先してこの文書を直す。

## 環境の違い

| | クラウドthread | ローカルPC（直接起動、またはRemote Control経由のthread） |
|---|---|---|
| 起点 | default branchの新しいclone。threadごとに別branch | 手元のcheckout |
| あるもの | コード、Gitに入った記録、uv、PyPIへの接続 | データ、GPU、`.env`、`results/` |
| ないもの | データ、GPU、`.env`、`results/`。kaggle.comは既定の接続先に載っていない | — |
| 制約 | 目安は4 vCPU・16 GB RAM・30 GB disk、1コマンド最長10分。pushしていない変更は失われうる | PCのsleep中は止まり、`claude remote-control`を終了すると停止する |
| 読まれる設定 | `CLAUDE.md`（`AGENTS.md`）、skill、agent。`.claude/settings.json`のhook・envは適用されない | すべて |

実際の有無は作業前に確認する：`ls data/raw`、`uv run python scripts/check_gpu.py`、`.env`または環境変数`KAGGLE_API_TOKEN`の有無（値は表示しない）。

## 役割分担

Projectを起点にする。coordinatorがクラウドthreadとローカルthread（Remote Control）へ作業を振り、ユーザーは方針・承認・mainへのmergeを受け持つ。

- **クラウド**：仕様整理、外部調査、実装、テスト、合成データや小標本でのsmoke、記録の整理、レビュー。
- **ローカル**：データ取得、Kaggle API操作、full評価、GPU学習、誤り分析、提出物の生成・検証、実提出。
- 合成データのsmokeで確認できるのは実行経路だけで、scoreではない。データがない環境で評価値を作らない。

## 引き継ぎ

1. **依頼する側**（多くはクラウド）：実験ディレクトリにコード・config・`SESSION_NOTES.md`のPlanを書き、データなしで通る範囲をテストする。Run Logに`queued`の行（実行コマンド・予算・必要なデータ）を足し、作業branchへpushする。
2. **実行する側**（ローカルthread。使えないときはローカルでClaude Codeを直接起動する）：`git status --short`が空であることを確かめてからbranchをcheckoutして実行する。未commitの変更があれば切り替えずに報告する。Run LogとResultsを実行環境・git SHA・実測値で更新し、同じbranchへcommit・pushする。
3. **判断**：記録にある実測値だけで採否を決める。新しいthreadはdefault branchから始まるので、次の作業が前提にする記録はmainへmergeしてから始める。

- `data/`・`results/`・`.env`は環境を越えない。判断に必要な数値と小さな表は`SESSION_NOTES.md`へ書く。OOFなどの成果物が別の環境で必要になったら、受け渡し方法をユーザーと決める（datasetへのuploadは承認が必要）。
- project memoryとローカルのmemoryは別物で、互いに見えない。実験の事実・数値・判断はrepoの記録に書く。
- 同じbranch・同じ実験ディレクトリを複数の環境で同時に編集しない。
- ローカルthreadのcommitは作業branchに限る。`git add -A`を使わずパスを指定してstageし、commit前に`git status --short`で対象を確かめる。データ・モデル・`.env`・想定外の大きなファイルが対象に入るなら止めて報告する。ユーザーが直接起動したセッションでは、従来どおりmessage案を示す（`AGENTS.md`）。
- ローカルthreadはコンペ用フォルダ本体を共有するので、同時に1本だけ動かす。GPUを使う学習も1本ずつにする。
- 長い学習はthreadから切り離して起動し、完了をログで確かめてから記録する（`docs/experiment_workflow.md`の実行と比較）。接続が切れたりPCがsleepしたときに実行中のコマンドが続くかは、公式文書に記載がない。

## 準備（ユーザーが行う）

1. コンペ用repoをGitHubへpushする。コンペのコード共有ルールを確認し、原則privateにする。Claude GitHub Appを入れ、Projectの作成時または設定のEnvironmentでrepoを追加する。
2. Project instructionsへ次を貼る。

   ```text
   Kaggleコンペ用のproject。作業ルールはrepoのAGENTS.md、環境の分担と引き継ぎはdocs/cloud_local.mdに従う。
   - データやGPUが必要な学習・full評価・提出物の生成と、Kaggle API操作は、ローカルPCのthreadで実行する。ローカルが使えないときはqueuedのまま残して報告する。
   - クラウドthreadでは実装・調査・smoke・記録整理を行い、ローカルに頼むrunはqueuedで記録する。
   - クラウド・ローカルのどのthreadも、作業branchに限りcommit・pushしてよい。mainへのmergeはユーザーが行う。
   - 実験の事実・数値・判断はrepoの記録に書く。project memoryだけに置かない。
   - 実提出・dataset uploadは必ずユーザーの承認を得る。
   ```

3. ローカルPCでは従来どおり`.env`とデータを用意する。依存はどの環境でも`uv run`の初回実行で`uv.lock`から入る。
4. ローカルthreadを使うときは、Claude Code v2.1.302以降でコンペ用フォルダから`claude remote-control`を起動したままにする。Projectの会話で「+」メニューの「Work locally」を選ぶか、依頼文でローカル実行と伝える。
   - `--spawn`は既定の`same-dir`のままにする。`worktree`にするとthreadごとの作業場所に`data/`・`.env`・`results/`がなく、学習の成果物も本体に残らない。
   - Projectから始めたローカルthreadは既定でauto modeで動く。変える場合は`claude remote-control --settings <file>`で指定する。

### クラウドからKaggle APIを使う場合（任意・未検証）

既定ではKaggle操作をローカルに寄せ、tokenをクラウドへ置かない。クラウドで公式情報やdiscussionを取得したい場合だけ設定する。

- environmentの「Additional allowed domains」に、失敗したホスト（`www.kaggle.com`など）を追加する。
- environmentの環境変数は、その環境を使える全員が読める。`KAGGLE_API_TOKEN`を置くのは自分だけが使う環境に限る。
- `.env`がない環境で`uv run --env-file .env`は失敗する。tokenが環境変数にあるなら`--env-file .env`を外す。
- このテンプレートではクラウドからのKaggle接続を検証していない。最初の1回は読み取りだけの操作で確認する。
