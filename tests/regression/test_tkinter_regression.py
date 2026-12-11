from __future__ import annotations

"""Tk 実体を使った回帰シナリオをまとめる regression test 群。

unit/integration では表現しづらい GUI 導線、ZIP 組み合わせ行列、cleanup と overlap
guard の連携を、実 App に近い形で崩れていないか確認する。
"""

import json
import shutil
import subprocess
import sys
import time
import zipfile
from dataclasses import asdict, replace
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image
from tkinter import filedialog, messagebox

import frontend.settings as frontend_settings
import frontend.ui_tkinter_controller as controller_module
from backend.contracts import CapabilityReport
from backend.orchestrator.job_runner import run_compression_request
from frontend.ui_tkinter_mapper import build_compression_request
from shared.locale_catalog import translate


pytestmark = [pytest.mark.regression, pytest.mark.requires_tk]

VIDEO_CAPABILITIES = CapabilityReport(
    True, True, None, None,
    ffmpeg_path='C:\\tools\\ffmpeg.exe',
    ffmpeg_source='system',
    ffmpeg_encoders=frozenset({'libx264', 'libx265', 'aac'}),
    ffprobe_path='C:\\tools\\ffprobe.exe',
    ffprobe_source='system',
)
AV1_ONLY_VIDEO_CAPABILITIES = replace(
    VIDEO_CAPABILITIES,
    ffmpeg_encoders=frozenset({'libsvtav1', 'aac'}),
)


def wait_threads(app, timeout: float = 15.0) -> None:
    """非同期 worker が自然終了するまで UI イベントループを回す。"""

    start = time.time()
    while time.time() - start < timeout:
        app.update()
        app.update_idletasks()
        alive = [thread for thread in app.threads if thread.is_alive()]
        if not alive:
            # 終了直前に中継された UI コールバック（実行状態の復帰など）を処理しきる。
            app.update()
            return
        time.sleep(0.05)
    raise TimeoutError('worker thread timeout')


def snapshot_input_tree(root: Path) -> dict[str, int]:
    """ZIP 展開前後で入力ツリーが不変かを見るためのスナップショット。"""

    snapshot: dict[str, int] = {}
    for file_path in root.rglob('*'):
        if file_path.is_file():
            rel = str(file_path.relative_to(root)).replace('\\', '/')
            snapshot[rel] = file_path.stat().st_size
    return snapshot


def clear_output_dir(output_dir: Path) -> None:
    """ZIP 行列ケースごとの差分を消すため出力を毎回初期化する。"""

    if output_dir.exists():
        shutil.rmtree(output_dir, ignore_errors=True)
    output_dir.mkdir(parents=True, exist_ok=True)


def create_zip_fixture(input_dir: Path) -> tuple[Path, Path, Path]:
    """通常ファイル + ZIP 内 target/non-target を含む行列用 fixture を作る。"""

    normal_jpg = input_dir / 'normal.jpg'
    normal_txt = input_dir / 'normal.txt'
    zip_dir = input_dir / 'subpack'
    zip_dir.mkdir(parents=True, exist_ok=True)
    zip_path = zip_dir / 'myzip.zip'

    Image.new('RGB', (320, 240), color=(0, 0, 255)).save(normal_jpg, 'JPEG', quality=95)
    normal_txt.write_text('normal-text', encoding='utf-8')

    payload_root = input_dir / '_payload_tmp'
    payload_img = payload_root / 'img' / 'photo.jpg'
    payload_txt = payload_root / 'docs' / 'readme.txt'
    payload_img.parent.mkdir(parents=True, exist_ok=True)
    payload_txt.parent.mkdir(parents=True, exist_ok=True)
    Image.new('RGB', (240, 180), color=(128, 64, 32)).save(payload_img, 'JPEG', quality=95)
    payload_txt.write_text('zip-non-target', encoding='utf-8')

    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(payload_img, arcname='img/photo.jpg')
        archive.write(payload_txt, arcname='docs/readme.txt')

    shutil.rmtree(payload_root, ignore_errors=True)
    return zip_path, normal_jpg, normal_txt


