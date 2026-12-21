#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

init_repo() {
  local repo_dir="$1"
  if [ -d "$repo_dir/.git" ]; then
    echo "already initialized: $repo_dir"
    return
  fi

  git -C "$repo_dir" init -q
  git -C "$repo_dir" checkout -b main >/dev/null 2>&1 || true
  git -C "$repo_dir" add Mason.toml
  git -C "$repo_dir" -c user.name="mason-fixture" -c user.email="fixtures@example.com" commit -q -m "init fixture"
  echo "initialized: $repo_dir"
}

init_repo "$SCRIPT_DIR/recursive-git/repos/rgLeafSys"
init_repo "$SCRIPT_DIR/recursive-git/repos/rgMid"
init_repo "$SCRIPT_DIR/mixed-recursive/repos/mxGitLeaf"
init_repo "$SCRIPT_DIR/mixed-recursive/repos/mxGitMid"

echo "git fixtures are ready"
