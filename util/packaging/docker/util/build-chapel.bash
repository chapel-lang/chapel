#!/usr/bin/env bash
#
# Build Chapel and all of the required runtimes for the Docker environment
#
# Environment variables for the Docker build
#  MAKE_THREADS - Number of threads to use for building
#

set -exuo pipefail

# build Chapel for both C and LLVM backends
CHPL_TARGET_COMPILER=llvm make -j$MAKE_THREADS
CHPL_TARGET_COMPILER=gnu make -j$MAKE_THREADS
# build lib-pic runtimes
CHPL_TARGET_COMPILER=llvm CHPL_LIB_PIC=pic make -j$MAKE_THREADS -C $CHPL_HOME
CHPL_TARGET_COMPILER=gnu CHPL_LIB_PIC=pic make -j$MAKE_THREADS -C $CHPL_HOME
