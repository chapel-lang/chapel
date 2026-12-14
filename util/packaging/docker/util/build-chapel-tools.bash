#!/usr/bin/env bash
#
# Build all the extra Chapel components for the Docker environment, like the
# Chapel tools
#
# Environment variables for the Docker build
#  MAKE_THREADS - Number of threads to use for building
#

set -exuo pipefail

make -j$MAKE_THREADS chpldoc test-venv mason
make -j$MAKE_THREADS chapel-py-venv chplcheck chpl-language-server
make -j$MAKE_THREADS c2chapel
