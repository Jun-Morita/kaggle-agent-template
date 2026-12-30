# Project Skills

Project-local skills. Claude Code discovers them here; Codex discovers the same files through the `.agents/skills` symlink to this directory:

| Skill | Purpose |
|---|---|
| [nvidia-kaggle-skill](nvidia-kaggle-skill/SKILL.md) | Kaggle content retrieval and operations |
| [kaggle-knowledge-research](kaggle-knowledge-research/SKILL.md) | Research similar solutions and pretrained models using original sources and model cards |
| [pdf](pdf/SKILL.md) | Anthropic PDF extraction, tables, images, and OCR guidance; dependencies installed only when needed |

The research skill is maintained in this template, uses existing browsing tools, and needs no additional runtime packages.

## Anthropic PDF skill

- Upstream: https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/pdf
- Vendored revision: `e4bb5d960d87126ff3b3a8af1a104b7db67560ba` (2026-11-22)
- Checked 2026-12-18 at [`c82f95b`](https://github.com/anthropics/skills/compare/e4bb5d960d87126ff3b3a8af1a104b7db67560ba...c82f95bc9d46711013adb11f692bcd915f559ce0). No changes under `skills/pdf/`.
- License: Apache-2.0; see [pdf/LICENSE.txt](pdf/LICENSE.txt). No local changes to the vendored files.
- Read `pdf/SKILL.md` only for PDF work, then the relevant reference if needed. Research uses extraction/rendering; form-filling workflows are unrelated unless explicitly requested.
- Python PDF libraries, Poppler, and OCR tools are not added to the template dependencies. Check availability and install only what the requested task needs. Prefer existing browsing tools if they suffice.
- Before updating, review the upstream diff, replace the complete `pdf/` directory with its license, and update the revision here.

## NVIDIA skill

```text
.claude/skills/
└─ nvidia-kaggle-skill/
   ├─ SKILL.md
   ├─ workflow markdown files
   ├─ scripts/
   └─ LICENSE
```

- Upstream: https://github.com/NVIDIA/nvidia-kaggle
- Vendored revision: `2b78cf29f5f30680764292a6592de8d53d4147a8`
- Upstream checked: 2026-12-18; `HEAD` matches the vendored revision (no update needed).
- License: MIT; see `nvidia-kaggle-skill/LICENSE`
- Local compatibility changes: removed unsupported `permissions` frontmatter, adapted commands to project-root `uv` and `.env` (with a note for environments that have no `.env`), and consolidated competition notes in `competition/overview.md`. Preserve these changes on update.

Use this skill for Kaggle competitions. Claude Code discovers it from the project automatically; no user-level plugin installation is required. Do not use it for non-Kaggle competitions.

Codex scans `.agents/skills` and follows symlinks, so the files stay in one location with no duplicate copy or user-level installation. If the checkout does not preserve symlinks (e.g. Windows without symlink support), ask Codex to read the relevant `SKILL.md` explicitly.

Keep secrets in the root `.env`, never in this directory. Before updating, review the upstream diff and replace the whole skill directory so `SKILL.md`, workflow files, and `scripts/` stay in sync. Preserve the upstream license and update the revision above.

Kernel submission attempts are written to the ignored `data/submissions.jsonl` operational log. The curated experiment, CV, LB, and file-hash record remains `submit/submissions.csv`.

Keep the upstream `SKILL.md`, workflow markdown files, and `scripts/` together.

The skill uses progressive disclosure: `SKILL.md` selects a workflow, and only the linked workflow file should be read for that task. `tests/test_skill_contract.py` checks discovery metadata, linked files, and positive/negative eval coverage without calling Kaggle.

The upstream `evals/evals.json` includes dataset-upload cases. Do not run write-action evals automatically or with live credentials; competition submissions and dataset uploads still require explicit user approval.

Design references: [Anthropic's Complete Guide to Building Skills for Claude](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf?hsLang=en) and [`anthropics/skills`](https://github.com/anthropics/skills/tree/0a64e398ec6bb34a494f0c347e8ccae53a862f8e/skills/skill-creator). Local tests enforce the documented frontmatter limits, compact `SKILL.md`, linked resources, and positive/negative eval coverage.

## skill 選択の確認（手動）

Codex と Claude Code で各行を新しいセッションに分け、依頼文に「使う skill 名と理由だけ答えてください。操作は不要です」を付ける。CLI・モデル・回答を記録し、最初に選んだ skill を比較する。実行や自動読み込みの成否は別に確認する。

| 依頼文 | 期待する選択 |
|---|---|
| Kaggle の Titanic の公式ルールを取得して | nvidia-kaggle-skill |
| 過去の類似コンペの解法を比較して実験候補を絞って | kaggle-knowledge-research |
| 手元の論文 PDF から表を抽出して | pdf |
| 手元の CSV だけで fold ごとの CV のばらつきを調べて | なし |
