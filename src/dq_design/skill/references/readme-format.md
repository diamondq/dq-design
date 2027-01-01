<!-- {{setting.covers}}: MI-I2, CX-I5, TC-I22, TC-I79, MI-I37 -->
# The docs README: layers, subsystems and the diagram

The file named by `[project] readme` (default `README.md`, inside the docs folder) gives the overview its two tiers
(layers, and the subsystems in each) and, optionally, a diagram. dq-design reads it line by line with fixed patterns;
this page is the whole grammar (the rest of the conventions are in `conventions.md`). A working example is in `examples/minimal/`.

## Explanatory text

The parser ignores every line that is not a layer heading, a subsystem row or the diagram, so a README can explain
itself. `dq-design init` writes this text under the title:

    This file names the layers and subsystems that the whole tool is built on: the status overview, the id prefixes and the checks all read it. The first layer is the lowest, and a layer builds on the ones before it. A subsystem's prefix is its layer's letter plus one or two letters, and its folder holds `design.md`. The grammar is in `dq-design skill --reference readme-format.md`.

and this sentence under its layer heading, as an example the project replaces with its own:

    Replace this sentence with what this layer is for and what belongs in it, for example the parts that everything else builds on.

## Layers

A layer is a level-2 heading with one capital letter, a colon and a name:

    ## P: Platform

- The letter is `A`-`Z`, exactly one. It names the layer in the diagram (see below) and orders the layers: the first
  heading is the lowest layer, and a layer builds on the ones before it in the file. A design that depends on a subsystem
  in a later layer needs an edge in the diagram (`layer-direction`).
- Any other heading is ignored. Text between the headings is ignored.
- A subsystem row before the first layer heading is ignored.

## Subsystems

Under a layer heading, one table row per subsystem:

    | `PX-` | Example | `platform/example/` |

- Three cells: the prefix in backticks with a trailing dash, a display name, the folder in backticks.
- The prefix must match `[ids] prefix` (default `[A-Z]{2,3}`) and start with its parent layer's single capital letter:
  `<L><S>-` (the layer letter followed by one or two letters for the subsystem, e.g. under `## P: Platform`, `PC-` for
  Control, `PX-` for Example). A subsystem whose prefix starts with another letter is reported (`prefix-layer`, under
  `[checks] layout`). An item whose id has a prefix that is in no row is a problem.
- The folder is relative to the docs folder (a leading docs folder, such as `{{setting.docs}}/`, is accepted); the trailing slash
  is optional. It holds `design.md` (`[layout] design_file`) and optionally `implementation.md`.
- Header and separator rows (`| Prefix | Name | Folder |`, `|---|---|---|`) do not match and are skipped. Extra cells
  after the folder are ignored.
- A folder with a `design.md` that is in no row is reported (`folder-unlisted`).
- A row whose folder has no `design.md`, a prefix or folder in two rows, a layer letter used twice, a row that nearly
  matches (a prefix without the dash or the backticks, fewer than three cells), a row above the first layer heading,
  a level-2 heading over a subsystem table that is not a layer heading, and a README with no layer heading are reported
  (`readme-folder-missing`, `readme-row-duplicate`, `readme-layer-duplicate`, `readme-row-malformed`,
  `readme-row-before-layer`, `readme-layer-heading`, `readme-no-layer`, under `[checks] readme`).

## The diagram (optional)

A fenced block opened by exactly ```` ```mermaid ```` on its own line and closed by ```` ``` ````. Without one, the overview has
no heat map and the `layer-direction` check does nothing. The first block is used. Only this subset of mermaid is read:

    flowchart TB
      subgraph P["Platform"]
        PX["Example"]
      end
      PX -.-> KX
      PX -. "reason" .-> KX
      PX <--> PY

- `subgraph ID["label"]` ... `end`, nested to any depth, and `ID["label"]` boxes. Ids are word characters.
- An id that equals a layer letter (`P` above) takes that layer's totals; an id that equals a subsystem prefix without the
  dash (`PX`) takes that subsystem's; any other group sums its children.
- Edges are only the dotted `-.->` (optionally with a quoted label, `-. "x" .->`) and two-way `<-->`. They mark an
  allowed dependency that points *up* the layers. Solid arrows, other node shapes (`[...]` without quotes, `(...)`),
  `classDef` and `style` lines are passed through to the output untouched but not interpreted.
- Everything else, including a line that does not match, is kept in the diagram text and drawn by mermaid as written.

## Limits

- One README, one docs folder, one level of layers (a layer cannot contain layers; nesting exists only in the diagram).
- Layer letters are single capitals, so at most 26 layers.
- The `layer-direction` check lets a subsystem count as another diagram box too, through `[layout] diagram_aliases`
  (entries like `"KS=KE"`); there are none by default.
- The wording "layer" and "subsystem" is fixed in the HTML and Markdown output.
