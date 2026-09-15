---
name: lean-work
description: Reduce redundant context and tool output during repository debugging, implementation, and testing, especially tasks with large logs or repeated searches. Use when asked to save Codex usage while preserving task scope and verification.
---

# Lean work

Keep the requested model, reasoning settings, deliverables, and required checks. This workflow reduces avoidable context; it cannot guarantee quota savings or unchanged latency.

- Locate likely files with scoped `rg --files` / `rg -n` queries; read the relevant functions and their callers before editing. Expand context whenever dependencies or uncertainty warrant it.
- Reuse evidence already in this conversation only while its inputs remain unchanged. Re-read after edits, branch changes, or external updates. Do not cache test success across changes to source, dependencies, configuration, or environment.
- Batch independent reads where tools support it. Keep dependent operations sequential. Do not introduce extra agents, discovery passes, or persistent state just to save tokens.
- For a noisy build or test, capture complete output to a unique local log using the normal execution tool, preserving the command's exit status. Use `scripts/log_digest.py` relative to this skill directory to read the completed log. Do not pipe a test through a summarizer and mistake the summarizer's status for the test's status.
- The digest is an index, not a verdict: inspect referenced log lines for failures, warnings, missing conclusions, or clipped content. Keyword selection can miss diagnostics. Never claim success based on absence of keywords; use the actual command status and required test results. For short output, read it directly.
- Complete required checks. Repeat or broaden tests when changes, failures, or unresolved risks justify it; avoid repeating unchanged successful checks without a reason.
- Keep progress and final answers concise but retain material results, test evidence, limitations, and requested detail. If this workflow adds overhead on a small task, use the ordinary direct workflow.

## Log digest

Python 3.9+, standard library only:

```sh
python3 /absolute/path/to/lean-work/scripts/log_digest.py /absolute/path/to/build.log --max-lines 60 --width 240
```

The helper reads only an explicitly provided local file. It retains head/tail lines and bounded keyword context, marks omissions and clipped lines, and prints a source hash. It does not run commands, alter logs, contact services, redact secrets, or measure account usage. Keep logs local and untracked; do not include confidential output in public commits.
