# mainvec/.github

Organization defaults and reusable GitHub Actions workflows for every `mainvec` repository.

- `CONTRIBUTING.md`, `SECURITY.md`, `PULL_REQUEST_TEMPLATE.md`, and `ISSUE_TEMPLATE/` apply automatically to any repository that does not define its own copy. This repository must stay **public** for organization defaults to apply.
- `.github/workflows/` holds parameterized reusable checks pinned by floating major tag (`@v1`).

## Reusable Workflows (`@v1`)

| Workflow | Purpose | Default Runner |
| :--- | :--- | :--- |
| `pr-title.yml@v1` | Enforces Conventional Commit PR titles, issue refs (`#NNN`), `Closes #NNN` warning, no AI attribution in the description or commits, and optional non-release `CHANGELOG.md` edit guard | `["ubuntu-latest"]` |
| `plan-lint.yml@v1` | Validates `plans/NNN-slug.md` naming and issue headers (skips `README.md` & `TEMPLATE.md`) | `["ubuntu-latest"]` |
| `go-ci.yml@v1` | Multi-module Go CI: `gofmt`, `min_go_version` floor check, `go build`, `go vet`, `go test -short`, optional `-race`, and automatic `golangci-lint` when `.golangci.yml` exists | `["ubuntu-latest"]` |
| `node-ui-ci.yml@v1` | Node/Vue/Vite/Tailwind CI: `npm ci`, type-check, unit tests, build, and optional Playwright E2E | `["ubuntu-latest"]` |
| `license-and-vuln-check.yml@v1` | Fail-closed OSS license allowlist (`MIT`, `MIT-0`, `Apache-2.0`, `BSD-*`, `ISC`, `Zlib`, `0BSD`, `Unlicense`, `CC0-1.0`, `BlueOak-1.0.0`, `OFL-1.1`, unmodified `MPL-2.0`) + `govulncheck` / `npm audit` + `actions/dependency-review-action` (public repos only) | `["ubuntu-latest"]` |

## Example Callers

### Public Repositories (always use default `ubuntu-latest`)

```yaml
# .github/workflows/workflow.yml
name: Workflow
on:
  pull_request:
    types: [opened, edited, synchronize, reopened]
permissions:
  contents: read
  pull-requests: read
jobs:
  pr-title:
    uses: mainvec/.github/.github/workflows/pr-title.yml@v1
    with:
      disallow_changelog_in_feature_prs: true
  plans:
    uses: mainvec/.github/.github/workflows/plan-lint.yml@v1
```

```yaml
# .github/workflows/ci.yml
name: CI
on:
  push:
    branches: [main]
  pull_request:
permissions:
  contents: read
  pull-requests: read
jobs:
  go:
    uses: mainvec/.github/.github/workflows/go-ci.yml@v1
    with:
      min_go_version: '1.25' # public Go libraries support latest 3 releases
  license-and-vuln:
    uses: mainvec/.github/.github/workflows/license-and-vuln-check.yml@v1
```

### Private Repositories (self-hosted runners)

```yaml
# .github/workflows/workflow.yml
name: Workflow
on:
  pull_request:
    types: [opened, edited, synchronize, reopened]
permissions:
  contents: read
  pull-requests: read
jobs:
  pr-title:
    uses: mainvec/.github/.github/workflows/pr-title.yml@v1
    with:
      runs_on: '["self-hosted", "linux", "x64"]'
      disallow_changelog_in_feature_prs: true
  plans:
    uses: mainvec/.github/.github/workflows/plan-lint.yml@v1
    with:
      runs_on: '["self-hosted", "linux", "x64"]'
```

## Agent Workflow

The public agent-facing rules and coding guidelines live in [mainvec/agents](https://github.com/mainvec/agents); each repository's `AGENTS.md` links to it. Keep `mainvec/.github` and `mainvec/agents` aligned when workflow rules change.
