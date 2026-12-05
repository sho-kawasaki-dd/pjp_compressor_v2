# Plan: 圧縮設定のアコーディオン化と、圧縮設定の初期値（アプリ設定タブ）— v2.8.1

> **凍結済み（2026-12-05）**: 実装計画を完了記録として保存します。未確認の項目は完了扱いにせず、後続の確認事項として残しています。
>
> v2.8.1は正式公開済みで、11点のアセットの添付・SHA256照合も完了しています。実画面の手動確認（5-5）、配布exeでの初期値保存・再起動確認（5-6）、公開後の一般利用者によるアセット取得確認とバイナリ・ソース対応等の配布確認（4-5）は未確認です。今後の作業は[リリースノート](../../release-notes-v2.8.1.md)の未解決事項も参照してください。

## 概要

圧縮設定タブの縦長を解消するため、細かい調整項目をアコーディオン（折りたたみ）にする。
その代わりに、折りたたんだ項目の**初期値をアプリ設定タブで設定・保存**できるようにする。

- 本改修を **v2.8.1** とする。**v2.8.0 はリリースしない**（タグ・GitHub Release とも未作成）。v2.8.0 の内容（AVIF / AV1 / 互換変換）と本改修を、v2.8.1 としてまとめてリリースする。
- ソースアーカイブの添付など、配布時の手続きも v2.8.1 のリリースに合わせて行う（フェーズ4）。

### アコーディオン化の対象（4つ。それぞれ独立して開閉する）

| # | 対象 | 含める項目 | 既存の枠・変数 |
|---|---|---|---|
| A1 | PDF 非可逆オプション | DPI、JPEG品質、PNG品質 | `lossy_lf`（native） |
| A2 | PDF 可逆オプション | Linearize、ObjStream圧縮、メタデータ除去、Flate再圧縮、孤立リソース削除 | `native_lossless_lf`、同じ変数を使う `gs_lossless_lf` |
| A3 | 画像圧縮 | 出力形式、AVIF品質・速度、PNGも対象にする、JPG品質、PNG品質、pngquant使用 | `_build_image_section()` の `img_lf` |
| A4 | 動画 | 動画品質、映像コーデック、エンコード速度、音声処理 | `_build_video_section()` の該当行 |

- 起動時は**すべて閉じた状態**。開閉状態は保存しない。
- 折りたたみ時は、見出しに現在値の要約を表示する（例: `DPI 150 / JPEG 75 / PNG 70`）。
- **アコーディオンの外（常時表示）に残す項目**
  - 「AVIF を JPEG に変換」（互換変換スイッチ。**現在の赤枠から外へ出す**）
  - 「AV1 動画を H.264 に変換」（現在も赤枠の外）
  - 「動画を圧縮する」、動画の長辺リサイズ上限、リサイズ設定、PDF エンジン・モードの選択
  - 理由: 互換変換は「対象ファイルしか処理しない」モードを切り替えるスイッチであり、折りたたんで見えなくなると誤操作・見落としの原因になる。

### 初期値として設定できる範囲（アプリ設定タブ）

アコーディオンの全項目に加え、次の項目も初期値にできる（決定 D-3）。

- PDF エンジン（native / Ghostscript）とモード（非可逆 / 可逆 / 両方）
- 「動画を圧縮する」の ON / OFF
- 動画の長辺リサイズ上限
- 互換変換スイッチ・リサイズ設定・Ghostscript の詳細（プリセット等）・出力設定タブの項目は**対象外**（互換変換は毎回意識して選ばせたいため。D-4）。

初期値を変更すると**即座に圧縮設定タブの現在値へも反映**する（D-2）。ジョブ実行中は実行中のジョブに影響しない（request は開始時に確定済み）。

## 前提（調査済みの事実）

