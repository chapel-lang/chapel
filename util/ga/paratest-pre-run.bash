#!/usr/bin/env bash

if [[ -n "${DO_BUILD_ONLY:-}" ]]; then
  # put ccache executables at front of PATH
  if [[ "${RUNNER_OS:-}" == "macOS" ]]; then
    ccache_libexec="$(brew --prefix ccache)/libexec"
    export PATH="$ccache_libexec:$PATH"
  else
    export PATH="/usr/lib/ccache:/usr/local/opt/ccache/libexec:$PATH"
  fi
fi

if [[ -n "${DO_PARATEST_RUNNER_CHECKS:-}" ]]; then
  mkdir -p "$PARATEST_RESULTS_DIR"
  echo "$SHARD_URL" > "$PARATEST_RESULTS_DIR/job.txt"

  report_warning() {
    echo "::warning::$1"
    echo "$1" >> "$PARATEST_RESULTS_DIR/warnings.txt"
  }

  if [[ "$USE_CONTAINER" != "true" ]]; then
    if [[ "${ImageOS:-}" != "$BUILD_IMAGE_OS" ||
          "${ImageVersion:-}" != "$BUILD_IMAGE_VERSION" ]]; then
      report_warning "Runner image differs from build: built with ${BUILD_IMAGE_OS:-unknown} ${BUILD_IMAGE_VERSION:-unknown}, running with ${ImageOS:-unknown} ${ImageVersion:-unknown}"
    elif [[ -z "$BUILD_IMAGE_OS" || -z "$BUILD_IMAGE_VERSION" ]]; then
      echo "::notice::Runner image metadata is unavailable; image versions cannot be compared"
    fi
  fi
fi

echo "$PRE_BUILD_STEPS" > "$RUNNER_TEMP/pre-steps.bash"
# shellcheck source=/dev/null
source "$RUNNER_TEMP/pre-steps.bash"
if [[ -n "$CRON_SCRIPT" ]]; then
  # shellcheck source=/dev/null
  source "$CRON_SCRIPT"
fi

if [[ -n "${DO_PARATEST_RUNNER_CHECKS:-}" ]]; then
  if [[ "$USE_CONTAINER" != "true" && -n "$BUILD_BREW_LLVM" ]]; then
    brew_llvm=""
    if command -v brew > /dev/null; then
      brew_llvm=$(brew list --formula --versions | awk '$1 == "llvm"')
    fi
    if [[ "$brew_llvm" != "$BUILD_BREW_LLVM" ]]; then
      report_warning "Homebrew LLVM differs from the build job: built with ${BUILD_BREW_LLVM}, running with ${brew_llvm:-no Homebrew llvm}"
    fi
  fi
fi

if [[ -n "${DO_RUN_ONLY:-}" ]]; then
  # limit core files to 0 to avoid filling up /dev/shm
  ulimit -c 0
fi
