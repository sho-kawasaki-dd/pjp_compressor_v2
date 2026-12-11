#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""frontend の UI 設定と表示用カタログを集約する。

frontend では値そのものよりも「どこから設定を読むか」が重要なので、JSON 読み込み、
既定値補完、リソースパス解決をこのモジュールへ集める。UI コードはここから完成済みの
定数や辞書を受け取るだけにして、設定ファイル形式の都合を広げない。
"""

from __future__ import annotations

import json
from pathlib import Path

from typing import Any, TypedDict, cast

from shared.runtime_paths import APP_BASE_DIR, RESOURCE_BASE_DIR
from backend.settings import (
    AVIF_QUALITY_DEFAULT,
    AVIF_SPEED_DEFAULT,
    AVIF_TARGET_PNG_DEFAULT,
    GS_ALLOWED_PRESETS,
    GS_DEFAULT_PRESET,
    IMAGE_JPG_QUALITY_DEFAULT,
    IMAGE_OUTPUT_FORMAT_DEFAULT,
    IMAGE_PNG_QUALITY_DEFAULT,
    IMAGE_USE_PNGQUANT_DEFAULT,
    PDF_ALLOWED_MODES,
    PDF_ENGINE_DEFAULT,
    PDF_LOSSLESS_OPTIONS_DEFAULT,
    PDF_LOSSY_DPI_DEFAULT,
    PDF_LOSSY_JPEG_QUALITY_DEFAULT,
    PDF_LOSSY_PNG_QUALITY_DEFAULT,
    PDF_MODE_DEFAULT,
    VIDEO_ALLOWED_AUDIO_MODES,
    VIDEO_ALLOWED_CODECS,
    VIDEO_ALLOWED_PRESETS_BY_CODEC,
    VIDEO_AUDIO_MODE_DEFAULT,
    VIDEO_CODEC_DEFAULT,
    VIDEO_ENABLED_DEFAULT,
    VIDEO_EXTENSIONS,
    VIDEO_MAX_LONG_EDGE_DEFAULT,
    VIDEO_PRESET_DEFAULT,
    VIDEO_PRESET_DEFAULT_BY_CODEC,
    VIDEO_QUALITY_DEFAULT,
)


UI_CATALOGS_PATH = RESOURCE_BASE_DIR / 'frontend' / 'config_data' / 'ui_catalogs.json'
MAX_RESIZE_DIMENSION = 65535


class CompressionDefaults(TypedDict):
    pdf_engine: str
    pdf_mode: str
    pdf_dpi: int
    gs_preset: str
    pdf_jpeg_quality: int
    pdf_png_quality: int
    pdf_ll_linearize: bool
    pdf_ll_object_streams: bool
    pdf_ll_clean_metadata: bool
    pdf_ll_recompress_streams: bool
    pdf_ll_remove_unreferenced: bool
    image_output_format: str
    avif_quality: int
    avif_speed: str
    avif_include_png: bool
    jpg_quality: int
    png_quality: int
    use_pngquant: bool
    resize_enabled: bool
    resize_mode: str
    resize_width: str
    resize_height: str
    resize_keep_aspect: bool
    resize_long_edge: str
    video_enabled: bool
    video_quality: int
    video_codec: str
    video_preset: str
    video_audio_mode: str
    video_max_long_edge: str


class AppSettings(TypedDict):
    language: str
    play_startup_sound: bool
    play_cleanup_sound: bool
    compression_defaults: CompressionDefaults


def factory_compression_defaults() -> CompressionDefaults:
    """圧縮設定の工場出荷時の初期値を返す。"""
    return {
        'pdf_engine': PDF_ENGINE_DEFAULT,
        'pdf_mode': PDF_MODE_DEFAULT,
        'pdf_dpi': PDF_LOSSY_DPI_DEFAULT,
        'gs_preset': GS_DEFAULT_PRESET,
        'pdf_jpeg_quality': PDF_LOSSY_JPEG_QUALITY_DEFAULT,
        'pdf_png_quality': PDF_LOSSY_PNG_QUALITY_DEFAULT,
        'pdf_ll_linearize': PDF_LOSSLESS_OPTIONS_DEFAULT['linearize'],
        'pdf_ll_object_streams': PDF_LOSSLESS_OPTIONS_DEFAULT['object_streams'],
        'pdf_ll_clean_metadata': PDF_LOSSLESS_OPTIONS_DEFAULT['clean_metadata'],
        'pdf_ll_recompress_streams': PDF_LOSSLESS_OPTIONS_DEFAULT['recompress_streams'],
        'pdf_ll_remove_unreferenced': PDF_LOSSLESS_OPTIONS_DEFAULT['remove_unreferenced'],
        'image_output_format': IMAGE_OUTPUT_FORMAT_DEFAULT,
        'avif_quality': AVIF_QUALITY_DEFAULT,
        'avif_speed': str(AVIF_SPEED_DEFAULT),
        'avif_include_png': AVIF_TARGET_PNG_DEFAULT,
        'jpg_quality': IMAGE_JPG_QUALITY_DEFAULT,
        'png_quality': IMAGE_PNG_QUALITY_DEFAULT,
        'use_pngquant': IMAGE_USE_PNGQUANT_DEFAULT,
        'resize_enabled': False,
        'resize_mode': 'manual',
        'resize_width': '0',
        'resize_height': '0',
        'resize_keep_aspect': True,
        'resize_long_edge': '1024',
        'video_enabled': VIDEO_ENABLED_DEFAULT,
        'video_quality': VIDEO_QUALITY_DEFAULT,
        'video_codec': VIDEO_CODEC_DEFAULT,
        'video_preset': VIDEO_PRESET_DEFAULT,
        'video_audio_mode': VIDEO_AUDIO_MODE_DEFAULT,
        'video_max_long_edge': str(VIDEO_MAX_LONG_EDGE_DEFAULT),
    }


APP_SETTINGS_DEFAULTS: AppSettings = {
    'language': '',
    'play_startup_sound': True,
    'play_cleanup_sound': True,
    'compression_defaults': factory_compression_defaults(),
}


def _validated_compression_defaults(value: object) -> CompressionDefaults:
    """初期値を項目単位で検証し、不正な項目だけ工場出荷値へ戻す。"""
    defaults = factory_compression_defaults()
    if not isinstance(value, dict):
        return defaults

    resolved = dict(defaults)

    def bounded_int(key: str, minimum: int, maximum: int) -> None:
        candidate = value.get(key)
        if isinstance(candidate, int) and not isinstance(candidate, bool) and minimum <= candidate <= maximum:
            resolved[key] = candidate

    def bool_value(key: str) -> None:
        candidate = value.get(key)
        if isinstance(candidate, bool):
            resolved[key] = candidate

    def choice(key: str, allowed: set[str] | frozenset[str] | tuple[str, ...]) -> None:
        candidate = value.get(key)
        if isinstance(candidate, str) and candidate in allowed:
            resolved[key] = candidate

    choice('pdf_engine', ('native', 'gs'))
    choice('pdf_mode', PDF_ALLOWED_MODES)
    bounded_int('pdf_dpi', *PDF_LOSSY_DPI_RANGE)
    choice('gs_preset', GS_ALLOWED_PRESETS)
    bounded_int('pdf_jpeg_quality', 1, 100)
    bounded_int('pdf_png_quality', 0, 100)
    for key in (
        'pdf_ll_linearize',
        'pdf_ll_object_streams',
        'pdf_ll_clean_metadata',
        'pdf_ll_recompress_streams',
        'pdf_ll_remove_unreferenced',
    ):
        bool_value(key)

    choice('image_output_format', ('original', 'avif'))
    bounded_int('avif_quality', 0, 100)
    candidate_speed = value.get('avif_speed')
    if isinstance(candidate_speed, str) and candidate_speed in tuple(str(speed) for speed in range(11)):
        resolved['avif_speed'] = candidate_speed
    bool_value('avif_include_png')
    bounded_int('jpg_quality', 1, 100)
    bounded_int('png_quality', 0, 100)
    bool_value('use_pngquant')
    bool_value('resize_enabled')
    choice('resize_mode', ('manual', 'long_edge'))
    for key in ('resize_width', 'resize_height'):
        candidate = value.get(key)
        if isinstance(candidate, str) and candidate.strip().isdigit():
            dimension = int(candidate)
            if 0 <= dimension <= MAX_RESIZE_DIMENSION:
                resolved[key] = str(dimension)
    bool_value('resize_keep_aspect')
    choice('resize_long_edge', LONG_EDGE_PRESETS)

    bool_value('video_enabled')
    bounded_int('video_quality', 0, 100)
    choice('video_codec', VIDEO_ALLOWED_CODECS)
    codec_value = resolved['video_codec']
    codec = codec_value if isinstance(codec_value, str) else VIDEO_CODEC_DEFAULT
    candidate_preset = value.get('video_preset')
    preset_map = VIDEO_PRESET_BACKEND_VALUES_BY_CODEC[codec]
    if (
        isinstance(candidate_preset, str)
        and candidate_preset in preset_map
        and preset_map[candidate_preset] in VIDEO_ALLOWED_PRESETS_BY_CODEC[codec]
    ):
        resolved['video_preset'] = candidate_preset
    else:
        backend_default = VIDEO_PRESET_DEFAULT_BY_CODEC[codec]
        resolved['video_preset'] = next(
            (
                ui_preset
                for ui_preset, backend_preset in preset_map.items()
                if backend_preset == backend_default
            ),
            VIDEO_PRESET_DEFAULT,
        )
    choice('video_audio_mode', VIDEO_ALLOWED_AUDIO_MODES)
    choice('video_max_long_edge', VIDEO_LONG_EDGE_CHOICES)
    return cast(CompressionDefaults, resolved)


def _read_ui_catalogs_payload(resource_path: Path | None = None) -> dict[str, Any]:
    """UI カタログ JSON 全体を読み込んで返す。

    形式不正は静かに握りつぶすより起動時に明示した方が修正しやすいため、呼び出し側で
    扱いやすい `RuntimeError` へ正規化して返す。
    """
    target_path = resource_path or UI_CATALOGS_PATH
    try:
        payload = json.loads(target_path.read_text(encoding='utf-8'))
    except FileNotFoundError as exc:
        raise RuntimeError(f'UI カタログが見つかりません: {target_path}') from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f'UI カタログ JSON の形式が不正です: {target_path}') from exc

    if not isinstance(payload, dict):
        raise RuntimeError('UI カタログ JSON のルートは object である必要があります')
    return payload


def load_app_settings(resource_path: Path | None = None) -> AppSettings:
    """永続化されたアプリ設定を読み込み、欠落値には既定値を補う。

    設定 JSON はユーザー編集や将来の項目追加で欠損しうるため、常に完全な辞書を返して
    UI 初期化側の分岐を減らす。
    """
    payload = _read_ui_catalogs_payload(resource_path)
    settings = payload.get('app_settings')
    if not isinstance(settings, dict):
        return {
            'language': APP_SETTINGS_DEFAULTS['language'],
            'play_startup_sound': APP_SETTINGS_DEFAULTS['play_startup_sound'],
            'play_cleanup_sound': APP_SETTINGS_DEFAULTS['play_cleanup_sound'],
            'compression_defaults': factory_compression_defaults(),
        }

    language = settings.get('language')
    play_startup_sound = settings.get('play_startup_sound')
    play_cleanup_sound = settings.get('play_cleanup_sound')
    return {
        'language': language if isinstance(language, str) else APP_SETTINGS_DEFAULTS['language'],
        'play_startup_sound': (
            play_startup_sound
            if isinstance(play_startup_sound, bool)
            else APP_SETTINGS_DEFAULTS['play_startup_sound']
        ),
        'play_cleanup_sound': (
            play_cleanup_sound
            if isinstance(play_cleanup_sound, bool)
            else APP_SETTINGS_DEFAULTS['play_cleanup_sound']
        ),
        'compression_defaults': _validated_compression_defaults(settings.get('compression_defaults')),
    }


def save_app_settings(
    *,
    language: str = '',
    play_startup_sound: bool,
    play_cleanup_sound: bool,
    compression_defaults: dict[str, object] | None = None,
    resource_path: Path | None = None,
) -> bool:
    """app_settings セクションだけを更新して JSON へ保存する。

    表示用カタログと同じ JSON を共有しているため、必要部分だけを書き換えて他セクションを
    壊さないことを優先する。
    """
    target_path = resource_path or UI_CATALOGS_PATH
    try:
        payload = _read_ui_catalogs_payload(target_path)
    except RuntimeError:
        return False

    existing_settings = payload.get('app_settings')
    existing_compression_defaults = (
        existing_settings.get('compression_defaults')
        if isinstance(existing_settings, dict)
        else None
    )
    defaults_to_save = (
        existing_compression_defaults
        if compression_defaults is None
        else compression_defaults
    )
    payload['app_settings'] = {
        'language': language,
        'play_startup_sound': bool(play_startup_sound),
        'play_cleanup_sound': bool(play_cleanup_sound),
        'compression_defaults': _validated_compression_defaults(defaults_to_save),
    }

    try:
        target_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    except OSError:
        return False
    return True


def _load_ui_catalogs() -> tuple[str, ...]:
    """UI 表示用の静的カタログを JSON から読み込む。

    文字列カタログを Python コードへベタ書きしないことで、UI 文言と選択肢の追加を
    コード変更なしで追いやすくする。
    """
    payload = _read_ui_catalogs_payload()

    long_edge_presets = payload.get('long_edge_presets')

    if not isinstance(long_edge_presets, list) or not all(isinstance(value, str) for value in long_edge_presets):
        raise RuntimeError('long_edge_presets は文字列配列である必要があります')

    return tuple(long_edge_presets)


LONG_EDGE_PRESETS = _load_ui_catalogs()

# DPI 範囲は UI スライダーと mapper の clamp 基準を揃えるため frontend 側で共有する。
PDF_LOSSY_DPI_RANGE = (36, 600)

# 動画設定の Combobox 選択肢。表示名ではなく backend 値を並べ、表示名は view 側で解決する。
VIDEO_PRESET_CHOICES = ('ultrafast', 'fast', 'medium', 'slow')
VIDEO_LONG_EDGE_CHOICES = ('0', '3840', '1920', '1280', '854')
VIDEO_PRESET_BACKEND_VALUES_BY_CODEC = {
    'libx264': {preset: preset for preset in VIDEO_PRESET_CHOICES},
    'libsvtav1': {
        'ultrafast': '8',
        'fast': '7',
        'medium': '6',
        'slow': '4',
    },
}

# 動画拡張子は backend を正とし、二重定義によるズレを防ぐ。
VIDEO_CLEANUP_EXTENSIONS = {f'.{ext}' for ext in VIDEO_EXTENSIONS}

INPUT_DIR_CLEANUP_EXTENSIONS = {'.pdf', '.jpg', '.jpeg', '.png', '.avif', '.zip'} | VIDEO_CLEANUP_EXTENSIONS
OUTPUT_DIR_CLEANUP_EXTENSIONS = {'.pdf', '.jpg', '.jpeg', '.png', '.avif', '.csv', '.zip'} | VIDEO_CLEANUP_EXTENSIONS

APP_DEFAULT_INPUT_DIR = APP_BASE_DIR / 'input_files'
APP_DEFAULT_OUTPUT_DIR = APP_BASE_DIR / 'output_files'
APP_DEFAULT_WINDOW_SIZE = '850x950'

SOUNDS_DIR = RESOURCE_BASE_DIR / 'sounds'
IMAGES_DIR = RESOURCE_BASE_DIR / 'images'

DEBUG_MODE_DEFAULT = False
COPY_NON_TARGET_FILES_DEFAULT = False
