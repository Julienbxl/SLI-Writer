#!/usr/bin/env python3
"""Resolve the latest *release* of a Flipper firmware update index.

Usage: latest_fw.py <directory.json URL> [hw_target]

Prints GitHub-Actions-style key=value lines:
  version=<firmware version>   e.g. 1.5.1 / unlshd-097
  sdk_url=<SDK zip URL>        pass to `ufbt update --url=...`

Picks versions[0] of the "release" channel, same as `ufbt update --channel=release`,
but pins the exact SDK URL so the build matches the version we name the asset after.
"""
import json
import re
import sys
import urllib.request

index_url = sys.argv[1]
target = sys.argv[2] if len(sys.argv) > 2 else "f7"

# Some index hosts reject Python's default User-Agent with 403.
request = urllib.request.Request(index_url, headers={"User-Agent": "SLI-Writer-CI"})
with urllib.request.urlopen(request, timeout=30) as resp:
    index = json.load(resp)

channel = next(c for c in index["channels"] if c["id"] == "release")
if not channel.get("versions"):
    sys.exit(f"No release versions in {index_url}")
latest = channel["versions"][0]
sdk = next(
    f for f in latest["files"] if f["type"] == "sdk_zip" and f["target"] == target
)

# The version ends up in file names and release asset names; refuse anything odd.
if not re.fullmatch(r"[A-Za-z0-9._-]+", latest["version"]):
    sys.exit(f"Unexpected version string: {latest['version']!r}")

print(f"version={latest['version']}")
print(f"sdk_url={sdk['url']}")
