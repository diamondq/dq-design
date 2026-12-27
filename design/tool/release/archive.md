## TR-D1

- **TR-D1** *(superseded; by TR-D13)* **Standard library only.** Standard library only; the package has no runtime dependency. Test helpers
  (pytest, pytest-xdist) are an optional extra.

## TR-D7

- **TR-D7** *(superseded; by TR-D19)* **Pre-commit framework supported.** Support the pre-commit framework as the way projects run the check. `.pre-commit-hooks.yaml`
  stays in the repository, untested. healthly keeps its own git hook and editable install, which the framework would
  not use. If taken up: first give `check` the baseline-growth notice that healthly's hook prints, then try it with
  `pre-commit try-repo` on a throwaway healthly branch.