- 圧縮設定タブは [`_build_settings_tab()`](../../../frontend/ui_tkinter_view.py) が PDF・画像・動画の3セクションを作り、各 widget を `self.*` に保持している。controller の有効/無効制御（`_update_pdf_controls`、`_update_conversion_controls` など）は widget の `state` を直接変えるため、**アコーディオンは widget を破棄せず `pack_forget()` で隠すだけ**にすれば、既存の制御・テストを壊さない。
- ttk には標準のアコーディオンが無い。自前の折りたたみ widget を作る必要がある。
- Tk 状態変数は [ui_tkinter_state.py](../../../frontend/ui_tkinter_state.py) に集約されている。ただし `jpg_quality` / `png_quality`（70）・`use_pngquant`（True）・`pdf_engine`（'native'）・`pdf_mode`（'both'）は**値が直書き**で、`backend.settings` の定数ではない。
- アプリ設定は [frontend/settings.py](../../../frontend/settings.py) の `load_app_settings()` / `save_app_settings()` が、`ui_catalogs.json` の `app_settings` セクションへ読み書きしている。`save_app_settings()` は現在 `app_settings` を**丸ごと上書き**するため、新しい項目を追加するときは既存項目を消さない設計が必要。
- 保存先の `frontend/config_data/ui_catalogs.json` は PyInstaller の onedir 配布（`_internal` 配下）にあり、インストーラーは `PrivilegesRequired=lowest`（ユーザー領域）なので書き込み可能。既存のサウンド・言語設定と同じ前提で動く。
- 回帰テストの [`tk_regression_app`](../../../tests/conftest.py) は `UI_CATALOGS_PATH` を差し替えていない。**初期値の保存を実行するテストを書くと、リポジトリの実ファイルを書き換えてしまう**。
- [test_ui_controller.py](../../../tests/integration/test_ui_controller.py) は `save_app_settings` を `(*, language, play_startup_sound, play_cleanup_sound)` のシグネチャで差し替えている。既存の呼び出し形を保てば、このテストは変更不要。

## フェーズ構成と依存関係

```
フェーズ1（初期値の保存基盤） ──┬─ フェーズ3（アプリ設定タブの初期値UI）
フェーズ2（アコーディオン部品とUI）┘
フェーズ4（v2.8.1リリース準備） ── フェーズ1〜3と並行して文書だけ先に進められる
フェーズ5（検証）
```

---

## フェーズ1: 初期値の保存基盤（frontend/settings.py・state）

- [x] 1-1. 直書きの既定値を定数にする。`backend/settings.py` に `IMAGE_JPG_QUALITY_DEFAULT = 70`、`IMAGE_PNG_QUALITY_DEFAULT = 70`、`IMAGE_USE_PNGQUANT_DEFAULT = True`、`PDF_ENGINE_DEFAULT = 'native'`、`PDF_MODE_DEFAULT = 'both'` を追加し、[ui_tkinter_state.py](../../../frontend/ui_tkinter_state.py) の直書きを置き換える（値は変えない）。
- [x] 1-2. [frontend/settings.py](../../../frontend/settings.py) に、初期値の**工場出荷値**を返す関数 `factory_compression_defaults()` を追加する。キーは次のとおり（値の型は state 変数に合わせる）。
  - PDF: `pdf_engine`, `pdf_mode`, `pdf_dpi`, `pdf_jpeg_quality`, `pdf_png_quality`, `pdf_ll_linearize`, `pdf_ll_object_streams`, `pdf_ll_clean_metadata`, `pdf_ll_recompress_streams`, `pdf_ll_remove_unreferenced`
  - 画像: `image_output_format`, `avif_quality`, `avif_speed`, `avif_include_png`, `jpg_quality`, `png_quality`, `use_pngquant`
  - 動画: `video_enabled`, `video_quality`, `video_codec`, `video_preset`, `video_audio_mode`, `video_max_long_edge`
- [x] 1-3. `APP_SETTINGS_DEFAULTS` に `compression_defaults`（上記の辞書）を加え、`load_app_settings()` を拡張する。
  - 項目ごとに型・範囲・選択肢を検証し、**不正・欠落した項目だけ工場出荷値に戻す**（他の項目は保持）。範囲は `PDF_LOSSY_DPI_RANGE`（36–600）、JPEG 1–100、PNG 0–100、AVIF品質 0–100、AVIF速度 0–10、動画品質 0–100。選択肢は `VIDEO_PRESET_CHOICES`・`VIDEO_ALLOWED_PRESETS_BY_CODEC`・`VIDEO_ALLOWED_AUDIO_MODES`・`VIDEO_LONG_EDGE_CHOICES`（`'0'` を含む）などを正とする。プリセットはコーデックに合わない値なら、そのコーデックの既定プリセットにする。
  - 戻り値の型注釈を `dict[str, bool | str | dict[str, ...]]` へ広げる。既存の呼び出し側（`ui_tkinter.py` の `app_settings['play_startup_sound']` など）は変えない。
  - 古い `ui_catalogs.json`（`compression_defaults` が無い）は、そのまま工場出荷値で動く。
