from __future__ import annotations

"""Tkinter の状態変数を初期化する mixin。

Tk 変数の宣言を 1 箇所へ集めることで、view と controller の両方が同じ状態名を前提に
動けるようにする。初期値の責務をここへ寄せ、widget 生成側で既定値を重複定義しない。
"""

import tkinter as tk

from backend.settings import (
    AVIF_QUALITY_DEFAULT,
    AVIF_SPEED_DEFAULT,
    AVIF_TARGET_PNG_DEFAULT,
    GS_DEFAULT_PRESET,
    IMAGE_OUTPUT_FORMAT_DEFAULT,
    PDF_LOSSLESS_OPTIONS_DEFAULT,
    PDF_LOSSY_DPI_DEFAULT,
    PDF_LOSSY_JPEG_QUALITY_DEFAULT,
    PDF_LOSSY_PNG_QUALITY_DEFAULT,
    VIDEO_AUDIO_MODE_DEFAULT,
    VIDEO_CODEC_DEFAULT,
    VIDEO_ENABLED_DEFAULT,
    VIDEO_MAX_LONG_EDGE_DEFAULT,
    VIDEO_PRESET_DEFAULT,
    VIDEO_QUALITY_DEFAULT,
    ZIP_OUTPUT_ENABLED_DEFAULT,
)
from frontend.settings import (
    APP_SETTINGS_DEFAULTS,
    COPY_NON_TARGET_FILES_DEFAULT,
    DEBUG_MODE_DEFAULT,
)
from frontend.i18n import get_current_language, t


class TkUiStateMixin:
    default_input_dir: str
    default_output_dir: str
    app_settings: dict[str, bool | str]

    def initialize_ui_state(self) -> None:
        """画面全体で共有する Tk 変数を用途別に初期化する。

        アプリ設定 JSON の永続値を取り込みつつ、backend 既定値と frontend 既定値を 1 回で
        結合する初期化ポイントでもある。
        """
        app_settings = dict(APP_SETTINGS_DEFAULTS)
        app_settings.update(getattr(self, 'app_settings', {}))

        # 入出力フォルダ関連。
        self.input_dir: tk.StringVar = tk.StringVar(value=self.default_input_dir)
        self.output_dir: tk.StringVar = tk.StringVar(value=self.default_output_dir)

        # PDF エンジンと非可逆設定。
        self.pdf_engine: tk.StringVar = tk.StringVar(value='native')
        self.pdf_mode: tk.StringVar = tk.StringVar(value='both')
        self.pdf_dpi: tk.IntVar = tk.IntVar(value=PDF_LOSSY_DPI_DEFAULT)
        self.pdf_jpeg_quality: tk.IntVar = tk.IntVar(value=PDF_LOSSY_JPEG_QUALITY_DEFAULT)
        self.pdf_png_quality: tk.IntVar = tk.IntVar(value=PDF_LOSSY_PNG_QUALITY_DEFAULT)

        # pikepdf の可逆最適化オプション。
        defaults = PDF_LOSSLESS_OPTIONS_DEFAULT
        self.pdf_ll_linearize: tk.BooleanVar = tk.BooleanVar(value=defaults['linearize'])
        self.pdf_ll_object_streams: tk.BooleanVar = tk.BooleanVar(value=defaults['object_streams'])
        self.pdf_ll_clean_metadata: tk.BooleanVar = tk.BooleanVar(value=defaults['clean_metadata'])
        self.pdf_ll_recompress_streams: tk.BooleanVar = tk.BooleanVar(value=defaults['recompress_streams'])
        self.pdf_ll_remove_unreferenced: tk.BooleanVar = tk.BooleanVar(value=defaults['remove_unreferenced'])

        self.gs_preset: tk.StringVar = tk.StringVar(value=GS_DEFAULT_PRESET)
        self.gs_custom_dpi: tk.IntVar = tk.IntVar(value=PDF_LOSSY_DPI_DEFAULT)
        self.gs_use_lossless: tk.BooleanVar = tk.BooleanVar(value=True)

        # 画像圧縮設定。
        self.jpg_quality: tk.IntVar = tk.IntVar(value=70)
        self.png_quality: tk.IntVar = tk.IntVar(value=70)
        self.use_pngquant: tk.BooleanVar = tk.BooleanVar(value=True)
        self.image_output_format: tk.StringVar = tk.StringVar(value=IMAGE_OUTPUT_FORMAT_DEFAULT)
        self.avif_quality: tk.IntVar = tk.IntVar(value=AVIF_QUALITY_DEFAULT)
        self.avif_speed: tk.StringVar = tk.StringVar(value=str(AVIF_SPEED_DEFAULT))
        self.avif_include_png: tk.BooleanVar = tk.BooleanVar(value=AVIF_TARGET_PNG_DEFAULT)
        self.image_avif_to_jpeg_compat: tk.BooleanVar = tk.BooleanVar(value=False)

        # リサイズ設定。
        self.resize_enabled: tk.BooleanVar = tk.BooleanVar(value=False)
        self.resize_width: tk.StringVar = tk.StringVar(value='0')
        self.resize_height: tk.StringVar = tk.StringVar(value='0')
        self.resize_keep_aspect: tk.BooleanVar = tk.BooleanVar(value=True)
        self.resize_mode: tk.StringVar = tk.StringVar(value='manual')
        self.long_edge_value_str: tk.StringVar = tk.StringVar(value='1024')

        # 動画圧縮設定。品質は UI 専用の 0〜100 で、CRF への変換は mapper が行う。
        self.video_enabled: tk.BooleanVar = tk.BooleanVar(value=VIDEO_ENABLED_DEFAULT)
        self.video_codec: tk.StringVar = tk.StringVar(value=VIDEO_CODEC_DEFAULT)
        self.video_av1_to_h264_compat: tk.BooleanVar = tk.BooleanVar(value=False)
        self.video_quality: tk.IntVar = tk.IntVar(value=VIDEO_QUALITY_DEFAULT)
        self.video_preset: tk.StringVar = tk.StringVar(value=VIDEO_PRESET_DEFAULT)
        self.video_audio_mode: tk.StringVar = tk.StringVar(value=VIDEO_AUDIO_MODE_DEFAULT)
        self.video_max_long_edge: tk.StringVar = tk.StringVar(value=str(VIDEO_MAX_LONG_EDGE_DEFAULT))

        # 出力・ログまわりの補助設定。
        self.csv_enable: tk.BooleanVar = tk.BooleanVar(value=True)
        self.csv_path: tk.StringVar = tk.StringVar(value='')
        self.extract_zip: tk.BooleanVar = tk.BooleanVar(value=True)
        self.zip_output_enabled: tk.BooleanVar = tk.BooleanVar(value=ZIP_OUTPUT_ENABLED_DEFAULT)
        self.debug_mode: tk.BooleanVar = tk.BooleanVar(value=DEBUG_MODE_DEFAULT)
        self.copy_non_target_files: tk.BooleanVar = tk.BooleanVar(value=COPY_NON_TARGET_FILES_DEFAULT)
        self.auto_switch_log_tab: tk.BooleanVar = tk.BooleanVar(value=True)
        self.play_startup_sound: tk.BooleanVar = tk.BooleanVar(value=app_settings['play_startup_sound'])
        self.play_cleanup_sound: tk.BooleanVar = tk.BooleanVar(value=app_settings['play_cleanup_sound'])
        self.ui_language: tk.StringVar = tk.StringVar(value=app_settings['language'] or get_current_language())

        # 画面下部の状態表示。
        self.status_var: tk.StringVar = tk.StringVar(value=t('status_idle'))