def run_zip_matrix_tests(app, input_dir: Path, output_dir: Path) -> None:
    """ZIP 展開・mirror・ZIP出力の 3 軸組み合わせを回帰確認する。"""

    zip_path, _, _ = create_zip_fixture(input_dir)
    input_before = snapshot_input_tree(input_dir)

    def execute_case(extract_zip: bool, mirror_mode: bool, zip_output_mode: bool = False) -> None:
        app.extract_zip.set(extract_zip)
        app._update_zip_output_controls()
        app.copy_non_target_files.set(mirror_mode)
        app.zip_output_enabled.set(zip_output_mode)
        app._update_zip_output_controls()
        expected_zip_output_mode = extract_zip and zip_output_mode
        request = build_compression_request(app).request
        assert request.extract_zip is extract_zip
        assert request.copy_non_target_files is mirror_mode
        assert app.zip_output_enabled.get() is expected_zip_output_mode
        assert app.zip_output_check.instate(('disabled',)) is (not extract_zip)
        assert request.zip_output_enabled is expected_zip_output_mode
        captured: list[object] = []
        run_compression_request(request=request, event_callback=captured.append)
        assert any(getattr(event, 'kind', '') == 'progress' for event in captured), 'progress event missing in zip case'
        assert any(getattr(event, 'kind', '') == 'stats' for event in captured), 'stats event missing in zip case'

    for extract_zip, mirror_mode, zip_output_mode in product((False, True), repeat=3):
        case_label = (
            f'extract_zip={extract_zip}, '
            f'mirror_mode={mirror_mode}, '
            f'zip_output_mode={zip_output_mode}'
        )
        clear_output_dir(output_dir)
        execute_case(extract_zip=extract_zip, mirror_mode=mirror_mode, zip_output_mode=zip_output_mode)

        normal_jpg_output = output_dir / 'normal.jpg'
        normal_txt_output = output_dir / 'normal.txt'
        zipped_output = output_dir / 'subpack' / 'myzip.zip'
        folder_output = output_dir / 'subpack' / 'myzip'
        zipped_file_entries: set[str] = set()

        assert normal_jpg_output.exists(), case_label
        assert normal_txt_output.exists() is mirror_mode, case_label

        expected_zip_exists = mirror_mode or (extract_zip and zip_output_mode)
        expected_folder_exists = extract_zip and not zip_output_mode
        expected_zip_files = {'img/photo.jpg'}
        if mirror_mode:
            expected_zip_files.add('docs/readme.txt')

        assert zipped_output.exists() is expected_zip_exists, case_label
        assert folder_output.exists() is expected_folder_exists, case_label

        if zipped_output.exists():
            with zipfile.ZipFile(zipped_output, 'r') as archive:
                zipped_file_entries = {name for name in archive.namelist() if not name.endswith('/')}
            assert zipped_file_entries == expected_zip_files, case_label

        photo_output = folder_output / 'img' / 'photo.jpg'
        txt_output = folder_output / 'docs' / 'readme.txt'
        assert photo_output.exists() is expected_folder_exists, case_label
        assert txt_output.exists() is (expected_folder_exists and mirror_mode), case_label

    input_after = snapshot_input_tree(input_dir)
    assert input_before == input_after
    assert zip_path.exists()


def seed_sample_images(input_dir: Path) -> tuple[Path, Path]:
    """GUI 導線テストで十分な JPG/PNG 入力を用意する。"""

    jpg_path = input_dir / 'sample.jpg'
    png_path = input_dir / 'sample.png'
    Image.new('RGB', (320, 240), color=(255, 0, 0)).save(jpg_path, 'JPEG', quality=95)
    Image.new('RGB', (320, 240), color=(0, 255, 0)).save(png_path, 'PNG')
    return jpg_path, png_path


def test_dialog_drop_and_csv_flow(tk_regression_app, monkeypatch: pytest.MonkeyPatch) -> None:
    app, input_dir, output_dir = tk_regression_app
    jpg_path, _ = seed_sample_images(input_dir)
    csv_file = output_dir / 'check.csv'

    monkeypatch.setattr(filedialog, 'askdirectory', lambda initialdir=None: str(input_dir))
    app.choose_input()
    assert Path(app.input_dir.get()) == input_dir

    monkeypatch.setattr(filedialog, 'askdirectory', lambda initialdir=None: str(output_dir))
    app.choose_output()
    assert Path(app.output_dir.get()) == output_dir

    app._on_drop_input(SimpleNamespace(data='{' + str(jpg_path) + '}'))
    assert Path(app.input_dir.get()) == input_dir

    monkeypatch.setattr(filedialog, 'asksaveasfilename', lambda **kwargs: str(csv_file))
    app._choose_csv_path()
    assert Path(app.csv_path.get()) == csv_file