- [x] 1-4. `save_app_settings()` に任意引数 `compression_defaults: dict | None = None` を追加する。`None` のときは**ファイル上の既存値を保持**する。これにより、サウンド・言語の保存（既存の呼び出し形）が初期値を消さない。書き込み前に 1-3 と同じ検証を通す。
- [x] 1-5. [ui_tkinter_state.py](../../../frontend/ui_tkinter_state.py) の `initialize_ui_state()` で、1-3 で読んだ初期値を各 Tk 変数の**初期値**にする。次の読み替えはここで行う。
  - 動画: 保存した `video_codec` が能力検出で使えない場合は、既存どおり使えるコーデックへ寄せる（[_build_video_section](../../../frontend/ui_tkinter_view.py) の既存処理を踏襲し、**保存値自体は書き換えない**）。
  - 画像: `image_output_format == 'avif'` でも AVIF が使えない環境では、UI 上は `original` として動かす（保存値は保持。D-13 の方針と同じ）。
  - PDF: Ghostscript 未検出で `pdf_engine == 'gs'` の場合は、既存の `_refresh_pdf_engine_status()` が native へ寄せる。
- [x] 1-6. [ui_contracts.py](../../../frontend/ui_contracts.py) のプロトコルに、追加する属性・メソッドを反映する。

## フェーズ2: アコーディオン部品と圧縮設定タブの改修

- [x] 2-1. 折りたたみ部品 `CollapsibleSection` を新規モジュール（`frontend/ui_tkinter_widgets.py`）に作る。
  - 見出し行（`▶` / `▼` ＋ タイトル ＋ 折りたたみ時のみ要約）と本体フレーム。クリックと Space / Enter キーで開閉する（見出しはフォーカス可能にする）。
  - 本体は `pack` / `pack_forget` で出し入れし、**中の widget は破棄しない**。
  - 要約の更新用に `set_summary(text)` を持つ。初期状態は閉じる。
  - 親の `pack` 順序を壊さないよう、部品全体を1つのフレームにして、その中で開閉する（`_update_pdf_controls()` が `native_frame` を `pack_forget()` / `pack()` で再配置しても順序が崩れないようにする）。
- [x] 2-2. A1・A2: [`_build_native_controls()`](../../../frontend/ui_tkinter_view.py) の `lossy_lf` と `native_lossless_lf` を `CollapsibleSection` へ置き換える（`lossy_lf` 等の属性名とその子 widget のリストは維持）。Ghostscript 側の `gs_lossless_lf` も、同じ変数を使うため同様にアコーディオン化する（決定 D-5）。
- [x] 2-3. A3: [`_build_image_section()`](../../../frontend/ui_tkinter_view.py) の `img_lf` をアコーディオンにする。**`image_compat_check`（AVIF→JPEG）はアコーディオンの外**へ出し、アコーディオンの直上（または直下）の常時表示の行に置く。`_compat_mode_widgets`・`_image_compat_widgets` の登録は維持する。
- [x] 2-4. A4: [`_build_video_section()`](../../../frontend/ui_tkinter_view.py) の動画品質・コーデック・エンコード速度・音声処理の4行をアコーディオンにする。「動画を圧縮する」、長辺上限、AV1→H.264 互換変換、各注記は外に残す。
- [x] 2-5. 折りたたみ時の要約を作る。値の変化（Tk 変数の `trace_add('write')`）で更新する。
  - A1: `DPI 150 / JPEG 75 / PNG 70`
  - A2: `5項目中 N 項目が有効`
  - A3: `出力形式 / JPG 70 / PNG 70 / pngquant`（AVIF 出力のときは AVIF 品質・速度も表示）
  - A4: `品質 75 (CRF 24) / H.264 / medium / 音声: そのままコピー`
  - 互換変換モードなどで項目が無効（disabled）のときは、要約に「（無効）」を付ける。
- [x] 2-6. 隠れている widget の状態が既存の制御と矛盾しないことを確認する。`_update_pdf_controls`・`_update_conversion_controls`・`_update_video_controls`・`_update_png_engine_labels` は widget への参照を保持したまま動くので変更不要の想定。変更が必要な箇所だけ最小限直す。
- [x] 2-7. 圧縮設定タブの高さが減るため、ウィンドウ既定サイズ（`APP_DEFAULT_WINDOW_SIZE`）と、スクロール領域の表示を確認し、必要なら調整する。

