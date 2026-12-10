# Minimal example docs

This file names the layers and subsystems that the whole tool is built on: the status overview, the id prefixes and the checks all read it. The first layer is the lowest, and a layer builds on the ones before it. A subsystem's prefix is its layer's letter plus one or two letters, and its folder holds `design.md`. The grammar is in `dq-design skill --reference readme-format.md`.

## K: Kinds

The lowest layer: the kinds of thing the example describes.

| Prefix | Name | Folder |
|---|---|---|
| `KX-` | Kinds example | `kinds/example/` |

## P: Platform

Builds on the kinds: the parts that use them.

| Prefix | Name | Folder |
|---|---|---|
| `PX-` | Example | `platform/example/` |

```mermaid
flowchart TB
  subgraph P["Platform"]
    PX["Example"]
  end
  subgraph K["Kinds"]
    KX["Kinds example"]
  end
  P --> K
```