def test_request_mapping_and_compression_run_produces_outputs(tk_regression_app) -> None:
    app, input_dir, output_dir = tk_regression_app
    seed_sample_images(input_dir)
    csv_file = output_dir / 'check.csv'

    app.input_dir.set(str(input_dir))
    app.output_dir.set(str(output_dir))
    app.jpg_quality.set(75)
    app.png_quality.set(70)
    app.resize_enabled.set(True)
    app.resize_mode.set('long_edge')
    app.long_edge_value_str.set('256')
    app.csv_enable.set(True)
    app.csv_path.set(str(csv_file))
    app.extract_zip.set(False)

    request = build_compression_request(app).request
    captured: list[object] = []
    run_compression_request(request=request, event_callback=captured.append)

    assert (output_dir / 'sample.jpg').exists()
    assert (output_dir / 'sample.png').exists()
    assert any(getattr(event, 'kind', '') == 'progress' for event in captured)
    assert any(getattr(event, 'kind', '') == 'stats' for event in captured)


def test_start_compress_cleanup_output_and_overlap_guard(tk_regression_app, monkeypatch: pytest.MonkeyPatch) -> None:
    app, input_dir, output_dir = tk_regression_app
    seed_sample_images(input_dir)

    app.input_dir.set(str(input_dir))
    app.output_dir.set(str(output_dir))

    original_runner = controller_module.run_compression_request
    try:
        def fake_runner(request, event_callback, job_control=None):
            event_callback(SimpleNamespace(kind='log', message='dummy'))
            event_callback(SimpleNamespace(kind='progress', current=1, total=1))
            event_callback(SimpleNamespace(kind='stats', orig_total=1, out_total=1, saved=0, saved_pct=0.0))

        pending_ui_callbacks: list = []
        controller_module.run_compression_request = fake_runner
        app.log = lambda msg: None
        app.update_progress = lambda current, total: None
        app.update_stats = lambda orig_total, out_total, saved, saved_pct: None
        app._set_status = lambda text: None
        # mainloop 外のワーカーからは after() を使えないため、UI 中継は手動で回す。
        app._schedule_on_ui_thread = pending_ui_callbacks.append

        app.start_compress()
        wait_threads(app)
        for callback in pending_ui_callbacks:
            callback()
        assert app._job_running is False
    finally:
        controller_module.run_compression_request = original_runner
        del app._schedule_on_ui_thread

    shutil.copy2(input_dir / 'sample.jpg', output_dir / 'sample.jpg')
    shutil.copy2(input_dir / 'sample.png', output_dir / 'sample.png')

    monkeypatch.setattr(messagebox, 'askyesno', lambda *args, **kwargs: True)
    monkeypatch.setattr(messagebox, 'showerror', lambda *args, **kwargs: None)
    app.cleanup_output()
    wait_threads(app)
    assert not (output_dir / 'sample.jpg').exists()
    assert not (output_dir / 'sample.png').exists()

    app.input_dir.set(str(input_dir))
    app.output_dir.set(str(input_dir))
    monkeypatch.setattr(messagebox, 'showwarning', lambda *args, **kwargs: None)
    app._validate_and_fix_dirs()
    assert app.input_dir.get() != app.output_dir.get()


def test_zip_matrix_full_regression(tk_regression_app) -> None:
    app, input_dir, output_dir = tk_regression_app
    app.input_dir.set(str(input_dir))
    app.output_dir.set(str(output_dir))
    app.csv_path.set(str(output_dir / 'zip_cases.csv'))

    run_zip_matrix_tests(app, input_dir, output_dir)


def test_app_settings_tab_is_built_with_sound_toggles(tk_regression_app) -> None:
    app, _input_dir, _output_dir = tk_regression_app

    assert len(app.notebook.tabs()) == 4
    assert app.play_startup_sound.get() is True
    assert app.play_cleanup_sound.get() is True


