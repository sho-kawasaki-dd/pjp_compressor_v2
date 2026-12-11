# PDF / JPG / PNG Compressor v2

**Batch-compress PDF, JPEG, PNG, AVIF, and video files by folder — Windows GUI application.**
フォルダ単位で PDF・JPEG・PNG・AVIF・動画ファイルを一括圧縮できる Windows GUI アプリケーションです。

> AVIF and AV1 support is included in **v2.8.1**. v2.8.0 was not released.
> AVIF / AV1 対応は **v2.8.1** に含まれます。v2.8.0 はリリースされていません。
> The current release is **v2.8.2**.
> 現行リリースは **v2.8.2** です。

> はじめて利用する方は、[一般ユーザー向け取扱説明書](USER_GUIDE.md)をご覧ください。

[![License: AGPL-3.0-or-later](https://img.shields.io/badge/License-AGPL--3.0--or--later-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.13%2B-blue)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)](https://www.microsoft.com/windows)

---

## Features / 主な機能

**PDF Compression / PDF 圧縮**
- **Ghostscript engine** — Re-distills PDFs using Ghostscript presets (`/screen`, `/ebook`, `/printer`, `/prepress`, `/default`) or custom DPI. Optional lossless pikepdf structural optimization can be combined.
  Ghostscript プリセット（`/screen` ～ `/prepress`）またはカスタム DPI で PDF を再蒸留。pikepdf 可逆最適化との組み合わせも可能。
- **Native engine** — Lossy/lossless/both modes using PyMuPDF (image recompression) + pikepdf (lossless optimization). CMYK-to-RGB normalization, soft-mask transparency preservation, PNG quantization via pngquant.
  PyMuPDF + pikepdf によるネイティブ処理。CMYK → RGB 正規化、soft mask 透過保持、pngquant PNG 量子化に対応。

**Image Compression / 画像圧縮**
- JPEG / PNG quality-controlled compression via Pillow (quality 0–100).
  Pillow による品質指定圧縮（0–100）。
- Lossy PNG compression via pngquant when available.
  pngquant によるPNG不可逆圧縮（利用可能な場合）。
- Optional JPEG-to-AVIF output with quality and speed controls. PNG conversion is opt-in; AVIF outputs that are not smaller keep the original. AVIF-to-JPEG compatibility conversion is separate and may increase file size.
  JPEG の AVIF 出力（品質・速度設定）に対応し、PNG は任意で対象にできます。AVIF 出力が小さくならない場合は元画像を維持します。AVIF→JPEG 互換変換は別設定で、容量が増える場合があります。
- Batch resizing: manual (width / height) or long-edge preset (640–3840 px) with aspect-ratio preservation.
  バッチリサイズ：手動（幅/高さ）または長辺プリセット（640〜3840 px）、アスペクト比保持対応。

**App Settings / アプリ設定**
- Compression defaults for PDF, images, and video can be saved from the **App Settings** tab. Changes are applied immediately to the current controls and restored on the next launch.
  **アプリ設定**タブから PDF・画像・動画の初期値を保存できます。変更は現在の圧縮設定へ即座に反映され、次回起動時にも復元されます。
- PDF defaults include the Ghostscript preset and a shared DPI value. The DPI can be entered with either a slider or a text box (36–600) and is also used as Ghostscript's custom DPI.
  PDF の初期値には Ghostscript プリセットと共通 DPI が含まれます。DPI はスライダーまたは入力欄（36〜600）で設定でき、Ghostscript のカスタム DPI にも同期されます。
- Image resize defaults include enabled / disabled, manual or long-edge mode, width, height, aspect-ratio preservation, and the long-edge value.
  画像リサイズの初期値として、有効 / 無効、手動 / 長辺モード、幅、高さ、アスペクト比保持、長辺サイズを設定できます。
- Turning AVIF→JPEG or AV1→H.264 compatibility conversion back off restores the PDF and normal compression controls automatically.
  AVIF→JPEG または AV1→H.264 の互換変換をOFFへ戻すと、PDF設定や通常圧縮設定のグレーアウトも自動的に解除されます。

**Video Compression / 動画圧縮**
- ffmpeg / ffprobe process `.mp4`, `.mov`, `.avi`, `.mkv`, `.webm`, `.wmv`, and `.m4v`; H.264 or AV1 output can be selected. Normal video output is kept only when smaller. AV1-to-H.264 compatibility conversion always emits a verified conversion even when larger.
  ffmpeg / ffprobe で動画を処理し、H.264 または AV1 出力を選べます。通常の動画出力は元より小さい場合のみ採用し、AV1→H.264 互換変換は検証済みの出力を容量に関係なく作成します。
- AV1 video conversion requires a usable AV1 decoder. H.265/HEVC is prohibited and HEVC inputs are copied unchanged without starting ffmpeg. In compatibility mode, only the explicitly enabled AVIF and/or AV1 categories are processed; other files are skipped (or copied unchanged when mirror mode is enabled).
  AV1 動画の変換には利用可能な AV1 デコーダーが必要です。H.265/HEVC は対象外で、HEVC 入力は ffmpeg を起動せず維持します。互換変換モードでは選択した AVIF / AV1 のみ処理し、それ以外には触れません（ミラー設定時のみ無変換コピー）。
- The first non-cover video, all audio and subtitle tracks, and related language, selection, chapter, orientation, and metadata information are preserved where possible. Additional video and cover art are outside the preservation target.
  最初のカバーアート以外の本編映像、全音声・全字幕、および言語・選択状態・チャプター・表示向き・メタデータなどの関連情報を可能な限り保持します。追加映像とカバーアートは保持対象外です。
- Audio defaults to copying AAC, MP3, AC-3, E-AC-3, ALAC, and FLAC. Other codecs, including Opus, are converted to AAC per track with a log notice; explicit AAC changes audio quality, and **No audio** removes all audio. Container support does not guarantee playback on every device.
  音声の既定はコピーで、AAC / MP3 / AC-3 / E-AC-3 / ALAC / FLAC が対象です。Opus などそれ以外はトラックごとに AAC へ変換し、ログに通知します。AAC 指定は音質を変え、**音声なし**は全音声を削除します。MP4 に格納できても全機器で再生できるとは限りません。
- HDR (including iPhone HDR), video over 8-bit, audio-only files, subtitles needing conversion or forced-subtitle flags, attachments, and unsupported data streams keep the original file. When publishing MP4, `tmcd` / `mebx` data streams are dropped and recorded in CSV notes.
  HDR（iPhone の HDR 撮影を含む）、8bit 超、映像なし、字幕変換が必要な動画・強制字幕、添付ファイルや未対応データストリームを含む動画は元ファイルを維持します。MP4 出力時は `tmcd` / `mebx` を削除し、CSV の備考に記録します。
- Only a smaller, verified result is published as MP4. Otherwise the original is copied with its original extension regardless of the mirror setting; an ordinary processing failure is copied only when mirroring is enabled.
  検証済みかつ元より小さい場合のみ MP4 を出力します。保持条件を満たせない場合やサイズが減らない場合は、ミラー設定に関係なく元の拡張子のままコピーします。通常の処理失敗時のコピーはミラー設定に従います。
- Only one job and one video encode run at a time; images and PDFs use separate workers. This does **not** cap CPU usage. Stop or exit waits for active work and leaves completed results in place.
  ジョブは同時に1件、動画エンコードは同時に1件です。画像・PDF は別ワーカーで処理します。CPU使用率の上限は**保証しません**。停止・終了時は実行中の処理を待ち、配置済みの結果は残ります。
- Output names are stable across reruns and existing destinations are overwritten. If a previous run produced an MP4 but a later run keeps a `.mov` original, the older MP4 remains.
  再実行時も出力名は変わらず、同名の既存出力は上書きします。前回 MP4 を出力した入力が次回 `.mov` の元維持になっても、古い MP4 は残ります。

**Archive & Workflow / アーカイブとワークフロー**
- Auto-extract ZIP archives with security checks (path traversal prevention, 10,000-member / 1 GB limits).
  ZIP 自動展開（パストラバーサル防止、メンバー数・サイズ上限付き）。
- Parallel processing via `ThreadPoolExecutor` for large batches.
  `ThreadPoolExecutor` による並列処理で大量ファイルにも対応。
- Per-file statistics and CSV log export.
  ファイルごとの圧縮統計と CSV ログ出力。
- Compatibility conversions are included in totals; overall size growth is reported as an increase rather than a reduction.
  互換変換も完了統計に含め、合計サイズが増えた場合は削減ではなく増加として表示します。
- Graceful degradation — app remains functional even when Ghostscript or pngquant is absent.
  Ghostscript / pngquant が未導入でもアプリは起動を継続し、該当機能のみ無効化されます。

**UI Localization / UI 多言語対応**
- Japanese / English UI localization is built in. All visible labels, dialogs, logs, and startup text are routed through locale files under `frontend/config_data/locales/`.
  日本語 / English の UI 多言語対応を組み込み済みです。表示ラベル、ダイアログ、ログ、起動時メッセージは `frontend/config_data/locales/` 配下のロケールファイルで管理されます。
- The language can be selected in the App Settings tab and is saved to `ui_catalogs.json` (`app_settings.language`), then applied on the next launch.
  言語はアプリ設定タブで選択でき、`ui_catalogs.json` の `app_settings.language` に保存されて、次回起動時に反映されます。
- Default folders and the desktop folder creation flow also follow the selected UI language.
  既定フォルダ名やデスクトップフォルダ作成の確認文も、選択した UI 言語に追従します。
- Task L-N: controller の状態更新をログ本文依存から `ProgressEvent` ベースへ整理し、cleanup 呼び出し境界も安定したキー渡しに変更しました。
- Task L-N: cleanup / image / PDF / worker のログ処理と message 合成を整え、JA/EN のログ多言語化を維持しやすい構成にしました。
- Task L-N: 関連する unit / integration テストを更新し、ログ本文の自然言語変更でも UI 状態が壊れないことを確認しました。
---

## Requirements / 動作環境

| | |
|---|---|
| **OS** | Windows 10 / 11 (64-bit) |
| **Python** | Not required for the installer edition / インストーラー版は不要 |
| **Ghostscript** | Optional — bundled in installer / 任意（インストーラーにバンドル） |
| **pngquant** | Optional — bundled in installer / 任意（インストーラーにバンドル） |
| **ffmpeg / ffprobe** | Both required for video; missing tools disable video only / 動画には両方必要。未検出時は動画のみ無効 |

---

## Installation / インストール

### Installer (recommended) / インストーラー（推奨）

1. Download an installer (`.exe`) from the [Releases](https://github.com/sho-kawasaki-dd/pjp_compressor_v2/releases) page.
   [Releases](https://github.com/sho-kawasaki-dd/pjp_compressor_v2/releases) ページからインストーラー（`.exe`）をダウンロードします。
2. Run the installer and follow the on-screen instructions.
   インストーラーを実行し、画面の指示に従います。
3. Launch **PDF JPG PNG Compressor** from the Start menu or desktop shortcut.
   スタートメニューまたはデスクトップのショートカットからアプリを起動します。

> Ghostscript and pngquant are bundled with the installer and require no separate installation.
> Ghostscript および pngquant はインストーラーにバンドルされており、別途インストールは不要です。

### Third-party source code / サードパーティのソースコード

For releases that include Ghostscript, pngquant, or FFmpeg binaries in the installer, the corresponding source archives will be published as separate assets in the same GitHub Release as the installer. The planned archives are:

- `libimagequant-main.zip` — libimagequant (pngquant dependency)
- `pngquant-main.zip` — pngquant
- `x264-source.tar.gz` — x264 source used by the approved FFmpeg build
- `svt-av1-source.tar.gz` — SVT-AV1 4.0.0 source used by the approved FFmpeg build
- `dav1d-source.tar.gz` — dav1d 1.5.3 source used by the approved FFmpeg build
- `ghostpdl-10.08.0.tar.gz` — Ghostscript
- `ffmpeg-source.tar.gz` — FFmpeg n9.0.2 source used by the approved build

インストーラーに Ghostscript、pngquant、FFmpeg のバイナリを含めるリリースでは、対応するソースアーカイブをインストーラーと同じ GitHub Release の別アセットとして掲載します。掲載予定のファイルと対応するソフトウェアは上記のとおりです。各リリースで、実際に同梱したバイナリとソースのバージョンおよび対応関係を確認してください。

---

## Usage / 使い方

1. **Select input folder / 入力フォルダを選択**
   Click "Browse" or drag-and-drop a folder onto the input field.
   「参照」ボタンをクリックするか、入力フィールドにフォルダをドラッグ＆ドロップします。

2. **Select output folder / 出力フォルダを選択**
   Choose a destination folder for compressed files.
   圧縮後のファイルを保存するフォルダを選択します。

3. **Configure settings / 設定を選択**
   Use the four tabs: Compression Settings, Output Settings, App Settings, and Log / Progress.
   「圧縮設定」「出力設定」「アプリ設定」「ログ・進捗」の4タブから設定します。

   In **App Settings**, configure startup defaults for PDF, image, video, and image resizing. PDF DPI supports slider and text input; the value is shared with Ghostscript custom DPI. The selected Ghostscript preset and resize settings are saved for the next launch.
   **アプリ設定**ではPDF・画像・動画・画像リサイズの起動時初期値を設定できます。PDF DPI はスライダーと入力欄のどちらでも指定でき、Ghostscript のカスタム DPI と共有されます。選択した Ghostscript プリセットとリサイズ設定も次回起動時へ保存されます。

4. **Run / 実行**
   Click "Start" to begin, or "Stop" to cancel and display partial totals. A second job or cleanup cannot start while work is running.
   「開始」で処理を実行し、「停止」で中断して部分集計を表示します。実行中は別のジョブやクリーンアップを開始できません。

5. **Review results / 結果を確認**
   Total savings and per-file statistics are displayed after processing. Optionally export a CSV log.
   処理完了後、合計削減量とファイルごとの統計が表示されます。CSV ログのエクスポートも可能です。

The output folder contains a hidden `.pjp_work/` directory for the output lock and video work files; output cleanup excludes it. Compression and output cleanup cannot use the same output folder concurrently, even from different app instances.
出力フォルダ直下にはロックと動画作業用の隠しフォルダ `.pjp_work/` が作られ、出力クリーンアップから除外されます。別インスタンスを含め、同じ出力先への圧縮・出力クリーンアップは同時に実行できません。

**Warning / 注意:** Input cleanup now also permanently deletes the video extensions listed above, including files in subfolders, regardless of whether video compression is enabled. Check the target folder before confirming.
**注意:** 入力クリーンアップは動画圧縮の有効・無効に関係なく、上記の動画拡張子もサブフォルダを含めて**取り消し不可で削除**します。実行前に対象フォルダを確認してください。

---

## Architecture / アーキテクチャ

This project follows a frontend / backend separation pattern with contract-based communication (Pydantic-like data models).
フロントエンド / バックエンド分離構成で、契約ベースのデータモデルを通じて通信します。

For detailed flow, sequence, and class diagrams, see:
詳細なフロー・シーケンス・クラス図は以下を参照してください:

- [Documentation/flow_sequence_and_class_diagrams.md](Documentation/flow_sequence_and_class_diagrams.md)
- [Documentation/README.md](Documentation/README.md) *(Japanese / 日本語)*
- [USER_GUIDE.md](USER_GUIDE.md) *(General user guide / 一般ユーザー向け取扱説明書)*

---

## For Developers / 開発者向け

### Prerequisites / 前提条件

- Python 3.13+
- PowerShell (Windows)

### Setup from source / ソースからのセットアップ

```powershell
# Install uv if needed, then sync the project environment
# uv が未導入の場合は先にインストールし、プロジェクト環境を同期します

uv sync
.\.venv\Scripts\Activate.ps1
```

### Run / 起動

```powershell
uv run python compressor_launcher_tkinter.py
```

### Run tests / テスト実行

```powershell
uv run pytest
```

Available markers / 使用可能なマーカー:

| Marker | Description |
|---|---|
| `unit` | Fast isolated tests / 高速な単体テスト |
| `integration` | Multi-module tests with real files / 実ファイルを使う統合テスト |
| `regression` | Previously fragile scenarios / 過去に不安定だったシナリオ |
| `requires_tk` | Requires a Tk runtime / Tk ランタイムが必要 |
| `requires_external` | Requires external tools such as Ghostscript, pngquant, or ffmpeg / 外部ツールが必要 |

```powershell
# Run only unit tests / ユニットテストのみ実行
uv run pytest -m unit
```

### Build installer / インストーラービルド

```powershell
# Builds PyInstaller executable + Inno Setup installer
# PyInstaller 実行ファイル + Inno Setup インストーラーをビルド
.\compressor_launcher.ps1 -Mode Build
```

---

## License / ライセンス

This project is licensed under the [GNU Affero General Public License v3.0 or later](LICENSE) (AGPL-3.0-or-later).
本プロジェクトは [GNU Affero General Public License v3.0 以降](LICENSE)（AGPL-3.0-or-later）のもとで公開されています。

Copyright (C) 2026 Kawasaki Sho

For the approved FFmpeg 9.0.2 build with x264, SVT-AV1 4.0.0, and dav1d 1.5.3, publish the exact `ffmpeg-source.tar.gz`, `x264-source.tar.gz`, `svt-av1-source.tar.gz`, and `dav1d-source.tar.gz` archives with the installer in the same GitHub Release. Verify that the binaries, sources, licenses, and build records match the [distribution manifest](Documentation/ffmpeg-x264-av1-candidate-manifest.json). This project approval is limited to that build and is not legal advice or a warranty of third-party rights.
承認対象の FFmpeg 9.0.2（x264、SVT-AV1 4.0.0、dav1d 1.5.3）については、対応する `ffmpeg-source.tar.gz`、`x264-source.tar.gz`、`svt-av1-source.tar.gz`、`dav1d-source.tar.gz` をインストーラーと同じ GitHub Release に掲載してください。バイナリ・ソース・ライセンス・ビルド記録が[配布マニフェスト](Documentation/ffmpeg-x264-av1-candidate-manifest.json)と一致することを確認します。この承認は当該ビルドに限定され、法的助言や第三者権利の保証を意味しません。

For the FFmpeg n9.0.2 build, executable-only distribution documentation must include this IJG notice:
FFmpeg n9.0.2 ビルドを実行ファイルのみで配布する場合、付属文書に次の IJG 表示を含めてください。

```text
This software is based in part on the work of the Independent JPEG Group.
For the FFmpeg n9.0.2 source used in this build, no changes, additions, or deletions were made to libavcodec/jfdctfst.c, libavcodec/jfdctint_template.c, or libavcodec/jrevdct.c.
```

The change statement is relative to the FFmpeg n9.0.2 source used for this build: its build script applies no source patches. It does not claim that the IJG-derived files are identical to the original IJG files, and it does not apply to other FFmpeg builds. The exact binaries, this notice, and corresponding source archives are covered by the approval recorded in the [distribution manifest](Documentation/ffmpeg-x264-av1-candidate-manifest.json).
変更内容は、このビルドで使用した FFmpeg n9.0.2 ソースを基準とした記述です。ビルドスクリプトはソースパッチを適用していません。この記述は IJG 由来ファイルが IJG 原典と同一であることを意味せず、他の FFmpeg ビルドにも適用されません。対象バイナリ・この表示・対応ソースアーカイブは[配布マニフェスト](Documentation/ffmpeg-x264-av1-candidate-manifest.json)に記録された承認範囲に含まれます。

The app supports H.264 (`libx264`) and AV1 (`libsvtav1`) video output. It does not encode or decode H.265/HEVC; if any video stream (including cover art) is HEVC, the app probes stream metadata and keeps the original without starting `ffmpeg`. AV1 inputs require an available decoder for normal compression. System `ffmpeg` and `ffprobe` on `PATH` take priority; the approved x264, SVT-AV1, and dav1d build under `vendor/ffmpeg-windows/` is the fallback and is included in frozen builds and `vendor.zip` after manifest hash verification. The gyan.dev `9.0.2-full_build` is not approved and must not be used or bundled. Detection is cached until the app restarts.
アプリの動画出力は H.264（`libx264`）と AV1（`libsvtav1`）に対応します。H.265/HEVC のエンコード・デコードは行いません。カバーアートを含むいずれかの映像ストリームが HEVC の場合、ストリーム情報を調べ、`ffmpeg` を起動せず元ファイルを維持します。AV1入力の通常圧縮には利用可能なデコーダーが必要です。PATH 上の system `ffmpeg` / `ffprobe` を優先し、未検出の場合は `vendor/ffmpeg-windows/` の承認済みx264・SVT-AV1・dav1d版をfallbackとして使用します。凍結版と `vendor.zip` にもマニフェストのハッシュ検証後に同梱します。gyan.dev `9.0.2-full_build` は承認対象外であり、使用・梱包しません。検出結果はアプリ再起動までキャッシュされます。

AVIF output and compatibility conversions are optional. AVIF→JPEG and AV1→H.264 compatibility conversions can increase file size; when either compatibility option is enabled, only the explicitly selected conversion categories are processed. Other files are left untouched unless mirror-copy mode is enabled.
AVIF出力と互換変換は任意機能です。AVIF→JPEG・AV1→H.264互換変換では容量が増えることがあります。どちらかの互換変換がONの場合、選択した種類のファイルだけを処理し、ミラーコピーがONの場合を除き他のファイルには触れません。

**Redistribution approval:** the exact FFmpeg 9.0.2 build with x264, SVT-AV1 4.0.0, and dav1d 1.5.3 identified by the [manifest](Documentation/ffmpeg-x264-av1-candidate-manifest.json) is approved for distribution with its corresponding source archives and notices. This does not approve the gyan.dev full build, other builds, or any package that omits the corresponding sources and notices. The approval is a project decision, not legal advice or a warranty of third-party rights.
**再配布承認:** [マニフェスト](Documentation/ffmpeg-x264-av1-candidate-manifest.json)で特定した FFmpeg 9.0.2（x264、SVT-AV1 4.0.0、dav1d 1.5.3）ビルドは、対応ソースアーカイブと表示を併せた配布を承認済みです。gyan.dev full build、他のビルド、または対応ソースと表示を欠く配布物は承認対象外です。この承認はプロジェクト上の判断であり、法的助言や第三者権利の保証ではありません。

See the [FFmpeg distribution audit](Documentation/ffmpeg-distribution-audit.md) and [manifest](Documentation/ffmpeg-x264-av1-candidate-manifest.json) for the approved build identity and release checklist.
承認対象ビルドの識別情報とリリース時の確認事項は[FFmpeg 配布物の調査記録](Documentation/ffmpeg-distribution-audit.md)および[マニフェスト](Documentation/ffmpeg-x264-av1-candidate-manifest.json)を参照してください。
