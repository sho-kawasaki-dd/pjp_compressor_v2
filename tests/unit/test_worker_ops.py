from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from backend.contracts import CapabilityReport, ImageCompressionConfig, JobControl, VideoCompressionConfig
from backend.core import worker_ops
from backend.core.video_utils import VideoCompressResult

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ('language', 'expected'),
    [('ja', '増加: 50.0B, +50.0%'), ('en', 'increased: 50.0B, +50.0%')],
)
def test_size_summary_reports_positive_growth_percentage(language: str, expected: str) -> None:
    summary = worker_ops.build_size_summary(100, 150, language)

    assert expected in summary
    assert '+-' not in summary


def build_task(inpath: Path, outpath: Path, ext: str, *extra: Any) -> tuple[Any, ...]:
    base = (
        str(inpath), str(outpath), ext,
        'native', 'both', 144, 70, 70, {}, 'ebook', None,
        70, 70, False, None, False,
        inpath.name, outpath.name, '', 'ja',
    )
    return base + tuple(extra)


def video_extra(**overrides: Any) -> tuple[Any, ...]:
    values: dict[str, Any] = {
        'video_config': VideoCompressionConfig(),
        'callback': None,
        'original_outpath': None,
        'job_control': JobControl(),
        'capabilities': CapabilityReport(False, False, None, None),
        'video_temp_dir': None,
    }
    values.update(overrides)
    return tuple(values.values())


def test_process_single_file_accepts_legacy_twenty_element_tasks(tmp_path: Path) -> None:
    source = tmp_path / 'note.txt'
    source.write_text('hello', encoding='utf-8')

    result = worker_ops.process_single_file(build_task(source, tmp_path / 'out' / 'note.txt', 'txt'))

    assert result.processed is False
    assert result.cancelled is False
    assert result.final_outpath is None


def test_process_single_file_returns_cancelled_result_without_creating_output(tmp_path: Path) -> None:
    source = tmp_path / 'photo.jpg'
    source.write_bytes(b'0' * 10)
    control = JobControl()
    control.request_cancel()
    outpath = tmp_path / 'out' / 'photo.jpg'

    result = worker_ops.process_single_file(
        build_task(source, outpath, 'jpg', None, None, str(outpath), control, None, None)
    )

    assert result.cancelled is True
    assert result.processed is False
    assert result.action_key == 'csv_action_cancelled'
    assert not outpath.parent.exists()


def test_process_single_file_rejects_video_task_without_required_context(tmp_path: Path) -> None:
    source = tmp_path / 'clip.mov'
    source.write_bytes(b'0' * 10)

    with pytest.raises(ValueError, match='video_temp_dir'):
        worker_ops.process_single_file(
            build_task(source, tmp_path / 'out' / 'clip.mp4', 'mov', *video_extra())
        )


def test_avif_output_routes_to_avif_encoder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    source = tmp_path / 'photo.jpg'
    source.write_bytes(b'original')
    output = tmp_path / 'out' / 'photo.avif'
    output.parent.mkdir()
    original = output.parent / source.name
    control = JobControl()
    seen: dict[str, Any] = {}

    def fake_encode(inpath, outpath, original_outpath, **kwargs):
        seen.update(kwargs)
        assert (inpath, outpath, original_outpath) == (source, output, original)
        outpath.write_bytes(b'avif')
        return worker_ops.ImageCompressResult(True, 'encoded', str(output))

    monkeypatch.setattr(worker_ops, 'compress_image_to_avif', fake_encode)
    result = worker_ops.process_single_file(
        build_task(
            source, output, 'jpg', None, None, str(original), control, None, None,
            ImageCompressionConfig(image_output_format='avif', avif_quality=42, avif_speed=3),
            str(tmp_path / 'work'),
        )
    )

    assert result.processed and result.final_outpath == str(output)
    assert seen['quality'] == 42 and seen['speed'] == 3
    assert seen['job_control'] is control