def test_compression_defaults_form_applies_saves_and_reloads(tk_regression_app) -> None:
    app, _input_dir, _output_dir = tk_regression_app

    assert app.compression_defaults_section.winfo_exists()
    assert app.compression_default_vars['pdf_dpi'] is not app.pdf_dpi
    assert app.compression_default_vars['pdf_dpi'].get() == app.pdf_dpi.get()

    app.compression_default_vars['pdf_dpi'].set(260)

    assert app.pdf_dpi.get() == 260
    assert app.gs_custom_dpi.get() == 260
    assert app.dpi_val_label.cget('text') == '260'
    assert app.gs_dpi_val_label.cget('text') == '260'
    assert app.compression_default_pdf_dpi_entry_var.get() == '260'
    assert 'DPI 260' in app.lossy_lf.header.cget('text')

    app.compression_default_pdf_dpi_entry_var.set('275')
    app._commit_compression_default_entry('pdf_dpi', 36, 600)
    assert app.compression_default_vars['pdf_dpi'].get() == 275
    assert app.pdf_dpi.get() == 275
    assert app.gs_custom_dpi.get() == 275

    app.compression_default_pdf_dpi_entry_var.set('9999')
    app._commit_compression_default_entry('pdf_dpi', 36, 600)
    assert app.compression_default_pdf_dpi_entry_var.get() == '600'
    assert app.pdf_dpi.get() == 600

    app.compression_default_pdf_dpi_entry_var.set('invalid')
    app._commit_compression_default_entry('pdf_dpi', 36, 600)
    assert app.compression_default_pdf_dpi_entry_var.get() == '600'

    app.compression_default_vars['gs_preset'].set('printer')
    assert app.gs_preset.get() == 'printer'

    app.compression_default_vars['resize_enabled'].set(True)
    app.compression_default_vars['resize_mode'].set('manual')
    app.compression_default_vars['resize_width'].set('1280')
    app.compression_default_vars['resize_height'].set('720')
    app.compression_default_vars['resize_keep_aspect'].set(False)
    app.compression_default_vars['resize_long_edge'].set('1920')
    assert app.resize_enabled.get() is True
    assert app.resize_mode.get() == 'manual'
    assert app.resize_width.get() == '1280'
    assert app.resize_height.get() == '720'
    assert app.resize_keep_aspect.get() is False
    assert app.long_edge_value_str.get() == '1920'

    audio_labels = app._video_audio_labels()
    audio_mode = next(key for key in audio_labels if key != app.video_audio_mode.get())
    app.compression_default_vars['video_audio_mode'].set(audio_mode)
    assert app.video_audio_mode.get() == audio_mode
    assert app._video_audio_display_var.get() == audio_labels[audio_mode]

    deadline = time.monotonic() + 2
    while app._compression_defaults_save_after_id is not None and time.monotonic() < deadline:
        app.update()
        time.sleep(0.02)
    assert app._compression_defaults_save_after_id is None
    saved_defaults = frontend_settings.load_app_settings()['compression_defaults']
    assert saved_defaults['pdf_dpi'] == 600
    assert saved_defaults['gs_preset'] == 'printer'
    assert saved_defaults['resize_enabled'] is True
    assert saved_defaults['resize_mode'] == 'manual'
    assert saved_defaults['resize_width'] == '1280'
    assert saved_defaults['resize_height'] == '720'
    assert saved_defaults['resize_keep_aspect'] is False
    assert saved_defaults['resize_long_edge'] == '1920'

    app.destroy()
    import frontend.ui_tkinter as ui_module

    restarted = ui_module.App()
    try:
        restarted.withdraw()
        assert restarted.pdf_dpi.get() == 600
        assert restarted.gs_custom_dpi.get() == 600
        assert restarted.gs_preset.get() == 'printer'
        assert restarted.resize_enabled.get() is True
        assert restarted.resize_mode.get() == 'manual'
        assert restarted.resize_width.get() == '1280'
        assert restarted.resize_height.get() == '720'
        assert restarted.resize_keep_aspect.get() is False
        assert restarted.long_edge_value_str.get() == '1920'
        assert restarted.video_audio_mode.get() == audio_mode
    finally:
        restarted.destroy()


