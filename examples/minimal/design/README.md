# Minimal example docs

## K: Kinds

| Prefix | Name | Folder |
|---|---|---|
| `KX-` | Kinds example | `kinds/example/` |

## P: Platform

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
