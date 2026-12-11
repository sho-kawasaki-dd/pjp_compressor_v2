from __future__ import annotations

"""UI 設定 JSON の既定値解決と保存を確認する unit test。"""

import json
from pathlib import Path

import pytest

import frontend.settings as frontend_settings


pytestmark = pytest.mark.unit


def test_load_app_settings_defaults_when_section_missing(tmp_path: Path) -> None:
    config_path = tmp_path / 'ui_catalogs.json'
    config_path.write_text(
        json.dumps(
            {
                'long_edge_presets': ['640'],
            },
            ensure_ascii=False,
        ),
        encoding='utf-8',
    )

    settings = frontend_settings.load_app_settings(config_path)

    assert settings == frontend_settings.APP_SETTINGS_DEFAULTS


def test_load_app_settings_uses_factory_compression_defaults_for_legacy_settings(tmp_path: Path) -> None:
    config_path = tmp_path / 'ui_catalogs.json'
    config_path.write_text(
        json.dumps(
            {
                'long_edge_presets': ['640'],
                'app_settings': {
                    'language': 'ja',
                    'play_startup_sound': False,
                    'play_cleanup_sound': True,
                },
            },
        ),
        encoding='utf-8',
    )

    settings = frontend_settings.load_app_settings(config_path)

    assert settings['language'] == 'ja'
    assert settings['compression_defaults'] == frontend_settings.factory_compression_defaults()


def test_save_app_settings_round_trip(tmp_path: Path) -> None:
    config_path = tmp_path / 'ui_catalogs.json'
    compression_defaults = frontend_settings.factory_compression_defaults()
    compression_defaults['pdf_dpi'] = 300
    compression_defaults['gs_preset'] = 'printer'
    compression_defaults['resize_enabled'] = True
    compression_defaults['resize_mode'] = 'long_edge'
    compression_defaults['resize_long_edge'] = '640'
    compression_defaults['video_quality'] = 61
    config_path.write_text(
        json.dumps(
            {
                'long_edge_presets': ['640'],
                'app_settings': {
                    'language': '',
                    'play_startup_sound': True,
                    'play_cleanup_sound': True,
                },
            },
            ensure_ascii=False,
        ),
        encoding='utf-8',
    )

    saved = frontend_settings.save_app_settings(
        language='en',
        play_startup_sound=False,
        play_cleanup_sound=True,
        compression_defaults=compression_defaults,
        resource_path=config_path,
    )

    assert saved is True
    assert frontend_settings.load_app_settings(config_path) == {
        'language': 'en',
        'play_startup_sound': False,
        'play_cleanup_sound': True,
        'compression_defaults': compression_defaults,
    }
    payload = json.loads(config_path.read_text(encoding='utf-8'))
    assert payload['long_edge_presets'] == ['640']


def test_load_compression_defaults_repairs_invalid_values_individually(tmp_path: Path) -> None:
    config_path = tmp_path / 'ui_catalogs.json'
    config_path.write_text(
        json.dumps(
            {
                'long_edge_presets': ['640'],
                'app_settings': {
                    'compression_defaults': {
                        'pdf_dpi': 999,
                        'gs_preset': 'invalid',
                        'resize_enabled': 'true',
                        'resize_mode': 'unknown',
                        'resize_width': '999999',
                        'resize_height': '-1',
                        'resize_keep_aspect': 1,
                        'resize_long_edge': '999',
                        'jpg_quality': True,
                        'png_quality': 42,
                        'video_codec': 'libsvtav1',
                        'video_preset': 'slow',
                        'video_audio_mode': 'unknown',
                    },
                },
            },
        ),
        encoding='utf-8',
    )

    defaults = frontend_settings.factory_compression_defaults()
    loaded = frontend_settings.load_app_settings(config_path)['compression_defaults']

    assert loaded['pdf_dpi'] == defaults['pdf_dpi']
    assert loaded['gs_preset'] == defaults['gs_preset']
    assert loaded['resize_enabled'] == defaults['resize_enabled']
    assert loaded['resize_mode'] == defaults['resize_mode']
    assert loaded['resize_width'] == defaults['resize_width']
    assert loaded['resize_height'] == defaults['resize_height']
    assert loaded['resize_keep_aspect'] == defaults['resize_keep_aspect']
    assert loaded['resize_long_edge'] == defaults['resize_long_edge']
    assert loaded['jpg_quality'] == defaults['jpg_quality']
    assert loaded['png_quality'] == 42
    assert loaded['video_codec'] == 'libsvtav1'
    assert loaded['video_preset'] == 'slow'
    assert loaded['video_audio_mode'] == defaults['video_audio_mode']


