# P-C36 `init` asks questions until every answer is given, then runs

Summary: P-C36 Status: done Scope: TC Desc: Make `dq-design init` something an AI drives: while any answer is missing it prints the questions still open for the AI to put to the user, and once every answer is on the command line it writes the project.

- *Created:* 2026-12-10
- *Spawned:* `TC-D3`, `TC-D27`, `TC-D30`, `TC-D31`, `TC-I25`, `TC-I26`
- *Outcome:* `init` asks its questions from one table in `src/dq_design/initq.py` until every answer is on the command line, and writes only when an AI agent runs it; any other caller gets the full command with `--force-human` (`TC-D30`, `TC-D31`, `TC-I25`, `TC-I26`).

Raised by the user on 2026-12-10. Today `init` guesses: it writes a starter `dq-design.toml`, a one-subsystem docs tree, one example change and the skill stubs (`TC-D3`), plus one instruction file and its links (`TC-D27`). The AI that runs it then has to rewrite the starter layer, subsystem, prefix, docs folder and so on by hand. `init` is meant to be run by an AI, so it should work as a conversation:

1. **Ask.** Added by the user on 2026-12-10: this is a loop, not two fixed steps. Each time the AI runs `init`, it checks which answers were given on the command line. If any is missing, `init` writes nothing and prints the questions still unanswered (project name, docs folder, first layer and subsystem with their prefixes, which agents to install for, whether to add a hook, and so on), each with its default, what it affects and the option that carries the answer. The text is addressed to the AI: put these to the user, do not answer them yourself, then run `init` again with the answers added to the ones already given.
2. **Run.** The loop ends when every answer is on the command line. `init` then writes the project, as now, and never overwrites a file (`TC-D3`). A first call with no answers is just the first turn of the loop and asks every question.

**Only from an AI.** Added by the user on 2026-12-10. `init` uses the calling-agent detection from `P-C32` (`TC-D21`, `src/dq_design/agents.py`) to tell whether it runs inside an AI tool call. When it does not, it writes nothing and prints a short message telling the user to run `init` from their AI agent (for example by asking it to set up dq-design), then stops. This replaces the idea of a person answering the questions at a terminal. The detection cannot tell a command the model chose to run from one the user typed inside the agent (`TC-R1`), which is acceptable here: both are inside an agent.

Points to keep in mind:

- Running `init` twice must still change nothing (`TC-D2`, `TC-D3`), so the final call has to be safe to repeat with the same answers.
- The questions must not guess from the repository without saying so. Anything `init` detects (installed agents, an existing instruction file, git root) should be shown as the default, so the user can overrule it. A default is not an answer: it still has to be given on the command line before `init` writes anything.
- Each turn asks only for what is still missing, and names every missing option, so the loop ends in as few turns as the user's answers allow.
- A wrong value (an unknown layer letter, a prefix that clashes) is asked again with the reason, not treated as missing.
- The pre-commit hook work (`P-C34`) adds questions of its own; the question list should be one place that change can add to.

## Questions to settle when accepted

1. *(settled by TC-D32)* Does `init --yes` accept every default and so end the loop at once (still only from an AI)? Otherwise a default must be repeated on the command line to count as an answer. (Answered 2026-12-10: yes, `--yes` accepts every default and ends the loop at once, still only from an AI.)
2. *(settled by TC-D31)* What does `init` do outside an AI: exit 0 or a non-zero code with the message, and is there an override (an environment variable or `--force-human`) for scripts, CI and the tests, which are not run by an AI? The existing tests and `healthly`'s use of `init` would otherwise break. (Answered 2026-12-10: yes, exit with a non-zero code and the message, and `--force-human` overrides the refusal.)
3. *(settled by TC-D31)* An agent that is not in the table (`TC-D21`) sets none of the signals, so `init` would refuse it. Is that acceptable, or does the message name the override? (Answered 2026-12-10: acceptable, with a dry run. A caller that is not detected as an AI still goes through the whole loop, asking until every answer is given. When all answers are present it does not write anything. It prints the full command line with every argument plus `--force-human`, so the user can run that command to do the work.)
4. *(settled by TC-D31)* The change makes `init` refuse a plain terminal, which departs from `TC-D3` (`init` writes the starter tree whoever runs it). Does a new decision supersede `TC-D3` for this, or is it an extension? (Answered 2026-12-10: an extension; `TC-D3` stays and a new decision adds the question loop and the AI-only rule.)
5. *(settled by TC-D32)* What does a turn of the loop print: plain text for the AI, JSON (`--json`) for a machine, or both? What exit code does it end with while questions remain (0, or a distinct code so the AI can tell "asking" from "done")? (Answered 2026-12-10: plain text for the AI plus `--json` for a machine; exit 0 when done, 1 on error, and a distinct code (2) while questions remain.)
6. *(settled by TC-D32)* Which answers does `init` ask for: the project name, docs folder, first layer and subsystem with prefixes, the agents to install for, the instruction file, the hook (`P-C34`), the license and owner? (Answered 2026-12-10: project name, docs folder, first layer and subsystem with prefixes, agents, instruction file and hook; license and owner are left out of the first version.)
7. *(settled by TC-D32)* Can a later question depend on an earlier answer (for example the hook route only when a hook is wanted), so that the set of missing answers grows as the loop goes on? (Answered 2026-12-10: yes; each turn recomputes the missing set and says more questions may follow.)
8. *(settled by TC-D32)* Does an `init` run in a repository that already has a `dq-design.toml` ask anything, or just fill in what is missing as `TC-D3` does today? (Answered 2026-12-10: asks nothing and fills in what is missing, as today; the AI-only rule still applies.)
9. *(settled by TC-D32)* Is the question list written once in code and reused by the skill guide and `--help`, with a test keeping them in step, as `TC-D27` does for the README text? (Answered 2026-12-10: yes, one table in code, with a test keeping the copies in step.)
