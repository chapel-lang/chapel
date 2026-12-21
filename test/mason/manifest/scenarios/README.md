# readManifest Scenario Fixtures

These manifests are designed for manual and incremental testing with:

- `test/mason/manifest/readManifest.chpl`

The goal is breadth, not immediate pass/fail stability. Some scenarios are intentionally likely to fail until dependency-resolution behavior is complete.

## Direct scenarios

1. Simple package
- Manifest: `scenarios/simple/Mason.toml`
- Run:
  - `./readManifest --tomlPath=scenarios/simple/Mason.toml`

2. Direct system dependency
- Manifest: `scenarios/system/Mason.toml`
- Run:
  - `./readManifest --tomlPath=scenarios/system/Mason.toml --printLock=true`

3. Direct registry dependency
- Manifest: `scenarios/registry/Mason.toml`
- Depends on `rrTop = "1.0.0"`
- For local-only testing, point Mason at the fixture registry:
  - `export MASON_REGISTRY=local|$PWD/scenarios/recursive-registry/local-registry`
  - `./readManifest --tomlPath=scenarios/registry/Mason.toml --printLock=true`

4. Direct git dependency
- Manifest: `scenarios/git/Mason.toml`
- Uses local path-like git URL entry as fixture data.
- Run:
  - `./readManifest --tomlPath=scenarios/git/Mason.toml --printLock=true`

## Recursive scenarios

5. Registry-only chain with system leaf
- Root manifest: `scenarios/recursive-registry/root/Mason.toml`
- Chain: `root -> rrTop -> rrMid -> rrLeafSys -> [system openssl]`
- Local registry root: `scenarios/recursive-registry/local-registry`
- Run:
  - `export MASON_REGISTRY=local|$PWD/scenarios/recursive-registry/local-registry`
  - `./readManifest --tomlPath=scenarios/recursive-registry/root/Mason.toml --printLock=true --manifestFromLock=true`

6. Git-only chain with system leaf
- Root manifest: `scenarios/recursive-git/root/Mason.toml`
- Chain: `root -> rgMid (git) -> rgLeafSys (git) -> [system libcurl]`
- Run:
  - `./readManifest --tomlPath=scenarios/recursive-git/root/Mason.toml --printLock=true`

7. Mixed registry + git recursive graph
- Root manifest: `scenarios/mixed-recursive/root/Mason.toml`
- Graph:
  - `mxRegMid -> mxRegLeaf -> [system sqlite3]` (registry side)
  - `mxGitMid -> mxGitLeaf -> rrTop` (git side feeding registry dep)
- Local registry root: `scenarios/mixed-recursive/local-registry`
- Run:
  - `export MASON_REGISTRY=local|$PWD/scenarios/mixed-recursive/local-registry`
  - `./readManifest --tomlPath=scenarios/mixed-recursive/root/Mason.toml --printLock=true --manifestFromLock=true`

## Metadata and prerequisite inference scenarios

8. Explicit tests and examples in manifest
- Manifest: `scenarios/explicit-metadata/Mason.toml`
- Tests listed explicitly in `brick.tests`; examples listed in `[examples]` with options per example.
- Source tree: `src/`, `test/`, `test/suite/`, `example/`, `example/nested/`
- Run:
  - `./readManifest --tomlPath=scenarios/explicit-metadata/Mason.toml`
  - `./readManifest --tomlPath=scenarios/explicit-metadata/Mason.toml --printLock=true`

9. Inferred tests and examples from source tree
- Manifest: `scenarios/inferred-metadata/Mason.toml` (no `tests` or `[examples]` keys)
- `readManifest` should discover `test/**/*.chpl` and `example/**/*.chpl` automatically.
- Source tree: `src/`, `test/`, `test/subsuite/`, `example/`, `example/demo/`
- Run:
  - `./readManifest --tomlPath=scenarios/inferred-metadata/Mason.toml`

10. Inferred prerequisites from source tree
- Manifest: `scenarios/inferred-prereqs/Mason.toml`
- Has `prereqs/some-c-lib/Makefile` — prerequisite is inferred automatically.
- Also has `test/` and `example/` dirs that will be inferred.
- Run:
  - `./readManifest --tomlPath=scenarios/inferred-prereqs/Mason.toml --printLock=true`

The following existing scenarios also carry prerequisite trees so `MasonPackage.prerequisites` is exercised across dependency types:

| Scenario | Prereq location |
|----------|----------------|
| `system/` | `scenarios/system/prereqs/syslib/Makefile` |
| `git/` | `scenarios/git/prereqs/gitlib/Makefile` |
| `recursive-registry/root/` | `scenarios/recursive-registry/root/prereqs/rootlib/Makefile` |
| `recursive-git/repos/rgLeafSys/` | `scenarios/recursive-git/repos/rgLeafSys/prereqs/leafsys/Makefile` |
| `mixed-recursive/repos/mxGitLeaf/` | `scenarios/mixed-recursive/repos/mxGitLeaf/prereqs/mxleaf/Makefile` |

## Notes

- Some git scenarios may require real git repos at the referenced paths if lock generation resolves/clones dependencies strictly.
- To make git scenarios local and reproducible, run:
  - `./scenarios/setup_git_fixtures.sh`
- If you want these wired into nightly test execution, add entries to `readManifest.execopts` selectively after confirming expected output behavior.
