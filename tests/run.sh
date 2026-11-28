#!/usr/bin/env bash
# Build the zip, install it into a throwaway Blender profile and run tests/check.py.
# The flatpak can't read /tmp, so the profile lives in ~/dl-pipeline/local/ (ignored).
set -euo pipefail
cd "$(dirname "$0")/.."
bash build.sh --zip
version=$(sed -n 's/^version *= *"\(.*\)"/\1/p' blender_manifest.toml)
T=~/dl-pipeline/local/acam-test
rm -rf "$T" && mkdir -p "$T"
E=(--env=BLENDER_USER_CONFIG="$T/config" --env=BLENDER_USER_EXTENSIONS="$T/ext" --env=BLENDER_USER_SCRIPTS="$T/scripts")
bl() { flatpak run "${E[@]}" --command=blender org.blender.Blender -b "$@"; }
bl --factory-startup --command extension install-file -r user_default --enable "$PWD/dist/Active-Camera-Settings-$version.zip"
bl --python "$PWD/tests/check.py" -- "$T/work" 2>&1 | grep -E "^(PASS|FAIL|RESULT)|Error|Traceback"
