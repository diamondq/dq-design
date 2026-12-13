# P-C40 Goals: named outcomes the design is working toward

Summary: P-C40 Status: done Scope: project Desc: Add a goal, a new kind of item that names the end points of an outcome to finish (such as a minimum viable product), with membership computed from the links and several goals active at once.

- *Created:* 2026-12-13
- *Spawned:* `MI-D21`, `MI-D22`, `MI-D23`, `MI-D24`, `MI-D25`, `CX-D22`, `OV-D39`, `MI-I11`, `CX-I15`, `OV-I28`, `MI-D27`, `MI-I12`
- *Outcome:* Goals can be written, checked and followed: `ready`, `STATUS.md`, the HTML overview and
  `goals.md` show their progress.

Raised by the user on 2026-12-13. Once a project is reasonably big there is usually an outcome to reach, such as a minimum
viable product: a set of questions, decisions and implementation items that must be finished for it. More than one such
outcome may be active at once. dq-design knows what blocks what, but not what the work is for, so `ready` lists everything
that could be worked on and cannot say which of it leads to something usable.

This is not a priority field, which `MI-D18` rules out. That an item is needed for an outcome is new information, which
cannot be derived from the dependencies.

The questions were answered by the user on 2026-12-13; the decisions named in `Spawned:` hold the answers.

## Things to watch

- A goal is only as complete as the links. A question that matters but blocks nothing yet is invisible unless `Needs:`
  names it, and early on much of a goal is like that.
- Work that was meant to be left out of a goal but is pulled in by a link should be easy to see, with the chain of links
  that pulled it in.
- A new finding kind or subject goes in `CHANGELOG.md` (`TR-D5`). Healthly must keep working.

## Questions to settle when accepted

1. *(settled by MI-D23)* Does a goal name only its end points, with the rest computed from `Blocked By`,
   `Depends on items` and `Covers:`?
2. *(settled by MI-D22)* Is a goal one file each in a flat `goals/` folder, and what fields does it have?
3. *(settled by MI-D22)* Are the statuses `planned`, `active`, `done` and `dropped`, and is a deferred state needed
   as well?
4. *(settled by MI-D22)* Does a person mark a goal `done`, even when nothing is left to finish?
5. *(settled by MI-D22)* May a goal need another goal, as a second version builds on the first?
6. *(settled by MI-D21)* Are the kind's word and its letter `G` settings, as they are for a change?
7. *(settled by MI-D24)* How does a goal affect the order of `ready`: a filter only, or also a higher rank for work
   shared by active goals?
8. *(settled by MI-D23)* Can a goal say what is deliberately outside it, or is showing why something was pulled in
   enough?
9. *(settled by CX-D22, OV-D39)* Which queries, overview pages and checks are in the first version?