## フェーズ3: アプリ設定タブの「圧縮設定の初期値」

- [x] 3-1. [`_build_app_settings_tab()`](../../../frontend/ui_tkinter_view.py) に、新しい枠「圧縮設定の初期値」を追加する。圧縮設定タブと同じ構成（PDF・画像・動画）で、1-2 の全項目の入力欄を置く。圧縮設定タブの widget は流用せず、**初期値用の別の Tk 変数と widget** を作る（同一変数を共有すると、ジョブ前に圧縮設定タブで一時的に変えた値が初期値として保存されてしまうため）。
  - Combobox の表示名↔内部値の対応は、既存のラベル生成（`_video_audio_labels()`、`_preset_labels()`、`_video_long_edge_labels()` など）を再利用する。
  - コーデックに応じたプリセット候補の切り替え、能力検出で使えない選択肢（AV1 エンコード不可・AVIF 不可・Ghostscript 未検出）は、圧縮設定タブと同じ基準で選べなくし、理由を注記する。
  - 説明文を添える（「ここで変えた値は、圧縮設定タブへ即座に反映され、次回起動時にも使われます」）。
- [x] 3-2. 変更の反映処理を1か所にまとめる。値が変わったら、(1) 初期値辞書を更新、(2) 対応する圧縮設定タブの Tk 変数へ書き込み、(3) 表示の同期、(4) 保存、の順に行う。
  - (3) は、スライダー横の数値ラベル、コーデック・プリセット・音声・長辺上限の Combobox 表示名、動画品質の CRF 表示、折りたたみの要約を明示的に更新し、続けて `_update_pdf_controls()` / `_update_conversion_controls()` を呼ぶ（Tk の変数への `set()` だけではラベルが更新されない箇所があるため）。
  - スライダーの連続操作では、保存を**デバウンス**（最後の操作から約 0.5 秒後、または `<ButtonRelease-1>`）にして、ファイルへ書き込む回数を抑える。
  - 保存に失敗しても画面の反映は維持し、ログまたは警告で知らせる（既存の `_save_app_settings` の戻り値の扱いに合わせる）。
- [x] 3-3. 「初期値を工場出荷状態に戻す」ボタンを追加する。確認ダイアログを出し、工場出荷値で上書きして 3-2 と同じ反映・保存を行う。
- [x] 3-4. [controller](../../../frontend/ui_tkinter_controller.py) に、初期値の反映・リセット・保存のメソッドを追加する（`_save_app_settings` は初期値を保持する 1-4 の呼び出し形のまま）。
- [x] 3-5. 翻訳文を [ja.json](../../../frontend/config_data/locales/ja.json) と [en.json](../../../frontend/config_data/locales/en.json) の**両方**に追加する（アコーディオン見出し・要約・初期値の枠と説明・リセットボタンと確認文・保存失敗の警告）。キーの対応は [test_locale_catalog.py](../../../tests/unit/test_locale_catalog.py) が確認する。

## フェーズ4: v2.8.1 リリース準備

v2.8.0 は未リリース（`git tag` は v2.7.0 が最新、GitHub Release も v2.7.0 が最新）。v2.8.0 の文書・表示を v2.8.1 に統合する。

- [x] 4-1. バージョン表記を更新する。
  - [pyproject.toml](../../../pyproject.toml) `version = "2.8.1"`、[uv.lock](../../../uv.lock) のプロジェクト自身のバージョン（`uv lock` で更新し、差分がバージョン行だけであることを確認）。
  - [ja.json](../../../frontend/config_data/locales/ja.json)・[en.json](../../../frontend/config_data/locales/en.json) の `app_title`（`v2.8.1`）。
  - インストーラーのバージョンは [compressor_launcher.ps1](../../../compressor_launcher.ps1) が `pyproject.toml` から渡すため、[pjp_compressor.iss](../../../pjp_compressor.iss) の変更は不要（確認のみ）。
- [x] 4-2. リリースノートを `git mv Documentation/release-notes-v2.8.0.md Documentation/release-notes-v2.8.1.md` で改名し、見出しを `v2.8.1` に変える。次を追記する。（検証結果と未完了項目を記録）
  - 「圧縮設定のアコーディオン化」と「アプリ設定タブでの圧縮設定の初期値」（保存先・即時反映・リセット・互換変換スイッチが常時表示であること）。
  - 「v2.8.0 は公開されず、v2.8.1 に含まれる」旨。
  - 末尾の「検証状況」を、フェーズ5の結果に基づいて更新する。
