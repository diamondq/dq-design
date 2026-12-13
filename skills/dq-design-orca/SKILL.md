---
name: dq-design-orca
description: >-
  Orchestrate Orca child worktree agents to implement `dq-design` changes (`-C<n>`)
  or ready implementation items (`-I<n>`), with user review gates, per-item commits,
  automatic merge, post-merge regeneration and strict verification, and worktree cleanup.
  Use when the user asks to implement `dq-design` changes or items in Orca worktree(s),
  in parallel or serially.
---

<!-- dq-design-stub-version: 0.3.5 -->

# dq-design Orca Implementation Workflow

Use this skill in any repository managed with `dq-design` when delegating the implementation of one or more `dq-design` change items (`-C<n>`) or implementation items (`-I<n>`) to Orca child worktree agents.

## Prerequisites & Delegation

Do not hardcode project paths, custom status words, or CLI flags—delegate to the version-matched companion skills:

- **Design workflow & project settings:** Load the `dq-design` skill (`DQ_DESIGN skill`). Always translate status *roles* (`proposed`, `open`, `accepted`, `todo`, `in progress`, `blocked`, `done`, `dropped`) using the repository's effective `dq-design.toml` settings.
- **Worker orchestration & callbacks:** Load the `orchestration` skill (`ORCA skills get orchestration`). Always use `ORCA orchestration worker-start` (which provides `ask`/`reply` and `worker_done` callbacks) rather than fire-and-forget `ORCA worktree create`.
- **Worktree cleanup:** Use the `orca-cli` skill (`ORCA skills get orca-cli`) when removing finished worktrees after final user approval.

---

## Phase 1: Parent Pre-flight & Spawning

1. **Check the parent workspace:** Confirm the parent's current branch (usually `main` or `develop`) and check `git status`. If uncommitted changes would interfere with merging later, ask the user before proceeding.
2. **Inspect requested items & dependencies:**
   - If the user asks to implement ready work without naming specific IDs, run `DQ_DESIGN ready --order` (or `--tracks`) to identify ready items.
   - Whenever multiple items are requested, run `DQ_DESIGN ready --order` (and `--explain` if needed) to check for dependencies between them. If item B depends on item A, warn the user that they cannot safely run in parallel and must run serially (or in dependency waves).
3. **Decide parallel vs. serial:**
   - **Clearly parallel** (e.g., "implement X and Y in parallel"): spawn one child worker/worktree per item in a single batch.
   - **Clearly serial** (e.g., "implement AB-I1, AB-I2, and AB-I3"): spawn one child worker/worktree that works through all listed items in order.
   - **Unclear:** Ask the user whether to run them in parallel (one worktree per item) or serially (one worktree working through them in order) before spawning.
4. **Match the parent's agent:** Always pass `--agent <agent>` matching the parent's own agent type (Antigravity spawns Antigravity; Claude Code spawns Claude Code; etc.).
5. **Spawn child worker(s) with callback:**
   - Write each worker's self-contained spec to a file (never use shell heredocs) and start with:
     ```text
     ORCA orchestration worker-start --environment local --worktree new-child --name <short-name> --agent <same-agent> --spec-file <path>
     ```
   - Include in the spec: the target item ID(s), whether it is Entry Point A (change) or Entry Point B (implementation items), the exact Phase 2 rules below (including `ask` review gates, non-blocking follow-up rules, per-item verification/commit, and `worker_done` reporting).
   - For parallel workers, start all independent workers in one batch per `orchestration` (`references/parallel-start.md`).
6. **End your turn** and wait for Orca to wake you on `ask` or `worker_done`. Never poll.

---

## Phase 2: Child Worker Execution

Each child worker loads `DQ_DESIGN skill` first, then processes its assigned item(s) in order (repeating Steps 1–4 for each item in a serial list).

### Entry Point A: Change Item (`-C<n>`)

1. Read the change file and owning subsystem docs.
2. Create all necessary child items in the owning subsystem(s):
   - Decisions marked `proposed`
   - Questions marked `open`
   - Research topics marked `todo`
   - Implementation items marked `blocked` (with `Blocked By:` naming any unapproved decisions, open questions, or todo research they depend on) or `todo` (only if they have no unapproved/unsettled blockers)
   - Record all created child IDs in the change's `Spawned:` field while keeping the change `open` during review.
