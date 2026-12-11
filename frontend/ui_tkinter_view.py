from __future__ import annotations

"""Tkinter 画面のレイアウト構築を担当する mixin。

この mixin は widget の生成順序とレイアウト構造だけを持ち、イベント判断や backend
 連携は controller へ委ねる。表示ロジックをここへ閉じ込めることで、controller が
 「どの widget をどう並べるか」まで知る必要をなくしている。
"""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Literal, Protocol, cast

from backend.contracts import CapabilityReport
from frontend.i18n import t
from frontend.settings import (
    CompressionDefaults,
    LONG_EDGE_PRESETS,
    PDF_LOSSY_DPI_RANGE,
    VIDEO_LONG_EDGE_CHOICES,
    VIDEO_PRESET_CHOICES,
)
from frontend.ui_tkinter_mapper import quality_to_crf
from frontend.ui_tkinter_widgets import CollapsibleSection


class _DndEntryProtocol(Protocol):
    """D&D 対応 Entry が持つ最小 API を表す Protocol。"""

    def drop_target_register(self, *dnd_types: object) -> object:
        ...

    def dnd_bind(self, sequence: str, func: Callable[..., object]) -> object:
        ...


class TkUiViewMixin:
    dnd_available: bool
    DND_FILES: str
    capabilities: CapabilityReport

    input_dir: tk.StringVar
    output_dir: tk.StringVar
    pdf_engine: tk.StringVar
    pdf_mode: tk.StringVar
    pdf_dpi: tk.IntVar
    pdf_jpeg_quality: tk.IntVar
    pdf_png_quality: tk.IntVar
    gs_preset: tk.StringVar
    gs_custom_dpi: tk.IntVar
    gs_use_lossless: tk.BooleanVar
    jpg_quality: tk.IntVar
    png_quality: tk.IntVar
    use_pngquant: tk.BooleanVar
    image_output_format: tk.StringVar
    avif_quality: tk.IntVar
    avif_speed: tk.StringVar
    avif_include_png: tk.BooleanVar
    image_avif_to_jpeg_compat: tk.BooleanVar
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
    copy_non_target_files: tk.BooleanVar
    auto_switch_log_tab: tk.BooleanVar
    play_startup_sound: tk.BooleanVar
    play_cleanup_sound: tk.BooleanVar
    ui_language: tk.StringVar
    status_var: tk.StringVar
    pdf_ll_linearize: tk.BooleanVar
    pdf_ll_object_streams: tk.BooleanVar
    pdf_ll_clean_metadata: tk.BooleanVar
    pdf_ll_recompress_streams: tk.BooleanVar
    pdf_ll_remove_unreferenced: tk.BooleanVar
    video_enabled: tk.BooleanVar
    video_codec: tk.StringVar
    video_av1_to_h264_compat: tk.BooleanVar
    video_quality: tk.IntVar
    video_preset: tk.StringVar
    video_audio_mode: tk.StringVar
    video_max_long_edge: tk.StringVar
    compression_defaults: CompressionDefaults
    compression_default_vars: dict[str, tk.Variable]

    choose_input: Callable[[], None]
    cleanup_input: Callable[[], None]
    choose_output: Callable[[], None]
    cleanup_output: Callable[[], None]
    _on_drop_input: Callable[[object], None]
    _update_pdf_controls: Callable[[], None]
    _update_resize_controls: Callable[[], None]
    _update_zip_output_controls: Callable[[], None]
    _update_video_controls: Callable[[], None]
    _update_conversion_controls: Callable[[], None]
    _save_app_settings: Callable[[], bool]
    _on_compression_default_changed: Callable[..., None]
    _reset_compression_defaults: Callable[[], None]
    _choose_csv_path: Callable[[], None]
    start_compress: Callable[[], None]
    stop_compress: Callable[[], None]
    on_exit: Callable[[], None]

    main_canvas: tk.Canvas
    main_scrollbar: ttk.Scrollbar
    main_container: ttk.Frame
    main_container_window: int
    input_entry: ttk.Entry
    notebook: ttk.Notebook
    settings_tab: ttk.Frame
    output_settings_tab: ttk.Frame
    log_tab: ttk.Frame
    app_settings_tab: ttk.Frame
    start_button: tk.Button
    stop_button: tk.Button
    cleanup_input_button: tk.Button
    cleanup_output_button: tk.Button
    video_engine_status_var: tk.StringVar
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
    native_rb: ttk.Radiobutton
    gs_rb: ttk.Radiobutton
    pdf_engine_status_var: tk.StringVar
    native_frame: ttk.Frame
    gs_frame: ttk.Frame
    lossy_lf: CollapsibleSection
    native_lossless_lf: CollapsibleSection
    gs_lossless_lf: CollapsibleSection
    img_lf: CollapsibleSection
    video_options_section: CollapsibleSection
    compression_default_avif_quality_scale: tk.Scale
    compression_default_video_quality_scale: tk.Scale
    _native_lossy_widgets: list[tk.Widget]
    _native_png_quality_widgets: list[tk.Widget]
    dpi_val_label: ttk.Label
    dpi_scale: tk.Scale
    jpeg_q_val_label: ttk.Label
    jpeg_q_scale: tk.Scale
    pdf_png_q_val_label: ttk.Label
    pdf_png_q_scale: tk.Scale
    jpeg_note_label: ttk.Label
    pdf_png_fallback_note_label: ttk.Label
    _native_ll_frame: ttk.Frame
    _native_lossless_widgets: list[ttk.Checkbutton]
    _gs_preset_widgets: list[ttk.Radiobutton]
    gs_dpi_val_label: ttk.Label
    gs_dpi_scale: tk.Scale
    _gs_custom_dpi_widgets: list[tk.Widget]
    gs_use_lossless_cb: ttk.Checkbutton
    _gs_ll_frame: ttk.Frame
    _gs_lossless_widgets: list[ttk.Checkbutton]
    jpg_quality_label: ttk.Label
    png_quality_label: ttk.Label
    pngquant_check: ttk.Checkbutton
    resize_mode_manual_rb: ttk.Radiobutton
    resize_width_entry: ttk.Entry
    resize_height_entry: ttk.Entry
    resize_keep_aspect_chk: ttk.Checkbutton
    resize_mode_long_rb: ttk.Radiobutton
    long_edge_combo: ttk.Combobox
    zip_output_check: ttk.Checkbutton
    stats_var: tk.StringVar
    progress: ttk.Progressbar
    log_text: tk.Text

    def build_layout(self) -> None:
        """メイン画面全体を上から順に組み立てる。"""
        self._build_root_scroll_container()
        self._build_folder_section()
        self._build_notebook()
        self._build_action_buttons()
        self._bind_root_mousewheel()

    def _as_tk_master(self) -> tk.Misc:
        """複数継承された `self` を Tk の親 widget として扱うための型補助。"""
        return cast(tk.Misc, self)

    def _build_root_scroll_container(self):
        """縦長レイアウトでも扱いやすいスクロール可能コンテナを作る。

        Notebook と複数の設定セクションを 1 画面へ収めるため、root 直下を Canvas + Frame
        構成にして全体スクロールを実現する。個々の子 widget へ個別スクロールを持たせる
        より、状態管理が単純になる。
        """
        root_frame = ttk.Frame(self._as_tk_master())
        root_frame.pack(fill='both', expand=True)

        self.main_canvas = tk.Canvas(root_frame, highlightthickness=0)
        self.main_canvas.pack(side='left', fill='both', expand=True)

        self.main_scrollbar = ttk.Scrollbar(root_frame, orient='vertical', command=self.main_canvas.yview)
        self.main_scrollbar.pack(side='right', fill='y')
        self.main_canvas.configure(yscrollcommand=self.main_scrollbar.set)

        self.main_container = ttk.Frame(self.main_canvas)
        self.main_container_window = self.main_canvas.create_window((0, 0), window=self.main_container, anchor='nw')

        self.main_container.bind('<Configure>', self._on_main_container_configure)
        self.main_canvas.bind('<Configure>', self._on_main_canvas_configure)

    def _on_main_container_configure(self, _event):
        """内部フレームの実サイズ変化に追随して scrollregion を更新する。"""
        self.main_canvas.configure(scrollregion=self.main_canvas.bbox('all'))

    def _on_main_canvas_configure(self, event):
        """Canvas 幅に合わせて内部コンテナ幅を同期し、横方向の崩れを防ぐ。"""
        self.main_canvas.itemconfigure(self.main_container_window, width=event.width)

    def _bind_root_mousewheel(self):
        """どの子 widget 上にいても画面全体をスクロールできるようにする。"""
        self._as_tk_master().bind_all('<MouseWheel>', self._on_root_mousewheel, add='+')

    def _on_root_mousewheel(self, event):
        """ルート全体のマウスホイールをスクロールコンテナへ中継する。

        ログ Text は独自スクロールを持つため、そこだけは root 側のホイール処理から除外し、
        画面全体スクロールと干渉しないようにする。
        """
        # Keep Text widget wheel behavior unchanged (log area scrolls itself).
        target = self._as_tk_master().winfo_containing(event.x_root, event.y_root)
        if target is not None and self._is_inside_widget(target, self.log_text):
            return

        delta = event.delta
        if delta == 0:
            return
        steps = int(-delta / 120)
        if steps == 0:
            steps = -1 if delta > 0 else 1
        self.main_canvas.yview_scroll(steps, 'units')

    def _is_inside_widget(self, child, parent) -> bool:
        """widget 親子関係をたどって、対象 widget 配下かどうかを判定する。"""
        widget = child
        while widget is not None:
            if widget == parent:
                return True
            try:
                parent_name = widget.winfo_parent()
            except Exception:
                return False
            if not parent_name:
                return False
            try:
                widget = widget.nametowidget(parent_name)
            except Exception:
                return False
        return False

    def _build_folder_section(self):
        """入出力フォルダ選択と D&D 導線をまとめて配置する。"""
        folder_frame = ttk.Frame(self.main_container)
        folder_frame.pack(fill='x', padx=14, pady=(12, 8))

        row_in = ttk.Frame(folder_frame)
        row_in.pack(fill='x', pady=4)
        ttk.Label(row_in, text=t('label_input_folder')).pack(side='left')
        self.input_entry = ttk.Entry(row_in, textvariable=self.input_dir, width=45)
        self.input_entry.pack(side='left', padx=8)
        ttk.Button(row_in, text=t('btn_select'), command=self.choose_input).pack(side='left', padx=4)
        self.cleanup_input_button = tk.Button(row_in, text=t('btn_cleanup'), command=self.cleanup_input, bg='#d0f6ff')
        self.cleanup_input_button.pack(side='left', padx=4)

        if self.dnd_available:
            dnd_input_entry = cast(_DndEntryProtocol, self.input_entry)
            dnd_input_entry.drop_target_register(self.DND_FILES)
            dnd_input_entry.dnd_bind('<<Drop>>', self._on_drop_input)
            ttk.Label(row_in, text=t('folder_dnd_available'), foreground='gray').pack(side='left', padx=6)
        else:
            ttk.Label(row_in, text=t('folder_dnd_unavailable'), foreground='gray').pack(side='left', padx=6)

        row_out = ttk.Frame(folder_frame)
        row_out.pack(fill='x', pady=4)
        ttk.Label(row_out, text=t('label_output_folder')).pack(side='left')
        ttk.Entry(row_out, textvariable=self.output_dir, width=45).pack(side='left', padx=8)
        ttk.Button(row_out, text=t('btn_select'), command=self.choose_output).pack(side='left', padx=4)
        self.cleanup_output_button = tk.Button(row_out, text=t('btn_cleanup'), command=self.cleanup_output, bg='#ffcaca')
        self.cleanup_output_button.pack(side='left', padx=4)

    def _build_notebook(self):
        """圧縮設定、出力設定、アプリ設定、ログの 4 タブを作成する。"""
        self.notebook = ttk.Notebook(self.main_container)
        self.notebook.pack(fill='both', expand=True, padx=14, pady=8)

        self.settings_tab = ttk.Frame(self.notebook)
        self.output_settings_tab = ttk.Frame(self.notebook)
        self.app_settings_tab = ttk.Frame(self.notebook)
        self.log_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_tab, text=f' {t("tab_compression")} ')
        self.notebook.add(self.output_settings_tab, text=f' {t("tab_output")} ')
        self.notebook.add(self.app_settings_tab, text=f' {t("tab_settings")} ')
        self.notebook.add(self.log_tab, text=f' {t("tab_log")} ')

        for tab, build in (
            (self.settings_tab, self._build_settings_tab),
            (self.output_settings_tab, self._build_output_section),
            (self.app_settings_tab, self._build_app_settings_tab),
            (self.log_tab, self._build_log_tab),
        ):
            content = ttk.Frame(tab)
            # Keep the content's natural height independent of the notebook's current height.
            content.place(x=0, y=0, relwidth=1)
            build(content)
            content.bind('<Configure>', self._on_notebook_content_configure)

        self.notebook.bind('<<NotebookTabChanged>>', self._on_notebook_content_configure)
        self.notebook.after_idle(self._resize_notebook_to_selected_tab)

    def _on_notebook_content_configure(self, _event) -> None:
        self.notebook.after_idle(self._resize_notebook_to_selected_tab)

    def _resize_notebook_to_selected_tab(self) -> None:
        selected = self.notebook.select()
        if selected:
            tab = self.notebook.nametowidget(selected)
            content = tab.winfo_children()[0]
            self.notebook.configure(height=content.winfo_reqheight())

    def _build_app_settings_tab(self, parent):
        """アプリ全体の動作設定を構築する。"""
        app_outer = tk.LabelFrame(
            parent,
            text=f' {t("section_app_settings")} ',
            bg='#f8f7ef',
            fg='black',
            bd=1,
            relief='solid',
        )
        app_outer.pack(fill='x', padx=8, pady=(8, 5))
        app_container = ttk.Frame(app_outer)
        app_container.pack(fill='x', padx=8, pady=(5, 8))

        startup_row = ttk.Frame(app_container)
        startup_row.pack(fill='x', padx=5, pady=4)
        ttk.Checkbutton(
            startup_row,
            text=t('app_settings_startup_sound'),
            variable=self.play_startup_sound,
            command=self._save_app_settings,
        ).pack(side='left')
        ttk.Label(
            startup_row,
            text=t('app_settings_startup_sound_note'),
            foreground='gray',
        ).pack(side='left', padx=(8, 0))

        cleanup_row = ttk.Frame(app_container)
        cleanup_row.pack(fill='x', padx=5, pady=4)
        ttk.Checkbutton(
            cleanup_row,
            text=t('app_settings_cleanup_sound'),
            variable=self.play_cleanup_sound,
            command=self._save_app_settings,
        ).pack(side='left')
        ttk.Label(
            cleanup_row,
            text=t('app_settings_cleanup_sound_note'),
            foreground='gray',
        ).pack(side='left', padx=(8, 0))

        language_outer = ttk.LabelFrame(app_container, text=t('section_language_settings'))
        language_outer.pack(fill='x', padx=5, pady=(8, 4))

        language_row = ttk.Frame(language_outer)
        language_row.pack(fill='x', padx=8, pady=6)
        ttk.Radiobutton(
            language_row,
            text=t('language_option_ja'),
            variable=self.ui_language,
            value='ja',
            command=self._save_app_settings,
        ).pack(side='left', padx=(0, 12))
        ttk.Radiobutton(
            language_row,
            text=t('language_option_en'),
            variable=self.ui_language,
            value='en',
            command=self._save_app_settings,
        ).pack(side='left')

        ttk.Label(
            language_outer,
            text=t('language_restart_note'),
            foreground='gray',
        ).pack(fill='x', padx=10, pady=(0, 6))

        self._build_compression_defaults_section(app_container)

        ttk.Label(
            app_container,
            text=t('app_copyright_notice'),
            foreground='gray',
        ).pack(anchor='e', padx=5, pady=(8, 0))

    def _build_compression_defaults_section(self, parent: ttk.Frame) -> None:
        """Create independent controls for the startup compression defaults."""
        defaults_outer = ttk.LabelFrame(parent, text=t('section_compression_defaults'))
        self.compression_defaults_section = defaults_outer
        defaults_outer.pack(fill='x', padx=5, pady=(8, 4))
        ttk.Label(
            defaults_outer,
            text=t('compression_defaults_note'),
            foreground='gray',
            wraplength=760,
            justify='left',
        ).pack(fill='x', padx=8, pady=(6, 2))
        defaults_container = ttk.Frame(defaults_outer)
        defaults_container.pack(fill='x', padx=5, pady=(2, 5))

        pdf_frame = ttk.LabelFrame(defaults_container, text=t('section_pdf_settings'))
        pdf_frame.pack(fill='x', padx=4, pady=3)
        self._build_compression_default_pdf_controls(pdf_frame)

        image_frame = ttk.LabelFrame(defaults_container, text=t('section_image_settings'))
        image_frame.pack(fill='x', padx=4, pady=3)
        self._build_compression_default_image_controls(image_frame)

        video_frame = ttk.LabelFrame(defaults_container, text=t('section_video_settings'))
        video_frame.pack(fill='x', padx=4, pady=3)
        self._build_compression_default_video_controls(video_frame)

        ttk.Button(
            defaults_container,
            text=t('btn_reset_compression_defaults'),
            command=self._reset_compression_defaults,
        ).pack(anchor='w', padx=4, pady=(5, 2))
        self._sync_compression_default_displays()

    def _compression_default_var(self, key: str) -> tk.Variable:
        return self.compression_default_vars[key]

    def _compression_default_string_var(self, key: str) -> tk.StringVar:
        return cast(tk.StringVar, self._compression_default_var(key))

    def _compression_default_int_var(self, key: str) -> tk.IntVar:
        return cast(tk.IntVar, self._compression_default_var(key))

    def _trace_compression_default(self, key: str) -> None:
        self._compression_default_var(key).trace_add(
            'write',
            lambda *_args, changed_key=key: self._on_compression_default_changed(changed_key),
        )

    def _build_compression_default_pdf_controls(self, parent: ttk.LabelFrame) -> None:
        engine_row = ttk.Frame(parent)
        engine_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(engine_row, text=t('label_engine')).pack(side='left')
        self.compression_default_pdf_engine_radios = []
        for value, label_key in (('native', 'engine_native'), ('gs', 'engine_ghostscript')):
            radio = ttk.Radiobutton(
                engine_row,
                text=t(label_key),
                variable=self._compression_default_var('pdf_engine'),
                value=value,
            )
            radio.pack(side='left', padx=(10, 5))
            self.compression_default_pdf_engine_radios.append(radio)
        self._trace_compression_default('pdf_engine')
        if not self.capabilities.ghostscript_available:
            self.compression_default_pdf_engine_radios[1].configure(state='disabled')
            ttk.Label(
                engine_row,
                text=t('compression_defaults_ghostscript_unavailable'),
                foreground='gray',
            ).pack(side='left', padx=5)

        mode_row = ttk.Frame(parent)
        mode_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(mode_row, text=t('label_mode')).pack(side='left')
        mode_var = self._compression_default_var('pdf_mode')
        for value in ('lossy', 'lossless', 'both'):
            ttk.Radiobutton(
                mode_row,
                text=t(f'pdf_mode.{value}'),
                variable=mode_var,
                value=value,
            ).pack(side='left', padx=(10, 3))
        self._trace_compression_default('pdf_mode')

        self._compression_default_scale(
            parent,
            'label_dpi',
            'pdf_dpi',
            PDF_LOSSY_DPI_RANGE[0],
            PDF_LOSSY_DPI_RANGE[1],
            with_entry=True,
        )
        preset_row = ttk.Frame(parent)
        preset_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(preset_row, text=t('label_preset')).pack(side='left')
        preset_grid = ttk.Frame(preset_row)
        preset_grid.pack(side='left', padx=(8, 0))
        self.compression_default_gs_preset_radios = []
        gs_preset = self._compression_default_var('gs_preset')
        for index, value in enumerate(('screen', 'ebook', 'printer', 'prepress', 'default', 'custom')):
            radio = ttk.Radiobutton(
                preset_grid,
                text=t(f'gs_preset.{value}'),
                variable=gs_preset,
                value=value,
            )
            row, column = divmod(index, 2)
            radio.grid(row=row, column=column, sticky='w', padx=(0, 14), pady=1)
            self.compression_default_gs_preset_radios.append(radio)
        self._trace_compression_default('gs_preset')
        self._compression_default_scale(parent, 'label_jpeg_quality', 'pdf_jpeg_quality', 1, 100)
        self._compression_default_scale(parent, 'label_png_quality', 'pdf_png_quality', 0, 100)
        for key, label_key in (
            ('pdf_ll_linearize', 'pdf_lossless.linearize'),
            ('pdf_ll_object_streams', 'pdf_lossless.object_streams'),
            ('pdf_ll_clean_metadata', 'pdf_lossless.clean_metadata'),
            ('pdf_ll_recompress_streams', 'pdf_lossless.recompress_streams'),
            ('pdf_ll_remove_unreferenced', 'pdf_lossless.remove_unreferenced'),
        ):
            variable = self._compression_default_var(key)
            ttk.Checkbutton(parent, text=t(label_key), variable=variable).pack(anchor='w', padx=8, pady=1)
            self._trace_compression_default(key)

    def _build_compression_default_image_controls(self, parent: ttk.LabelFrame) -> None:
        format_row = ttk.Frame(parent)
        format_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(format_row, text=t('label_image_output_format')).pack(side='left')
        self.compression_default_image_format_display = tk.StringVar()
        self.compression_default_image_format_combo = ttk.Combobox(
            format_row,
            textvariable=self.compression_default_image_format_display,
            state='readonly',
            width=18,
        )
        self.compression_default_image_format_combo.pack(side='left', padx=(8, 0))
        self.compression_default_image_format_combo.bind(
            '<<ComboboxSelected>>', self._on_compression_default_image_format_selected
        )
        self._trace_compression_default('image_output_format')
        if not self.capabilities.avif_available:
            ttk.Label(
                format_row,
                text=t('capability_avif_unavailable'),
                foreground='gray',
            ).pack(side='left', padx=6)

        self._compression_default_scale(parent, 'label_avif_quality', 'avif_quality', 0, 100)
        if not self.capabilities.avif_available:
            self.compression_default_avif_quality_scale.configure(state='disabled')
        speed_row = ttk.Frame(parent)
        speed_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(speed_row, text=t('label_avif_speed')).pack(side='left')
        self.compression_default_avif_speed_combo = ttk.Combobox(
            speed_row,
            textvariable=self._compression_default_var('avif_speed'),
            values=tuple(str(speed) for speed in range(11)),
            state='readonly',
            width=6,
        )
        self.compression_default_avif_speed_combo.pack(side='left', padx=(8, 0))
        self._trace_compression_default('avif_speed')
        include_png = self._compression_default_var('avif_include_png')
        self.compression_default_avif_include_png_check = ttk.Checkbutton(
            speed_row,
            text=t('checkbox_avif_include_png'),
            variable=include_png,
        )
        self.compression_default_avif_include_png_check.pack(side='left', padx=(12, 0))
        self._trace_compression_default('avif_include_png')
        if not self.capabilities.avif_available:
            self.compression_default_avif_speed_combo.configure(state='disabled')
            self.compression_default_avif_include_png_check.configure(state='disabled')

        self._compression_default_scale(parent, 'label_jpg_quality', 'jpg_quality', 1, 100)
        self._compression_default_scale(parent, 'label_png_quality', 'png_quality', 0, 100)
        pngquant_row = ttk.Frame(parent)
        pngquant_row.pack(fill='x', padx=5, pady=2)
        pngquant = self._compression_default_var('use_pngquant')
        self.compression_default_pngquant_check = ttk.Checkbutton(
            pngquant_row,
            text=t('checkbox_pngquant'),
            variable=pngquant,
        )
        self.compression_default_pngquant_check.pack(side='left')
        self._trace_compression_default('use_pngquant')
        if not self.capabilities.pngquant_available:
            self.compression_default_pngquant_check.configure(state='disabled')
            ttk.Label(
                pngquant_row,
                text=t('note_pngquant_unavailable'),
                foreground='gray',
            ).pack(side='left', padx=8)

        resize_outer = ttk.LabelFrame(parent, text=f' {t("section_resize_settings")} ')
        resize_outer.pack(fill='x', padx=8, pady=(5, 2))
        enable_resize = self._compression_default_var('resize_enabled')
        self.compression_default_resize_enable_check = ttk.Checkbutton(
            resize_outer,
            text=t('checkbox_enable_resize'),
            variable=enable_resize,
        )
        self.compression_default_resize_enable_check.pack(anchor='w', padx=5, pady=2)
        self._trace_compression_default('resize_enabled')

        resize_mode = self._compression_default_var('resize_mode')
        manual_row = ttk.Frame(resize_outer)
        manual_row.pack(fill='x', padx=5, pady=2)
        self.compression_default_resize_manual_rb = ttk.Radiobutton(
            manual_row,
            text=t('resize_mode.manual'),
            variable=resize_mode,
            value='manual',
        )
        self.compression_default_resize_manual_rb.pack(side='left')
        ttk.Label(manual_row, text=t('label_width')).pack(side='left', padx=(10, 2))
        self.compression_default_resize_width_entry = ttk.Entry(
            manual_row,
            textvariable=self._compression_default_string_var('resize_width'),
            width=6,
        )
        self.compression_default_resize_width_entry.pack(side='left')
        ttk.Label(manual_row, text=t('label_height')).pack(side='left', padx=(10, 2))
        self.compression_default_resize_height_entry = ttk.Entry(
            manual_row,
            textvariable=self._compression_default_string_var('resize_height'),
            width=6,
        )
        self.compression_default_resize_height_entry.pack(side='left')
        self.compression_default_resize_keep_aspect_check = ttk.Checkbutton(
            manual_row,
            text=t('checkbox_keep_aspect'),
            variable=self._compression_default_var('resize_keep_aspect'),
        )
        self.compression_default_resize_keep_aspect_check.pack(side='left', padx=(12, 0))
        self._trace_compression_default('resize_mode')
        self._trace_compression_default('resize_width')
        self._trace_compression_default('resize_height')
        self._trace_compression_default('resize_keep_aspect')

        long_edge_row = ttk.Frame(resize_outer)
        long_edge_row.pack(fill='x', padx=5, pady=2)
        self.compression_default_resize_long_rb = ttk.Radiobutton(
            long_edge_row,
            text=t('resize_mode.long_edge'),
            variable=resize_mode,
            value='long_edge',
        )
        self.compression_default_resize_long_rb.pack(side='left')
        ttk.Label(long_edge_row, text=t('label_long_edge')).pack(side='left', padx=(10, 2))
        self.compression_default_resize_long_edge_combo = ttk.Combobox(
            long_edge_row,
            textvariable=self._compression_default_string_var('resize_long_edge'),
            values=LONG_EDGE_PRESETS,
            state='readonly',
            width=8,
        )
        self.compression_default_resize_long_edge_combo.pack(side='left')
        self._trace_compression_default('resize_long_edge')

    def _build_compression_default_video_controls(self, parent: ttk.LabelFrame) -> None:
        enabled = self._compression_default_var('video_enabled')
        self.compression_default_video_enable_check = ttk.Checkbutton(
            parent,
            text=t('checkbox_video_enable'),
            variable=enabled,
        )
        self.compression_default_video_enable_check.pack(anchor='w', padx=8, pady=2)
        self._trace_compression_default('video_enabled')

        self._compression_default_scale(parent, 'label_video_quality', 'video_quality', 0, 100)

        codec_row = ttk.Frame(parent)
        codec_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(codec_row, text=t('label_video_codec')).pack(side='left')
        available_codecs = {
            codec: t(f'video_codec.{codec}')
            for codec, available in (
                ('libx264', self.capabilities.h264_encode_available),
                ('libsvtav1', self.capabilities.av1_encode_available),
            )
            if available
        }
        self._compression_default_video_codec_labels = {
            codec: t(f'video_codec.{codec}') for codec in ('libx264', 'libsvtav1')
        }
        self._compression_default_available_video_codecs = available_codecs
        self.compression_default_video_codec_display = tk.StringVar()
        self.compression_default_video_codec_combo = ttk.Combobox(
            codec_row,
            textvariable=self.compression_default_video_codec_display,
            values=list(available_codecs.values()),
            state='readonly',
            width=24,
        )
        self.compression_default_video_codec_combo.pack(side='left', padx=(8, 0))
        self.compression_default_video_codec_combo.bind(
            '<<ComboboxSelected>>', self._on_compression_default_video_codec_selected
        )
        self._trace_compression_default('video_codec')
        for _, available, reason_key in (
            ('libx264', self.capabilities.h264_encode_available, 'capability_h264_unavailable'),
            ('libsvtav1', self.capabilities.av1_encode_available, 'capability_av1_encode_unavailable'),
        ):
            if not available:
                ttk.Label(codec_row, text=t(reason_key), foreground='gray').pack(side='left', padx=6)

        preset_row = ttk.Frame(parent)
        preset_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(preset_row, text=t('label_video_preset')).pack(side='left')
        self.compression_default_video_preset_display = tk.StringVar()
        self.compression_default_video_preset_combo = ttk.Combobox(
            preset_row,
            textvariable=self.compression_default_video_preset_display,
            state='readonly',
            width=12,
        )
        self.compression_default_video_preset_combo.pack(side='left', padx=(8, 0))
        self.compression_default_video_preset_combo.bind(
            '<<ComboboxSelected>>', self._on_compression_default_video_preset_selected
        )
        self._trace_compression_default('video_preset')

        audio_row = ttk.Frame(parent)
        audio_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(audio_row, text=t('label_video_audio')).pack(side='left')
        self.compression_default_video_audio_display = tk.StringVar()
        self.compression_default_video_audio_combo = ttk.Combobox(
            audio_row,
            textvariable=self.compression_default_video_audio_display,
            values=list(self._video_audio_labels().values()),
            state='readonly',
            width=44,
        )
        self.compression_default_video_audio_combo.pack(side='left', padx=(8, 0))
        self.compression_default_video_audio_combo.bind(
            '<<ComboboxSelected>>', self._on_compression_default_video_audio_selected
        )
        self._trace_compression_default('video_audio_mode')

        edge_row = ttk.Frame(parent)
        edge_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(edge_row, text=t('label_video_long_edge')).pack(side='left')
        self.compression_default_video_edge_display = tk.StringVar()
        self.compression_default_video_edge_combo = ttk.Combobox(
            edge_row,
            textvariable=self.compression_default_video_edge_display,
            values=list(self._video_long_edge_labels().values()),
            state='readonly',
            width=12,
        )
        self.compression_default_video_edge_combo.pack(side='left', padx=(8, 0))
        self.compression_default_video_edge_combo.bind(
            '<<ComboboxSelected>>', self._on_compression_default_video_edge_selected
        )
        self._trace_compression_default('video_max_long_edge')

        if not (
            self.capabilities.ffprobe_available
            and (self.capabilities.h264_encode_available or self.capabilities.av1_encode_available)
        ):
            reason = t('capability_video_unavailable')
            ttk.Label(parent, text=reason, foreground='gray').pack(anchor='w', padx=8, pady=2)
            self.compression_default_video_enable_check.configure(state='disabled')
            self.compression_default_video_quality_scale.configure(state='disabled')
            for widget in (
                self.compression_default_video_codec_combo,
                self.compression_default_video_preset_combo,
                self.compression_default_video_audio_combo,
                self.compression_default_video_edge_combo,
            ):
                widget.configure(state='disabled')

    def _compression_default_scale(
        self,
        parent: ttk.LabelFrame,
        label_key: str,
        key: str,
        minimum: int,
        maximum: int,
        *,
        with_entry: bool = False,
    ) -> None:
        row = ttk.Frame(parent)
        row.pack(fill='x', padx=5, pady=2)
        ttk.Label(row, text=t(label_key)).pack(side='left')
        if with_entry:
            entry_var = tk.StringVar(value=str(self._compression_default_var(key).get()))
            value_widget: ttk.Entry | ttk.Label = ttk.Entry(row, textvariable=entry_var, width=6)
            value_widget.pack(side='left', padx=5)
            value_widget.bind(
                '<Return>',
                lambda _event: self._commit_compression_default_entry(key, minimum, maximum),
            )
            value_widget.bind(
                '<FocusOut>',
                lambda _event: self._commit_compression_default_entry(key, minimum, maximum),
            )
            setattr(self, f'compression_default_{key}_entry', value_widget)
            setattr(self, f'compression_default_{key}_entry_var', entry_var)
        else:
            value_widget = ttk.Label(
                row,
                text=str(self._compression_default_var(key).get()),
                width=5,
            )
            value_widget.pack(side='left', padx=5)
        scale = tk.Scale(
            row,
            from_=minimum,
            to=maximum,
            orient='horizontal',
            variable=self._compression_default_int_var(key),
            command=lambda value: self._update_compression_default_value_display(key, value),
            length=260,
            showvalue=False,
            resolution=1,
        )
        scale.pack(side='left')
        self._trace_compression_default(key)
        setattr(self, f'compression_default_{key}_label', value_widget)
        setattr(self, f'compression_default_{key}_scale', scale)

    def _update_compression_default_value_display(self, key: str, value: object) -> None:
        text = str(int(float(value)))
        entry_var = getattr(self, f'compression_default_{key}_entry_var', None)
        if entry_var is not None:
            entry_var.set(text)
            return
        label = getattr(self, f'compression_default_{key}_label', None)
        if label is not None:
            label.config(text=text)

    def _commit_compression_default_entry(self, key: str, minimum: int, maximum: int) -> str:
        entry_var = getattr(self, f'compression_default_{key}_entry_var')
        try:
            value = int(entry_var.get().strip())
        except ValueError:
            value = self._compression_default_int_var(key).get()
        value = max(minimum, min(maximum, value))
        self._compression_default_int_var(key).set(value)
        entry_var.set(str(value))
        return 'break'

    def _on_compression_default_image_format_selected(self, _event=None) -> None:
        selected = self.compression_default_image_format_display.get()
        value = next(
            (
                key for key in ('original', 'avif')
                if t(f'image_output_format.{key}') == selected
            ),
            'original',
        )
        self._compression_default_var('image_output_format').set(value)

    def _on_compression_default_video_codec_selected(self, _event=None) -> None:
        selected = self.compression_default_video_codec_display.get()
        codec = next(
            (
                key for key, label in self._compression_default_video_codec_labels.items()
                if label == selected
            ),
            'libx264',
        )
        self._compression_default_var('video_codec').set(codec)
        preset_labels = self._preset_labels(codec)
        preset_var = self._compression_default_var('video_preset')
        if preset_var.get() not in preset_labels:
            preset_var.set('medium')
        self._sync_compression_default_displays()

    def _on_compression_default_video_preset_selected(self, _event=None) -> None:
        codec = self._compression_default_string_var('video_codec').get()
        labels = self._preset_labels(codec)
        selected = self.compression_default_video_preset_display.get()
        preset = next((key for key, label in labels.items() if label == selected), 'medium')
        self._compression_default_var('video_preset').set(preset)

    def _on_compression_default_video_audio_selected(self, _event=None) -> None:
        labels = self._video_audio_labels()
        selected = self.compression_default_video_audio_display.get()
        mode = next((key for key, label in labels.items() if label == selected), 'copy')
        self._compression_default_var('video_audio_mode').set(mode)

    def _on_compression_default_video_edge_selected(self, _event=None) -> None:
        labels = self._video_long_edge_labels()
        selected = self.compression_default_video_edge_display.get()
        edge = next((key for key, label in labels.items() if label == selected), '0')
        self._compression_default_var('video_max_long_edge').set(edge)

    def _sync_compression_default_displays(self) -> None:
        """Refresh labels and translated combobox values for the defaults form."""
        for key in ('pdf_dpi', 'pdf_jpeg_quality', 'pdf_png_quality', 'avif_quality',
                    'jpg_quality', 'png_quality', 'video_quality'):
            entry_var = getattr(self, f'compression_default_{key}_entry_var', None)
            if entry_var is not None:
                entry_var.set(str(self._compression_default_var(key).get()))
                continue
            label = getattr(self, f'compression_default_{key}_label', None)
            if label is not None:
                label.config(text=str(self._compression_default_var(key).get()))

        image_formats = {'original': t('image_output_format.original')}
        if self.capabilities.avif_available:
            image_formats['avif'] = t('image_output_format.avif')
        self.compression_default_image_format_combo.configure(values=list(image_formats.values()))
        image_format = self._compression_default_string_var('image_output_format').get()
        self.compression_default_image_format_display.set(
            t(f'image_output_format.{image_format}')
        )

        codec = self._compression_default_string_var('video_codec').get()
        codec_labels = self._compression_default_video_codec_labels
        display_codec = codec
        if codec not in self._compression_default_available_video_codecs:
            display_codec = next(iter(self._compression_default_available_video_codecs), codec)
        self.compression_default_video_codec_display.set(codec_labels.get(display_codec, display_codec))
        preset_labels = self._preset_labels(codec)
        self.compression_default_video_preset_combo.configure(values=list(preset_labels.values()))
        preset = self._compression_default_string_var('video_preset').get()
        self.compression_default_video_preset_display.set(preset_labels.get(preset, preset))
        video_tools_available = self.capabilities.ffprobe_available and bool(
            self._compression_default_available_video_codecs
        )
        self.compression_default_video_enable_check.configure(
            state='normal' if video_tools_available else 'disabled'
        )
        self.compression_default_video_quality_scale.configure(
            state='normal' if video_tools_available else 'disabled'
        )
        self.compression_default_video_codec_combo.configure(
            state=(
                'readonly'
                if video_tools_available and self._compression_default_available_video_codecs
                else 'disabled'
            )
        )
        codec_available = codec in self._compression_default_available_video_codecs
        self.compression_default_video_preset_combo.configure(
            state='readonly' if video_tools_available and codec_available else 'disabled'
        )
        for combo in (
            self.compression_default_video_audio_combo,
            self.compression_default_video_edge_combo,
        ):
            combo.configure(state='readonly' if video_tools_available else 'disabled')

        audio_labels = self._video_audio_labels()
        audio = self._compression_default_string_var('video_audio_mode').get()
        self.compression_default_video_audio_display.set(audio_labels.get(audio, audio))
        edge_labels = self._video_long_edge_labels()
        edge = self._compression_default_string_var('video_max_long_edge').get()
        self.compression_default_video_edge_display.set(edge_labels.get(edge, edge))

    def _sync_compression_setting_displays(self) -> None:
        """Refresh compression-tab labels and translated comboboxes after default changes."""
        self.dpi_val_label.config(text=str(self.pdf_dpi.get()))
        self.gs_dpi_val_label.config(text=str(self.gs_custom_dpi.get()))
        self.jpeg_q_val_label.config(text=str(self.pdf_jpeg_quality.get()))
        self.pdf_png_q_val_label.config(text=str(self.pdf_png_quality.get()))
        self.jpg_quality_label.config(text=str(self.jpg_quality.get()))
        self.png_quality_label.config(text=str(self.png_quality.get()))
        self.avif_quality_value_label.config(text=str(self.avif_quality.get()))
        self._image_output_display_var.set(t(f'image_output_format.{self.image_output_format.get()}'))

        self._video_codec_display_var.set(
            self._video_codec_labels.get(self.video_codec.get(), t(f'video_codec.{self.video_codec.get()}'))
        )
        self._video_preset_labels = self._preset_labels(self.video_codec.get())
        self.video_preset_combo.configure(values=list(self._video_preset_labels.values()))
        self._video_preset_display_var.set(
            self._video_preset_labels.get(self.video_preset.get(), self.video_preset.get())
        )
        audio_labels = self._video_audio_labels()
        self._video_audio_display_var.set(
            audio_labels.get(self.video_audio_mode.get(), self.video_audio_mode.get())
        )
        edge_labels = self._video_long_edge_labels()
        self._video_long_edge_display_var.set(
            edge_labels.get(self.video_max_long_edge.get(), self.video_max_long_edge.get())
        )
        self._update_video_quality_label()
        self._update_accordion_summaries()

    def _build_settings_tab(self, parent):
        """設定タブ内に PDF・画像・動画の 3 セクションを並べる。"""
        pdf_outer = tk.LabelFrame(
            parent,
            text=f' {t("section_pdf_settings")} ',
            bg='#fff1f1',
            fg='black',
            bd=1,
            relief='solid',
        )
        pdf_outer.pack(fill='x', padx=8, pady=(8, 5))
        pdf_container = ttk.Frame(pdf_outer)
        pdf_container.pack(fill='x', padx=8, pady=(5, 8))
        self._build_pdf_section(pdf_container)

        image_outer = tk.LabelFrame(
            parent,
            text=f' {t("section_image_settings")} ',
            bg='#f1f6ff',
            fg='black',
            bd=1,
            relief='solid',
        )
        image_outer.pack(fill='x', padx=8, pady=5)
        image_container = ttk.Frame(image_outer)
        image_container.pack(fill='x', padx=8, pady=(5, 8))
        self._build_image_section(image_container)
        self._build_resize_section(image_container)

        video_outer = tk.LabelFrame(
            parent,
            text=f' {t("section_video_settings")} ',
            bg='#f1fff4',
            fg='black',
            bd=1,
            relief='solid',
        )
        video_outer.pack(fill='x', padx=8, pady=5)
        video_container = ttk.Frame(video_outer)
        video_container.pack(fill='x', padx=8, pady=(5, 8))
        self._build_video_section(video_container)
        self._configure_accordion_summaries()

    @staticmethod
    def _video_audio_labels() -> dict[str, str]:
        """音声モードの backend 値と表示名の対応表。"""
        return {mode: t(f'video_audio_mode.{mode}') for mode in ('copy', 'aac', 'none')}

    def _video_long_edge_labels(self) -> dict[str, str]:
        """長辺上限の backend 値（文字列）と表示名の対応表。'0' はリサイズなし。"""
        labels = {'0': t('video_long_edge_none')}
        labels.update({value: value for value in VIDEO_LONG_EDGE_CHOICES if value != '0'})
        return labels

    def _build_video_section(self, parent):
        """動画圧縮（ffmpeg）の設定を構築する。

        Combobox は表示名で選ばせるが、state 変数には backend 値だけを保持する。表示名を
        そのまま request へ流さないよう、選択イベントで逆引きして書き戻す。
        """
        self._video_widgets = []
        self._video_combo_widgets = []
        self.video_engine_status_var = tk.StringVar(value='')

        status_row = ttk.Frame(parent)
        status_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(status_row, textvariable=self.video_engine_status_var, foreground='gray').pack(side='left')

        enable_row = ttk.Frame(parent)
        enable_row.pack(fill='x', padx=5, pady=2)
        self.video_enable_check = ttk.Checkbutton(
            enable_row,
            text=t('checkbox_video_enable'),
            variable=self.video_enabled,
            command=self._update_conversion_controls,
        )
        self.video_enable_check.pack(side='left')
        self._compat_mode_widgets = getattr(self, '_compat_mode_widgets', [])

        self.video_options_section = CollapsibleSection(
            parent,
            t('label_video_compression_options'),
        )
        self.video_options_section.pack(fill='x', padx=5, pady=2)
        video_options = self.video_options_section.content

        quality_row = ttk.Frame(video_options)
        quality_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(quality_row, text=t('label_video_quality')).pack(side='left')
        self.video_quality_value_label = ttk.Label(quality_row, text='', width=14)
        self.video_quality_value_label.pack(side='left', padx=5)
        self.video_quality_scale = tk.Scale(
            quality_row,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.video_quality,
            command=lambda _v: self._update_video_quality_label(),
            length=300,
            showvalue=False,
        )
        self.video_quality_scale.pack(side='left')
        self._video_widgets.append(self.video_quality_scale)

        codec_row = ttk.Frame(video_options)
        codec_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(codec_row, text=t('label_video_codec')).pack(side='left')
        self.video_codec_label = ttk.Label(codec_row, text='')
        self.video_codec_label.pack_forget()
        self._video_codec_labels = {
            codec: t(f'video_codec.{codec}')
            for codec, available in (
                ('libx264', self.capabilities.h264_encode_available),
                ('libsvtav1', self.capabilities.av1_encode_available),
            )
            if available
        }
        if (
            self.video_codec.get() not in self._video_codec_labels
            and 'libsvtav1' in self._video_codec_labels
        ):
            self.video_codec.set('libsvtav1')
        codec_values = list(self._video_codec_labels.values())
        self._video_codec_display_var = tk.StringVar(
            value=self._video_codec_labels.get(self.video_codec.get(), t('video_codec.libx264'))
        )
        self.video_codec_combo = ttk.Combobox(
            codec_row,
            textvariable=self._video_codec_display_var,
            values=codec_values,
            state='readonly',
            width=24,
        )
        self.video_codec_combo.pack(side='left', padx=(8, 0))
        self.video_codec_combo.bind('<<ComboboxSelected>>', self._on_video_codec_selected)
        self._video_combo_widgets.append(self.video_codec_combo)

        preset_row = ttk.Frame(video_options)
        preset_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(preset_row, text=t('label_video_preset')).pack(side='left')
        self._video_preset_labels = self._preset_labels(self.video_codec.get())
        self._video_preset_display_var = tk.StringVar(
            value=self._video_preset_labels.get(self.video_preset.get(), self.video_preset.get())
        )
        self.video_preset_combo = ttk.Combobox(
            preset_row,
            textvariable=self._video_preset_display_var,
            values=list(self._video_preset_labels.values()),
            state='readonly',
            width=12,
        )
        self.video_preset_combo.pack(side='left', padx=(8, 0))
        self.video_preset_combo.bind('<<ComboboxSelected>>', self._on_video_preset_selected)
        self._video_combo_widgets.append(self.video_preset_combo)

        audio_labels = self._video_audio_labels()
        audio_display = tk.StringVar(value=audio_labels.get(self.video_audio_mode.get(), audio_labels['copy']))
        self._video_audio_display_var = audio_display
        audio_row = ttk.Frame(video_options)
        audio_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(audio_row, text=t('label_video_audio')).pack(side='left')
        self.video_audio_combo = ttk.Combobox(
            audio_row,
            textvariable=audio_display,
            values=list(audio_labels.values()),
            state='readonly',
            width=44,
        )
        self.video_audio_combo.pack(side='left', padx=(8, 0))
        self.video_audio_combo.bind(
            '<<ComboboxSelected>>',
            lambda _e: self.video_audio_mode.set(
                next((mode for mode, label in audio_labels.items() if label == audio_display.get()), 'copy')
            ),
        )
        self._video_combo_widgets.append(self.video_audio_combo)

        edge_labels = self._video_long_edge_labels()
        edge_display = tk.StringVar(value=edge_labels.get(self.video_max_long_edge.get(), edge_labels['0']))
        self._video_long_edge_display_var = edge_display
        edge_row = ttk.Frame(parent)
        edge_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(edge_row, text=t('label_video_long_edge')).pack(side='left')
        self.video_long_edge_combo = ttk.Combobox(
            edge_row,
            textvariable=edge_display,
            values=list(edge_labels.values()),
            state='readonly',
            width=12,
        )
        self.video_long_edge_combo.pack(side='left', padx=(8, 0))
        self.video_long_edge_combo.bind(
            '<<ComboboxSelected>>',
            lambda _e: self.video_max_long_edge.set(
                next((value for value, label in edge_labels.items() if label == edge_display.get()), '0')
            ),
        )
        self._video_combo_widgets.append(self.video_long_edge_combo)

        self.video_options_section.pack_configure(before=edge_row)

        compat_row = ttk.Frame(parent)
        compat_row.pack(fill='x', padx=5, pady=2)
        self.video_compat_check = ttk.Checkbutton(
            compat_row,
            text=t('checkbox_av1_to_h264_compat'),
            variable=self.video_av1_to_h264_compat,
            command=self._update_conversion_controls,
        )
        self.video_compat_check.pack(side='left')
        self._compat_mode_widgets.append(self.video_compat_check)
        self.video_av1_speed_note = ttk.Label(parent, text=t('note_av1_slow'), foreground='gray')
        self.video_av1_speed_note.pack(fill='x', padx=5, pady=(0, 2))

        ttk.Label(parent, text=t('note_video_retention'), foreground='gray', wraplength=760, justify='left').pack(
            fill='x', padx=5, pady=(4, 0)
        )
        ttk.Label(parent, text=t('note_video_limits'), foreground='gray', wraplength=760, justify='left').pack(
            fill='x', padx=5, pady=(0, 2)
        )

        self._update_video_quality_label()

    @staticmethod
    def _preset_labels(codec: str) -> dict[str, str]:
        if codec == 'libsvtav1':
            return {
                'ultrafast': t('video_preset.av1_ultrafast'),
                'fast': t('video_preset.av1_fast'),
                'medium': t('video_preset.av1_medium'),
                'slow': t('video_preset.av1_slow'),
            }
        return {preset: t(f'video_preset.{preset}') for preset in VIDEO_PRESET_CHOICES}

    def _on_video_codec_selected(self, _event=None) -> None:
        selected = self._video_codec_display_var.get()
        self.video_codec.set(next(
            (codec for codec, label in self._video_codec_labels.items() if label == selected),
            'libx264',
        ))
        self._video_preset_labels = self._preset_labels(self.video_codec.get())
        self.video_preset_combo.configure(values=list(self._video_preset_labels.values()))
        self._video_preset_display_var.set(
            self._video_preset_labels.get(self.video_preset.get(), next(iter(self._video_preset_labels.values())))
        )
        self._update_conversion_controls()

    def _on_video_preset_selected(self, _event=None) -> None:
        self.video_preset.set(next(
            (preset for preset, label in self._video_preset_labels.items()
             if label == self._video_preset_display_var.get()),
            'medium',
        ))

    def _update_video_quality_label(self) -> None:
        """現在の品質値から選択中コーデックの CRF の目安を表示する。"""
        quality = int(self.video_quality.get())
        codec = self.video_codec.get()
        crf = quality_to_crf(quality, codec)
        self.video_quality_value_label.config(text=t('video_quality_value', quality=quality, crf=crf))

    def _build_pdf_section(self, parent):
        """PDF エンジン選択とエンジン別詳細設定を構築する。

        native/GS の詳細フレームはここで両方生成しておき、実際に見せる側を controller が
        pack/forget で切り替える。毎回再生成しないことで、選択状態を保持しやすくする。
        """
        engine_frame = ttk.Frame(parent)
        engine_frame.pack(fill='x', padx=8, pady=(6, 4))

        ttk.Label(engine_frame, text=t('label_engine')).pack(side='left')
        self.native_rb = ttk.Radiobutton(
            engine_frame,
            text=t('engine_native'),
            variable=self.pdf_engine,
            value='native',
            command=self._update_pdf_controls,
        )
        self.native_rb.pack(side='left', padx=(10, 5))
        self.gs_rb = ttk.Radiobutton(
            engine_frame,
            text=t('engine_ghostscript'),
            variable=self.pdf_engine,
            value='gs',
            command=self._update_pdf_controls,
        )
        self.gs_rb.pack(side='left', padx=5)

        self.pdf_engine_status_var = tk.StringVar(value=t('engine_detecting'))
        ttk.Label(engine_frame, textvariable=self.pdf_engine_status_var, foreground='purple').pack(side='left', padx=(10, 0))

        self.native_frame = ttk.Frame(parent)
        self._build_native_controls(self.native_frame)

        self.gs_frame = ttk.Frame(parent)
        self._build_gs_controls(self.gs_frame)

    def _build_native_controls(self, parent):
        """PyMuPDF + pikepdf を使うネイティブ圧縮設定を構築する。

        controller が一括で enable/disable しやすいよう、非可逆系 widget と PNG 品質用
        widget をリストへ収集しながら生成する。
        """
        mode_frame = ttk.Frame(parent)
        mode_frame.pack(fill='x', padx=5, pady=2)
        ttk.Label(mode_frame, text=t('label_mode')).pack(side='left')
        self._pdf_mode_widgets = []
        for value in ('lossy', 'lossless', 'both'):
            radio = ttk.Radiobutton(
                mode_frame,
                text=t(f'pdf_mode.{value}'),
                variable=self.pdf_mode,
                value=value,
                command=self._update_pdf_controls,
            )
            radio.pack(side='left', padx=(10, 3))
            self._pdf_mode_widgets.append(radio)

        self.lossy_lf = CollapsibleSection(parent, t('section_pdf_lossy_options'))
        self.lossy_lf.pack(fill='x', padx=8, pady=4)
        lossy_content = self.lossy_lf.content
        self._native_lossy_widgets = []
        self._native_png_quality_widgets = []

        dpi_row = ttk.Frame(lossy_content)
        dpi_row.pack(fill='x', padx=5, pady=2)
        dpi_label = ttk.Label(dpi_row, text=t('label_dpi'))
        dpi_label.pack(side='left')
        self._native_lossy_widgets.append(dpi_label)
        self.dpi_val_label = ttk.Label(dpi_row, text=str(self.pdf_dpi.get()), width=4)
        self.dpi_val_label.pack(side='left', padx=5)
        self._native_lossy_widgets.append(self.dpi_val_label)
        self.dpi_scale = tk.Scale(
            dpi_row,
            from_=PDF_LOSSY_DPI_RANGE[0],
            to=PDF_LOSSY_DPI_RANGE[1],
            orient='horizontal',
            variable=self.pdf_dpi,
            command=lambda v: self.dpi_val_label.config(text=str(int(float(v)))),
            length=300,
            showvalue=False,
            resolution=1,
        )
        self.dpi_scale.pack(side='left', padx=5)
        self._native_lossy_widgets.append(self.dpi_scale)

        jpeg_row = ttk.Frame(lossy_content)
        jpeg_row.pack(fill='x', padx=5, pady=2)
        jpeg_label = ttk.Label(jpeg_row, text=t('label_jpeg_quality'))
        jpeg_label.pack(side='left')
        self._native_lossy_widgets.append(jpeg_label)
        self.jpeg_q_val_label = ttk.Label(jpeg_row, text=str(self.pdf_jpeg_quality.get()), width=4)
        self.jpeg_q_val_label.pack(side='left', padx=5)
        self._native_lossy_widgets.append(self.jpeg_q_val_label)
        self.jpeg_q_scale = tk.Scale(
            jpeg_row,
            from_=1,
            to=100,
            orient='horizontal',
            variable=self.pdf_jpeg_quality,
            command=lambda v: self.jpeg_q_val_label.config(text=str(int(float(v)))),
            length=300,
            showvalue=False,
            resolution=1,
        )
        self.jpeg_q_scale.pack(side='left', padx=5)
        self._native_lossy_widgets.append(self.jpeg_q_scale)

        self.jpeg_note_label = ttk.Label(jpeg_row, text=t('note_jpeg_only'), foreground='gray')

        png_row = ttk.Frame(lossy_content)
        png_row.pack(fill='x', padx=5, pady=2)
        pdf_png_label = ttk.Label(png_row, text=t('label_png_quality'))
        pdf_png_label.pack(side='left')
        self._native_lossy_widgets.append(pdf_png_label)
        self._native_png_quality_widgets.append(pdf_png_label)
        self.pdf_png_q_val_label = ttk.Label(png_row, text=str(self.pdf_png_quality.get()), width=4)
        self.pdf_png_q_val_label.pack(side='left', padx=5)
        self._native_lossy_widgets.append(self.pdf_png_q_val_label)
        self._native_png_quality_widgets.append(self.pdf_png_q_val_label)
        self.pdf_png_q_scale = tk.Scale(
            png_row,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.pdf_png_quality,
            command=lambda v: self.pdf_png_q_val_label.config(text=str(int(float(v)))),
            length=300,
            showvalue=False,
            resolution=1,
        )
        self.pdf_png_q_scale.pack(side='left', padx=5)
        self._native_lossy_widgets.append(self.pdf_png_q_scale)
        self._native_png_quality_widgets.append(self.pdf_png_q_scale)

        source_label = t(f'tool_source.{self.capabilities.pngquant_source}')
        self.pdf_png_method_label = ttk.Label(
            png_row,
            text=t('pdf_png_engine.pngquant', source=source_label) if self.capabilities.pngquant_available else t('pdf_png_engine.pillow', source=source_label),
            foreground='gray',
        )

        self.pdf_png_fallback_note_label = ttk.Label(
            png_row,
            text=t('note_pngquant_fallback'),
            foreground='gray',
        )

        self.native_lossless_lf = CollapsibleSection(parent, t('section_pdf_lossless_options'))
        self.native_lossless_lf.pack(fill='x', padx=8, pady=4)
        self._native_ll_frame, self._native_lossless_widgets = self._create_lossless_controls(
            self.native_lossless_lf.content
        )
        self._native_ll_frame.pack(fill='x')

    def _build_gs_controls(self, parent):
        """Ghostscript 圧縮と追加の pikepdf 最適化設定を構築する。

        GS 本体の設定と、後段で任意に足す pikepdf 可逆最適化を同じ画面に置くが、意味が
        異なるため controller 側で個別に有効/無効を切り替えられる構造にしている。
        """
        preset_lf = ttk.LabelFrame(parent, text=t('label_preset'))
        preset_lf.pack(fill='x', padx=8, pady=4)
        self._gs_preset_widgets = []

        preset_grid = ttk.Frame(preset_lf)
        preset_grid.pack(fill='x', padx=5, pady=2)
        all_presets = [(key, t(f'gs_preset.{key}')) for key in ('screen', 'ebook', 'printer', 'prepress', 'default')] + [('custom', t('gs_preset.custom'))]
        for idx, (key, label) in enumerate(all_presets):
            display = f'{label}' if key == 'custom' else f'{key}: {label}'
            radio = ttk.Radiobutton(
                preset_grid,
                text=display,
                variable=self.gs_preset,
                value=key,
                command=self._update_pdf_controls,
            )
            row, column = divmod(idx, 2)
            radio.grid(row=row, column=column, sticky='w', padx=(0, 20), pady=2)
            self._gs_preset_widgets.append(radio)

        custom_row = ttk.Frame(parent)
        custom_row.pack(fill='x', padx=12, pady=4)
        custom_label = ttk.Label(custom_row, text=t('label_custom_dpi'))
        custom_label.pack(side='left')
        self.gs_dpi_val_label = ttk.Label(custom_row, text=str(self.gs_custom_dpi.get()), width=4)
        self.gs_dpi_val_label.pack(side='left', padx=5)
        self.gs_dpi_scale = tk.Scale(
            custom_row,
            from_=PDF_LOSSY_DPI_RANGE[0],
            to=PDF_LOSSY_DPI_RANGE[1],
            orient='horizontal',
            variable=self.gs_custom_dpi,
            command=lambda v: self.gs_dpi_val_label.config(text=str(int(float(v)))),
            length=300,
            showvalue=False,
            resolution=1,
        )
        self.gs_dpi_scale.pack(side='left', padx=5)
        self._gs_custom_dpi_widgets = [custom_label, self.gs_dpi_val_label, self.gs_dpi_scale]

        ll_check_row = ttk.Frame(parent)
        ll_check_row.pack(fill='x', padx=12, pady=4)
        self.gs_use_lossless_cb = ttk.Checkbutton(
            ll_check_row,
            text=t('checkbox_pikepdf_lossless'),
            variable=self.gs_use_lossless,
            command=self._update_pdf_controls,
        )
        self.gs_use_lossless_cb.pack(side='left')

        self.gs_lossless_lf = CollapsibleSection(
            parent,
            f'{t("section_pdf_lossless_options")}（pikepdf）',
        )
        self.gs_lossless_lf.pack(fill='x', padx=8, pady=4)
        self._gs_ll_frame, self._gs_lossless_widgets = self._create_lossless_controls(
            self.gs_lossless_lf.content
        )
        self._gs_ll_frame.pack(fill='x')

    def _build_image_section(self, parent):
        """JPEG/PNG の品質と pngquant 利用設定を構築する。

        画像圧縮の設定は PDF 設定と独立しているため、別セクションに分けて「通常画像」と
        「PDF 内画像」の品質ノブを混同しないようにする。
        """
        self.img_lf = CollapsibleSection(parent, t('label_image_compression'))
        self.img_lf.pack(fill='x', padx=8, pady=5)
        img_lf = self.img_lf.content
        self._image_normal_widgets = []
        self._avif_widgets = []
        self._image_compat_widgets = []
        self._compat_mode_widgets = []

        format_row = ttk.Frame(img_lf)
        format_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(format_row, text=t('label_image_output_format')).pack(side='left')
        self._image_output_display_var = tk.StringVar(value=t(f'image_output_format.{self.image_output_format.get()}'))
        self.image_output_combo = ttk.Combobox(
            format_row,
            textvariable=self._image_output_display_var,
            values=[t('image_output_format.original'), t('image_output_format.avif')],
            state='readonly',
            width=18,
        )
        self.image_output_combo.pack(side='left', padx=(8, 0))
        self.image_output_combo.bind('<<ComboboxSelected>>', self._on_image_output_selected)
        self._image_normal_widgets.append(self.image_output_combo)
        ttk.Label(format_row, text=t('label_avif_quality')).pack(side='left', padx=(12, 0))
        self.avif_quality_value_label = ttk.Label(format_row, text=str(self.avif_quality.get()), width=4)
        self.avif_quality_value_label.pack(side='left', padx=3)
        self.avif_quality_scale = tk.Scale(
            format_row,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.avif_quality,
            command=lambda value: self.avif_quality_value_label.config(text=str(int(float(value)))),
            length=180,
            showvalue=False,
        )
        self.avif_quality_scale.pack(side='left')
        self._avif_widgets.extend((self.avif_quality_value_label, self.avif_quality_scale))

        avif_row = ttk.Frame(img_lf)
        avif_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(avif_row, text=t('label_avif_speed')).pack(side='left')
        self.avif_speed_combo = ttk.Combobox(
            avif_row,
            textvariable=self.avif_speed,
            values=tuple(str(speed) for speed in range(11)),
            state='readonly',
            width=6,
        )
        self.avif_speed_combo.pack(side='left', padx=(8, 0))
        self._avif_widgets.append(self.avif_speed_combo)
        self.avif_include_png_check = ttk.Checkbutton(
            avif_row,
            text=t('checkbox_avif_include_png'),
            variable=self.avif_include_png,
            command=self._update_conversion_controls,
        )
        self.avif_include_png_check.pack(side='left', padx=(12, 0))
        self._avif_widgets.append(self.avif_include_png_check)
        compat_row = ttk.Frame(parent)
        compat_row.pack(fill='x', padx=5, pady=(0, 2))
        self.image_compat_check = ttk.Checkbutton(
            compat_row,
            text=t('checkbox_avif_to_jpeg_compat'),
            variable=self.image_avif_to_jpeg_compat,
            command=self._update_conversion_controls,
        )
        self.image_compat_check.pack(side='left')
        self._image_compat_widgets.append(self.image_compat_check)
        self._compat_mode_widgets.append(self.image_compat_check)

        jpg_row = ttk.Frame(img_lf)
        jpg_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(jpg_row, text=t('label_jpg_quality')).pack(side='left')
        self.jpg_quality_label = ttk.Label(jpg_row, text=str(self.jpg_quality.get()), width=4)
        self.jpg_quality_label.pack(side='left', padx=5)
        self.jpg_quality_scale = tk.Scale(
            jpg_row,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.jpg_quality,
            command=lambda v: self.jpg_quality_label.config(text=str(int(float(v)))),
            length=300,
            showvalue=False,
        )
        self.jpg_quality_scale.pack(side='left')
        self._image_normal_widgets.append(self.jpg_quality_scale)

        png_row = ttk.Frame(img_lf)
        png_row.pack(fill='x', padx=5, pady=2)
        ttk.Label(png_row, text=t('label_png_quality')).pack(side='left')
        self.png_quality_label = ttk.Label(png_row, text=str(self.png_quality.get()), width=4)
        self.png_quality_label.pack(side='left', padx=5)
        self.png_quality_scale = tk.Scale(
            png_row,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.png_quality,
            command=lambda v: self.png_quality_label.config(text=str(int(float(v)))),
            length=300,
            showvalue=False,
        )
        self.png_quality_scale.pack(side='left')
        self.png_engine_note_label = ttk.Label(
            png_row,
            text=t('image_png_engine.pngquant', source=t(f'tool_source.{self.capabilities.pngquant_source}')) if self.use_pngquant.get() and self.capabilities.pngquant_available else t('image_png_engine.pillow', source=t(f'tool_source.{self.capabilities.pngquant_source}')),
            foreground='gray',
        )
        self.png_engine_note_label.pack(side='left', padx=(8, 0))
        self._image_normal_widgets.extend((self.png_quality_scale, self.png_engine_note_label))

        pq_row = ttk.Frame(img_lf)
        pq_row.pack(fill='x', padx=5, pady=2)
        self.pngquant_check = ttk.Checkbutton(
            pq_row,
            text=t('checkbox_pngquant'),
            variable=self.use_pngquant,
            command=self._update_png_engine_labels,
        )
        self.pngquant_check.pack(side='left')
        self._image_normal_widgets.append(self.pngquant_check)
        if not self.capabilities.pngquant_available:
            # 未検出時に UI からも無効化しておくと、実行時フォールバックの理由が分かりやすい。
            self.pngquant_check.config(state='disabled')
            ttk.Label(pq_row, text=t('note_pngquant_unavailable'), foreground='gray').pack(side='left', padx=10)

    def _configure_accordion_summaries(self) -> None:
        """Track compression values and refresh each collapsed-section summary."""
        variables = (
            self.pdf_engine, self.pdf_mode, self.pdf_dpi, self.pdf_jpeg_quality, self.pdf_png_quality,
            self.pdf_ll_linearize, self.pdf_ll_object_streams, self.pdf_ll_clean_metadata,
            self.pdf_ll_recompress_streams, self.pdf_ll_remove_unreferenced,
            self.image_output_format, self.avif_quality, self.avif_speed, self.avif_include_png,
            self.image_avif_to_jpeg_compat, self.jpg_quality, self.png_quality, self.use_pngquant,
            self.gs_use_lossless, self.video_enabled, self.video_codec,
            self.video_av1_to_h264_compat, self.video_quality,
            self.video_preset, self.video_audio_mode,
        )
        for variable in variables:
            variable.trace_add('write', self._on_accordion_value_changed)
        self._update_accordion_summaries()

    def _on_accordion_value_changed(self, *_args) -> None:
        self._update_accordion_summaries()

    def _update_accordion_summaries(self) -> None:
        """Update summaries from current values, including compatibility-mode disablement."""
        if not hasattr(self, 'video_options_section'):
            return

        compat_mode = self.image_avif_to_jpeg_compat.get() or self.video_av1_to_h264_compat.get()
        lossy_disabled = (
            self.pdf_engine.get() != 'native'
            or self.pdf_mode.get() not in ('lossy', 'both')
            or compat_mode
        )
        lossy_summary = t(
            'accordion_summary.pdf_lossy',
            dpi=self.pdf_dpi.get(),
            jpeg=self.pdf_jpeg_quality.get(),
            png=self.pdf_png_quality.get(),
        )
        self.lossy_lf.set_summary(self._summary_with_disabled(lossy_summary, lossy_disabled))

        lossless_enabled = sum((
            self.pdf_ll_linearize.get(),
            self.pdf_ll_object_streams.get(),
            self.pdf_ll_clean_metadata.get(),
            self.pdf_ll_recompress_streams.get(),
            self.pdf_ll_remove_unreferenced.get(),
        ))
        lossless_summary = t('accordion_summary.pdf_lossless', enabled=lossless_enabled)
        native_lossless_disabled = (
            self.pdf_engine.get() != 'native'
            or self.pdf_mode.get() not in ('lossless', 'both')
            or compat_mode
        )
        gs_lossless_disabled = (
            self.pdf_engine.get() != 'gs'
            or not self.gs_use_lossless.get()
            or compat_mode
        )
        self.native_lossless_lf.set_summary(
            self._summary_with_disabled(lossless_summary, native_lossless_disabled)
        )
        self.gs_lossless_lf.set_summary(
            self._summary_with_disabled(lossless_summary, gs_lossless_disabled)
        )

        image_format = t(f'image_output_format.{self.image_output_format.get()}')
        image_summary = t(
            'accordion_summary.image',
            format=image_format,
            jpg=self.jpg_quality.get(),
            png=self.png_quality.get(),
            pngquant=t(
                'accordion_summary.pngquant' if self.use_pngquant.get()
                and self.capabilities.pngquant_available else 'accordion_summary.no_pngquant'
            ),
        )
        if self.image_output_format.get() == 'avif':
            image_summary += t(
                'accordion_summary.avif',
                quality=self.avif_quality.get(),
                speed=self.avif_speed.get(),
            )
        self.img_lf.set_summary(self._summary_with_disabled(image_summary, compat_mode))

        effective_codec: Literal['libx264', 'libsvtav1'] = (
            'libsvtav1'
            if not self.video_av1_to_h264_compat.get() and self.video_codec.get() == 'libsvtav1'
            else 'libx264'
        )
        codec_label = self._video_codec_labels.get(effective_codec, effective_codec)
        preset_label = self._preset_labels(effective_codec).get(self.video_preset.get(), self.video_preset.get())
        audio_mode = self.video_audio_mode.get()
        audio_label = (
            t(f'accordion_audio.{audio_mode}')
            if audio_mode in ('copy', 'aac', 'none')
            else audio_mode
        )
        video_summary = t(
            'accordion_summary.video',
            quality=self.video_quality.get(),
            crf=quality_to_crf(self.video_quality.get(), effective_codec),
            codec=codec_label,
            preset=preset_label,
            audio=audio_label,
        )
        video_disabled = (
            not self.video_enabled.get()
            or (compat_mode and not self.video_av1_to_h264_compat.get())
            or not self.capabilities.ffprobe_available
            or not (self.capabilities.h264_encode_available or self.capabilities.av1_encode_available)
        )
        self.video_options_section.set_summary(self._summary_with_disabled(video_summary, video_disabled))

    @staticmethod
    def _summary_with_disabled(summary: str, disabled: bool) -> str:
        return f'{summary} {t("accordion_disabled")}' if disabled else summary

    def _on_image_output_selected(self, _event=None) -> None:
        selected = self._image_output_display_var.get()
        self.image_output_format.set(
            'avif' if selected == t('image_output_format.avif') else 'original'
        )
        self._update_conversion_controls()

    def _set_widget_tooltip(self, widget: tk.Misc, text: str) -> None:
        """指定された widget に必要時だけ表示する軽量ツールチップを設定する。"""
        state = getattr(widget, '_pjp_tooltip_state', None)
        if state is None:
            state = {'text': '', 'window': None}
            setattr(widget, '_pjp_tooltip_state', state)

            def show(_event) -> None:
                if not state['text'] or state['window'] is not None:
                    return
                window = tk.Toplevel(widget)
                state['window'] = window
                window.wm_overrideredirect(True)
                window.wm_geometry(f'+{widget.winfo_rootx() + 12}+{widget.winfo_rooty() + 20}')
                ttk.Label(window, text=state['text'], padding=5, relief='solid').pack()

            def hide(_event) -> None:
                window = state['window']
                if window is not None:
                    window.destroy()
                    state['window'] = None

            widget.bind('<Enter>', show, add='+')
            widget.bind('<Leave>', hide, add='+')
        state['text'] = text

    def _build_resize_section(self, parent):
        """画像リサイズ設定を手動指定と長辺指定の両方で提供する。

        同じリサイズ機能でも利用者の考え方が異なるため、ピクセル指定と長辺指定の両方を
        並べ、controller 側で今有効な入力だけを残す。
        """
        resize_lf = ttk.LabelFrame(parent, text=f' {t("section_resize_settings")} ')
        resize_lf.pack(fill='x', padx=8, pady=5)

        enable_row = ttk.Frame(resize_lf)
        enable_row.pack(fill='x', padx=5, pady=2)
        ttk.Checkbutton(
            enable_row,
            text=t('checkbox_enable_resize'),
            variable=self.resize_enabled,
            command=self._update_resize_controls,
        ).pack(side='left')

        ctrl_row = ttk.Frame(resize_lf)
        ctrl_row.pack(fill='x', padx=5, pady=2)
        self.resize_mode_manual_rb = ttk.Radiobutton(
            ctrl_row,
            text=t('resize_mode.manual'),
            variable=self.resize_mode,
            value='manual',
            command=self._update_resize_controls,
        )
        self.resize_mode_manual_rb.pack(side='left')
        ttk.Label(ctrl_row, text=t('label_width')).pack(side='left', padx=(10, 2))
        self.resize_width_entry = ttk.Entry(ctrl_row, textvariable=self.resize_width, width=6)
        self.resize_width_entry.pack(side='left')
        ttk.Label(ctrl_row, text=t('label_height')).pack(side='left', padx=(10, 2))
        self.resize_height_entry = ttk.Entry(ctrl_row, textvariable=self.resize_height, width=6)
        self.resize_height_entry.pack(side='left')
        self.resize_keep_aspect_chk = ttk.Checkbutton(ctrl_row, text=t('checkbox_keep_aspect'), variable=self.resize_keep_aspect)
        self.resize_keep_aspect_chk.pack(side='left', padx=(12, 0))

        long_row = ttk.Frame(resize_lf)
        long_row.pack(fill='x', padx=5, pady=2)
        self.resize_mode_long_rb = ttk.Radiobutton(
            long_row,
            text=t('resize_mode.long_edge'),
            variable=self.resize_mode,
            value='long_edge',
            command=self._update_resize_controls,
        )
        self.resize_mode_long_rb.pack(side='left')
        ttk.Label(long_row, text=t('label_long_edge')).pack(side='left', padx=(10, 2))
        self.long_edge_combo = ttk.Combobox(long_row, textvariable=self.long_edge_value_str, values=LONG_EDGE_PRESETS, width=8)
        self.long_edge_combo.pack(side='left')

    def _build_output_section(self, parent):
        """CSV、ZIP 展開、ミラー圧縮などの出力補助設定を構築する。

        これらは圧縮アルゴリズムではなくジョブ全体のふるまいを変える設定なので、
        出力設定として別枠にまとめている。
        """
        out_lf = ttk.LabelFrame(parent, text=f' {t("section_output_settings")} ')
        out_lf.pack(fill='x', padx=8, pady=5)

        csv_row = ttk.Frame(out_lf)
        csv_row.pack(fill='x', padx=5, pady=2)
        ttk.Checkbutton(csv_row, text=t('checkbox_csv_output'), variable=self.csv_enable).pack(side='left')
        ttk.Label(csv_row, text=t('label_csv_path')).pack(side='left', padx=(10, 2))
        ttk.Entry(csv_row, textvariable=self.csv_path, width=35).pack(side='left', padx=5)
        ttk.Button(csv_row, text=t('btn_browse'), command=self._choose_csv_path).pack(side='left', padx=2)

        zip_row = ttk.Frame(out_lf)
        zip_row.pack(fill='x', padx=5, pady=2)
        ttk.Checkbutton(
            zip_row,
            text=t('checkbox_extract_zip'),
            variable=self.extract_zip,
            command=self._update_zip_output_controls,
        ).pack(side='left')

        zip_output_row = ttk.Frame(out_lf)
        zip_output_row.pack(fill='x', padx=5, pady=2)
        self.zip_output_check = ttk.Checkbutton(
            zip_output_row,
            text=t('checkbox_zip_repack'),
            variable=self.zip_output_enabled,
        )
        self.zip_output_check.pack(side='left')

        debug_row = ttk.Frame(out_lf)
        debug_row.pack(fill='x', padx=5, pady=2)
        ttk.Checkbutton(debug_row, text=t('checkbox_debug_output'), variable=self.debug_mode).pack(side='left')

        copy_row = ttk.Frame(out_lf)
        copy_row.pack(fill='x', padx=5, pady=2)
        ttk.Checkbutton(
            copy_row,
            text=t('checkbox_mirror_copy'),
            variable=self.copy_non_target_files,
        ).pack(side='left')

        log_row = ttk.Frame(out_lf)
        log_row.pack(fill='x', padx=5, pady=2)
        ttk.Checkbutton(log_row, text=t('checkbox_auto_switch_log_tab'), variable=self.auto_switch_log_tab).pack(side='left')

    def _build_log_tab(self, parent):
        """進捗バー、統計、ログテキストを備えたログ表示タブを構築する。

        実行中の安心感を出すため、状態、進捗率、詳細ログを 1 タブへ集約する。controller は
        ここに対して文字列や数値を流すだけでよい。
        """
        stats_frame = ttk.Frame(parent)
        stats_frame.pack(fill='x', padx=14, pady=(12, 8))
        self.stats_var = tk.StringVar(value=t('stats_initial'))
        ttk.Label(stats_frame, textvariable=self.stats_var, foreground='blue', font=('Arial', 10, 'bold')).pack(side='left')

        progress_lf = ttk.LabelFrame(parent, text=f' {t("progress_label")} ')
        progress_lf.pack(fill='x', padx=14, pady=(0, 8))

        status_row = ttk.Frame(progress_lf)
        status_row.pack(fill='x', padx=10, pady=(8, 4))
        ttk.Label(status_row, text=t('status_label')).pack(side='left')
        ttk.Label(status_row, textvariable=self.status_var, foreground='purple').pack(side='left', padx=(8, 0))

        self.progress = ttk.Progressbar(progress_lf, maximum=100, mode='determinate')
        self.progress.pack(fill='x', padx=10, pady=(0, 10))

        log_frame = ttk.Frame(parent)
        log_frame.pack(fill='both', expand=True, padx=14, pady=(0, 12))
        scrollbar = ttk.Scrollbar(log_frame)
        scrollbar.pack(side='right', fill='y')
        self.log_text = tk.Text(log_frame, height=15, width=85, yscrollcommand=scrollbar.set)
        self.log_text.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.log_text.yview)

    def _build_action_buttons(self):
        """画面下部の主要アクションを中央に配置する。"""
        frame = ttk.Frame(self.main_container)
        frame.pack(fill='x', padx=14, pady=(6, 12))
        inner = ttk.Frame(frame)
        inner.pack(anchor='center')
        self.start_button = tk.Button(inner, text=t('btn_start_compress'), command=self.start_compress, width=16, bg='#ccffcc')
        self.start_button.pack(side='left', padx=14)
        self.stop_button = tk.Button(inner, text=t('btn_stop'), command=self.stop_compress, width=12, bg='#ffe0b3', state='disabled')
        self.stop_button.pack(side='left', padx=14)
        tk.Button(inner, text=t('btn_exit'), command=self.on_exit, width=12, bg='#e6e6e6').pack(side='left', padx=14)

    def _create_lossless_controls(self, parent):
        """pikepdf 可逆最適化オプションのチェックボックス群を共通生成する。

        native/GS の両経路で同じ pikepdf オプションを使うため、UI の生成だけ共通化して
        説明ラベルや初期値のズレを防ぐ。
        """
        frame = ttk.Frame(parent)
        widgets: list[ttk.Checkbutton] = []

        row1 = ttk.Frame(frame)
        row1.pack(fill='x', padx=5, pady=2)
        for text_key, var in [
            ('pdf_lossless.linearize', self.pdf_ll_linearize),
            ('pdf_lossless.object_streams', self.pdf_ll_object_streams),
            ('pdf_lossless.clean_metadata', self.pdf_ll_clean_metadata),
        ]:
            checkbox = ttk.Checkbutton(row1, text=t(text_key), variable=var)
            checkbox.pack(side='left', padx=(0, 12))
            widgets.append(checkbox)

        row2 = ttk.Frame(frame)
        row2.pack(fill='x', padx=5, pady=2)
        for text_key, var in [
            ('pdf_lossless.recompress_streams', self.pdf_ll_recompress_streams),
            ('pdf_lossless.remove_unreferenced', self.pdf_ll_remove_unreferenced),
        ]:
            checkbox = ttk.Checkbutton(row2, text=t(text_key), variable=var)
            checkbox.pack(side='left', padx=(0, 12))
            widgets.append(checkbox)

        return frame, widgets
