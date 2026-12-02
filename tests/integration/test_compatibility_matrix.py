from __future__ import annotations

import csv
from pathlib import Path

import pytest

from backend.contracts import CapabilityReport, ImageCompressionConfig, VideoCompressionConfig
from backend.core import image_utils, worker_ops
from backend.core.video_utils import VideoCompressResult
from backend.orchestrator import job_runner
from shared.locale_catalog import translate as tlog


pytestmark = pytest.mark.integration


class CompatibilityJobHarness:
    def __init__(self, sample_paths) -> None:
        self.paths = sample_paths
        self.logs: list[str] = []
        self.progress: list[tuple[int, int]] = []
        self.stats: list[tuple[int, int, int, float]] = []

    def run(self, **kwargs) -> None:
        params = {
            'input_dir': str(self.paths.input_dir),
            'output_dir': str(self.paths.output_dir),
            'jpg_quality': 70,
            'png_quality': 70,
            'use_pngquant': False,
            'log_func': self.logs.append,
            'progress_func': lambda current, total: self.progress.append((current, total)),
            'stats_func': lambda *values: self.stats.append(values),
            'csv_enable': True,
            'csv_path': str(self.paths.csv_path),
            'log_language': 'ja',
            'avif_quality': 60,
            'avif_speed': 6,
            'avif_include_png': True,
        }
        params.update(kwargs)
        job_runner.run_compression_job(**params)


