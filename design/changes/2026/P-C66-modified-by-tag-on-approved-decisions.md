# P-C66 A decision can modify an approved decision and the approved one says so

Summary: P-C66 Status: done Scope: project Desc: a decision that changes part of an approved decision says `modifies XX-Dn` in its tag, and the tool lets the approved decision gain `modified by XX-Dn` in its tag, so a reader of either finds the other.

- *Created:* 2026-12-15
- *Spawned:* `MI-D31`, `CX-D26`, `OV-D43`, `MI-I15`, `CX-I20`, `OV-I31`
- *Outcome:* Decisions and approved decisions can carry `modifies` and `modified by` tags (MI-D31); the approval guard allows the backed tag-only edit, `modifies-mismatch` checks the pairs, and `modification-untagged` (off by default) reports wording that needs them (CX-D26); the HTML copies link them (OV-D43). First uses: MI-D30 modifies MI-D5, CX-D25 modifies CX-D19.

Seen while implementing `P-C65`. `MI-D30` takes `Reading list` out of the section names that the approved `MI-D5`
fixes, and `CX-D25` takes `reading-missing` out of `CX-D19`. Neither old decision can be edited, and superseding them
would mean restating all of each and repointing about 60 citations (mostly research records). So they stay `approved`
and their text still lists the names. Nothing in `MI-D5` tells a reader that `MI-D30` changes it, and the only link is
a sentence in `MI-D30` ("It replaces ... `MI-D5`") that nothing parses. The project already writes such links in free
text in a tag (`extends CX-D3`) or in the body (`MI-D28`, `MI-D29`), and none of them is checked or shown.

What to add:

- **A tag suffix on the new decision**: `*(approved 2026-12-15; modifies MI-D5)*`, several ids allowed. A reader who
  starts from `MI-D30` finds the base definition.
- **A tag suffix on the approved decision**: `*(approved 2026-12-06; modified by MI-D30)*`, several ids allowed. A reader
  who starts from `MI-D5` finds what changes it. The decision stays `approved` and live: no new status word, so
  Coverage, rollups and the ready query are unchanged.
- **The approval guard** allows a tag-only edit that adds `modified by XX-Dn` to an approved decision, like the
  `revised <date>` of `CX-D24`: the text and the approval date stay as they were, and `build` and `check` print a
  `notice[newly-modified]`.
- **Checks**: both suffixes name a decision that exists and is not dropped; `modifies X` needs `modified by` on `X` and
  the reverse; a decision that is later superseded loses nothing, because `superseded by` replaces its tag. Citing a
  modified decision is not a finding.
- **Display**: the overview and the HTML copies show "modifies" and "modified by" as links beside the decision.
- **Docs and guide**: `docs/conventions.md` and `dq-design skill` tell the AI to use the tags when a new decision
  changes part of an approved one, and not only to say so in the text.
- **First uses**: `MI-D30` modifies `MI-D5`, and `CX-D25` modifies `CX-D19`.

Enforcement has a limit. The tool cannot know that a decision changes part of another one, so the tags cannot be
required in every case. What it can check is that the two tags agree, and, as a heuristic, that a decision whose text
says it replaces, extends or changes part of an approved decision (words such as "replaces part of", "extends",
"amends") names that decision in `modifies`. The heuristic would be a finding that is not on by default until it has been
tried on this repository. The guide's wording then does the rest.

## Questions to settle when accepted

1. *(settled by CX-D26)* Should the heuristic check exist at all, which phrases does it read, and is the finding on by
   default? It would report, among others, `CX-D24`, `MI-D27`, `MI-D28` and `MI-D29`, which say "extends" or "replaces
   part of" in free text today. (Answered 2026-12-15: yes, off by default.)
2. *(settled by CX-D26)* How are those existing decisions brought in line: by adding `modifies` to their approved tags
   (a second tag-only edit the guard would have to allow), or by leaving them as they are and exempting a decision
   approved before this release? (Answered 2026-12-15: neither. The tool does not retrofit; when the heuristic is on, it
   reports them with an instruction that the AI should fix them.)
3. *(settled by CX-D26)* May `modified by` be added to an approved decision only when the decision that names it exists,
   is approved and says `modifies` back, in the same working tree, or may it also be added by hand with nothing behind
   it (and be reported)? (Answered 2026-12-15: it needs backing.)
4. *(settled by MI-D31)* Are `modifies` and `modified by` fixed words, like `revised` and `settles`, or does a project
   map its own words? (Answered 2026-12-15: fixed words.)
