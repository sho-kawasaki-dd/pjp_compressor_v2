from __future__ import annotations

"""Tkinter の状態変数を初期化する mixin。

Tk 変数の宣言を 1 箇所へ集めることで、view と controller の両方が同じ状態名を前提に
動けるようにする。初期値の責務をここへ寄せ、widget 生成側で既定値を重複定義しない。
"""

import tkinter as tk

from backend.settings import (
    IMAGE_OUTPUT_FORMAT_DEFAULT,
    VIDEO_ALLOWED_CODECS,
    ZIP_OUTPUT_ENABLED_DEFAULT,
)
from backend.contracts import CapabilityReport
from frontend.settings import (
    AppSettings,
    APP_SETTINGS_DEFAULTS,
    CompressionDefaults,
    COPY_NON_TARGET_FILES_DEFAULT,
    DEBUG_MODE_DEFAULT,
    factory_compression_defaults,
)
from frontend.i18n import get_current_language, t


class TkUiStateMixin:
    default_input_dir: str
    default_output_dir: str
    app_settings: AppSettings
    capabilities: CapabilityReport
    compression_defaults: CompressionDefaults
    compression_default_vars: dict[str, tk.Variable]

    def initialize_ui_state(self) -> None:
        """画面全体で共有する Tk 変数を用途別に初期化する。

        アプリ設定 JSON の永続値を取り込みつつ、backend 既定値と frontend 既定値を 1 回で
        結合する初期化ポイントでもある。
        """
        stored_settings = getattr(self, 'app_settings', {})
        compression_defaults = factory_compression_defaults()
        if isinstance(stored_settings, dict):
            stored_defaults = stored_settings.get('compression_defaults')
            if isinstance(stored_defaults, dict):
                compression_defaults.update(stored_defaults)
            language = stored_settings.get('language')
            play_startup_sound = stored_settings.get('play_startup_sound')
            play_cleanup_sound = stored_settings.get('play_cleanup_sound')
        else:
            language = None
            play_startup_sound = None
            play_cleanup_sound = None
        if not isinstance(language, str):
            language = APP_SETTINGS_DEFAULTS['language']
        if not isinstance(play_startup_sound, bool):
            play_startup_sound = APP_SETTINGS_DEFAULTS['play_startup_sound']
        if not isinstance(play_cleanup_sound, bool):
            play_cleanup_sound = APP_SETTINGS_DEFAULTS['play_cleanup_sound']

        self.compression_defaults = compression_defaults
        self.compression_default_vars = {}
        for key, value in compression_defaults.items():
            if isinstance(value, bool):
                variable: tk.Variable = tk.BooleanVar(value=value)
            elif isinstance(value, int):
                variable = tk.IntVar(value=value)
            elif isinstance(value, str):
                variable = tk.StringVar(value=value)
            else:
                raise TypeError(f'Unsupported compression default type for {key!r}')
            self.compression_default_vars[key] = variable

        # 入出力フォルダ関連。
        self.input_dir: tk.StringVar = tk.StringVar(value=self.default_input_dir)
        self.output_dir: tk.StringVar = tk.StringVar(value=self.default_output_dir)

        # PDF エンジンと非可逆設定。
        self.pdf_engine: tk.StringVar = tk.StringVar(value=compression_defaults['pdf_engine'])
        self.pdf_mode: tk.StringVar = tk.StringVar(value=compression_defaults['pdf_mode'])
        self.pdf_dpi: tk.IntVar = tk.IntVar(value=compression_defaults['pdf_dpi'])
        self.pdf_jpeg_quality: tk.IntVar = tk.IntVar(value=compression_defaults['pdf_jpeg_quality'])
        self.pdf_png_quality: tk.IntVar = tk.IntVar(value=compression_defaults['pdf_png_quality'])

        # pikepdf の可逆最適化オプション。
        self.pdf_ll_linearize: tk.BooleanVar = tk.BooleanVar(value=compression_defaults['pdf_ll_linearize'])
        self.pdf_ll_object_streams: tk.BooleanVar = tk.BooleanVar(value=compression_defaults['pdf_ll_object_streams'])
        self.pdf_ll_clean_metadata: tk.BooleanVar = tk.BooleanVar(value=compression_defaults['pdf_ll_clean_metadata'])
        self.pdf_ll_recompress_streams: tk.BooleanVar = tk.BooleanVar(value=compression_defaults['pdf_ll_recompress_streams'])
        self.pdf_ll_remove_unreferenced: tk.BooleanVar = tk.BooleanVar(value=compression_defaults['pdf_ll_remove_unreferenced'])

        self.gs_preset: tk.StringVar = tk.StringVar(value=compression_defaults['gs_preset'])
        self.gs_custom_dpi: tk.IntVar = tk.IntVar(value=compression_defaults['pdf_dpi'])
        self.gs_use_lossless: tk.BooleanVar = tk.BooleanVar(value=True)

        # 画像圧縮設定。
        self.jpg_quality: tk.IntVar = tk.IntVar(value=compression_defaults['jpg_quality'])
        self.png_quality: tk.IntVar = tk.IntVar(value=compression_defaults['png_quality'])
        self.use_pngquant: tk.BooleanVar = tk.BooleanVar(value=compression_defaults['use_pngquant'])
        image_output_format = compression_defaults['image_output_format']
        if image_output_format == 'avif' and not self.capabilities.avif_available:
            image_output_format = IMAGE_OUTPUT_FORMAT_DEFAULT
        self.image_output_format: tk.StringVar = tk.StringVar(value=image_output_format)
        self.avif_quality: tk.IntVar = tk.IntVar(value=compression_defaults['avif_quality'])
        self.avif_speed: tk.StringVar = tk.StringVar(value=compression_defaults['avif_speed'])
        self.avif_include_png: tk.BooleanVar = tk.BooleanVar(value=compression_defaults['avif_include_png'])
        self.image_avif_to_jpeg_compat: tk.BooleanVar = tk.BooleanVar(value=False)

        # リサイズ設定。
        self.resize_enabled: tk.BooleanVar = tk.BooleanVar(
            value=compression_defaults['resize_enabled']
        )
        self.resize_width: tk.StringVar = tk.StringVar(
            value=compression_defaults['resize_width']
        )
        self.resize_height: tk.StringVar = tk.StringVar(
            value=compression_defaults['resize_height']
        )
        self.resize_keep_aspect: tk.BooleanVar = tk.BooleanVar(
            value=compression_defaults['resize_keep_aspect']
        )
        self.resize_mode: tk.StringVar = tk.StringVar(
            value=compression_defaults['resize_mode']
        )
        self.long_edge_value_str: tk.StringVar = tk.StringVar(
            value=compression_defaults['resize_long_edge']
        )

        # 動画圧縮設定。品質は UI 専用の 0〜100 で、CRF への変換は mapper が行う。
        self.video_enabled: tk.BooleanVar = tk.BooleanVar(value=compression_defaults['video_enabled'])
        video_codec = compression_defaults['video_codec']
        if video_codec not in VIDEO_ALLOWED_CODECS or (
            video_codec == 'libx264' and not self.capabilities.h264_encode_available
        ) or (
            video_codec == 'libsvtav1' and not self.capabilities.av1_encode_available
        ):
            if self.capabilities.h264_encode_available:
                video_codec = 'libx264'
            elif self.capabilities.av1_encode_available:
                video_codec = 'libsvtav1'
        self.video_codec: tk.StringVar = tk.StringVar(value=video_codec)
        self.video_av1_to_h264_compat: tk.BooleanVar = tk.BooleanVar(value=False)
        self.video_quality: tk.IntVar = tk.IntVar(value=compression_defaults['video_quality'])
        self.video_preset: tk.StringVar = tk.StringVar(value=compression_defaults['video_preset'])
        self.video_audio_mode: tk.StringVar = tk.StringVar(value=compression_defaults['video_audio_mode'])
        self.video_max_long_edge: tk.StringVar = tk.StringVar(value=compression_defaults['video_max_long_edge'])

        # 出力・ログまわりの補助設定。
        self.csv_enable: tk.BooleanVar = tk.BooleanVar(value=True)
        self.csv_path: tk.StringVar = tk.StringVar(value='')
        self.extract_zip: tk.BooleanVar = tk.BooleanVar(value=True)
        self.zip_output_enabled: tk.BooleanVar = tk.BooleanVar(value=ZIP_OUTPUT_ENABLED_DEFAULT)
        self.debug_mode: tk.BooleanVar = tk.BooleanVar(value=DEBUG_MODE_DEFAULT)
        self.copy_non_target_files: tk.BooleanVar = tk.BooleanVar(value=COPY_NON_TARGET_FILES_DEFAULT)
        self.auto_switch_log_tab: tk.BooleanVar = tk.BooleanVar(value=True)
        self.play_startup_sound: tk.BooleanVar = tk.BooleanVar(value=play_startup_sound)
        self.play_cleanup_sound: tk.BooleanVar = tk.BooleanVar(value=play_cleanup_sound)
        self.ui_language: tk.StringVar = tk.StringVar(value=language or get_current_language())

        # 画面下部の状態表示。
        self.status_var: tk.StringVar = tk.StringVar(value=t('status_idle'))
