from __future__ import annotations

"""UI 状態を backend 向け `CompressionRequest` へ正規化する。

controller は widget 操作、backend は request 契約に集中したいので、その間の値変換を
このモジュールへ分離している。文字列入力の補正や engine ごとの採用ルールもここで
吸収し、controller に細かな if 文を増やさない。
"""

from dataclasses import dataclass
from typing import Literal

from backend.contracts import CompressionRequest, VideoCompressionConfig
from backend.settings import (
    VIDEO_ALLOWED_AUDIO_MODES,
    VIDEO_ALLOWED_PRESETS_BY_CODEC,
    VIDEO_CRF_DEFAULT_BY_CODEC,
    VIDEO_CRF_RANGE_BY_CODEC,
    VIDEO_PRESET_DEFAULT_BY_CODEC,
    VIDEO_QUALITY_DEFAULT,
)
from frontend.i18n import get_current_language
from frontend.settings import PDF_LOSSY_DPI_RANGE
from frontend.ui_contracts import CompressionRequestAppProtocol


MAX_RESIZE_DIMENSION = 65535

_CRF_SPAN = 22
_SVT_AV1_PRESET_BY_UI_PRESET = {
    'ultrafast': '8',
    'fast': '7',
    'medium': '6',
    'slow': '4',
}


def quality_to_crf(q: int, codec: Literal['libx264', 'libsvtav1'] = 'libx264') -> int:
    """UI の品質値 (0〜100) をコーデック別 CRF へ変換する。"""
    quality = max(0, min(100, int(q)))
    if codec == 'libsvtav1':
        crf_min, crf_max = VIDEO_CRF_RANGE_BY_CODEC[codec]
        default_crf = VIDEO_CRF_DEFAULT_BY_CODEC[codec]
        default_quality = VIDEO_QUALITY_DEFAULT
        if quality <= default_quality:
            return round(crf_max - (crf_max - default_crf) * quality / default_quality)
        return round(default_crf - (default_crf - crf_min) * (quality - default_quality) / (100 - default_quality))
    base = round(40 - (quality / 100.0) * _CRF_SPAN)
    return base


@dataclass(frozen=True)
class RequestBuildResult:
    """request 本体と、UI 表示やログに使う派生値をまとめた戻り値。"""

    request: CompressionRequest
    resize_config: dict[str, int | bool | str] | bool
    resize_width: int
    resize_height: int


def to_non_negative_int(value: str, max_value: int | None = None) -> int:
    """入力欄文字列を非負整数へ丸める。

    UI 入力欄は空文字や小数を含みうるため、例外を出さず backend が扱える整数へ揃える。
    """
    try:
        parsed = int(float(value.strip()))
        normalized = parsed if parsed >= 0 else 0
        if max_value is not None:
            return min(normalized, max_value)
        return normalized
    except Exception:
        return 0


def build_resize_config(app: CompressionRequestAppProtocol) -> tuple[dict[str, int | bool | str] | bool, int, int]:
    """UI のリサイズ入力を backend が理解しやすい辞書へ変換する。

    `manual` と `long_edge` の UI は入力形態が異なるが、backend には 1 つの設定オブジェクト
    として渡したいので、ここで mode ごとの差を吸収する。
    """
    mode = app.resize_mode.get()
    resize_width = to_non_negative_int(app.resize_width.get(), max_value=MAX_RESIZE_DIMENSION)
    resize_height = to_non_negative_int(app.resize_height.get(), max_value=MAX_RESIZE_DIMENSION)

    try:
        long_edge = to_non_negative_int(app.long_edge_value_str.get(), max_value=MAX_RESIZE_DIMENSION)
    except Exception:
        long_edge = 0

    resize_config: dict[str, int | bool | str] | bool = False
    if app.resize_enabled.get():
        if mode == 'long_edge' and long_edge > 0:
            # 長辺指定は縦横のどちらが長い画像でも同じ設定で再利用できる。
            resize_config = {
                'enabled': True,
                'mode': 'long_edge',
                'long_edge': long_edge,
                'keep_aspect': True,
            }
        elif mode == 'manual' and (resize_width > 0 or resize_height > 0):
            # manual では未入力側を 0 のまま渡し、画像側で片辺指定を解決する。
            resize_config = {
                'enabled': True,
                'mode': 'manual',
                'width': resize_width,
                'height': resize_height,
                'keep_aspect': app.resize_keep_aspect.get(),
            }

    return resize_config, resize_width, resize_height


def build_lossless_options(app: CompressionRequestAppProtocol) -> dict[str, bool]:
    """可逆圧縮オプション群を UI から抽出する。

    UI のチェックボックス集合を 1 箇所で辞書化しておくと、native/GS の採用判定を後段で
    共有しやすい。
    """
    return {
        'linearize': app.pdf_ll_linearize.get(),
        'object_streams': app.pdf_ll_object_streams.get(),
        'clean_metadata': app.pdf_ll_clean_metadata.get(),
        'recompress_streams': app.pdf_ll_recompress_streams.get(),
        'remove_unreferenced': app.pdf_ll_remove_unreferenced.get(),
    }


def resolve_pdf_lossless_options(
    app: CompressionRequestAppProtocol,
    base_options: dict[str, bool],
) -> dict[str, bool] | None:
    """PDF エンジンとモードに応じて可逆オプションの採用可否を決める。

    UI 上では常に可逆オプション群が見えていても、実際に意味を持つのは engine/mode に
    よって異なる。その差分を request 化の段階で明示的に `None` へ落とし込む。
    """
    engine = app.pdf_engine.get()
    if engine == 'gs':
        # Ghostscript 系では追加の pikepdf 最適化を明示的に有効化した時だけ適用する。
        return base_options if app.gs_use_lossless.get() else None

    mode = app.pdf_mode.get()
    return base_options if mode in ('lossless', 'both') else None


