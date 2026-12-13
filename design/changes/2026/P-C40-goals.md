# P-C40 Goals: named outcomes the design is working toward

Summary: P-C40 Status: open Scope: project Desc: Add a goal, a new kind of item that names the end points of an outcome to finish (such as a minimum viable product), with membership computed from the links and several goals active at once.

- *Created:* 2026-12-13
- *Spawned:*
- *Outcome:*

Raised by the user on 2026-12-13. Once a project is reasonably big there is usually an outcome to reach, such as a minimum
viable product: a set of questions, decisions and implementation items that must be finished for it. More than one such
outcome may be active at once. dq-design knows what blocks what, but not what the work is for, so `ready` lists everything
that could be worked on and cannot say which of it leads to something usable.

This is not a priority field, which `MI-D18` rules out. That an item is needed for an outcome is new information, which
cannot be derived from the dependencies.

## Agreed with the user so far

To be written as decisions when the change is accepted.

- The kind is called a **goal**.
- A goal **finishes**. An open-ended theme (such as "security hardening") is not a goal.
- Goals are numbered once for the whole project, like changes (`MI-D7`), so an id reads `P-G1`, not `MI-G1`. A goal cuts
  across subsystems, and what it touches moves while its id must not.

## Proposed, not yet agreed

- **Membership is computed.** A goal names only its end points, in a `Needs:` field: items, decisions, questions, research
  topics, changes or other goals. Everything else it needs is found by following `Blocked By`, `Depends on items` and
  `Covers:` upstream. `ready --target` already computes this set for one id (`MI-D18`). No other kind gets a new field, as
  with `Spawned:` (`MI-D10`).
- **One file per goal** (`MI-D13`), `design/goals/P-G1-<slug>.md`, in a flat folder, with a `Done when:` field and no
  scope field.
- **Statuses** `planned`, `active`, `done` and `dropped`.
- **A person decides `done`.** The tool reports that nothing is left; whether `Done when:` is met is a person's judgement.
- **Queries and overview:** progress and the next ready item for each goal; work shared by several active goals ranked
  higher; the open questions and proposed decisions holding up each goal; the work no active goal reaches.
- **Checks:** unknown ids, numbering gaps, an active goal that needs something deferred or dropped, and a goal marked
  `done` with work unfinished.

## Things to watch

- A goal is only as complete as the links. A question that matters but blocks nothing yet is invisible unless `Needs:`
  names it, and early on much of a goal is like that.
- Work that was meant to be left out of a goal but is pulled in by a link should be easy to see, with the chain of links
  that pulled it in.
- A sixth kind of item needs a decision that supersedes `MI-D2`, and a new finding kind or subject goes in `CHANGELOG.md`
  (`TR-D5`). Healthly must keep working.

## Questions to settle when accepted

1. Does a goal name only its end points, with the rest computed from `Blocked By`, `Depends on items` and `Covers:`?
2. Is a goal one file each in a flat `goals/` folder, and what fields does it have?
3. Are the statuses `planned`, `active`, `done` and `dropped`, and is a deferred state needed as well?
4. Does a person mark a goal `done`, even when nothing is left to finish?
5. May a goal need another goal, as a second version builds on the first?
6. Are the kind's word and its letter `G` settings, as they are for a change?
7. How does a goal affect the order of `ready`: a filter only, or also a higher rank for work shared by active goals?
8. Can a goal say what is deliberately outside it, or is showing why something was pulled in enough?
9. Which queries, overview pages and checks are in the first version?