- [x] 4-3. 文書内の v2.8.0 の言及を v2.8.1 に更新する。
  - [README.md](../../../README.md)（6〜7行目）、[Documentation/README.md](../../README.md)（3行目と13行目のリンク）。
  - [Documentation/README.html](../../README.html) は [pandoc_script.txt](../../pandoc_script.txt) の手順で再生成する。
  - [plan-avifAv1Support.md](./plan-avifAv1Support.md) の 9-1 を「v2.8.1 としてリリースする（v2.8.0 は見送り）」に書き換え、変更履歴に記録する。リリースノートのリンク先も改名後のパスにする。
- [x] 4-4. [flow_sequence_and_class_diagrams.md](../../flow_sequence_and_class_diagrams.md) に、初期値の読み込み・保存の流れと `CollapsibleSection` を追記し、HTML を再生成する。
- [ ] 4-5. **リリース時の手順**（v2.8.1 は公開済み。アセット添付・SHA256照合済み、公開後の一般利用者による取得確認とバイナリ・ソース対応等の配布確認は未確認）。
  1. `compressor_launcher.ps1` で PyInstaller ビルドとインストーラー（`PDF_JPG_PNG_Compressor-v2.8.1-Setup.exe`）を作る。
  2. ライセンス文書・FFmpeg マニフェストの照合を確認する（既存手順。[ffmpeg-distribution-audit.md](../../ffmpeg-distribution-audit.md)）。
  3. GitHub Release `v2.8.1` に、インストーラーと**対応ソースアーカイブ**を別アセットとして添付する。対象は監査記録の掲載方針（[ffmpeg-distribution-audit.md](../../ffmpeg-distribution-audit.md) の「GitHub Releases での対応ソース掲載方針」）のとおり、`ffmpeg-source.tar.gz`、`x264-source.tar.gz`、`svt-av1-source.tar.gz`、`dav1d-source.tar.gz`、`ghostpdl-10.08.0.tar.gz`、`pngquant-main.zip`、`libimagequant-main.zip`。
  4. 添付後、バイナリとソースのバージョン・対応関係を確認し、ダウンロードできること（アセットの SHA256 を[マニフェスト](../../ffmpeg-x264-av1-candidate-manifest.json)と照合）を確認する。
  5. `git tag v2.8.1` を打つ。**v2.8.0 のタグ・Release は作らない。**
  - タグ付け・Release 作成・アセット添付はユーザーの明示的な指示で行う（実装作業では実行しない）。

## フェーズ5: 検証

- [x] 5-1. 単体テストを追加する（既存ファイルに追記する）。
  - [test_app_settings.py](../../../tests/unit/test_app_settings.py): `compression_defaults` が無い旧ファイルで工場出荷値になる、範囲外・型違い・未知の選択肢の項目だけが工場出荷値に戻り他は保持される、`save_app_settings()` が `compression_defaults=None` のとき既存の初期値を保持する、往復保存で変わらない、`app_settings` 以外のセクション（`long_edge_presets`）を壊さない。
  - 動画プリセットがコーデックに合わない場合の補正。
- [x] 5-2. Tk 回帰テスト（[test_tkinter_regression.py](../../../tests/regression/test_tkinter_regression.py)）を追加する。**`tk_regression_app` を拡張して `UI_CATALOGS_PATH` を一時コピーへ差し替える**（実ファイルを書き換えない）。
  - 起動時に4つのアコーディオンがすべて閉じている。開閉で本体が表示・非表示になり、中の widget の状態は維持される。
  - 互換変換スイッチ（AVIF→JPEG、AV1→H.264）がアコーディオンの外にあり、アコーディオンを閉じても見えている・操作できる。
  - アプリ設定タブで初期値を変えると、圧縮設定タブの Tk 変数・数値ラベル・Combobox 表示・要約が即座に変わり、`ui_catalogs.json` に保存される。再起動（`App` の再生成）で初期値が使われる。
  - リセットボタンで工場出荷値へ戻る。
  - 保存済みの `video_codec = 'libsvtav1'` が AV1 エンコード不可の環境で、動画設定が破綻しない（保存値は保持）。
