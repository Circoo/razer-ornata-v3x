#!/bin/sh
set -e

cd "$(dirname "$0")"

echo "[1/3] Fetching and syncing master, dev, and tags from GitHub..."
git fetch --all --tags --prune --force
git checkout master
git reset --hard origin/master
git checkout dev
git reset --hard origin/dev
git checkout master

echo "[2/3] Stopping running ornata-helper if active..."
if pgrep -x ornata-helper >/dev/null 2>&1; then
    sudo pkill -x ornata-helper || true
fi

echo "[3/3] Rebuilding ornata-helper..."
make ornata-helper

echo "Update complete! Run 'sudo ./ornata-helper &' and 'python3 ornata-gui.py' to start."