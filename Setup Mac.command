#!/bin/bash
# Double-click me. Installs what Reel Studio needs, asks before each program, then tests everything.
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH" PYTHONUTF8=1
echo; echo "  Reel Studio setup"; echo

offer() { # name, brew package, web page
  echo "  $1 is missing."
  if ! command -v brew >/dev/null; then
    echo "  Install it from $3 (or install Homebrew from https://brew.sh), then double-click this file again."
    return
  fi
  read -r -p "  Install $1 now? [Y/n] " answer
  case "$answer" in [nN]*) return ;; esac
  # shellcheck disable=SC2086
  brew install $2
}

python=""
find_python() {
  for p in python3.13 python3.12 python3.11 python3.10 python3; do
    if command -v "$p" >/dev/null && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; then
      python="$p"; return
    fi
  done
}
find_python
[ -n "$python" ] || { offer "Python 3.12" python@3.12 https://www.python.org/downloads/; find_python; }
[ -n "$python" ] || { echo "  Python 3.10 or newer is needed first."; exit 1; }
command -v node >/dev/null || offer Node.js node https://nodejs.org
command -v ffmpeg >/dev/null || offer FFmpeg ffmpeg https://ffmpeg.org/download.html
[ -d "/Applications/Google Chrome.app" ] || offer "Google Chrome" "--cask google-chrome" https://www.google.com/chrome

if "$python" studio.py setup; then
  echo; echo "  Testing every part on this computer. This takes a few minutes."; echo
  "$python" studio.py selftest
  echo; echo "  Finished. The report is selftest-report.txt in this folder."
else
  echo; echo "  Setup stopped. The lines above say what is missing. Fix that and double-click this file again."
fi
