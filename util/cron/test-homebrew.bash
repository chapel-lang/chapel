#!/usr/bin/env bash

# This script is to test the current homebrew formula on the local repository.
# This script will clone the home-brew repository under test and copies the chapel formula in chapel-lang repo under
# util/packaging/home-brew
# replace the url and sha in the chapel formula with the url pointing to the tarball created and sha of the tarball.
# run home-brew scripts to install chapel.

set -exo pipefail

UTIL_CRON_DIR=$(cd $(dirname ${BASH_SOURCE[0]}) ; pwd)

# common-tarball sets CHPL_HOME
source $UTIL_CRON_DIR/common-tarball.bash

phase="creating the Chapel release tarball"
function homebrew_exit_hook()
{
  local rc=$?
  if [[ $rc -ne 0 && -n "${FAILURE_EMAIL_ADDENDUM:-}" ]]; then
    echo "Failed while $phase." > "$FAILURE_EMAIL_ADDENDUM"
  fi
  exit_hook
}
trap homebrew_exit_hook EXIT

# Tell gen_release to use existing repo instead of creating a new one with
# git-archive.
export CHPL_GEN_RELEASE_NO_CLONE=true
# skip docs build for a faster tarball
export CHPL_GEN_RELEASE_SKIP_DOCS=true

export CHPL_LLVM=none
# $UTIL_CRON_DIR/common.bash sets this to none, but Homebrew builds with native
export CHPL_TARGET_CPU=native

log_info "Moving to ${CHPL_HOME}"
cd $CHPL_HOME

# This will copy the chapel formula in chapel-lang repo under util/packaging/home-brew
# replace the url and sha in the chapel formula with the url pointing to the tarball created and sha of the tarball.
# run home-brew scripts to install chapel.

# Create a tarball from current repo.
# The tarball is left in root of repo in tar/ directory.
short_version=$(get_short_version)
gen_release $short_version

cd ${CHPL_HOME}/util/packaging/homebrew

# Get the tarball from the root tar/ directory and replace the url in chapel.rb with the tarball location
location="${CHPL_HOME}/tar/chapel-${short_version}.tar.gz"
# Bail early if the tarball doesn't exist
if [[ ! -f $location ]]; then
  log_error "FATAL: Did not find tarball at ${location}"
  exit 1
fi

log_info $location

# Replace the url and sha256 in chapel.rb with the location of the tarball and sha256 of the tarball generated.
sha=($(shasum -a 256 $location))
sha256=${sha[0]}
log_info $sha256

# write url and sha256 to chapel.rb for testing
sed_command="sed -i.bak -e "
$sed_command "s#url.*#url \"file\:///$location\"#" chapel.rb
$sed_command "1s/sha256.*/sha256 \"$sha256\"/;t" -e "1,/sha256.*/s//sha256 \"$sha256\"/" chapel.rb
# drop any revision
$sed_command "/^[[:space:]]*revision [[:digit:]][[:digit:]]*[[:space:]]*$/d" chapel.rb

phase="setting up Homebrew on the runner (likely a runner or Homebrew issue, not a Chapel or formula bug)"
${CHPL_HOME}/util/packaging/docker/test/brew_get_bogus_bottles.bash |
  ${CHPL_HOME}/util/packaging/docker/test/brew_replace_bottles.bash chapel.rb

log_info "Chapel formula to be tested:"
cat chapel.rb

# Test if homebrew install using the chapel formula works.

# Update Homebrew itself
RETRIES=10
until brew update; do
  if [ $RETRIES -le 0 ]; then
    log_error "Failed to update Homebrew after multiple attempts."
    exit 1
  fi
  log_info "Retrying brew update... Attempts left: $RETRIES"
  RETRIES=$((RETRIES - 1))
  sleep 5
done

# update homebrew packages
# we retry to install in case of either network issues or the error
# "Error: File exists", this happens somewhat frequently and just
# rerunning the command seems to fix it.
RETRIES=10
until brew upgrade --force --overwrite; do
  if [ $RETRIES -le 0 ]; then
    log_error "Failed to update Homebrew after multiple attempts."
    exit 1
  fi
  log_info "Retrying brew update... Attempts left: $RETRIES"
  RETRIES=$((RETRIES - 1))
  sleep 5
done

# uninstall the old chapel so we can do a clean install
HOMEBREW_NO_AUTO_UPDATE=1 brew uninstall --force chapel

# Remove the cached chapel tar file before running brew install --build-from-source chapel.rb
rm -f $HOME/Library/Caches/Homebrew/downloads/*--chapel-${short_version}.tar.gz

core_tap=$(brew --repository homebrew/core)
RETRIES=5
until [[ -d "$core_tap/Formula/c" ]]; do
  if [ $RETRIES -le 0 ]; then
    log_error "Failed to tap homebrew/core after multiple attempts."
    exit 1
  fi
  HOMEBREW_NO_AUTO_UPDATE=1 brew tap --force homebrew/core || sleep 10
  RETRIES=$((RETRIES - 1))
done

# install chapel.rb to the core tap
cp ./chapel.rb "$core_tap/Formula/c/chapel.rb"
# install chapel
# per the docs, HOMEBREW_NO_INSTALL_FROM_API must be set
# https://docs.brew.sh/FAQ#can-i-edit-formulae-myself
phase="building Chapel from the formula"
HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_FROM_API=1 \
  brew install -v --build-from-source --overwrite chapel \
    | awk 'tolower($0)~/failed steps? ignored/{r=1} 1; END{exit(r)}'

# run the formula's `test do` block
phase="running the Chapel formula tests"
HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_FROM_API=1 \
  brew test --verbose chapel

phase="running the Homebrew-installed chpl"
chpl --version

# Run pidigits and see if it works
cd ${CHPL_HOME}/examples/benchmarks/shootout
chpl pidigits.chpl
./pidigits

export CHPL_NIGHTLY_TEST_CONFIG_NAME="homebrew"
