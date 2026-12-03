#!/usr/bin/env bash

# Some tests assume git has been properly configured, so configure it here for the test runner.
git config --global user.email "41898282+github-actions[bot]@users.noreply.github.com"
git config --global user.name "github-actions[bot]"
if [[ -f /home/chpl-tester/.lldbinit ]]; then
  cat /home/chpl-tester/.lldbinit >> "$HOME/.lldbinit"
fi
