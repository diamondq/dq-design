<!-- covers: TC-I82, TC-I81, TC-I87, OV-I43, CX-I26 -->
# Publishing the design overview from CI

The overview of a project (the HTML pages of `dq-design build`) can be built on every push by a CI job and published
as a static site. This page gives the commands, the workflow that `dq-design` writes for GitHub, and the same steps for
GitLab Pages, Azure DevOps and Jenkins (`TC-D92`, `OV-D52`, `CX-D32`). The tool generates a workflow only for GitHub;
for the other engines you copy the steps below.

## The site mode of `build`

```text
dq-design build --site <dir>
```

writes the HTML pages as one self-contained folder that any static host serves:

- the overview is `<dir>/index.html`; the deferred pages and the folder of the HTML copies of the docs sit beside it,
  and every link between them is relative, so the folder works from any path and from a `file:` open;
- `<dir>/.nojekyll` is written, which GitHub Pages needs and nothing else minds;
- nothing tracked is written: `STATUS.md`, the changes index and the goals index are left as they are, so
  `check --strict` and the site build can run in one job without a dirty checkout;
- a file in `<dir>` that the run did not write is removed, so a renamed doc leaves no page behind. Name a folder that
  holds nothing else, never the repository itself (the command refuses it);
- an id of another project (`healthly-PS-D21`) is plain text in the site, since a CI checkout has no checkout of that
  project to link to (`OV-D53`);
- a shallow clone is refused, because the age and heat columns are read from the git history (`OV-D54`). Fetch the full
  history (`git fetch --unshallow`, or `fetch-depth: 0` on GitHub Actions) or set `[status] git_age = false`.

`--site` cannot be combined with `-o/--output` or with `--markdown`. Without `--site`, `build` is unchanged.

## GitHub: `init --ci github`

```text
dq-design init --ci github [--public] [--force]
```

writes `.github/workflows/design-site.yml` and nothing else (no questions, no project files, and no setting in
`dq-design.toml`). It is the only engine the tool generates. An existing file is kept: the command stops unless
`--force` is given.

On every push and pull request the workflow checks out the full history (`fetch-depth: 0`), installs `dq-design` at the
tag of the running tool (`dq-design @ git+https://github.com/diamondq/dq-design.git@v<X.Y.Z>`), runs
`dq-design check --strict`, runs `dq-design build --site _site` and uploads `_site` as an artifact named `design-site`.
That is the whole workflow of a private repository.

`--public` adds the GitHub Pages deployment: the folder is also uploaded with `actions/upload-pages-artifact`, and a
`deploy` job (permissions `pages: write` and `id-token: write`, environment `github-pages`) runs
`actions/deploy-pages`. It runs on a push to the default branch only, since Pages serves one site per repository, so a
pull request never deploys. The choice is recorded only by what the file contains. Turn Pages on in the repository
settings with the source set to GitHub Actions. The pin is written only for a released tool: from a version that is not
`X.Y.Z` the command refuses, because no tag exists to pin to.

### The tool's own repository: `--from-source`

```text
dq-design init --ci github [--public] --from-source [--force]
```

changes one thing in the file: the install step is `pip install .`, run in the checkout, in place of the tagged git
dependency (`TC-D96`). Everything else stays as above (the full history, `check --strict`, `build --site`, the artifact
and, with `--public`, the Pages job), so each run tests the tool of the commit it checks out, for a push and for a pull
request. The file holds no pin, so an untagged tool is not refused and the Migration Step `ci-workflow` leaves it alone. The command stops when the repository
root has no `pyproject.toml`; it does not detect which project it runs on. Use it only in the `dq-design` repository itself, never in a project that merely uses the tool: that project would try
to install itself. The comment at the top of the file says so.

### An old pin

The pin goes stale with every release, so `dq-design init` refreshes it every time a project migrates to a new release
(`TC-D149`). The Migration Step `ci-workflow` is one of every release, like the refresh of the skill stubs: its check
reads the pin of `.github/workflows/design-site.yml`, a file this tool generated, and when it is older than the running
tool the step regenerates the file as `init --ci github --force` does, keeping the Pages deployment when the file has
one and the `--from-source` form. A file with no pin, and a workflow this tool did not generate, are left alone.

`check` no longer reads `.github/workflows/`. The notice of an old pin that it printed before is gone: a project
that is behind the running release is stopped by the gate until `init` has run the step, so the pin cannot lag a
release. Read a diff after `init` if you edited the generated file.

## GitLab Pages

Add a job named `pages` to `.gitlab-ci.yml`. GitLab publishes the folder `public/`, and the clone must be full:

```yaml
pages:
  image: python:3.12
  variables:
    GIT_DEPTH: "0"
  script:
    - pip install "dq-design @ git+https://github.com/diamondq/dq-design.git@v<X.Y.Z>"
    - dq-design check --strict
    - dq-design build --site public
  artifacts:
    paths:
      - public
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
```

Replace `<X.Y.Z>` with the release you use. To check the design on merge requests as well, add a second job that runs
the first two script lines and publishes nothing.

## Azure DevOps

In `azure-pipelines.yml`, check out the full history, build the site and publish the folder as a pipeline artifact. To
host it, deploy the artifact to Azure Static Web Apps or any web server.

```yaml
trigger:
  - main
pool:
  vmImage: ubuntu-latest
steps:
  - checkout: self
    fetchDepth: 0
  - task: UsePythonVersion@0
    inputs:
      versionSpec: "3.12"
  - script: pip install "dq-design @ git+https://github.com/diamondq/dq-design.git@v<X.Y.Z>"
    displayName: Install dq-design
  - script: dq-design check --strict
    displayName: Check the design
  - script: dq-design build --site $(Build.ArtifactStagingDirectory)/design-site
    displayName: Build the site
  - publish: $(Build.ArtifactStagingDirectory)/design-site
    artifact: design-site
```

`fetchDepth: 0` is what keeps the clone from being shallow, which `build --site` refuses.

## Jenkins

In a `Jenkinsfile`, make the checkout full (the Git plugin's "Advanced clone behaviours" with shallow clone off, which
is the default for a pipeline from SCM unless `depth` is set), then:

```groovy
pipeline {
  agent any
  stages {
    stage('Design') {
      steps {
        sh 'python3 -m venv .venv-design'
        sh '.venv-design/bin/pip install "dq-design @ git+https://github.com/diamondq/dq-design.git@v<X.Y.Z>"'
        sh '.venv-design/bin/dq-design check --strict'
        sh '.venv-design/bin/dq-design build --site design-site'
        archiveArtifacts artifacts: 'design-site/**'
        publishHTML target: [reportDir: 'design-site', reportFiles: 'index.html', reportName: 'Design overview',
                             keepAll: true, allowMissing: false, alwaysLinkToLastBuild: true]
      }
    }
  }
}
```

`publishHTML` needs the HTML Publisher plugin; leave it out to keep only the archived artifact. Jenkins serves the report
under a content security policy that may stop the page's script and style, so a host that serves the folder as it is (the
engines above, or any web server) shows it best.

## The same steps anywhere

Whatever the engine, the job does four things: a clone with the full history, install `dq-design` at a tag, run
`dq-design check --strict`, run `dq-design build --site <folder>`, and publish the folder as the engine's artifact or
static site. Pin a tag, never a branch, so the site does not change when `dq-design` does (`TR-D22`).
