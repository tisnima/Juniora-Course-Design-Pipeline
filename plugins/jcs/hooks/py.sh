#!/bin/sh
# Run a Python script with whichever interpreter really works here.
# macOS/Linux usually have only python3; Windows (Git Bash) usually only python,
# and its "python3" may be the Microsoft Store stub, so we test that it runs.
# `exec` keeps the script's exit code (2 = block) intact.
if python3 -c "" >/dev/null 2>&1; then
  exec python3 "$@"
fi
exec python "$@"
