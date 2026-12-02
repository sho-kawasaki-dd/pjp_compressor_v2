#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 5 ]]; then
    echo "Usage: bash build_ffmpeg_x264_av1.sh <ffmpeg-source> <x264-source> <svt-av1-source.tar.gz> <dav1d-source.tar.gz> <new-output-directory>" >&2
    exit 2
fi

for tool in cygpath gcc make nasm pkg-config ar ranlib windres tar sha256sum diff cmp grep tee cmake meson ninja; do
    command -v "$tool" >/dev/null || { echo "Missing build tool: $tool" >&2; exit 1; }
done

ffmpeg_source=$(cygpath -au "$1")
x264_source=$(cygpath -au "$2")
svt_archive=$(cygpath -au "$3")
dav1d_archive=$(cygpath -au "$4")
output=$(cygpath -au "$5")
jobs=${JOBS:-4}
script=$(cygpath -au "${BASH_SOURCE[0]}")

svt_sha256=4bb19aa82d6dfc7f53e074a7e86e25175c59dce1b4286f4780ec9b6483f45774
dav1d_sha256=37b82f7402cc5235acdc03977e558bd51647b558eec55d795a226783893c7952

for source in "$ffmpeg_source" "$x264_source"; do
    [[ -f "$source/configure" && -f "$source/Makefile" ]] || {
        echo "Incomplete source directory: $source" >&2
        exit 1
    }
done
[[ -f "$svt_archive" ]] || { echo "Missing SVT-AV1 source archive: $svt_archive" >&2; exit 1; }
[[ -f "$dav1d_archive" ]] || { echo "Missing dav1d source archive: $dav1d_archive" >&2; exit 1; }
echo "$svt_sha256  $svt_archive" | sha256sum --check --status || {
    echo "SVT-AV1 source archive SHA256 mismatch" >&2
    exit 1
}
echo "$dav1d_sha256  $dav1d_archive" | sha256sum --check --status || {
    echo "dav1d source archive SHA256 mismatch" >&2
    exit 1
}

if [[ -e "$output" ]]; then
    [[ "${RESUME:-0}" == 1 ]] || {
        echo "Output directory already exists; set RESUME=1 to continue this build: $output" >&2
        exit 1
    }
    diff -qr "$ffmpeg_source" "$output/sources/ffmpeg"
    diff -qr "$x264_source" "$output/sources/x264"
    cmp "$svt_archive" "$output/audit/svt-av1-source.tar.gz"
    cmp "$dav1d_archive" "$output/audit/dav1d-source.tar.gz"
else
    mkdir -p "$output"/{sources,work/x264,work/svt-av1,work/dav1d,work/ffmpeg,package,audit}
    cp -a "$ffmpeg_source" "$output/sources/ffmpeg"
    cp -a "$x264_source" "$output/sources/x264"
    cp "$svt_archive" "$output/audit/svt-av1-source.tar.gz"
    cp "$dav1d_archive" "$output/audit/dav1d-source.tar.gz"
    tar -czf "$output/audit/ffmpeg-source.tar.gz" -C "$output/sources" ffmpeg
    tar -czf "$output/audit/x264-source.tar.gz" -C "$output/sources" x264
    tar -xzf "$output/audit/svt-av1-source.tar.gz" -C "$output/sources"
    tar -xzf "$output/audit/dav1d-source.tar.gz" -C "$output/sources"
    mv "$output/sources/SVT-AV1-4.0.0" "$output/sources/svt-av1"
    mv "$output/sources/dav1d-1.5.3" "$output/sources/dav1d"
fi

cp "$script" "$output/audit/build_ffmpeg_x264_av1.sh"
prefix=$(cygpath -am "$output/package")
export PKG_CONFIG_PATH="$output/package/lib/pkgconfig"

{
    printf 'PATH=%s\nJOBS=%s\n' "$PATH" "$jobs"
    gcc --version
    make --version
    nasm --version
    pkg-config --version
    cmake --version
    meson --version
    ninja --version
    gcc -dumpmachine
} > "$output/audit/toolchain.txt"

cd "$output/work/x264"
x264_options=(
    "--prefix=$prefix" --enable-static --disable-cli --disable-opencl
    --disable-lavf --disable-ffms --disable-gpac
)
printf '%q ' "${x264_options[@]}" > "$output/audit/x264-configure.txt"
if [[ ! -f config.mak ]]; then
    bash "$output/sources/x264/configure" "${x264_options[@]}"
fi
make -j"$jobs"
make install

cmake -S "$output/sources/svt-av1" -B "$output/work/svt-av1" -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    "-DCMAKE_INSTALL_PREFIX=$prefix" \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DBUILD_SHARED_LIBS=OFF \
    -DBUILD_TESTING=OFF \
    -DBUILD_APPS=OFF \
    -DREPRODUCIBLE_BUILDS=ON \
    -DEXCLUDE_HASH=ON \
    2>&1 | tee "$output/audit/svt-av1-cmake-configure.txt"
cmake --build "$output/work/svt-av1" --config Release --parallel "$jobs"
cmake --install "$output/work/svt-av1" --config Release

meson setup "$output/work/dav1d" "$output/sources/dav1d" \
    --prefix "$prefix" --libdir lib --default-library=static --buildtype=release \
    -Denable_tools=false -Denable_examples=false -Denable_tests=false \
    2>&1 | tee "$output/audit/dav1d-meson-setup.txt"
ninja -C "$output/work/dav1d" -j "$jobs"
ninja -C "$output/work/dav1d" install

