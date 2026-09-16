---
name: lean-work
description: Reduce context in large repositories, debugging, large logs, and repeated tests.
---

# Lean work

Skip for small tasks.

- Locate files with scoped `rg --files` / `rg -n`; avoid repository-wide reads.
- Before editing, read the target function, needed callers, and dependencies. Expand only if uncertain.
- Reuse evidence only if source, config, dependencies, branch, and environment are unchanged. After changes, re-read and re-verify.
- Batch independent reads; order dependent operations.
- Do not add agents, repeat discovery, or add steps to save tokens.
- For large build/test output, save everything to a unique local log and preserve its exit status.
- Summarize large logs with:

```sh
python3 /absolute/path/to/lean-work/scripts/log_digest.py /absolute/path/to/build.log --max-lines 60 --width 240
```

- Digest is only an index; missing `error` / `failure` keywords never proves success.
- Base conclusions on the real exit code, required results, and relevant original-log lines.
- Re-run necessary tests after changes, failures, or unresolved risks. Avoid repeating successes with unchanged inputs.
- Keep logs local and untracked; keep sensitive output out of public commits.
- Final reply: changes, verification, failures, limitations, and unresolved risks.