@pytest.mark.parametrize('image_compat', [False, True])
@pytest.mark.parametrize('video_compat', [False, True])
@pytest.mark.parametrize('mirror', [False, True])
def test_mixed_compatibility_modes_route_only_targets_and_report_outputs(
    sample_paths,
    monkeypatch: pytest.MonkeyPatch,
    image_compat: bool,
    video_compat: bool,
    mirror: bool,
) -> None:
    sources = {
        'photo.jpg': b'j' * 100,
        'screenshot.png': b'p' * 100,
        'document.pdf': b'd' * 100,
        'legacy.avif': b'a' * 100,
        'av1.webm': b'1' * 100,
        'h264.mov': b'h' * 100,
        'hevc.mkv': b'e' * 100,
    }
    for name, payload in sources.items():
        (sample_paths.input_dir / name).write_bytes(payload)

    monkeypatch.setattr(
        job_runner,
        'detect_capabilities',
        lambda: CapabilityReport(
            True,
            True,
            None,
            None,
            ffmpeg_path='ffmpeg',
            ffprobe_path='ffprobe',
            ffmpeg_encoders=frozenset({'libx264', 'libsvtav1', 'aac'}),
            av1_decode_available=True,
            avif_available=True,
        ),
    )

    image_calls: list[str] = []

    def fake_image_task(
        inpath: Path,
        outpath: Path,
        original_outpath: Path,
        ext: str,
        *,
        image_config: ImageCompressionConfig,
        job_control,
        temp_dir,
        log_language: str,
        **_kwargs,
    ) -> image_utils.ImageCompressResult:
        image_calls.append(inpath.name)
        target_extension = image_utils.converted_image_extension(ext, image_config)
        if target_extension is None:
            outpath.write_bytes(b'i' * 70)
            return image_utils.ImageCompressResult(True, 'compressed', str(outpath))

        def encode(staged: Path) -> image_utils.ImageEncodeOutcome:
            staged.write_bytes(b'i' * 70)
            return image_utils.ImageEncodeOutcome('encoded')

        return image_utils.save_converted_image(
            inpath,
            outpath,
            original_outpath,
            encode=encode,
            keep_if_not_smaller=target_extension == '.avif',
            job_control=job_control,
            temp_dir=temp_dir,
            log_language=log_language,
        )

    monkeypatch.setattr(worker_ops, '_process_image_task', fake_image_task)

    pdf_calls: list[str] = []

    def fake_pdf_compress(input_path, output_path, **_kwargs):
        pdf_calls.append(Path(input_path).name)
        Path(output_path).write_bytes(b'p' * 70)
        return True, 'compressed'

    monkeypatch.setattr(worker_ops, 'compress_pdf_native', fake_pdf_compress)

    video_calls: list[str] = []

    def fake_video_compress(
        input_path,
        output_path,
        _original_outpath,
        _config,
        *,
        job_control,
        **_kwargs,
    ) -> VideoCompressResult:
        name = Path(input_path).name
        video_calls.append(name)
        if video_compat and name != 'av1.webm':
            return VideoCompressResult(
                ok=False,
                message='not AV1',
                final_outpath=None,
                is_non_target=True,
            )
        Path(output_path).write_bytes(b'v' * 70)
        return VideoCompressResult(
            ok=True,
            message='converted',
            final_outpath=str(output_path),
            notes=('compat_conversion',) if video_compat else (),
        )

    monkeypatch.setattr(worker_ops, 'compress_video_ffmpeg', fake_video_compress)

    if video_compat:
        video_config = VideoCompressionConfig(av1_to_h264_compat=True)
    elif image_compat:
        video_config = None
    else:
        video_config = VideoCompressionConfig()

    harness = CompatibilityJobHarness(sample_paths)
    harness.run(
        pdf_engine='native',
        image_output_format='original' if image_compat else 'avif',
        avif_to_jpeg_compat=image_compat,
        video_config=video_config,
        copy_non_target_files=mirror,
    )

    if image_compat:
        expected_image_calls = ['legacy.avif']
        expected_pdf_calls: list[str] = []
        image_output = 'legacy.jpg'
        image_action = 'csv_action_compat_jpeg'
    elif video_compat:
        expected_image_calls = []
        expected_pdf_calls = []
        image_output = None
        image_action = None
    else:
        expected_image_calls = ['photo.jpg', 'screenshot.png']
        expected_pdf_calls = ['document.pdf']
        image_output = None
        image_action = 'csv_action_avif'
    if video_compat:
        expected_video_calls = ['av1.webm', 'h264.mov', 'hevc.mkv']
        video_output = 'av1.mp4'
        video_action = 'csv_action_compat_h264'
    elif image_compat:
        expected_video_calls = []
        video_output = None
        video_action = None
    else:
        expected_video_calls = ['av1.webm', 'h264.mov', 'hevc.mkv']
        video_output = None
        video_action = 'csv_action_video'

    assert sorted(image_calls) == sorted(expected_image_calls)
    assert pdf_calls == expected_pdf_calls
    assert sorted(video_calls) == sorted(expected_video_calls)

    with sample_paths.csv_path.open(newline='', encoding='utf-8') as handle:
        rows = list(csv.DictReader(handle))
    by_input = {
        Path(row[tlog('ja', 'csv_header_input_path')]).name: row
        for row in rows
    }
    assert set(by_input) == set(sources)

    expected_outputs: dict[str, str] = {}
    expected_actions: dict[str, str] = {}
    processed_count = 0
    if image_compat:
        expected_outputs['legacy.avif'] = image_output
        expected_actions['legacy.avif'] = image_action
        processed_count += 1
    elif not video_compat:
        for name, output_name in (
            ('photo.jpg', 'photo.avif'),
            ('screenshot.png', 'screenshot.avif'),
        ):
            expected_outputs[name] = output_name
            expected_actions[name] = image_action
            processed_count += 1
        expected_outputs['document.pdf'] = 'document.pdf'
        expected_actions['document.pdf'] = 'csv_action_pdf'
        processed_count += 1
    if video_compat:
        expected_outputs['av1.webm'] = video_output
        expected_actions['av1.webm'] = video_action
        processed_count += 1
    elif not image_compat:
        for name in ('av1.webm', 'h264.mov', 'hevc.mkv'):
            expected_outputs[name] = Path(name).with_suffix('.mp4').name
            expected_actions[name] = video_action
            processed_count += 1

    non_target_action = 'csv_action_non_target_copy' if mirror else 'csv_action_non_target_skip'
    for name in sources.keys() - expected_outputs.keys():
        expected_actions[name] = non_target_action
        if mirror:
            expected_outputs[name] = name

    for name, row in by_input.items():
        expected_output = expected_outputs.get(name, '')
        assert row[tlog('ja', 'csv_header_action')] == tlog('ja', expected_actions[name])
        assert row[tlog('ja', 'csv_header_output_path')] == expected_output
        output_path = sample_paths.output_dir / expected_output if expected_output else None
        assert (output_path is not None and output_path.is_file()) is bool(expected_output)
        if expected_output and expected_actions[name] in {
            tlog('ja', 'csv_action_non_target_copy'),
        }:
            assert output_path.read_bytes() == sources[name]

    assert harness.progress[-1] == (len(sources), len(sources))
    total_original = processed_count * 100
    total_output = processed_count * 70
    assert harness.stats == [
        (total_original, total_output, total_original - total_output, 30.0)
    ]
