# Configuration

*Depends on:* nothing.
*Used by:* `MI`, `CX`, `CS`, `CR`, `OV`, `TC`.

How a project tells dq-design about its own layout, words and policies (`src/dq_design/config.py`; the settings are in
its docstring and in `dq-design --show-config`).

## Decisions

- **MC-D1** *(approved)* **One settings file.** A project's settings are one file, `dq-design.toml`, looked up in the project root
  only (or named by `--config`). It starts with `schema = 1`. An unknown table or key, a value of the wrong type or an
  invalid value stops the run with exit 2; nothing is silently ignored.
- **MC-D2** *(approved)* **Generic defaults.** Every setting has a default, and with no file the tool runs on the defaults. The
  defaults are generic: none carries one project's policy (the approval bypass variable, folders exempt from the README
  tables, diagram aliases). A project that wants such a policy writes it in its file.
- **MC-D3** *(approved; modified by TC-D83, MC-D12)* **Status words map to roles.** A `[status.<kind>]` table maps each status word a project writes to a fixed role (a
  question's roles are open, open-proposed, deferred, settled, folded, dropped; a role is not a counter). A table that is
  given replaces the default table of that kind. The words are translated where they are read; the checks and the
  messages use the default word of each role.
- **MC-D4** *(approved; modified by TC-D83)* **Implementation kind name.** The kind of an implementation item is called `implementation` in the settings;
  "item" is the general word for every kind.
- **MC-D5** *(approved)* **One docs folder.** A project has one docs folder and one README in it.
- **MC-D6** *(approved)* **Command line wins.** A command-line option wins over the same setting in the file.

- **MC-D7** *(approved; settles P-C14 question 1)* **Other projects by name.** Another project's items are cited only by the name of a
  project listed in a `[projects.<name>]` table of the settings (`P-C14`). The name is lower case: letters and digits,
  starting with a letter, so it cannot be mistaken for part of an id. The table has two keys, both optional: `path`,
  the folder of a local checkout of that project (relative to the project root, or absolute), and `url`, its web
  address. The project itself may not be listed. A bad name or a value that is not a string stops the run with exit 2
  (`MC-D1`). A listed name with neither key only makes the form `<project>-<id>` known (`MI-D20`).

- **MC-D8** *(approved; settles P-C14 question 1; modified by OV-D47)* **Machine-local settings file.** A second file, `dq-design.local.toml`, holds the settings
  that belong to one machine, such as the `path` of a `[projects]` entry, so they need not be committed.
  (1) It is looked up next to `dq-design.toml` (or next to the file `--config` names), and it is optional: a missing
  file is no error and no finding. (2) It is merged over `dq-design.toml` before validation: tables are merged key by
  key and the local value wins; a scalar or a list replaces the whole value. `schema` may be left out of it; if given,
  it must equal the one in `dq-design.toml`. (3) It is not restricted: it may set any table or key that
  `dq-design.toml` accepts, and is validated by the same rules as `MC-D1` (an unknown key stops the run with exit 2).
  A clean clone, such as CI, has no local file, so the shared result is the one that counts. (4) Git ignores it:
  `init` adds it to `.gitignore` (`TC-D34`), and a finding of the new kind `local-config-tracked` is reported when git
  tracks it. (5) A relative `path` in it is relative to the project root. (6) `--show-config` prints the merged
  settings and marks every value that came from the local file. (7) A generated file (`STATUS.md`, the changes index,
  the HTML copies, the JSON) never holds a value that came from the local file, nor a `[projects]` `path`, so it is
  the same on every machine. (8) A command-line option still wins (`MC-D6`).

- **MC-D9** *(approved; settles P-C52 question 5)* **Worktree copy list.** A `[worktree]` table lists, in `copy`, the
  git-ignored files that a new worktree needs (`P-C52`). An entry is the path of a file or a glob pattern, relative
  to the project root and inside the repository. The list is empty by default (`MC-D2`).

- **MC-D10** *(approved; modified by MC-D13)* **Notify URLs.** A `[notify]` table lists, in `urls`, the Apprise URLs that `notify` sends to (`P-C51`,
  `TC-D52`). The list is empty by default. It usually sits in `dq-design.local.toml` (`MC-D8`), since it belongs to
  one developer, and whoever's URLs are configured is the developer notified; there is no registration step. The URLs
  hold tokens: `--show-config` masks each as `<scheme>://****`, and a URL in the committed `dq-design.toml` is a
  finding of the new kind `notify-url-committed`.

- **MC-D11** *(approved; settles P-C84 questions 2 and 3)* **Git age columns switch.** A `[status]` table has one key, `git_age`, a
  boolean that is `true` by default (`MC-D2`). With `true` the overview shows the "Last change" and "Oldest waiting"
  columns, as it does today. With `false` the git calls that fill them (`git log` per subsystem and `git blame` per file
  with a waiting item) are not made, and the columns are left out of the HTML and the JSON (`OV-D50`). It covers only
  those columns: the review flag of `ready` ("unchanged in git for N days") is not switched by it. `--show-config`
  lists it; a value that is not a boolean stops the run (`MC-D1`).

- **MC-D12** *(approved; modifies MC-D3)* **Question roles and counters.** The roles and counters of the question words follow the words of `MI-D37`
  (`P-C86`). (1) *Roles.* A question's roles are `todo`, `todo-proposed` (a `todo` with a `proposed by` clause),
  `deferred`, `done`, `superseded` and `dropped`, and `blocked` once `MI-D35` is implemented; `folded` is gone, because
  `folded into` is removed (`MI-D37`). The words of the table in `config.py` map to these roles; a role is still not a
  counter. (2) *Counters.* `q_open` becomes `q_todo` and `q_settled` becomes `q_done`, the names a research topic, an
  implementation item, a change and a goal already use for the same state; `dropped` counts in `q_done`, as it counted
  in `q_settled`. A new counter `q_superseded` counts the question word `superseded`, where `folded` counted in
  `q_settled`. `q_deferred` is unchanged. (3) *Everywhere a counter is read.* The overview, the JSON, `ready`, the
  timing report and `--show-config` use the new names (`OV-D51`). This modifies `MC-D3`, which names the old roles; the
  rest of it stands.

- **MC-D13** *(approved; modifies MC-D10)* **Notification glyph.** The `[notify]` table gains `glyph`, the emoji that marks the project in the
  title line of a notification (`P-C110`, `TC-D103`); the rest of `MC-D10` stands. (1) *Value.* A string of at most
  eight characters with no whitespace and no control character, normally one emoji; an empty string turns the project
  glyph off; any other value stops the run (`MC-D1`). It may sit in the committed `dq-design.toml` or in
  `dq-design.local.toml`, since it names the project and holds no secret. (2) *Default.* When `glyph` is absent the glyph
  is one of nine squares (🟥 🟧 🟨 🟩 🟦 🟪 🟫 ⬛ ⬜) picked by the SHA-256 of the project name (`[project] name`, else the
  name of the root folder), so two checkouts of one project agree and a project with no setup is told apart in a shared
  room; two projects can pick the same square, which `glyph` resolves. (3) *Show.* `--show-config` lists the value in
  use and says whether it is set or the default. (4) *Release.* The entry of `P-C110` in `CHANGELOG.md` covers it.
