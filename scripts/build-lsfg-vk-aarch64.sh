#!/bin/bash
# Builds an unmodified lsfg-vk release for aarch64 in the layout of the
# upstream x86 archive, minus the 32-bit layer.
# lsfg-vk is CC BY-NC-ND 4.0; its author allows these aarch64 builds only
# without source modifications, so this must never apply patches.
# Usage: build-lsfg-vk-aarch64.sh <version> <commit> <output-dir>
# Expects Ubuntu 22.04 with the packages from upstream's dist/podman/Containerfile.
set -euo pipefail

version="$1"
commit="$2"
output_dir="$(mkdir -p "$3" && cd "$3" && pwd)"
# A fixed path, because ThinLTO derives symbol names from it.
work_dir=/tmp/lsfg-vk-build
rm -rf "$work_dir"
mkdir -p "$work_dir"
trap 'rm -rf "$work_dir"' EXIT

# A full clone, because upstream derives the version string from git describe.
git clone --quiet https://git.lsfg-vk.dev/lsfg-vk.git "$work_dir/src"
git -C "$work_dir/src" -c advice.detachedHead=false checkout --quiet "refs/tags/$version"
# The tag lives on upstream's own server and could move.
actual="$(git -C "$work_dir/src" rev-parse HEAD)"
if [ "$actual" != "$commit" ]; then
    echo "Tag $version is $actual, expected $commit" >&2
    exit 1
fi
# rcc embeds resource timestamps, which a fresh clone sets to now.
SOURCE_DATE_EPOCH="$(git -C "$work_dir/src" log -1 --format=%ct)"
export SOURCE_DATE_EPOCH QT_RCC_SOURCE_DATE_OVERRIDE="$SOURCE_DATE_EPOCH"

cmake -B "$work_dir/build" -S "$work_dir/src" -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON \
    -DCMAKE_CXX_COMPILER=clang++ \
    -DLSFGVK_LAYER_LIBRARY_PATH=../../../lib/liblsfg-vk-layer.so \
    -DLSFGVK_BUILD_LAYER=ON \
    -DLSFGVK_BUILD_UI=ON \
    -DLSFGVK_BUILD_CLI=ON \
    -DLSFGVK_INSTALL_LIBRARIES=OFF
cmake --build "$work_dir/build"
cmake --install "$work_dir/build" --prefix "$work_dir/install"

archive="$output_dir/lsfg-vk-$version-aarch64.tar.xz"
tar --sort=name --owner=0 --group=0 --numeric-owner \
    --mtime="@$SOURCE_DATE_EPOCH" \
    -cJf "$archive" -C "$work_dir/install" .
cp "$work_dir/src/LICENSE.txt" "$output_dir/lsfg-vk-$version-LICENSE.txt"
sha256sum "$archive"
