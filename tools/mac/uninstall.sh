#!/bin/bash
launchctl bootout gui/$(id -u) "$HOME/Library/LaunchAgents/uk.horsebox.fuel.plist" 2>/dev/null; rm -f "$HOME/Library/LaunchAgents/uk.horsebox.fuel.plist"
for a in client_id client_secret github_token; do security delete-generic-password -s horsebox-fuel -a $a >/dev/null 2>&1; done
rm -rf "$HOME/Library/Application Support/HorseboxFuel"; echo "Horsebox fuel prices removed from this Mac."
