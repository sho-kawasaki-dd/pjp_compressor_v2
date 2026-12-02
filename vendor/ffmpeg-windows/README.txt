FFmpeg 9.0.2 - x264, SVT-AV1, and dav1d static Windows x86_64 build

Built locally on 2026-11-30 from FFmpeg n9.0.2, x264 commit
0480cb05fa188d37ae87e8f4fd8f1aea3711f7ee (API 164), SVT-AV1 4.0.0, and
dav1d 1.5.3. General built-in codecs, filters and containers remain enabled;
this is not a minimum-size build.
H.264 (libx264/libx264rgb), AV1 (libsvtav1), and built-in AAC encoding are
enabled. AV1 decoding through libdav1d is enabled.
HEVC encoders, decoders, parsers and HEVC-specific bitstream filters and raw
containers are disabled. Container metadata may still identify HEVC streams.
Network, ffplay, avdevice and hardware acceleration are disabled.

License: GNU GPL version 3 or later. See LICENSE and licenses/ for FFmpeg,
x264, SVT-AV1, dav1d, and AOM Patent License notices.
The supplied FFmpeg, x264, SVT-AV1, and dav1d sources were built without
source patches.
This software is based in part on the work of the Independent JPEG Group.

SHA256:
ffmpeg.exe  89d76a29182c611ebc6ce2fdc8f0d471bac41b93ded41e1b50058711972501ad
ffprobe.exe 146613ee5dfffe24a3a8eb3404a580de54124b295ca62b48c446c66b35ad3014

Repository-relative build and verification records:
  build/ffmpeg-x264-av1-candidate/audit/
Corresponding source archives:
  build/ffmpeg-x264-av1-candidate/audit/ffmpeg-source.tar.gz
  build/ffmpeg-x264-av1-candidate/audit/x264-source.tar.gz
  build/ffmpeg-x264-av1-candidate/audit/svt-av1-source.tar.gz
  build/ffmpeg-x264-av1-candidate/audit/dav1d-source.tar.gz
Rebuild script: scripts/build_ffmpeg_x264_av1.sh
Distribution review:
  Documentation/ffmpeg-distribution-audit.md

Distribution manifest: Documentation/ffmpeg-x264-av1-candidate-manifest.json

This exact build is approved for redistribution. Publish all four
corresponding source archives and notices in the same GitHub Release as the
installer. Approval is limited to the build identified by
Documentation/ffmpeg-x264-av1-candidate-manifest.json; it is not legal advice
or a warranty of third-party rights.