3. **Stop for user review:** Call `ORCA orchestration ask` with a concise summary of the proposed decisions, open questions, research topics, and implementation items, then end your turn and wait for the parent's `reply`.
4. **On user approval (`reply`):**
   - Tag approved decisions `*(approved YYYY-MM-DD)*` (or `*(approved YYYY-MM-DD; settles XX-Qn)*` and tag settled questions `*(settled by XX-Dn)*`). Never promote a `proposed` decision without explicit user approval in the reply, and never set the approval-guard bypass environment variable.
   - Mark the change `accepted` and unblock implementation items whose blockers are resolved (`blocked` → `todo`, clearing resolved IDs from `Blocked By:`).
   - Continue to the Implementation Loop for the spawned items.

### Entry Point B: Implementation Item(s) (`-I<n>`)

Start directly in the Implementation Loop below.

### Implementation Loop

1. Read the subsystem's `implementation.md` (Reading list and Seams) and the item's `Covers:` decisions. Mark the item `in progress`.
2. Implement code, tests (citing decision IDs and matching test-naming rules), and docs/manual updates together.
3. **Blocking issues:** If a blocking issue arises (ambiguous design, behavior change needing a decision, missing prerequisite):
   - For each gap in the design, create one of a `proposed` decision (when you can recommend an answer; it is itself the request for approval) or an `open` question (when you cannot), never both. Add any prerequisite implementation item(s).
   - Add them to the current item's `Blocked By:` and mark the item `blocked`.
   - Call `ORCA orchestration ask` summarizing the blockers and wait for the parent's `reply`.
   - Once the parent replies with user approval/answers, record them in `design.md`, unblock the item, and **loop back** to continue implementing (repeat if additional blockers arise).
4. **Non-blocking issues:** If a non-blocking issue arises (untested edge case, minor quirk noticed, follow-up cleanup):
   - Record independent `todo` implementation item(s), `open` question(s), or `proposed` decision(s) in the appropriate subsystem.
   - **Change-closure rule:** Do **not** add non-blocking follow-up items to the current change's `Spawned:` list, so the change can still be marked `done` cleanly.
   - Continue finishing the current item.
5. **Finish, verify, and commit the item:**
   - Update the item's `Summary` (`Status: done`, empty `Blocked By:`), `Evidence`, header `*Status:*`, and `Coverage` table.
   - Remove this item from any dependent item's `Blocked By:` (changing `blocked` → `todo` when `Blocked By:` becomes empty).
   - If finishing this item completes every entry in a change's `Spawned:` list, mark the change `done` with an `Outcome:`.
   - Run the project's tests and `DQ_DESIGN build --strict` (all must pass; never pass `--allow-new` to `baseline update`; keep LF line endings).
   - **Commit** the completed item on the worktree branch (in a serial worker, commit **after each item**).
6. **Report completion:** When all assigned items are done and committed, call `ORCA orchestration worker-done` with: branch name, commits created, items completed, verification results, and any non-blocking follow-up items recorded.

---

## Phase 3: Parent Review Relay

Whenever Orca wakes the parent with a worker `question` (Entry Point A review or a mid-implementation blocker):

1. Present the worker's summary (identifying the worker/worktree and item IDs) clearly to the user.
2. Wait for the user's approvals/answers.
3. Relay the user's response back via `ORCA orchestration reply --id <message_id> --body-file <path>` (or `--body`), then end your turn.

---

## Phase 4: Merge, Regenerate, Final Review & Cleanup

1. **Wait for all children:** Do not start merging until every spawned child has settled with `worker_done`. If any worker failed or escalated, report the failure to the user instead of merging.
2. **Merge child branches:** On the parent's branch, merge each child worktree branch using standard `git merge <child-branch>`.
   - If parallel branches conflict on generated files (`STATUS.md`, `changes.md`, HTML copies), resolve by regenerating them in Step 3.
   - If non-trivial code or design conflicts occur, stop and ask the user before resolving.
3. **Regenerate & run full strict check:**
   - Run `DQ_DESIGN build --strict` to regenerate all overview and index files from the merged tree and check them.
   - Run the project's full test suite.
   - If regeneration updated generated files after merging, commit them cleanly.
4. **Stop for final user review:**
   - Present a concise summary of all merged branches/items, commits, verification results, and any non-blocking follow-up items created.
   - Ask the user to review the merged result. **Do not delete any worktree, worker, or branch yet.**
5. **Cleanup (only after the user confirms they are happy):**
   - Ensure each child worker is closed/ended.
   - Remove each spawned Orca worktree using `ORCA` (`orca-cli`).
   - Delete each merged child branch (`git branch -d <child-branch>`).
   - Confirm that all worktrees, workers, and temporary branches have been cleaned up.
