from __future__ import annotations

"""contract dataclass が橋渡し層として壊れていないか確認する unit test。"""

import pytest
from dataclasses import replace

from backend.contracts import (
    CapabilityReport,
    CompressionRequest,
    ImageCompressionConfig,
    JobControl,
    ProgressEvent,
    VideoCompressionConfig,
)


pytestmark = pytest.mark.unit


def test_image_config_defaults_and_bounds() -> None:
    config = ImageCompressionConfig()
    assert (config.image_output_format, config.avif_quality, config.avif_speed) == ('original', 60, 6)
    assert not config.avif_include_png and not config.avif_to_jpeg_compat
    assert ImageCompressionConfig(avif_quality=0, avif_speed=10).avif_speed == 10
    assert ImageCompressionConfig(avif_quality=100, avif_speed=0).avif_quality == 100
    assert ImageCompressionConfig(output_format='avif').image_output_format == 'avif'
    assert ImageCompressionConfig(avif_to_jpeg_compat=True).image_output_format == 'original'


@pytest.mark.parametrize(
    'payload',
    [
        {'output_format': 'jpeg'},
        {'output_format': []},
        {'avif_quality': -1},
        {'avif_quality': 101},
        {'avif_quality': True},
        {'avif_quality': '60'},
        {'avif_speed': -1},
        {'avif_speed': 11},
        {'avif_speed': False},
        {'avif_include_png': 1},
        {'avif_to_jpeg_compat': 'yes'},
        {'image_output_format': 'avif', 'avif_to_jpeg_compat': True},
    ],
)
def test_image_config_rejects_invalid_values(payload: dict) -> None:
    with pytest.raises(ValueError):
        ImageCompressionConfig(**payload)


def test_video_config_defaults_and_validation() -> None:
    config = VideoCompressionConfig()

    assert (config.codec, config.crf, config.preset, config.audio_mode) == ('libx264', 24, 'medium', 'copy')
    assert not config.av1_to_h264_compat
    assert config.audio_bitrate is None and config.max_long_edge == 0
    assert VideoCompressionConfig.from_mapping({'codec': 'libx264', 'crf': 30, 'audio_bitrate': '192k'}).crf == 30
    assert VideoCompressionConfig(av1_to_h264_compat=True).codec == 'libx264'
    av1_config = VideoCompressionConfig(codec='libsvtav1', crf=35, preset='6')
    assert (av1_config.codec, av1_config.crf, av1_config.preset) == ('libsvtav1', 35, '6')


@pytest.mark.parametrize(
    'payload',
    [
        {'codec': 'vp9'},
        {'codec': 'libx265'},
        {'crf': 52},
        {'crf': -1},
        {'codec': 'libsvtav1', 'crf': 64, 'preset': '6'},
        {'codec': 'libsvtav1', 'preset': 'medium'},
        {'crf': '24'},
        {'crf': True},
        {'preset': 'turbo'},
        {'codec': 'libsvtav1', 'av1_to_h264_compat': True, 'preset': '6'},
        {'enabled': False, 'av1_to_h264_compat': True},
        {'av1_to_h264_compat': 1},
        {'audio_mode': 'opus'},
        {'audio_bitrate': '128'},
        {'audio_bitrate': 'fast'},
        {'max_long_edge': -1},
        {'enabled': 1},
        {'bogus': 1},
    ],
)
def test_video_config_rejects_invalid_values(payload: dict) -> None:
    with pytest.raises(ValueError):
        VideoCompressionConfig.from_mapping(payload)


def test_video_config_from_mapping_rejects_non_mapping() -> None:
    with pytest.raises(ValueError):
        VideoCompressionConfig.from_mapping('libx264')  # type: ignore[arg-type]


def test_capability_report_video_properties() -> None:
    base = dict(fitz_available=True, pikepdf_available=True, ghostscript_path=None, pngquant_path=None)
    ready = CapabilityReport(
        **base,
        ffmpeg_path='ffmpeg', ffmpeg_source='system', ffmpeg_encoders=frozenset({'libx264', 'libx265'}),
        ffprobe_path='ffprobe', ffprobe_source='system',
    )
    assert ready.video_available

    no_hevc = CapabilityReport(**base, ffmpeg_path='ffmpeg', ffmpeg_encoders=frozenset({'libx264'}), ffprobe_path='ffprobe')
    assert no_hevc.video_available

    no_probe = CapabilityReport(**base, ffmpeg_path='ffmpeg', ffmpeg_encoders=frozenset({'libx264'}))
    assert no_probe.ffmpeg_available and not no_probe.ffprobe_available and not no_probe.video_available

    failed = CapabilityReport(
        **base, ffmpeg_path='ffmpeg', ffmpeg_encoders=frozenset({'libx264'}), ffmpeg_detection_error='boom',
        ffprobe_path='ffprobe',
    )
    assert not failed.ffmpeg_available and not failed.video_available

    no_x264 = CapabilityReport(**base, ffmpeg_path='ffmpeg', ffmpeg_encoders=frozenset({'libx265'}), ffprobe_path='ffprobe')
    assert not no_x264.ffmpeg_available
    av1_only = CapabilityReport(
        **base, ffmpeg_path='ffmpeg', ffmpeg_encoders=frozenset({'libsvtav1'}), ffprobe_path='ffprobe',
    )
    assert av1_only.av1_encode_available and not av1_only.h264_encode_available
    assert not av1_only.video_available


