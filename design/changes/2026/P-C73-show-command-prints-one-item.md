# P-C73 A command that prints one item's definition

Summary: P-C73 Status: done Scope: project Desc: add a read-only command that prints the definition of one or several ids (decision, question, research topic, implementation item, change, goal), so an AI agent no longer finds an id with grep and reads it with a guessed sed range.

- *Created:* 2026-12-15
- *Spawned:* TC-D77, TC-I63
- *Outcome:* `dq-design show <id>...` (`TC-D77`, `TC-I63`) prints the definition of each id and follows `Covers` and superseded or modified decisions; `ready --ai --next` ends with a hint to it.

Found while asking whether the usual agent flow is token efficient. An agent runs `ready` or `ready --next` to learn the
next id, then reads the details with a grep for the id followed by a sed range. That costs two round trips, and the
grep prints every citation of the id in code, tests and other documents, when only the definition matters. The sed
range is a guess, because nothing tells the agent where the section ends: a range that is too short needs another
call, and one that is too long pulls in the neighbouring items. Some agents read the whole file instead, which is worse
for a long `design.md`.

What exists today: `ready --json` has a `where` field per item (file and the start line), which removes the grep but
gives no end line. `ready --explain` and `--field` describe readiness (blockers, wave, score), not the text of the item.
No command prints the body of one id.

What to change, as proposed (the answers below are the user's to give):

- A command `show <id>...` (read-only, writes nothing) that prints the definition of each id: from its heading or its
  tagged line to the start of the next sibling, so the agent never guesses an end.
- Several ids in one call, so reading a decision and the decisions it cites costs one round trip.
- A short header per id with its kind, status, blockers and the file and line, so the agent can edit the file without
  another lookup.
- A brief form (`--brief`) with only the title, status and first paragraph, for triage.
- `--json` for machine-readable output, like the other read-only commands.
- The parser already finds each id's definition (the HTML copies put an anchor on it), so the command reuses it.
- The guide (`dq-design skill`), the stub skill and `docs/` tell agents to call `show` instead of grep and sed, and
  `CHANGELOG.md` records the new command.

## Questions to settle when accepted

1. *(settled by TC-D77)* Is the command a new subcommand `show`, or a mode of `ready` (for example `ready --target <id> --body`)? A separate
   subcommand reads better, but `ready` is the default command and already has the filters.
2. *(settled by TC-D77)* Does `show` follow references, for example `--with-cited` to print the decisions an implementation item covers, or
   does the agent list those ids itself?
3. *(settled by TC-D77)* For an implementation item, does the output include its `Summary:` line, `Covers:`, `Evidence` and `Coverage` rows,
   or only the prose? The agent that implements the item needs all of them.
4. *(settled by TC-D77)* Should the `ready --ai` output end with a hint such as `read it with: dq-design show <id>`, so the agent learns the
   command from the output it already reads?
5. *(settled by TC-D77)* What does `show` print for an id that does not exist, is retired, or lives only under the history folder?