def test_load_compression_defaults_repairs_invalid_choice_and_type_individually(tmp_path: Path) -> None:
    config_path = tmp_path / 'ui_catalogs.json'
    config_path.write_text(
        json.dumps(
            {
                'long_edge_presets': ['640'],
                'app_settings': {
                    'compression_defaults': {
                        'image_output_format': 'webp',
                        'avif_quality': 101,
                        'avif_speed': 5,
                        'video_enabled': 'false',
                        'video_max_long_edge': '999',
                        'jpg_quality': 84,
                    },
                },
            },
        ),
        encoding='utf-8',
    )

    defaults = frontend_settings.factory_compression_defaults()
    loaded = frontend_settings.load_app_settings(config_path)['compression_defaults']

    assert loaded['image_output_format'] == defaults['image_output_format']
    assert loaded['avif_quality'] == defaults['avif_quality']
    assert loaded['avif_speed'] == defaults['avif_speed']
    assert loaded['video_enabled'] == defaults['video_enabled']
    assert loaded['video_max_long_edge'] == defaults['video_max_long_edge']
    assert loaded['jpg_quality'] == 84


def test_load_compression_defaults_accepts_supported_ghostscript_presets(tmp_path: Path) -> None:
    config_path = tmp_path / 'ui_catalogs.json'
    config_path.write_text(
        json.dumps(
            {
                'long_edge_presets': ['640'],
                'app_settings': {
                    'compression_defaults': {
                        'gs_preset': 'custom',
                    },
                },
            },
        ),
        encoding='utf-8',
    )

    loaded = frontend_settings.load_app_settings(config_path)['compression_defaults']

    assert loaded['gs_preset'] == 'custom'


@pytest.mark.parametrize(
    ('codec', 'preset'),
    [('libx264', '6'), ('libsvtav1', 'veryslow')],
)
def test_load_compression_defaults_uses_codec_default_for_invalid_preset(
    tmp_path: Path, codec: str, preset: str,
) -> None:
    config_path = tmp_path / 'ui_catalogs.json'
    config_path.write_text(
        json.dumps(
            {
                'long_edge_presets': ['640'],
                'app_settings': {
                    'compression_defaults': {
                        'video_codec': codec,
                        'video_preset': preset,
                    },
                },
            },
        ),
        encoding='utf-8',
    )

    loaded = frontend_settings.load_app_settings(config_path)['compression_defaults']

    assert loaded['video_codec'] == codec
    assert loaded['video_preset'] == 'medium'


def test_save_app_settings_without_compression_defaults_preserves_existing_values(tmp_path: Path) -> None:
    config_path = tmp_path / 'ui_catalogs.json'
    compression_defaults = frontend_settings.factory_compression_defaults()
    compression_defaults['pdf_dpi'] = 300
    config_path.write_text(
        json.dumps(
            {
                'long_edge_presets': ['640'],
                'app_settings': {
                    'compression_defaults': compression_defaults,
                    'language': '',
                    'play_startup_sound': True,
                    'play_cleanup_sound': True,
                },
            },
        ),
        encoding='utf-8',
    )

    saved = frontend_settings.save_app_settings(
        language='ja',
        play_startup_sound=True,
        play_cleanup_sound=False,
        resource_path=config_path,
    )

    assert saved is True
    assert frontend_settings.load_app_settings(config_path)['compression_defaults']['pdf_dpi'] == 300
    assert json.loads(config_path.read_text(encoding='utf-8'))['long_edge_presets'] == ['640']