- [x] 5-3. 統合テスト（[test_ui_controller.py](../../../tests/integration/test_ui_controller.py)）に、初期値の保存呼び出しと、`_save_app_settings` が初期値を上書きしないことを追加する。
- [x] 5-4. 既存の全テストが通る: `pytest tests`（`tests/unit`、`tests/integration`、`tests/regression`）。互換変換の8通りの統合テストと、mapper のテスト（request の内容が変わらないこと）を重点的に確認する。
- [ ] 5-5. GUI を実際に起動して確認する（スクリーンショットで、閉じた状態・開いた状態・アプリ設定タブを確認）。互換変換 ON 時にアコーディオン内の無効表示と要約が正しいこと、キーボード操作、ウィンドウの縮小時のスクロールを見る。（作業中：自動Tk回帰は通過。実画面での一連の手動確認は未完了。起動した画面が既存インストール版と識別できず、混同を避けて操作を中断）
- [ ] 5-6. 配布用 exe（一時領域でビルド）を起動し、初期値の保存と再起動後の反映を確認する。インストール先のユーザー領域で書き込めること。（作業中：一時領域へのPyInstallerビルドは成功。起動時のウィンドウが既存インストール版と識別できなかったため、exeでの保存・再起動後の確認は未完了）
- [x] 5-7. 検証結果をリリースノートの「検証状況」に反映し、このプランのチェックと変更履歴を更新する。

---

## Decisions

- [x] D-1. アコーディオンは赤枠ごとに独立した4つ（A1〜A4）にする。起動時はすべて閉じ、開閉状態は保存しない。
- [x] D-2. 初期値の変更は、圧縮設定タブの現在値へ**即座に反映**する（再起動を待たない）。
- [x] D-3. 初期値の対象は、アコーディオン内の全項目に加え、PDF エンジン・モード、動画圧縮 ON/OFF、動画の長辺上限とする。
- [x] D-4. 互換変換スイッチ（AVIF→JPEG、AV1→H.264）は、アコーディオンの外に常時表示し、初期値の対象にもしない（毎回の意識的な選択とする。既存の「既定で OFF」を維持）。
- [x] D-5. Ghostscript 経路の pikepdf 可逆オプション（`gs_lossless_lf`）は、native と同じ変数を使うため、同様にアコーディオン化する。Ghostscript のプリセット・カスタム DPI・「pikepdf も使う」は初期値の対象外（赤枠の範囲外のため）。
- [x] D-6. 「初期値を工場出荷状態に戻す」ボタンを付ける。
- [x] D-7. v2.8.0 はリリースしない。リリースノートは `release-notes-v2.8.1.md` へ改名し、本改修の内容を追記する。

## 未確定の論点

1. 要約（折りたたみ時の見出し表示）の文言と、互換変換中の「（無効）」表記の細部は、実装時に画面で確認して調整する。
2. 初期値の保存先を `ui_catalogs.json` の `app_settings.compression_defaults` とする案で進める。将来、利用者設定をインストール先の外（`%APPDATA%` など）へ移す場合は別途検討する（アップデートでインストール先が上書きされると初期値が消える可能性がある。サウンド・言語設定と同じ既存の制約）。

## 変更履歴

| 日付 | 内容 |
|---|---|
| 2026-12-05 | 実装計画を凍結し、完了記録へ移動。v2.8.1公開とアセット添付・SHA256照合を記録し、未確認の配布・手動検証は未完了のまま残した |
| 2026-12-05 | フェーズ5の単体・統合・Tk回帰テストを追加し `pytest tests` 541件成功。一時領域でPyInstallerビルド成功。実画面の手動確認とexeでの保存・再起動確認は未完了のため5-5・5-6を保留し、結果をリリースノートへ記録 |
| 2026-12-05 | フェーズ4-1・4-3・4-4を実装し、4-2のリリースノートを更新。検証状況の最終更新はフェーズ5後、タグ・GitHub Release・配布アセットは4-5のとおりリリース時まで保留 |
| 2026-12-05 | フェーズ2を実装。アコーディオン4領域・互換変換スイッチの常時表示・値連動要約を追加。関連テスト53件成功 |
| 2026-12-05 | フェーズ1を実装。圧縮初期値の既定値・検証・保存保持と Tk 状態への反映を追加 |
| 2026-12-05 | 初版を作成。アコーディオン4か所、初期値の範囲、v2.8.0 を見送り v2.8.1 でリリースする方針を確定 |
