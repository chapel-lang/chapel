#!/usr/bin/env bash
#
# Usage: exec-in-controller.bash <container> <script>
#
# Run a GitHub Actions step script inside the Slurm controller container.
# Used as a custom `shell:`. Forwards CI-related environment variables by
# name pattern

set -euo pipefail

container=$1
shift

env_args=()
while IFS= read -r name; do
  env_args+=(--env "$name")
done < <(compgen -e | grep -E '^(CI_|CHPL_|GITHUB_|NIGHTLY_|COMM$|RUNNER_TEMP$)')

exec docker exec --user chpl-tester --workdir "$GITHUB_WORKSPACE" \
  --env HOME=/home/chpl-tester "${env_args[@]}" \
  "$container" bash -exuo pipefail "$@"
