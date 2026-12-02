from __future__ import annotations

"""UI 値の clamp と request 変換規約を確認する unit test。"""

import pytest

from frontend.ui_tkinter_mapper import (
    build_compression_request,
    build_resize_config,
    build_video_config,
    build_video_config_for_codec,
    quality_to_crf,
    resolve_pdf_lossless_options,
    to_non_negative_int,
)


pytestmark = pytest.mark.unit


class DummyVar:
    """mapper が読む `get` / `set` インターフェースだけを再現する。"""

    def __init__(self, value):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value


class DummyApp:
    """mapper の入力面を最小限で満たすダミー App。"""

    def __init__(self) -> None:
        self.input_dir = DummyVar('input')
        self.output_dir = DummyVar('output')
        self.jpg_quality = DummyVar(70)
        self.png_quality = DummyVar(60)
        self.use_pngquant = DummyVar(True)
        self.image_output_format = DummyVar('original')
        self.avif_quality = DummyVar(60)
        self.avif_speed = DummyVar('6')
        self.avif_include_png = DummyVar(False)
        self.image_avif_to_jpeg_compat = DummyVar(False)
        self.pdf_engine = DummyVar('native')
        self.pdf_mode = DummyVar('both')
        self.pdf_dpi = DummyVar(144)
        self.pdf_jpeg_quality = DummyVar(65)
        self.pdf_png_quality = DummyVar(62)
        self.pdf_ll_linearize = DummyVar(True)
        self.pdf_ll_object_streams = DummyVar(True)
        self.pdf_ll_clean_metadata = DummyVar(True)
        self.pdf_ll_recompress_streams = DummyVar(False)
        self.pdf_ll_remove_unreferenced = DummyVar(True)
        self.gs_preset = DummyVar('/screen')
        self.gs_custom_dpi = DummyVar(0)
        self.gs_use_lossless = DummyVar(False)
        self.resize_enabled = DummyVar(True)
        self.resize_mode = DummyVar('long_edge')
        self.resize_width = DummyVar('0')
        self.resize_height = DummyVar('0')
        self.resize_keep_aspect = DummyVar(True)
        self.long_edge_value_str = DummyVar('1024')
        self.csv_enable = DummyVar(True)
        self.csv_path = DummyVar('  out/log.csv  ')
        self.extract_zip = DummyVar(True)
        self.zip_output_enabled = DummyVar(False)
        self.debug_mode = DummyVar(True)
        self.copy_non_target_files = DummyVar(False)
        self.video_enabled = DummyVar(True)
        self.video_codec = DummyVar('libx264')
        self.video_av1_to_h264_compat = DummyVar(False)
        self.video_quality = DummyVar(75)
        self.video_preset = DummyVar('medium')
        self.video_audio_mode = DummyVar('copy')
        self.video_max_long_edge = DummyVar('0')


def test_to_non_negative_int_normalizes_invalid_values() -> None:
    assert to_non_negative_int('42') == 42
    assert to_non_negative_int('-4') == 0
    assert to_non_negative_int('3.8') == 3
    assert to_non_negative_int('abc') == 0
    assert to_non_negative_int('999999', max_value=100) == 100


def test_build_resize_config_supports_long_edge_mode() -> None:
    app = DummyApp()

    resize_config, resize_width, resize_height = build_resize_config(app)

    assert resize_config == {
        'enabled': True,
        'mode': 'long_edge',
        'long_edge': 1024,
        'keep_aspect': True,
    }
    assert resize_width == 0
    assert resize_height == 0


def test_build_resize_config_clamps_manual_dimensions() -> None:
    app = DummyApp()
    app.resize_mode.set('manual')
    app.resize_width.set('999999')
    app.resize_height.set('70000')

    resize_config, resize_width, resize_height = build_resize_config(app)

    assert resize_config == {
        'enabled': True,
        'mode': 'manual',
        'width': 65535,
        'height': 65535,
        'keep_aspect': True,
    }
    assert resize_width == 65535
    assert resize_height == 65535


def test_build_resize_config_clamps_long_edge_value() -> None:
    app = DummyApp()
    app.long_edge_value_str.set('999999')

    resize_config, _resize_width, _resize_height = build_resize_config(app)

    assert resize_config == {
        'enabled': True,
        'mode': 'long_edge',
        'long_edge': 65535,
        'keep_aspect': True,
    }


def test_resolve_pdf_lossless_options_respects_engine() -> None:
    app = DummyApp()
    options = {'linearize': True}

    assert resolve_pdf_lossless_options(app, options) == options
    app.pdf_engine.set('gs')
    app.gs_use_lossless.set(False)
    assert resolve_pdf_lossless_options(app, options) is None
    app.gs_use_lossless.set(True)
    assert resolve_pdf_lossless_options(app, options) == options


def test_build_compression_request_includes_debug_mode_and_trimmed_csv() -> None:
    app = DummyApp()
    result = build_compression_request(app)

    assert result.request.debug_mode is True
    assert result.request.zip_output_enabled is False
    assert result.request.pdf_png_quality == 62
    assert result.request.csv_path == 'out/log.csv'
    assert result.request.resize_config == {
        'enabled': True,
        'mode': 'long_edge',
        'long_edge': 1024,
        'keep_aspect': True,
    }


