#!/usr/bin/env bash

if [[ -n "$DO_BUILD_ONLY" ]]; then
  # put ccache executables at front of PATH
  if [[ "${RUNNER_OS:-}" == "macOS" ]]; then
    ccache_libexec="$(brew --prefix ccache)/libexec"
    export PATH="$ccache_libexec:$PATH"
  else
    export PATH="/usr/lib/ccache:/usr/local/opt/ccache/libexec:$PATH"
  fi
fi

echo "$PRE_BUILD_STEPS" > "$RUNNER_TEMP/pre-build-steps.bash"
# shellcheck source=/dev/null
source "$RUNNER_TEMP/pre-build-steps.bash"
if [[ -n "$CRON_SCRIPT" ]]; then
  # shellcheck source=/dev/null
  source "$CRON_SCRIPT"
fi

if [[ -n "$DO_RUN_ONLY" ]]; then
  # limit core files to 0 to avoid filling up /dev/shm
  ulimit -c 0
fi
