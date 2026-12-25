#!/bin/sh
# Build Athlete OS watch face.
# With fr265 device files installed (SDK Manager, Garmin login):
#   ./build.sh fr265
# Without them, generic compile check only:
#   ./build.sh
set -e
cd "$(dirname "$0")"
SDK_BIN=$(ls -d "$HOME"/.Garmin/ConnectIQ/Sdks/connectiq-sdk-*/bin 2>/dev/null | sort | tail -1)
if [ -z "$SDK_BIN" ]; then
  SDK_BIN=$(ls -d "$HOME"/workspace/.ciq-tools/home/.Garmin/ConnectIQ/Sdks/connectiq-sdk-*/bin 2>/dev/null | sort | tail -1)
  export HOME="$HOME/workspace/.ciq-tools/home"
  export PATH="/home/hatch/workspace/.ciq-tools/jre/bin:$PATH"
fi
mkdir -p bin
if [ "$1" = "fr265" ]; then
  JAVA_TOOL_OPTIONS=-Duser.home="$HOME/workspace/.ciq-tools/home" "$SDK_BIN/monkeyc" -f monkey.jungle -d fr265 -o bin/AthleteOS-fr265.prg -y developer_key.der -w -r
  echo "Built bin/AthleteOS-fr265.prg"
else
  "$SDK_BIN/monkeyc" -f monkey.jungle -o bin/AthleteOS.prg -y developer_key.der -w -l 2 -r
  echo "Built generic bin/AthleteOS.prg (not fr265-targeted, see README)"
fi
