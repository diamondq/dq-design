# dq-design: design

The design of dq-design, tracked with dq-design itself. Run `python -m dq_design check --strict` from the repository
root (the source tree, not an installed release) and `python -m dq_design build --strict` to refresh `STATUS.md` and check. The
conventions are in `docs/conventions.md`; the README grammar below is in `docs/readme-format.md`. Requests and ideas
are change files in `changes/`.

Where the text names an id of healthly, it is written with the project name (`healthly-PS-D21`, `MI-D20`): healthly is
listed in `dq-design.toml`, and the tool does not count that id as one of these.

## M: Model

What the design docs are: the tree, the kinds of items, their ids and statuses, and the settings that shape them.

| Prefix | Name | Folder |
|---|---|---|
| `MI-` | Items and ids | `model/items/` |
| `MC-` | Configuration | `model/config/` |

## C: Checks

What is checked about a design tree, the code that cites it, and how findings are allowed to shrink.

| Prefix | Name | Folder |
|---|---|---|
| `CX-` | Cross-file checks | `checks/cross/` |
| `CS-` | Source traceability | `checks/source/` |
| `CR-` | Ratchet | `checks/ratchet/` |

## O: Output

| Prefix | Name | Folder |
|---|---|---|
| `OV-` | Overview | `output/overview/` |

## T: Tool

How it is run, packaged, released and adopted.

| Prefix | Name | Folder |
|---|---|---|
| `TC-` | Command line | `tool/cli/` |
| `TR-` | Packaging and release | `tool/release/` |

```mermaid
flowchart TB
  subgraph T["Tool"]
    TC["Command line"]
    TR["Packaging and release"]
  end
  subgraph O["Output"]
    OV["Overview"]
  end
  subgraph C["Checks"]
    CX["Cross-file checks"]
    CS["Source traceability"]
    CR["Ratchet"]
  end
  subgraph M["Model"]
    MI["Items and ids"]
    MC["Configuration"]
  end
  T --> O
  O --> C
  C --> M
```