def test_progress_event_video_phase_defaults_to_none() -> None:
    assert ProgressEvent(kind='progress').video_phase is None
    event = ProgressEvent(kind='video_progress', message='a.mp4', video_phase='started', current=None)
    assert event.video_phase == 'started' and event.current is None
    assert ProgressEvent(kind='cancelled', message='stopped').kind == 'cancelled'


def test_job_control_tracks_processes_and_cancel() -> None:
    control = JobControl()
    proc = object()

    assert control.is_cancelled is False
    control.register(proc)  # type: ignore[arg-type]
    assert control.snapshot() == (proc,)
    control.request_cancel()
    assert control.is_cancelled is True and control.cancel_event.is_set()
    control.unregister(proc)  # type: ignore[arg-type]
    control.unregister(proc)  # type: ignore[arg-type]
    assert control.snapshot() == ()
    assert not control.launch_lock.locked()
    assert JobControl().cancel_event is not control.cancel_event


def test_capability_report_properties_reflect_detected_paths() -> None:
    report = CapabilityReport(
        fitz_available=False,
        pikepdf_available=True,
        ghostscript_path='C:/gs/gswin64c.exe',
        pngquant_path=None,
        ghostscript_source='bundled',
        pngquant_source='unavailable',
    )

    assert report.ghostscript_available is True
    assert report.pngquant_available is False
    assert report.native_pdf_available is True
    assert report.ghostscript_source == 'bundled'


def test_progress_event_defaults_are_optional() -> None:
    event = ProgressEvent(kind='log', message='hello')

    assert event.message == 'hello'
    assert event.current is None
    assert event.saved_pct is None


def test_compression_request_to_legacy_kwargs_includes_debug_mode() -> None:
    request = CompressionRequest(
        input_dir='input',
        output_dir='output',
        jpg_quality=72,
        png_quality=61,
        use_pngquant=True,
        pdf_engine='native',
        pdf_mode='both',
        pdf_dpi=144,
        pdf_jpeg_quality=60,
        pdf_png_quality=58,
        pdf_lossless_options={'linearize': True},
        gs_preset='/screen',
        gs_custom_dpi=None,
        resize_config={'enabled': True, 'mode': 'long_edge', 'long_edge': 1280},
        resize_width=0,
        resize_height=0,
        csv_enable=True,
        csv_path='out/log.csv',
        extract_zip=True,
        zip_output_enabled=False,
        debug_mode=True,
        copy_non_target_files=False,
        log_language='ja',
        avif_to_jpeg_compat=True,
    )

    log_messages: list[str] = []
    progress_calls: list[tuple[int, int]] = []
    stats_calls: list[tuple[int, int, int, float]] = []
    kwargs = request.to_legacy_kwargs(
        log_func=log_messages.append,
        progress_func=lambda current, total: progress_calls.append((current, total)),
        stats_func=lambda orig, out, saved, pct: stats_calls.append((orig, out, saved, pct)),
    )

    assert kwargs['debug_mode'] is True
    assert kwargs['zip_output_enabled'] is False
    assert kwargs['pdf_png_quality'] == 58
    assert kwargs['resize_enabled'] == {'enabled': True, 'mode': 'long_edge', 'long_edge': 1280}
    assert kwargs['video_config'] is None
    assert kwargs['image_output_format'] == 'original'
    assert kwargs['avif_quality'] == 60
    assert kwargs['avif_speed'] == 6
    assert kwargs['avif_include_png'] is False
    assert kwargs['avif_to_jpeg_compat'] is True
    request_with_video = replace(request, video_config=VideoCompressionConfig(crf=28))
    assert request_with_video.to_legacy_kwargs(print, lambda c, t: None, lambda *a: None)['video_config'].crf == 28
    assert request.log_language == 'ja'
    assert kwargs['log_func'].__self__ is log_messages
    assert callable(kwargs['progress_func'])
    assert callable(kwargs['stats_func'])