def test_avif_to_jpeg_compat_routes_to_converter(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    input_ext, output_ext = 'avif', 'jpg'
    config = ImageCompressionConfig(avif_to_jpeg_compat=True)
    source = tmp_path / f'photo.{input_ext}'
    source.write_bytes(b'original')
    output = tmp_path / 'out' / f'photo.{output_ext}'
    original = output.parent / source.name
    seen: dict[str, Any] = {}

    def fake_convert(inpath, outpath, original_outpath, **kwargs):
        seen.update(kwargs)
        assert (inpath, outpath, original_outpath) == (source, output, original)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(b'jpeg')
        return worker_ops.ImageCompressResult(True, 'converted', str(output), notes=('compat_conversion',))

    monkeypatch.setattr(worker_ops, 'convert_avif_to_jpeg', fake_convert)

    result = worker_ops.process_single_file(
        build_task(source, output, input_ext, None, None, str(original), JobControl(), None, None, config, str(tmp_path / 'work'))
    )

    assert result.processed and result.final_outpath == str(output)
    assert result.action_key == 'csv_action_compat_jpeg'
    assert result.notes == 'compat_conversion'
    assert seen['quality'] == 70
    assert seen['job_control'] is not None


def test_avif_without_compat_mode_is_a_non_target(tmp_path: Path) -> None:
    source = tmp_path / 'photo.avif'
    source.write_bytes(b'original')
    output = tmp_path / 'out' / 'photo.avif'

    result = worker_ops.process_single_file(build_task(source, output, 'avif'))

    assert not result.processed and result.is_non_target
    assert result.action_key == 'csv_action_non_target_skip'
    assert result.out_size is None and result.final_outpath is None
    assert not output.parent.exists()


def test_process_single_file_preserves_hevc_prohibition_in_csv_notes(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    source = tmp_path / 'clip.mov'
    source.write_bytes(b'original')
    original_outpath = tmp_path / 'out' / source.name

    def fake_compress(*_args, **_kwargs):
        return VideoCompressResult(
            ok=True,
            message='original kept because H.265/HEVC use is prohibited',
            final_outpath=str(original_outpath),
            kept_original=True,
            kept_original_reason='retention',
            notes=('hevc_input_prohibited',),
        )

    monkeypatch.setattr(worker_ops, 'compress_video_ffmpeg', fake_compress)
    outcome = worker_ops.process_single_file(
        build_task(
            source,
            tmp_path / 'out' / 'clip.mp4',
            'mov',
            *video_extra(original_outpath=str(original_outpath), video_temp_dir=str(tmp_path / 'work')),
        )
    )

    assert outcome.action_key == 'csv_action_video_kept_retention'
    assert outcome.processed is True
    assert outcome.notes == 'hevc_input_prohibited'


def test_video_compat_conversion_has_compatibility_csv_action(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    source = tmp_path / 'clip.mov'
    source.write_bytes(b'original')
    output = tmp_path / 'out' / 'clip.mp4'
    output.parent.mkdir()
    output.write_bytes(b'converted')
    config = VideoCompressionConfig(av1_to_h264_compat=True)

    monkeypatch.setattr(
        worker_ops,
        'compress_video_ffmpeg',
        lambda *_args, **_kwargs: VideoCompressResult(
            ok=True, message='converted', final_outpath=str(output),
        ),
    )
    result = worker_ops.process_single_file(
        build_task(
            source, output, 'mov',
            *video_extra(
                video_config=config,
                original_outpath=str(tmp_path / 'out' / 'clip.mov'),
                video_temp_dir=str(tmp_path / 'work'),
            ),
        )
    )

    assert result.processed
    assert result.action_key == 'csv_action_compat_h264'


@pytest.mark.parametrize(
    ('result', 'expected_key', 'expected_processed'),
    [
        (dict(ok=True, kept_original=False), 'csv_action_video', True),
        (dict(ok=True, kept_original=True, kept_original_reason='no_gain'), 'csv_action_video_kept_original', True),
        (dict(ok=True, kept_original=True, kept_original_reason='retention'), 'csv_action_video_kept_retention', True),
        (dict(ok=False), 'csv_action_failed', False),
        (dict(ok=False, cancelled=True), 'csv_action_cancelled', False),
    ],
)
def test_process_single_file_maps_video_results(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    result: dict[str, Any],
    expected_key: str,
    expected_processed: bool,
) -> None:
    source = tmp_path / 'clip.mov'
    source.write_bytes(b'0' * 100)
    placed = tmp_path / 'out' / 'clip.mp4'
    calls: list[dict[str, Any]] = []

    def fake_compress(inpath, outpath, original_outpath, config, **kwargs):
        calls.append({'original_outpath': original_outpath, **kwargs})
        final = None
        if result['ok']:
            placed.parent.mkdir(parents=True, exist_ok=True)
            placed.write_bytes(b'1' * 40)
            final = str(placed)
        return VideoCompressResult(final_outpath=final, message='msg', notes=('a=1', 'b'), **result)

    monkeypatch.setattr(worker_ops, 'compress_video_ffmpeg', fake_compress)
    control = JobControl()

    outcome = worker_ops.process_single_file(
        build_task(
            source, placed, 'mov',
            *video_extra(original_outpath=str(tmp_path / 'out' / 'clip.mov'), job_control=control, video_temp_dir=str(tmp_path / 'work')),
        )
    )

    assert outcome.action_key == expected_key
    assert outcome.processed is expected_processed
    assert outcome.notes == 'a=1;b'
    assert outcome.cancelled is bool(result.get('cancelled'))
    assert outcome.out_size == (40 if result['ok'] else 100)
    assert calls[0]['original_outpath'] == str(tmp_path / 'out' / 'clip.mov')
    assert calls[0]['job_control'] is control
