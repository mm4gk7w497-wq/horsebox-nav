#!/bin/bash
# Horsebox Nav fuel prices - Mac installer. Run:  bash <(curl -fsSL https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools/mac/install.sh)
set -e
DIR="$HOME/Library/Application Support/HorseboxFuel"; RAW="https://raw.githubusercontent.com/mm4gk7w497-wq/horsebox-nav/main/tools"
PLIST="$HOME/Library/LaunchAgents/uk.horsebox.fuel.plist"; LOG="$HOME/Library/Logs/horsebox-fuel.log"
echo "== Horsebox Nav fuel prices =="
if ! /usr/bin/python3 -c 'print()' >/dev/null 2>&1; then echo "Python isn't installed yet. A box will ask to install Command Line Tools: click Install, wait for it to finish, then run this again."; xcode-select --install 2>/dev/null || true; exit 1; fi
mkdir -p "$DIR" "$HOME/Library/LaunchAgents"
curl -fsSL "$RAW/fuel_sync.py" -o "$DIR/fuel_sync.py"; curl -fsSL "$RAW/mac/fuel_mac.py" -o "$DIR/fuel_mac.py"
ask(){ local v; while [ -z "$v" ]; do read -r -s -p "$1: " v </dev/tty; echo >&2; done; printf "%s" "$v"; }
if [ "$1" != "--keep-keys" ]; then
  echo "Paste each value and press Enter (nothing shows while you paste - that's normal)."
  CID=$(ask "Fuel Finder Client ID"); SEC=$(ask "Fuel Finder Client Secret"); TOK=$(ask "GitHub token")
  for a in client_id client_secret github_token; do security delete-generic-password -s horsebox-fuel -a $a >/dev/null 2>&1 || true; done
  security add-generic-password -s horsebox-fuel -a client_id -w "$CID" -T /usr/bin/security
  security add-generic-password -s horsebox-fuel -a client_secret -w "$SEC" -T /usr/bin/security
  security add-generic-password -s horsebox-fuel -a github_token -w "$TOK" -T /usr/bin/security
  unset CID SEC TOK; echo "Saved in your Keychain."
fi
cat > "$PLIST" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>uk.horsebox.fuel</string>
<key>ProgramArguments</key><array><string>/usr/bin/python3</string><string>$DIR/fuel_mac.py</string></array>
<key>StartInterval</key><integer>7200</integer>
<key>RunAtLoad</key><true/>
<key>StandardOutPath</key><string>$LOG</string><key>StandardErrorPath</key><string>$LOG</string>
</dict></plist>
P
launchctl bootout gui/$(id -u) "$PLIST" >/dev/null 2>&1 || true
echo "Running a first download now (about 1-2 minutes)..."
if /usr/bin/python3 "$DIR/fuel_mac.py"; then echo "SUCCESS - prices are published."; else echo "It didn't work - tell Claude, it can read the status."; fi
launchctl bootstrap gui/$(id -u) "$PLIST"
echo "Set to run every 2 hours while this Mac is on. Log: $LOG"