def test_compression_defaults_reset_button_restores_factory_values(
    tk_regression_app,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app, _input_dir, _output_dir = tk_regression_app
    monkeypatch.setattr(messagebox, 'askyesno', lambda *_args, **_kwargs: True)
    app.compression_default_vars['pdf_dpi'].set(300)
    assert app.pdf_dpi.get() == 300

    app._reset_compression_defaults()

    defaults = frontend_settings.factory_compression_defaults()
    assert app.compression_defaults == defaults
    assert app.pdf_dpi.get() == defaults['pdf_dpi']
    assert frontend_settings.load_app_settings()['compression_defaults'] == defaults


def test_saved_av1_default_falls_back_when_encoder_is_unavailable(
    tmp_path: Path,
) -> None:
    pytest.importorskip('tkinterdnd2')
    input_dir = tmp_path / 'input'
    output_dir = tmp_path / 'output'
    input_dir.mkdir()
    output_dir.mkdir()
    report_data = asdict(VIDEO_CAPABILITIES)
    report_data['ffmpeg_encoders'] = sorted(VIDEO_CAPABILITIES.ffmpeg_encoders)
    payload = json.dumps({
        'report': report_data,
        'enabled': True,
        'input_dir': str(input_dir),
        'output_dir': str(output_dir),
        'compression_defaults': {'video_codec': 'libsvtav1'},
    })
    probe = Path(__file__).with_name('video_ui_probe.py')
    completed = subprocess.run(
        [sys.executable, str(probe), payload],
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='replace',
        timeout=30,
        creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
    )
    assert completed.returncode == 0, completed.stderr
    result_lines = [
        line.removeprefix('PJP_UI_RESULT=')
        for line in completed.stdout.splitlines()
        if line.startswith('PJP_UI_RESULT=')
    ]
    assert len(result_lines) == 1, completed.stdout
    state = json.loads(result_lines[0])
    if 'skip' in state:
        pytest.skip(state['skip'])

    assert state['codec_label'] == 'libx264'
    assert state['stored_video_codec'] == 'libsvtav1'


def test_compression_accordions_start_closed_and_preserve_widget_state(tk_regression_app) -> None:
    app, _input_dir, _output_dir = tk_regression_app
    sections = (
        app.lossy_lf,
        app.native_lossless_lf,
        app.img_lf,
        app.video_options_section,
    )

    assert all(not section.expanded for section in sections)
    assert all(section.content.winfo_manager() == '' for section in sections)
    assert 'DPI 150' in app.lossy_lf.header.cget('text')
    assert 'JPG 70' in app.img_lf.header.cget('text')
    assert 'PNG 70' in app.img_lf.header.cget('text')
    assert 'pngquant なし' in app.img_lf.header.cget('text')
    assert '音声: そのままコピー' in app.video_options_section.header.cget('text')

    app.dpi_scale.config(state='disabled')
    app.lossy_lf.header.invoke()
    app.update_idletasks()
    assert app.lossy_lf.expanded
    assert app.lossy_lf.content.winfo_manager() == 'pack'
    assert app.dpi_scale.cget('state') == 'disabled'

    app.pdf_dpi.set(200)
    assert 'DPI 200' not in app.lossy_lf.header.cget('text')

    app.lossy_lf.header.invoke()
    app.update_idletasks()
    assert not app.lossy_lf.expanded
    assert app.lossy_lf.content.winfo_manager() == ''
    assert app.dpi_scale.cget('state') == 'disabled'
    assert 'DPI 200' in app.lossy_lf.header.cget('text')

    assert app.image_compat_check.winfo_manager() == 'pack'
    assert app.image_compat_check.master.master is app.img_lf.master
    assert app.video_compat_check.winfo_manager() == 'pack'
    assert app.video_compat_check.master.master is app.video_options_section.master
    assert app.video_long_edge_combo.master.master is app.video_options_section.master

    for section, compat_switch in (
        (app.img_lf, app.image_compat_check),
        (app.video_options_section, app.video_compat_check),
    ):
        section.header.invoke()
        app.update_idletasks()
        assert compat_switch.winfo_manager() == 'pack'
        section.header.invoke()
        app.update_idletasks()
        assert compat_switch.winfo_manager() == 'pack'


def test_notebook_height_tracks_selected_tab_and_accordions(tk_regression_app) -> None:
    app, _input_dir, _output_dir = tk_regression_app
    app.deiconify()
    app.update()

    def assert_selected_tab_fits() -> int:
        app.update()
        tab = app.nametowidget(app.notebook.select())
        assert abs(tab.winfo_height() - tab.winfo_children()[0].winfo_reqheight()) <= 2
        gap = app.start_button.winfo_rooty() - (tab.winfo_rooty() + tab.winfo_height())
        assert 0 <= gap <= 40
        return app.notebook.winfo_height()

    closed_height = assert_selected_tab_fits()
    sections = (app.lossy_lf, app.native_lossless_lf, app.img_lf, app.video_options_section)
    for section in sections:
        section.header.invoke()
        assert assert_selected_tab_fits() > closed_height
        section.header.invoke()
        assert assert_selected_tab_fits() == closed_height

    for section in sections:
        section.header.invoke()
    assert assert_selected_tab_fits() > closed_height
    app.main_canvas.yview_moveto(1)
    app.update()
    assert app.main_canvas.yview()[1] == 1.0
    assert app.start_button.winfo_rooty() + app.start_button.winfo_height() <= (
        app.main_canvas.winfo_rooty() + app.main_canvas.winfo_height()
    )

    for tab in (app.output_settings_tab, app.app_settings_tab, app.log_tab, app.settings_tab):
        app.notebook.select(tab)
        assert_selected_tab_fits()

    for section in sections:
        section.header.invoke()
    assert_selected_tab_fits()
    assert app.notebook.winfo_height() == closed_height

    app.pdf_engine.set('gs')
    app._update_pdf_controls()
    gs_closed_height = assert_selected_tab_fits()
    app.gs_lossless_lf.header.invoke()
    assert assert_selected_tab_fits() > gs_closed_height
    app.gs_lossless_lf.header.invoke()
    assert assert_selected_tab_fits() == gs_closed_height


@pytest.mark.parametrize(
    ('report', 'available', 'enabled', 'reason_key'),
    [
        pytest.param(
            replace(VIDEO_CAPABILITIES, ffmpeg_path=None, ffmpeg_source='unavailable'),
            False, True, 'video_ffmpeg_missing', id='ffmpeg-missing',
        ),
        pytest.param(
            replace(VIDEO_CAPABILITIES, ffprobe_path=None, ffprobe_source='unavailable'),
            False, True, 'video_ffprobe_missing', id='ffprobe-missing',
        ),
        pytest.param(
            replace(VIDEO_CAPABILITIES, ffmpeg_detection_error='broken binary'),
            False, True, None, id='ffmpeg-detection-failed',
        ),
        pytest.param(
            replace(VIDEO_CAPABILITIES, ffmpeg_encoders=frozenset({'libx264', 'aac'})),
            True, True, None, id='system-ffmpeg-without-hevc-encoder',
        ),
        pytest.param(AV1_ONLY_VIDEO_CAPABILITIES, True, True, None, id='av1-only-encoder'),
        pytest.param(VIDEO_CAPABILITIES, True, False, None, id='video-disabled'),
        pytest.param(VIDEO_CAPABILITIES, True, True, None, id='video-enabled'),
    ],
)
def test_video_controls_and_tabs_at_startup(
    report: CapabilityReport, available: bool, enabled: bool, reason_key: str | None, tmp_path: Path,
) -> None:
    pytest.importorskip('tkinterdnd2')
    input_dir = tmp_path / 'input'
    output_dir = tmp_path / 'output'
    input_dir.mkdir()
    output_dir.mkdir()
    report_data = asdict(report)
    report_data['ffmpeg_encoders'] = sorted(report.ffmpeg_encoders)
    payload = json.dumps({
        'report': report_data, 'enabled': enabled, 'input_dir': str(input_dir), 'output_dir': str(output_dir),
    })
    probe = Path(__file__).with_name('video_ui_probe.py')
    completed = subprocess.run(
        [sys.executable, str(probe), payload],
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='replace',
        timeout=30,
        creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
    )
    assert completed.returncode == 0, completed.stderr
    result_lines = [line.removeprefix('PJP_UI_RESULT=') for line in completed.stdout.splitlines() if line.startswith('PJP_UI_RESULT=')]
    assert len(result_lines) == 1, completed.stdout
    state = json.loads(result_lines[0])
    if 'skip' in state:
        pytest.skip(state['skip'])

    assert state['tab_order_ok'] and state['tab_selection_ok']
    assert state['stop_state'] == 'disabled'
    assert state['enable_disabled'] is not available
    assert state['quality_state'] == ('normal' if available and enabled else 'disabled')
    assert state['h265_widget_present'] is False
    expected_codec = 'libsvtav1' if report.av1_encode_available and not report.h264_encode_available else 'libx264'
    assert state['codec_label'] == expected_codec
    expected_options = [
        codec for codec, supported in (
            ('libx264', report.h264_encode_available),
            ('libsvtav1', report.av1_encode_available),
        ) if supported
    ]
    assert state['codec_options'] == expected_options
    assert 'H.265' not in state['engine_status']
    assert state['combos_readonly'] == [available and enabled] * 4
    assert state['combos_disabled'] == [not (available and enabled)] * 4
    if reason_key:
        assert translate('ja', reason_key) in state['engine_status']
    if report.ffmpeg_detection_error:
        assert report.ffmpeg_detection_error in state['engine_status']
    if available:
        assert state['combos_disabled_after_toggle']
        assert state['combos_readonly_after_toggle']