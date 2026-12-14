#!/usr/bin/env bash
#
# Cleanup steps after building Chapel, ensures we don't keep
# unnecessary files in the Docker environment
#
# Environment variables for the Docker build
#  MAKE_THREADS - Number of threads to use for building
#

set -exuo pipefail

make -j$MAKE_THREADS cleanall