cd "$output/work/ffmpeg"
ffmpeg_options=(
    --target-os=mingw32 --arch=x86_64
    "--prefix=$prefix" --enable-static --disable-shared
    --disable-autodetect --disable-ffplay --disable-doc --disable-debug
    --disable-network --disable-avdevice --disable-hwaccels
    --disable-bsf=dovi_split
    --enable-gpl --enable-version3 --enable-libx264
    --enable-libsvtav1 --enable-libdav1d
    --pkg-config-flags=--static --extra-ldflags=-static
)
for kind in encoders decoders parsers bsfs demuxers muxers; do
    list=$(bash "$output/sources/ffmpeg/configure" "--list-$kind")
    for component in $list; do
        if [[ "$component" == *hevc* || "$component" == libx265 ]]; then
            ffmpeg_options+=("--disable-${kind%s}=$component")
        fi
    done
done
printf '%q ' "${ffmpeg_options[@]}" > "$output/audit/ffmpeg-configure.txt"
bash "$output/sources/ffmpeg/configure" "${ffmpeg_options[@]}"
make -j"$jobs"
make install

for tool in ffmpeg ffprobe; do
    "$output/package/bin/$tool.exe" -version > "$output/audit/$tool-version.txt"
done
for mode in buildconf encoders decoders; do
    "$output/package/bin/ffmpeg.exe" -hide_banner "-$mode" > "$output/audit/$mode.txt" 2>&1
done
cp config_components.h "$output/audit/config_components.h"
cp config.h "$output/audit/config.h"
cp ffbuild/config.log "$output/audit/ffmpeg-config.log"
cp ffbuild/config.mak "$output/audit/ffmpeg-config.mak"
cp "$output/work/x264/config.log" "$output/audit/x264-config.log"
cp "$output/work/x264/config.mak" "$output/audit/x264-config.mak"
if grep -E '^[[:space:]]*[A-Z.]{6}[[:space:]]+[^[:space:]]*(hevc|x265)' \
    "$output/audit/encoders.txt" "$output/audit/decoders.txt"; then
    echo "Forbidden HEVC encoder/decoder found" >&2
    exit 1
fi
if grep -E '^#define CONFIG_(HEVC.*|LIBX265.*) 1$' "$output/audit/config_components.h"; then
    echo "Forbidden HEVC component found" >&2
    exit 1
fi
for component in HEVC_DECODER HEVC_PARSER HEVC_DEMUXER HEVC_MUXER LIBX265_ENCODER; do
    grep -Fx "#define CONFIG_${component} 0" "$output/audit/config_components.h" >/dev/null
done
grep -Eq '^[[:space:]]*V[.A-Z]{5}[[:space:]]+libx264[[:space:]]' "$output/audit/encoders.txt"
grep -Eq '^[[:space:]]*V[.A-Z]{5}[[:space:]]+libsvtav1[[:space:]]' "$output/audit/encoders.txt"
grep -Eq '^[[:space:]]*A[.A-Z]{5}[[:space:]]+aac[[:space:]]' "$output/audit/encoders.txt"
grep -Eq '^[[:space:]]*V[.A-Z]{5}[[:space:]]+libdav1d[[:space:]]' "$output/audit/decoders.txt"

mkdir -p "$output/package/licenses"
cp "$output/sources/ffmpeg/COPYING.GPLv3" "$output/package/licenses/FFmpeg-COPYING.GPLv3"
cp "$output/sources/ffmpeg/LICENSE.md" "$output/package/licenses/FFmpeg-LICENSE.md"
cp "$output/sources/ffmpeg/CREDITS" "$output/package/licenses/FFmpeg-CREDITS"
cp "$output/sources/x264/COPYING" "$output/package/licenses/x264-COPYING"
cp "$output/sources/svt-av1/LICENSE.md" "$output/package/licenses/SVT-AV1-LICENSE.md"
cp "$output/sources/svt-av1/PATENTS.md" "$output/package/licenses/SVT-AV1-PATENTS.md"
cp "$output/sources/dav1d/COPYING" "$output/package/licenses/dav1d-COPYING"
printf '%s\n' \
    'This software is based in part on the work of the Independent JPEG Group.' \
    'x264 is distributed under its applicable GPL license; see x264-COPYING.' \
    'SVT-AV1 is provided under the BSD 3-Clause Clear License and the AOM Patent License 1.0; see SVT-AV1-LICENSE.md and SVT-AV1-PATENTS.md.' \
    'dav1d is provided under the BSD 2-Clause License; see dav1d-COPYING.' \
    > "$output/package/licenses/NOTICE.txt"
cp "$output/package/licenses/FFmpeg-COPYING.GPLv3" "$output/package/LICENSE"
printf '%s\n' \
    'FFmpeg 9.0.2 with x264, SVT-AV1 4.0.0, and dav1d 1.5.3' \
    'Static Windows x86_64 build. HEVC encoder, decoder, parser, demuxer, and muxer are disabled.' \
    'This is a build candidate and is NOT approved for redistribution.' \
    'See licenses/ and the corresponding source archives for license texts and source.' \
    > "$output/package/README.txt"
cp "$output/sources/x264/x264.h" "$output/audit/x264.h"
cd "$output"
sha256sum package/bin/*.exe audit/*source.tar.* audit/build_ffmpeg_x264_av1.sh > audit/SHA256SUMS
echo "Built AV1 candidate; not approved for redistribution: $output/package/bin"
