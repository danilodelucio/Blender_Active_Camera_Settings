#!/usr/bin/env bash
# Validate + build the extension zip with Blender's own builder (flatpak), then
# install it into the real Blender profile.
#   bash build.sh            validate + build + install
#   bash build.sh --zip      validate + build only
# Output: dist/Blender_Active_Camera_Settings-<version>.zip (version read from blender_manifest.toml).
# That zip is the file to upload to extensions.blender.org and to attach to the
# GitHub release. Older versions stay in dist/ (git-ignored) as an archive.
set -euo pipefail
cd "$(dirname "$0")"
blender() { flatpak run --command=blender org.blender.Blender -b --factory-startup "$@"; }

version=$(sed -n 's/^version *= *"\(.*\)"/\1/p' blender_manifest.toml)
[[ -n $version ]] || { echo "build.sh: no version in blender_manifest.toml" >&2; exit 1; }
zip="dist/Blender_Active_Camera_Settings-$version.zip"

blender --command extension validate "$PWD"
mkdir -p dist && rm -f "$zip"
blender --command extension build --source-dir "$PWD" --output-filepath "$PWD/$zip"
blender --command extension validate "$PWD/$zip"
echo "built $zip"
[[ ${1:-} == --zip ]] && exit 0
# Install with the user's OWN preferences loaded (no --factory-startup): enabling
# saves the preferences, and from a factory startup that would overwrite them.
flatpak run --command=blender org.blender.Blender -b --command extension install-file -r user_default "$PWD/$zip" --enable
