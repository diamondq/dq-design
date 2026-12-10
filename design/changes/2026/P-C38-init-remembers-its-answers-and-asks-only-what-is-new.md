# P-C38 `init` remembers its answers in an existing project and asks only what is new

Summary: P-C38 Status: done Scope: TC Desc: In a project that already has a dq-design.toml, init takes the answers it can find there as given, still runs the ask-until-every-answer-is-given loop for the rest, and so asks a question a newer dq-design added while keeping every earlier answer.

- *Created:* 2026-12-10
- *Spawned:* `TC-D32`, `TC-I27`
- *Outcome:* `init` stores every answer in an `[init]` table of `dq-design.toml` and, in an initialised project, takes an answer from the command line, then the project files, then the stored answer, so it asks only the questions with no answer (`TC-D32`, `TC-I27`).

Raised by the user on 2026-12-10, after `init` was run with no options in this repository (which has a `dq-design.toml`) and wrote files at once. That follows `TC-D30` (6): in a repository that already has a `dq-design.toml`, `init` "asks nothing and fills in what is missing", and `read_turn` in `src/dq_design/initq.py` takes the default for every question (`existing`). The user says this was never the intent. The intent of an existing setup is to **supply the answers that are not on the command line**, not to accept every default. `init` should still run the loop of `TC-D30` (3) until every answer is given.

Why: a later release of dq-design adds questions (`TC-D30` (1) says a change adds one by adding a row to the table). A project that ran `init` on an older release must be asked only the new questions when it runs `init` again, with every earlier answer remembered and not asked again, and not silently given the new question's default either.

What the user asked for:

1. **A stored answer counts as given.** In an initialised project, each question whose answer is already recorded in the project is treated as answered, as if it were on the command line. A command-line option for the same question overrides the stored answer for this run.
2. **The loop still runs.** While any question has no stored answer and none on the command line, `init` writes nothing and prints the questions still open, exactly as `TC-D30` (3) says for a new project. A default is still not an answer (`--yes` still takes it).
3. **Every answer given is stored.** Added by the user on 2026-12-10. Remembering answers means every answer that `init` is given, on the command line or by an earlier run, is recorded somewhere the project keeps, so that a later `init` (after dq-design has added questions) can load it again. Reading some answers back from the README or the instruction files is not enough, because some answers leave no trace there (which agents to install for, a "no" to the hook, the instruction file chosen when none existed).
4. **Idempotence.** When every question is answered, a repeated run changes nothing (`TC-D2`, `TC-D3`). This is the same need as `P-C37`, which stops the starter example files and the instruction section being written again.

This extends or supersedes `TC-D30` (6) ("asks nothing"); it does not change `TC-D31` (only an AI agent writes).

Points to keep in mind:

- Some answers can be read back from files the project already has: the project name and docs folder from `dq-design.toml`, the layers, subsystems and prefixes from the README table, the instruction file from which of `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` is the real file (`TC-D28`), the hook from the hook file `TC-D29` writes. Others leave no trace today, such as which agents to install for.
- A question added by a newer release has no stored answer, so it is the one that gets asked.
- A stored answer that no longer passes its check (a prefix that clashes now) is asked again with the reason, as `TC-D30` (3) says for a wrong value.
- A changed answer on the command line must not rewrite or overwrite a file the project already has (`TC-D3`); it can only add what is missing.
- `P-C37` and this change overlap on what a second run writes; whichever is taken on first should say how the other follows.

## Questions to settle when accepted

1. *(settled by TC-D32)* Where are the stored answers kept: in `dq-design.toml` (for example an `[init]` section with one key per question id), or in a file of their own (for example `design/init-answers.toml`)? `dq-design.toml` holds the project's settings and the answers to name and docs folder are settings already, so a separate file would split them; but a separate file keeps answers that are not settings (the agents installed for, the hook) out of the settings file that `--show-config` validates. Either way the file is committed, so a clone has the same answers. (Answered 2026-12-10: in an `[init]` section of `dq-design.toml`, one key per question id.)
2. *(settled by TC-D32)* Does the file record the release that asked each question, or only the answers? Recording the release would let `init` say "asked since 0.3.5", but the question ids already tell which answers are missing, so the release may not be needed. (Answered 2026-12-10: answers only, no release.)
3. *(settled by TC-D32)* Are all answers stored, or only the ones that are not recoverable from the project's files? Storing all is simpler and one place to look; storing only the rest avoids a stored answer that disagrees with the README after someone edits it. Which wins when they disagree (the file, or the README)? (Answered 2026-12-10: store all, and the project files win when they disagree.)
4. *(settled by TC-D32)* How does a project that ran `init` on a release before this change (with no stored answers) get its answers? Read back what can be read and ask the rest, or ask everything once? (Answered 2026-12-10: read back what can be read, ask the rest, then store everything.)
5. *(settled by TC-D32)* Which questions does a project with a stored answer for the layer and subsystem still ask: none (the first layer and subsystem are the starter's and only matter on a first run), or are they remembered too, for the starter files `P-C37` is about? (Answered 2026-12-10: remembered like every other answer, never asked again in an initialised project.)
6. *(settled by TC-D32)* Does a command-line answer that differs from the stored one change the project (rewrite `dq-design.toml`'s record, or add the new agent's skill stubs) or only apply to this run? Must it say so in one line? (Answered 2026-12-10: the stored answer is replaced, init adds only what is missing and never overwrites a file, and it says in one line which answer changed.)
7. *(settled by TC-D32)* Does this supersede `TC-D30` (6) with a new decision, or extend it? `TC-D30` (3) already says the loop asks until every answer is given, so the change may only need (6) replaced. (Answered 2026-12-10: a new decision supersedes all of TC-D30, not only its clause 6.)
8. *(settled by TC-D32)* Does `--yes` in an initialised project take the default only for the questions that have no stored answer (so it fills in just the new ones)? (Answered 2026-12-10: yes, only the questions with no answer already found.)
