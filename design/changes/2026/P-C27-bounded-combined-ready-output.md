# P-C27 Bounded, truncation-safe combined `ready` output

Summary: P-C27 Status: done Scope: project Desc: Bound the combined `ready` / `ready --ai` output on large repositories so it stays single-shot and low-token instead of blowing past agent tool output limits.

- *Created:* 2026-12-08
- *Spawned:* `OV-D32`, `OV-D33`, `OV-D34`, `OV-I24`
- *Outcome:* Combined `ready` text output is bounded by section budgets with `N of M` and `... N more` indicators and a waiting-action breakdown (`OV-D32`, `OV-I24`); `--all` and `--limit` control it (`OV-D33`); `--json` stays uncapped and reports `total`/`shown`/`truncated` per section in `sections_meta` (`OV-D34`). `OV-D31`/`OV-I23` made the `--ai` guidance name the top item and the waiting breakdown.

Raised by the user on 2026-12-08 after running `dq-design ready --ai` (added in `P-C25`) on `healthly` and asking "What's next?".

## Problem observed

On `healthly`, `dq-design ready --ai` has no default output cap in combined mode and dumps every item across all four buckets:

- 61 ready items (60 `todo` items + 1 `todo` research)
- 85 blocked items
- 117 waiting items (51 proposed decisions `[approve]` + 66 open questions `[answer]`)
- 0 open changes

That produces ~275 lines. Because `render_text()` prints `Header + AI guidance -> Ready -> Blocked -> Waiting -> Open changes`, an agent's tool-output buffer that truncates from the top (keeping only the tail ~98 lines) loses the header, `AI guidance`, the entire `Ready` section, the entire `Blocked` section, and all 51 `[approve]` items at the top of `Waiting`. The agent then has to issue extra commands (`ready --next` and `ready --waiting | Select-String ...`) just to recover what was cut off — defeating `P-C25`'s single-command, low-token goal.

Additionally, even when `--limit N` is passed today in combined mode (`model/ready.py`), it applies uniformly to all four sections (`rs[:limit]`) and `render_text()` prints the sliced length as the section count (`Ready (10):`) with no `... and M more` indicator, hiding how many items were omitted and how to view the rest.

## Proposed direction

1. **Default bounded output in combined mode (and/or `--ai`).** Keep the full combined output small enough to fit comfortably inside an agent's tool-output budget (e.g. ~40–60 lines) even on repositories with hundreds of items.
2. **Clear truncation / overflow indicators.** When a section is capped, show both the shown count and total count (e.g. `Ready (10 of 61):`) plus a short `... 51 more` line (and for `Waiting`, a breakdown by action such as `51 approve, 66 answer` so an agent doesn't need to grep `ready --waiting` to check whether `[approve]` or `[close]` items exist).
3. **Explicit way to request unbounded output.** Provide a flag (such as `--all` or `--limit 0`) when the caller genuinely wants every item across all sections, while explicit single-section modes (`--ready`, `--blocked`, `--waiting`) remain unbounded unless `--limit` is passed.

## Questions to settle when accepted

1. *(settled by OV-D32)* Should the default cap apply to combined `ready` in general, or only when `--ai` is passed?
2. *(settled by OV-D32)* Should combined mode use a single uniform per-section cap (e.g. 10 per section) or section-aware budgets (e.g. more rows for `Ready` and `Open changes`, fewer rows plus count/action summaries for `Blocked` and `Waiting`)?
3. *(settled by OV-D33, OV-D34)* How should the user ask for unbounded combined output (`--all`, `--limit 0`, or both), and how should `--json` represent capped vs. full sections (e.g. `truncated` / `total` counts)?