def test_build_compression_request_propagates_zip_output_toggle() -> None:
    app = DummyApp()
    app.zip_output_enabled.set(True)

    result = build_compression_request(app)

    assert result.request.extract_zip is True
    assert result.request.zip_output_enabled is True


def test_build_compression_request_clears_zip_output_when_extract_zip_off() -> None:
    app = DummyApp()
    app.extract_zip.set(False)
    app.zip_output_enabled.set(True)

    result = build_compression_request(app)

    assert result.request.extract_zip is False
    assert result.request.zip_output_enabled is False


def test_build_compression_request_maps_avif_settings_and_compatibility_mode() -> None:
    app = DummyApp()
    app.image_output_format.set('avif')
    app.avif_quality.set(72)
    app.avif_speed.set('3')
    app.avif_include_png.set(True)
    request = build_compression_request(app).request
    assert (
        request.image_output_format,
        request.avif_quality,
        request.avif_speed,
        request.avif_include_png,
        request.avif_to_jpeg_compat,
    ) == ('avif', 72, 3, True, False)

    app.image_avif_to_jpeg_compat.set(True)
    compatible = build_compression_request(app).request
    assert compatible.image_output_format == 'original'
    assert compatible.avif_to_jpeg_compat is True
    assert app.image_output_format.get() == 'avif'
    assert compatible.video_config is None


def test_build_video_config_maps_selected_codec_and_compatibility_to_h264() -> None:
    app = DummyApp()
    app.video_codec.set('libsvtav1')
    av1_config = build_compression_request(app).request.video_config
    assert av1_config is not None
    assert av1_config.codec == 'libsvtav1'
    assert av1_config.preset == '6'

    app.video_av1_to_h264_compat.set(True)
    compat_config = build_compression_request(app).request.video_config
    assert compat_config is not None
    assert compat_config.enabled
    assert compat_config.codec == 'libx264'
    assert compat_config.av1_to_h264_compat


def test_video_compatibility_is_not_restored_when_video_is_disabled() -> None:
    app = DummyApp()
    app.video_enabled.set(False)
    app.video_av1_to_h264_compat.set(True)
    assert build_compression_request(app).request.video_config is None


def test_build_compression_request_clamps_custom_gs_dpi() -> None:
    app = DummyApp()
    app.gs_preset.set('custom')
    app.gs_custom_dpi.set(999999)

    result = build_compression_request(app)

    assert result.request.gs_custom_dpi == 600


@pytest.mark.parametrize(
    ('quality', 'expected'),
    [
        (100, 18),
        (75, 24),
        (0, 40),
        (-20, 40),
        (500, 18),
    ],
)
def test_quality_to_crf_boundaries(quality: int, expected: int) -> None:
    assert quality_to_crf(quality) == expected


@pytest.mark.parametrize(
    ('quality', 'expected'),
    [(0, 63), (75, 35), (100, 0), (-10, 63), (110, 0)],
)
def test_quality_to_crf_supports_svt_av1(quality: int, expected: int) -> None:
    assert quality_to_crf(quality, 'libsvtav1') == expected


def test_build_video_config_defaults_to_copy_audio_and_auto_bitrate() -> None:
    config = build_video_config(DummyApp())

    assert config is not None
    assert config.codec == 'libx264'
    assert config.crf == 24
    assert config.preset == 'medium'
    assert config.audio_mode == 'copy'
    assert config.audio_bitrate is None
    assert config.max_long_edge == 0


def test_build_video_config_uses_h264_and_normalizes_edge() -> None:
    app = DummyApp()
    app.video_quality.set(100)
    app.video_audio_mode.set('aac')
    app.video_max_long_edge.set('1920')

    config = build_video_config(app)

    assert config is not None
    assert (config.codec, config.crf, config.audio_mode, config.max_long_edge) == ('libx264', 18, 'aac', 1920)

    app.video_max_long_edge.set('abc')
    assert build_video_config(app).max_long_edge == 0  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ('ui_preset', 'expected'),
    [('ultrafast', '8'), ('fast', '7'), ('medium', '6'), ('slow', '4')],
)
def test_build_video_config_maps_ui_presets_to_svt_av1(
    ui_preset: str, expected: str,
) -> None:
    app = DummyApp()
    app.video_preset.set(ui_preset)

    config = build_video_config_for_codec(app, 'libsvtav1')

    assert config is not None
    assert (config.codec, config.crf, config.preset) == ('libsvtav1', 35, expected)


def test_build_video_config_falls_back_for_display_labels_and_unknown_values() -> None:
    app = DummyApp()
    app.video_audio_mode.set('そのままコピー')
    app.video_preset.set('turbo')
    config = build_video_config(app)

    assert config is not None
    assert (config.codec, config.preset, config.audio_mode) == ('libx264', 'medium', 'copy')


def test_build_video_config_is_none_when_disabled_and_request_carries_it() -> None:
    app = DummyApp()
    assert build_compression_request(app).request.video_config is not None

    app.video_enabled.set(False)

    assert build_video_config(app) is None
    assert build_compression_request(app).request.video_config is None


def test_video_compatibility_is_not_requested_when_video_is_disabled() -> None:
    app = DummyApp()
    app.video_enabled.set(False)
    app.video_av1_to_h264_compat.set(True)

    assert build_video_config_for_codec(app, 'libsvtav1') is None
    assert build_compression_request(app).request.video_config is None