def build_video_config(app: CompressionRequestAppProtocol) -> VideoCompressionConfig | None:
    """UI が選択したコーデックの動画設定を構築する。"""
    codec = getattr(app, 'video_codec', None)
    selected = codec.get() if codec is not None else 'libx264'
    if selected not in ('libx264', 'libsvtav1'):
        selected = 'libx264'
    return build_video_config_for_codec(app, selected)


def build_video_config_for_codec(
    app: CompressionRequestAppProtocol,
    codec: Literal['libx264', 'libsvtav1'],
) -> VideoCompressionConfig | None:
    """動画設定をコーデック別に正規化した config へ変換する。動画無効時は None。

    Combobox の表示名は view 側で backend 値へ変換済みの変数に保持するが、想定外の値が
    入っても backend の検証エラーにせず、安全な既定値へ寄せる。
    """
    compat_mode = app.video_enabled.get() and app.video_av1_to_h264_compat.get()
    if not app.video_enabled.get() and not compat_mode:
        return None

    if compat_mode:
        codec = 'libx264'
    preset = app.video_preset.get()
    if codec == 'libsvtav1':
        preset = _SVT_AV1_PRESET_BY_UI_PRESET.get(preset, VIDEO_PRESET_DEFAULT_BY_CODEC[codec])
    elif codec == 'libx264' and preset not in VIDEO_ALLOWED_PRESETS_BY_CODEC[codec]:
        preset = VIDEO_PRESET_DEFAULT_BY_CODEC[codec]
    audio_mode = app.video_audio_mode.get()
    if audio_mode not in VIDEO_ALLOWED_AUDIO_MODES:
        audio_mode = 'copy'

    return VideoCompressionConfig(
        enabled=True,
        codec=codec,
        crf=quality_to_crf(app.video_quality.get(), codec),
        preset=preset,
        audio_mode=audio_mode,  # type: ignore[arg-type]
        # 固定ビットレートは UI に出さず、チャンネル数に応じた自動値に任せる。
        audio_bitrate=None,
        max_long_edge=to_non_negative_int(app.video_max_long_edge.get(), max_value=MAX_RESIZE_DIMENSION),
        av1_to_h264_compat=compat_mode,
    )


def build_compression_request(app: CompressionRequestAppProtocol) -> RequestBuildResult:
    """現在の UI 状態から `CompressionRequest` を構築する。

    controller が backend 用の詳細知識を持たなくてよいように、UI 状態から request 契約へ
    正規化する最後の関門として振る舞う。
    """
    resize_config, resize_width, resize_height = build_resize_config(app)
    lossless_options = build_lossless_options(app)
    pdf_lossless_options = resolve_pdf_lossless_options(app, lossless_options)

    gs_custom_dpi = None
    if app.gs_preset.get() == 'custom':
        # Ghostscript custom DPI は UI と backend の両方で clamp し、極端値でも request を
        # 安全側へ寄せる。
        gs_custom_dpi = max(PDF_LOSSY_DPI_RANGE[0], min(PDF_LOSSY_DPI_RANGE[1], int(app.gs_custom_dpi.get())))
    # カスタム以外のプリセットでは DPI を使わないため、不要な値は None に揃える。

    extract_zip = app.extract_zip.get()
    zip_output_enabled = extract_zip and app.zip_output_enabled.get()

    image_compat = app.image_avif_to_jpeg_compat.get()
    video_compat = app.video_enabled.get() and app.video_av1_to_h264_compat.get()
    video_config = None
    if not (image_compat and not video_compat):
        video_config = build_video_config(app)
    request = CompressionRequest(
        input_dir=app.input_dir.get(),
        output_dir=app.output_dir.get(),
        jpg_quality=app.jpg_quality.get(),
        png_quality=app.png_quality.get(),
        use_pngquant=app.use_pngquant.get(),
        pdf_engine=app.pdf_engine.get(),
        pdf_mode=app.pdf_mode.get(),
        pdf_dpi=app.pdf_dpi.get(),
        pdf_jpeg_quality=app.pdf_jpeg_quality.get(),
        pdf_png_quality=app.pdf_png_quality.get(),
        pdf_lossless_options=pdf_lossless_options,
        gs_preset=app.gs_preset.get(),
        gs_custom_dpi=gs_custom_dpi,
        resize_config=resize_config,
        resize_width=resize_width,
        resize_height=resize_height,
        csv_enable=app.csv_enable.get(),
        csv_path=app.csv_path.get().strip() or None,
        extract_zip=extract_zip,
        zip_output_enabled=zip_output_enabled,
        debug_mode=app.debug_mode.get(),
        copy_non_target_files=app.copy_non_target_files.get(),
        log_language=get_current_language(),
        video_config=video_config,
        image_output_format='original' if image_compat else app.image_output_format.get(),
        avif_quality=app.avif_quality.get(),
        avif_speed=to_non_negative_int(app.avif_speed.get(), max_value=10),
        avif_include_png=app.avif_include_png.get(),
        avif_to_jpeg_compat=image_compat,
    )

    return RequestBuildResult(
        request=request,
        resize_config=resize_config,
        resize_width=resize_width,
        resize_height=resize_height,
    )
