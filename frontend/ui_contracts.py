from __future__ import annotations

"""frontend の mixin 間で共有する Protocol を定義する。

実体クラス `App` は複数 mixin を合成して構築されるため、各 mixin が必要とする属性を
Protocol で明示しておくと、責務境界と型補完の両方を保ちやすい。
"""

import threading
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Protocol

from backend.contracts import CapabilityReport
from frontend.settings import AppSettings, CompressionDefaults
from frontend.ui_tkinter_widgets import CollapsibleSection


class CompressionRequestAppProtocol(Protocol):
    """圧縮 request 生成に必要な UI 状態だけを切り出した Protocol。"""

    input_dir: tk.StringVar
    output_dir: tk.StringVar
    jpg_quality: tk.IntVar
    png_quality: tk.IntVar
    use_pngquant: tk.BooleanVar
    image_output_format: tk.StringVar
    avif_quality: tk.IntVar
    avif_speed: tk.StringVar
    avif_include_png: tk.BooleanVar
    image_avif_to_jpeg_compat: tk.BooleanVar
    pdf_engine: tk.StringVar
    pdf_mode: tk.StringVar
    pdf_dpi: tk.IntVar
    pdf_jpeg_quality: tk.IntVar
    pdf_png_quality: tk.IntVar
    pdf_ll_linearize: tk.BooleanVar
    pdf_ll_object_streams: tk.BooleanVar
    pdf_ll_clean_metadata: tk.BooleanVar
    pdf_ll_recompress_streams: tk.BooleanVar
    pdf_ll_remove_unreferenced: tk.BooleanVar
    gs_preset: tk.StringVar
    gs_custom_dpi: tk.IntVar
    gs_use_lossless: tk.BooleanVar
    resize_enabled: tk.BooleanVar
    resize_mode: tk.StringVar
    resize_width: tk.StringVar
    resize_height: tk.StringVar
    resize_keep_aspect: tk.BooleanVar
    long_edge_value_str: tk.StringVar
    csv_enable: tk.BooleanVar
    csv_path: tk.StringVar
    extract_zip: tk.BooleanVar
    zip_output_enabled: tk.BooleanVar
    debug_mode: tk.BooleanVar
    copy_non_target_files: tk.BooleanVar
    play_startup_sound: tk.BooleanVar
    play_cleanup_sound: tk.BooleanVar
    ui_language: tk.StringVar
    compression_defaults: CompressionDefaults
    compression_default_vars: dict[str, tk.Variable]
    _compression_defaults_save_after_id: str | None
    _compression_defaults_resetting: bool
    video_enabled: tk.BooleanVar
    video_codec: tk.StringVar
    video_av1_to_h264_compat: tk.BooleanVar
    video_av1_to_h264_compat: tk.BooleanVar
    video_quality: tk.IntVar
    video_preset: tk.StringVar
    video_audio_mode: tk.StringVar
    video_max_long_edge: tk.StringVar


class DropEventProtocol(Protocol):
    """tkinterdnd2 のイベントから利用する最小属性だけを表す Protocol。"""

    data: str


class TkUiControllerHostProtocol(CompressionRequestAppProtocol, Protocol):
    """controller mixin が依存する `App` 側の属性群。

    mixin 間の依存を「`App` 全体」ではなく必要属性集合として表現することで、責務境界と
    型補完を両立する。
    """

    capabilities: CapabilityReport
    threads: list[threading.Thread]
    default_input_dir: str
    default_output_dir: str
    app_settings: AppSettings
    auto_switch_log_tab: tk.BooleanVar
    status_var: tk.StringVar
    stats_var: tk.StringVar
    pdf_engine_status_var: tk.StringVar
    video_engine_status_var: tk.StringVar
    notebook: ttk.Notebook
    log_tab: ttk.Frame
    app_settings_tab: ttk.Frame
    output_settings_tab: ttk.Frame
    start_button: tk.Button
    stop_button: tk.Button
    cleanup_input_button: tk.Button
    cleanup_output_button: tk.Button
    video_enable_check: ttk.Checkbutton
    video_quality_scale: tk.Scale
    video_quality_value_label: ttk.Label
    video_codec_label: ttk.Label
    video_codec_combo: ttk.Combobox
    video_preset_combo: ttk.Combobox
    video_audio_combo: ttk.Combobox
    video_long_edge_combo: ttk.Combobox
    _video_widgets: list[tk.Misc]
    _video_combo_widgets: list[ttk.Combobox]
    _image_normal_widgets: list[tk.Misc]
    _avif_widgets: list[tk.Misc]
    _image_compat_widgets: list[tk.Misc]
    _compat_mode_widgets: list[tk.Misc]
    image_output_combo: ttk.Combobox
    avif_quality_scale: tk.Scale
    avif_speed_combo: ttk.Combobox
    avif_include_png_check: ttk.Checkbutton
    image_compat_check: ttk.Checkbutton
    video_compat_check: ttk.Checkbutton
    video_av1_speed_note: ttk.Label
    _set_widget_tooltip: Callable[[tk.Misc, str], None]
    native_rb: ttk.Radiobutton
    gs_rb: ttk.Radiobutton
    native_frame: ttk.Frame
    gs_frame: ttk.Frame
    lossy_lf: CollapsibleSection
    native_lossless_lf: CollapsibleSection
    gs_lossless_lf: CollapsibleSection
    img_lf: CollapsibleSection
    video_options_section: CollapsibleSection
    _native_lossy_widgets: list[tk.Misc]
    _native_png_quality_widgets: list[tk.Misc]
    _pdf_mode_widgets: list[ttk.Radiobutton]
    dpi_scale: tk.Scale
    jpeg_q_scale: tk.Scale
    pdf_png_q_scale: tk.Scale
    jpeg_note_label: ttk.Label
    pdf_png_method_label: ttk.Label
    pdf_png_fallback_note_label: ttk.Label
    png_engine_note_label: ttk.Label
    _native_lossless_widgets: list[ttk.Checkbutton]
    _gs_custom_dpi_widgets: list[tk.Misc]
    _gs_lossless_widgets: list[ttk.Checkbutton]
    resize_width_entry: ttk.Entry
    resize_height_entry: ttk.Entry
    resize_keep_aspect_chk: ttk.Checkbutton
    resize_mode_manual_rb: ttk.Radiobutton
    resize_mode_long_rb: ttk.Radiobutton
    long_edge_combo: ttk.Combobox
    zip_output_check: ttk.Checkbutton
    progress: ttk.Progressbar
    log_text: tk.Text
    tk: Any

    def after(self, ms: int, func: Callable[[], object] | None = None, *args: object) -> str | None:
        ...

    def after_cancel(self, id: str) -> None:
        ...

    def update_idletasks(self) -> None:
        ...

    def destroy(self) -> None:
        ...

    def _update_accordion_summaries(self) -> None:
        ...

    def _sync_compression_default_displays(self) -> None:
        ...

    def _sync_compression_setting_displays(self) -> None:
        ...