# 追加図面：フロー図、シーケンス図およびクラス図

## 改修関連ドキュメント

- README（HTML）: [README.html](./README.html)
- README（Markdown）: [README.md](./README.md)

## 処理フロー（図）

```mermaid
flowchart TD
    A[アプリ起動] --> A0[ui_catalogs.json から UI カタログと app_settings を読込]
    A0 --> A0b[compression_defaults を項目別に検証
欠落・不正な項目は工場出荷値へ]
    A0b --> A1[detect_capabilities 実行
system 優先 / vendor fallback / 未検出を解決]
    A1 --> A2[CapabilityReport(source付き)でUI状態を制御]
    A2 --> A3[圧縮設定 / アプリ設定 / ログ の各タブを構築]
    A3 --> A4{play_startup_sound ?}
    A4 -- はい --> A5[open_window.wav を再生]
    A4 -- いいえ --> B
    A5 --> B[入力フォルダを指定]
    B --> C[出力フォルダを指定]
    C --> C1{Windows かつ Desktop 既定フォルダ不足?}
    C1 -- はい --> C2{play_startup_sound ?}
    C2 -- はい --> C3[notice.wav を再生]
    C2 -- いいえ --> C4[Desktop 作成確認ダイアログ]
    C3 --> C4[Desktop 作成確認ダイアログ]
    C1 -- いいえ --> D
    C4 --> D
    C --> D[圧縮設定]
    D --> D1[画像出力形式・動画コーデック・互換変換を設定]
    D1 --> D1a[詳細項目は CollapsibleSection で開閉
閉じた見出しに現在値の要約を表示]
    D1a --> D2[出力設定で debug_mode を選択 任意]
    D2 --> D3[アプリ設定タブで効果音・圧縮初期値を変更 任意]
    D3 --> D3a[圧縮初期値を圧縮設定タブへ即時反映
表示と有効状態も同期]
    D3a --> D4[app_settings.compression_defaults を
約500ms後に JSON へ保存]
    D4 --> E[CompressionRequest を組み立て\n互換変換時は通常設定を実効値へ正規化]
    E --> F[run_compression_request 呼び出し]
    F --> G[run_compression_job 実行]
    G --> H[ZIP展開ON時は一時作業領域で再帰展開
member数 展開後合計サイズ 危険pathを検査]
    H --> I[入力ファイルを再帰走査]
    I --> J[ファイル単位タスク化]
    J --> K[ThreadPoolExecutorで並列処理]
    K --> K0{互換変換がON?}
    K0 -- はい --> K1{ONカテゴリの対象?}
    K1 -- AVIF --> CAVIF[AVIF → JPEG\n容量増加でも出力]
    K1 -- AV1動画 --> CAV1[AV1 → H.264\n条件検証後に出力]
    K1 -- 対象外 --> T[対象外としてスキップ\nミラーONのみ無変換コピー]
    K0 -- いいえ --> L{worker_opsで拡張子分岐}
    L -- PDF --> M{pdf_engine}
    M -- ghostscript --> N[Ghostscript圧縮
system→bundled→skip
timeout DPI正規化 dSAFER]
    M -- native --> O[PyMuPDF + pikepdf]
    O --> O0{透過保持が必要?\nsoft mask または alpha}
    O0 -- はい --> O4{pngquant 利用可?}
    O0 -- いいえ --> O3{PDF内PNG系画像?}
    O3 -- はい --> O4{pngquant 利用可?}
    O4 -- はい --> O5[pngquant(system/bundled) で PNG のまま量子化]
    O4 -- いいえ --> O6[Pillow 256色固定減色へフォールバック]
    O3 -- いいえ --> O7[JPEG系画像は JPEG 再圧縮]
    O --> O1{debug_mode ON?}
    O1 -- はい --> O2[PyMuPDF 非可逆段の debug stats を標準出力へ出力]
    O1 -- いいえ --> U
    O2 --> U
    O5 --> O1
    O6 --> O1
    O7 --> O1
    L -- JPG/JPEG --> P0{画像出力形式}
    P0 -- 元の形式 --> P[Pillow圧縮]
    P0 -- AVIF --> P1[AVIF変換\n小さくならなければ元画像を維持]
    L -- PNG --> P2{AVIF出力かつPNG対象?}
    P2 -- はい --> P1
    P2 -- いいえ --> Q{use_pngquant}
    Q -- true --> R[pngquant圧縮
system→bundled→Pillow fallback
quality正規化 timeout]
    Q -- false --> S[Pillow圧縮]
    L -- 動画 --> V0{出力コーデック}
    V0 -- H.264 --> V1[libx264でMP4出力]
    V0 -- AV1 --> V2[libsvtav1でMP4出力]
    V1 --> V3{検証済みかつ小さい?}
    V2 --> V3
    V3 -- はい --> V4[MP4を配置]
    V3 -- いいえ --> V5[元ファイルを維持]
    L -- その他 --> T[圧縮対象外として通過]
    N --> U[ProgressEvent log/progress]
    O --> U
    P --> U
    P1 --> U
    R --> U
    S --> U
    CAVIF --> U
    CAV1 --> U
    V4 --> U
    V5 --> U
    T --> U
    U --> V{全タスク完了?}
    V -- いいえ --> L
    V -- はい --> W[ProgressEvent stats とCSV出力\n互換変換も集計・容量増加を表示]
    W --> X[クリーンアップ実行時は play_cleanup_sound に応じて warning.wav 再生]
```

## シーケンス図（圧縮処理の全体フロー）

```mermaid
sequenceDiagram
    participant User as ユーザー
    participant App as GUI(App)
    participant Config as frontend.settings
    participant Ctrl as Controller
    participant Mapper as RequestMapper
    participant Cap as CapabilityDetector
    participant Paths as RuntimePathsResolver
    participant Ctr as Contracts
    participant Runner as JobRunner
    participant FS as ファイルシステム
    participant Worker as WorkerOps(ThreadPool)
    participant Svc as Services
    participant GS as Ghostscript
    participant Native as NativePDF(PyMuPDF+pikepdf)
    participant PNGQ as pngquant
    participant PIL as Pillow
    participant FFmpeg as FFmpeg

    App->>Config: load_app_settings() / UIカタログ読込
    Config-->>App: app_settings + 表示カタログ
    Note over Config,App: compression_defaults は項目ごとに検証し、不正・欠落項目は工場出荷値で補完
    App->>Cap: detect_capabilities()
    Cap->>Paths: resolve_ghostscript_executable() / resolve_pngquant_executable()
    Paths-->>Cap: ExternalToolResolution(system/bundled/unavailable)
    Cap-->>App: CapabilityReport(source付き)
    alt play_startup_sound == True
        App->>App: open_window.wav 再生
    end
    User->>App: 入力/出力フォルダ・圧縮設定
    User->>App: アプリ設定タブで圧縮初期値を変更
    App->>Ctrl: _on_compression_default_changed(key)
    Ctrl->>App: 圧縮設定の Tk 変数へ即時反映
    Ctrl->>App: 数値・Combobox・CRF・アコーディオン要約を同期
    Note over Ctrl,Config: スライダー操作が止まってから約500ms後に保存
    Ctrl->>Config: save_app_settings(compression_defaults=...)
    Config-->>Ctrl: 保存結果
    User->>App: 初期値を工場出荷状態へリセット（確認後）
    App->>Ctrl: _reset_compression_defaults()
    Ctrl->>App: 初期値・圧縮設定を工場出荷値へ反映
    Ctrl->>Config: save_app_settings(compression_defaults=...)
    Config-->>Ctrl: 保存結果
    User->>App: アプリ設定タブで効果音トグル変更
    App->>Config: save_app_settings()
    Config-->>App: 保存結果
    User->>Ctrl: 圧縮開始クリック
    Ctrl->>Mapper: build_compression_request()
    Mapper-->>Ctrl: CompressionRequest(debug_mode を含む)
    Note over Mapper,Runner: 互換変換がONなら通常圧縮設定を実効値へ正規化。対象外カテゴリは処理しない
    Ctrl->>Runner: run_compression_request(request)
    Runner->>FS: ZIP展開ON時は一時作業領域で展開（入力不変）
    Runner->>FS: ファイル一覧取得
    Runner->>Worker: 並列タスク投入

    loop 各ファイル処理
        Worker->>FS: 入力ファイルサイズ取得

        alt PDF
            alt request.pdf_engine == ghostscript
                Worker->>Svc: pdf_service
                Svc->>GS: PDF圧縮
                alt Ghostscript 成功
                    GS-->>Worker: 出力PDF
                else Ghostscript 失敗 / タイムアウト / 未検出
                    GS-->>Worker: 対象PDFを skip して元ファイルを維持
                end
            else request.pdf_engine == native
                Worker->>Svc: pdf_service
                Svc->>Native: PDF圧縮
                alt soft mask 付き画像 or PDF内PNG系画像 and pngquant available
                    Native->>PNGQ: PNGのまま量子化
                    PNGQ-->>Native: 量子化済みPNG
                else soft mask 付き画像 or PDF内PNG系画像 and pngquant unavailable
                    Native->>PIL: 256色固定減色PNG
                    PIL-->>Native: フォールバックPNG
                else JPEG系画像
                    Native->>PIL: JPEG再圧縮
                    PIL-->>Native: 圧縮済みJPEG
                end
                alt request.debug_mode == True
                    Native-->>FS: 非可逆段の debug stats を標準出力へ出力
                end
                Native-->>Worker: 出力PDF
            end
        else AVIF 互換変換
            Worker->>PIL: AVIF読み込み・静止画判定・JPEG変換
            PIL-->>Worker: JPEG出力（容量増加でも配置）
        else JPG/PNG
            alt JPEG/対象PNG and output_format == AVIF
                Worker->>PIL: AVIFエンコード
                PIL-->>Worker: 小さくなった場合のみAVIFを配置
            else PNG and request.use_pngquant
                Worker->>Svc: image_service
                Svc->>PNGQ: PNG圧縮
                alt pngquant 成功
                    PNGQ-->>Worker: 出力PNG
                else pngquant 失敗 / 未検出
                    PNGQ-->>Worker: Pillow フォールバック出力PNG
                end
            else JPG or Pillow使用
                Worker->>Svc: image_service
                Svc->>PIL: 画像圧縮
                PIL-->>Worker: 出力画像
            end
        else 動画
            alt 通常圧縮・出力codec == libsvtav1
                Worker->>FFmpeg: AV1 MP4エンコード・出力検証
                FFmpeg-->>Worker: 小さくなった場合のみMP4を配置
            else AV1→H.264互換変換
                Worker->>FFmpeg: AV1判定・互換性検証・H.264変換
                FFmpeg-->>Worker: 検証済みMP4（容量増加でも配置）
            else H.264通常圧縮
                Worker->>FFmpeg: H.264 MP4エンコード・出力検証
                FFmpeg-->>Worker: 小さくなった場合のみMP4を配置
            end
        else その他
            Worker->>Worker: 入力フォルダに残す
        end

        Worker->>FS: 出力サイズ取得
        Worker-->>Runner: 単一ファイル結果
        Runner->>Ctr: ProgressEvent(kind=log/progress)
        Ctr-->>App: イベント通知
    end

    Runner->>Ctr: ProgressEvent(kind=stats)
    Note over Runner,Ctr: 互換変換も処理件数・前後サイズに含め、合計増加時は「増加」と表示
    Ctr-->>App: 統計イベント通知
    User->>Ctrl: クリーンアップ実行
    alt play_cleanup_sound == True
        Ctrl->>App: warning.wav 再生
    end
    App-->>User: 完了・統計表示
```

## クラス図（主要コンポーネントと責務）

```mermaid
classDiagram
    class App {
        +input_dir: StringVar
        +output_dir: StringVar
        +play_startup_sound: BooleanVar
        +play_cleanup_sound: BooleanVar
        +pdf_engine: StringVar
        +pdf_mode: StringVar
        +pdf_dpi: IntVar
        +pdf_jpeg_quality: IntVar
        +pdf_png_quality: IntVar
        +gs_preset: StringVar
        +gs_custom_dpi: IntVar
        +jpg_quality: IntVar
        +png_quality: IntVar
        +use_pngquant: BooleanVar
        +image_output_format: StringVar
        +avif_quality: IntVar
        +avif_speed: StringVar
        +avif_include_png: BooleanVar
        +image_avif_to_jpeg_compat: BooleanVar
        +resize_enabled: BooleanVar
        +resize_mode: StringVar
        +csv_enable: BooleanVar
        +debug_mode: BooleanVar
        +video_codec: StringVar
        +video_av1_to_h264_compat: BooleanVar
        +compression_defaults: CompressionDefaults
        +compression_default_vars: dict
        +start_compress()
        +cleanup_input()
        +cleanup_output()
        +_save_app_settings()
        +_on_compression_default_changed()
        +_apply_compression_defaults()
        +_save_compression_defaults()
        +_reset_compression_defaults()
        +log()
    }

    class FrontendSettings {
        +factory_compression_defaults()
        +load_app_settings()
        +save_app_settings()
    }

    class CollapsibleSection {
        +header
        +content
        +expanded
        +set_summary(text)
        +toggle()
        +set_expanded(expanded)
    }

    class CapabilityDetector {
        +detect_capabilities()
    }

    class RuntimePathsResolver {
        +resolve_ghostscript_executable()
        +resolve_pngquant_executable()
        +describe_tool_source()
    }

    class ExternalToolResolution {
        +path
        +source
        +available
    }

    class CapabilityReport {
        +fitz_available
        +pikepdf_available
        +ghostscript_path
        +pngquant_path
        +ghostscript_source
        +pngquant_source
    }

    class TkUiStateMixin {
        +initialize_ui_state()
    }

    class TkUiViewMixin {
        +build_layout()
    }

    class TkUiControllerMixin {
        +start_compress()
        +_on_progress_event()
    }

    class RequestMapper {
        +build_compression_request()
    }

    class Contracts {
        +CompressionRequest
        +ProgressEvent
        +CapabilityReport
    }

    class CompressionRequest {
        +input_dir
        +output_dir
        +pdf_engine
        +pdf_mode
        +pdf_png_quality
        +use_pngquant
        +resize_config
        +csv_enable
        +debug_mode
        +extract_zip
    }

    class ProgressEvent {
        +kind
        +message
        +current
        +total
        +orig_total
        +out_total
        +saved
        +saved_pct
    }

    class JobRunner {
        +run_compression_request()
        +run_compression_job()
    }

    class Services {
        +pdf_service
        +image_service
        +archive_service
        +cleanup_service
    }

    class Cleanup {
        +cleanup_folder()
        +count_target_files()
    }

    class WorkerOps {
        +process_single_file()
    }

    class ExternalTools {
        +Ghostscript
        +PyMuPDF
        +pikepdf
        +pngquant
        +Pillow
    }

    App --> CapabilityDetector : 起動時に実行
    CapabilityDetector --> RuntimePathsResolver : system→bundled→未検出を解決
    RuntimePathsResolver --> ExternalToolResolution : 返却
    CapabilityDetector --> CapabilityReport : 返却
    App --> FrontendSettings : app_settings読込/保存
    App --> Contracts : Request/Eventを利用
    App --> TkUiStateMixin : 状態初期化
    App --> TkUiViewMixin : 画面構築
    App --> TkUiControllerMixin : イベント処理
    App *-- CollapsibleSection : 圧縮詳細の折りたたみ
    App --> FrontendSettings : 圧縮初期値を反映・保存
    TkUiControllerMixin --> RequestMapper : DTO変換
    RequestMapper --> CompressionRequest : 生成
    App --> JobRunner : 圧縮要求
    JobRunner --> ProgressEvent : 発行
    JobRunner --> Services : 処理委譲
    JobRunner --> WorkerOps : ファイル単位処理
    App --> Cleanup : 呼び出し
    Services --> ExternalTools : 利用
```

## 設定レイヤ構成（2026年3月15日追記）

設定まわりは単一の `shared/configs.py` から、所有責務ごとの層へ再編しました。

- `shared/runtime_paths.py`
    通常実行と PyInstaller 実行の両方で使う `APP_BASE_DIR` / `RESOURCE_BASE_DIR` を提供します。
    さらに `vendor/` 配下の bundled ツール探索と、Ghostscript / pngquant の system 優先 resolver もここへ集約します。
    Path 計算や `sys.frozen` / `sys._MEIPASS` 判定のような runtime 依存ロジックはここへ集約します。
- `backend/settings.py`
  PDF 圧縮既定値、Ghostscript 既定プリセット、backend が許可する PDF モード値を保持します。
  backend は UI 表示ラベルに依存せず、`PDF_ALLOWED_MODES` のような処理都合の値だけを参照します。
- `frontend/settings.py`
  UI の既定値、cleanup 対象拡張子、サウンド/画像リソースパス、表示カタログローダを保持します。
  frontend が JSON を読む責務はここに閉じ込め、画面コードはロード済み定数だけを使います。
- `frontend/config_data/ui_catalogs.json`
  純粋データだけを置く領域です。現時点では PDF モード表示名、Ghostscript プリセット表示名、長辺プリセットを管理します。
  Path、OS 判定、PyInstaller 判定のようなロジックはここへ入れません。
- `shared/configs.py`
  旧 import 互換のための再エクスポート層です。
  新規コードは原則としてこのモジュールを直接参照せず、runtime / backend / frontend の各設定モジュールを直接参照します。

## 今回の改修（v2.6.0 / 2026年4月25日追記）

- Ghostscript / pngquant の外部ツール探索を system 優先・bundled fallback・未検出の共通 resolver に統一しました。
- `shared/runtime_paths.py` に bundled `vendor/` の探索規約を追加し、開発実行と PyInstaller one-folder 配布で同じ探索順を使うようにしました。
- `backend/contracts.py` の `CapabilityReport` に source 情報を追加し、UI とログで system / bundled / 未検出 を表示できるようにしました。
- Ghostscript は実行失敗時に対象 PDF だけを skip して元ファイルを維持するよう整理しました。
- pngquant は通常 PNG と PDF 内 PNG の両方で source 付き表示にし、失敗時は Pillow フォールバックを維持するように整理しました。
- PyInstaller one-folder 配布では `vendor/` を条件付きで同梱し、ビルドスクリプトでは vendor 不在時も警告のみで継続します。
- `tests/unit/test_capabilities.py`、`tests/unit/test_image_utils.py`、`tests/unit/test_pdf_utils.py`、`tests/integration/test_job_runner.py`、`tests/integration/test_ui_controller.py` で source-aware な分岐と fallback を回帰確認しました。

この改修が必要だった理由:

- system にあるツールを優先しつつ、配布物では bundled fallback を使えるようにして、開発環境と配布環境の差を小さくするためです。
- どの経路で Ghostscript / pngquant を使ったかを UI とログで追えるようにし、失敗時の挙動を説明可能にするためです。
- Ghostscript 失敗時の skip と pngquant fallback を明確に分けることで、job 全体を止めずに対象ファイル単位での継続性を保つためです。

## 今回の改修（v2.4.0 / 2026年3月16日追記）

- 対象バージョンは `pyproject.toml` の `2.4.0` です。
- ネイティブ PDF 非可逆圧縮で、PDF 内 PNG 系画像を JPEG へ逃がさず PNG のまま量子化するフローへ変更しました。
- PDF 用設定から `PNG→JPEG変換` を廃止し、`PNG品質` スライダーを追加しました。
- `pngquant` が利用可能な環境では、PDF 用 PNG 品質スライダー値を上限とした quality 範囲で量子化します。
- `pngquant` が利用できない環境では、Pillow の 256 色固定減色へフォールバックし、UI では PDF 用 PNG 品質スライダーを無効化して理由を注記します。
- `backend/contracts.py` の `CompressionRequest` は `pdf_png_quality` を持つようになり、worker まで同値が伝搬します。

この改修が必要だった理由:

- PDF 内 PNG 系画像を JPEG へ逃がす設計は、透明情報や PNG 素材由来の特性を崩しやすく、設定意図が UI から読み取りにくかったため。
- `pngquant` が導入されている環境と未導入の環境で、どの品質ノブが実際に効くのかを UI と backend の両方で明確にする必要があったため。
- `pdf_png_quality` を request 契約へ昇格させておくことで、controller のログ、worker の分岐、将来の回帰テストが同じ意味で追えるようになるため。

## PDF soft mask 透過保持（2026年3月30日追記）

`backend/core/pdf_utils.py` の `compress_pdf_lossy()` は、PDF 画像本体とは別 xref に置かれた `SMask` を読み取り、透過を 1 枚の Pillow 画像へ再構成してから再圧縮するようになりました。

今回の変更内容:

- `doc.extract_image(xref)` の戻り値に `smask` がある場合、mask 側の画像も抽出して alpha として再構成します。
- 内部拡張子が JPEG 系でも、再構成後に透過が存在する画像は PNG 再圧縮経路へ送ります。
- `pngquant` が利用できない場合でも、透過付き画像は Pillow の 256 色固定減色 PNG へフォールバックします。
- soft mask の抽出または decode に失敗した場合は、処理全体を止めずに従来の raster 圧縮へ戻し、debug stats に失敗件数を残します。

この変更が必要だった理由:

- WeasyPrint 由来 PDF では、HTML 上の透過 PNG が PDF 内部で `base image + /SMask` に分かれて格納されることがあるため。
- 画像本体だけを再圧縮して `replace_image()` すると、見た目は PNG 素材でも透過情報を取り落として黒背景化し得るため。
- ext ベースだけで PNG/JPEG を分けると、「見た目は透過ありだが内部形式は JPEG + soft mask」というケースを正しく扱えないため。

関連テスト:

- `tests/unit/test_pdf_utils.py` で、soft mask を再構成して透過を保ったまま PNG 経路へ送ることを unit テスト化しています。
- 同ファイルで、soft mask 抽出失敗時に処理全体は継続し、debug 出力で追跡できることも確認しています。

## 設定レイヤ再編が必要だった理由

- shared を「なんでも置き場」にすると、責務境界が曖昧になり、どの層がその値を所有しているのか説明しづらくなるため。
- backend の検証ロジックと frontend の表示ラベルを切り離さないと、画面都合の変更が処理条件へ波及しやすくなるため。
- JSON 化は純粋データだけに限定し、Path や PyInstaller 判定のような runtime ロジックは Python 側へ残すことで、配布と起動の責務を壊さずに整理するため。
- one-folder 配布でも `frontend/config_data/` を含める対象が明確になり、配布漏れを避けやすくするため。

## PyMuPDF 実描画画像 xref 走査（2026年3月15日追記）

`backend/core/pdf_utils.py` の `compress_pdf_lossy()` は、PyMuPDF による PDF 内画像の非可逆再圧縮を担当します。

今回の変更内容:

- `page.get_images(full=True)` ベースの走査をやめ、`page.get_image_info(xrefs=True)` ベースへ変更しました。
- 実際にページ上へ描画されている画像だけを対象にし、`bbox` をそのまま使って実表示サイズから DPI を計算します。
- 同じ xref は `processed_xrefs` で 1 回だけ判定し、`replace_image()` 後に別ページで再 replace しません。
- xref が欠落している情報や zero bbox は、その場の skip 理由として debug に残しつつ安全に通過します。

この変更が必要だった理由:

- `page.get_images(full=True)` は「そのページの resources に登録された画像」を返すため、「そのページで実描画されている画像」と一致しないことがあります。
- 特に WeasyPrint 系 PDF では、先頭ページの resources に後続ページの画像 xref が見えていても、そのページの `get_image_rects(xref)` は空になることがあります。
- 旧実装ではこの負の結果を xref 単位の失敗キャッシュとして扱っていたため、後続ページで本当に描画されている画像も再確認せず skip され、`replaced_count=0` のような誤った結果になり得ました。
- 実描画画像ベースへ寄せることで、debug summary も `image_infos_seen`、`skip_already_processed`、`replaced`、`skip_not_smaller` といった意味の揃った値になり、原因分析しやすくなります。

関連テスト:

- `tests/unit/test_pdf_utils.py` で、`get_image_info(xrefs=True)` を使うこと、同じ xref を 1 回だけ処理すること、xref 欠落と zero bbox を安全にスキップすることを unit テスト化しています。

## ui_contracts.py（2026年3月11日追記）

frontend 配下の型契約整理に合わせて、`frontend/ui_contracts.py` の現行内容を記録します。

```python
from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Protocol

from backend.contracts import CapabilityReport


class CompressionRequestAppProtocol(Protocol):
    input_dir: tk.StringVar
    output_dir: tk.StringVar
    jpg_quality: tk.IntVar
    png_quality: tk.IntVar
    use_pngquant: tk.BooleanVar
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
    copy_non_target_files: tk.BooleanVar


class DropEventProtocol(Protocol):
    data: str


class TkUiControllerHostProtocol(CompressionRequestAppProtocol, Protocol):
    capabilities: CapabilityReport
    threads: list[threading.Thread]
    default_input_dir: str
    default_output_dir: str
    auto_switch_log_tab: tk.BooleanVar
    status_var: tk.StringVar
    stats_var: tk.StringVar
    pdf_engine_status_var: tk.StringVar
    notebook: ttk.Notebook
    log_tab: ttk.Frame
    native_rb: ttk.Radiobutton
    gs_rb: ttk.Radiobutton
    native_frame: ttk.Frame
    gs_frame: ttk.Frame
    _native_lossy_widgets: list[tk.Misc]
    dpi_scale: tk.Scale
    jpeg_q_scale: tk.Scale
    jpeg_note_label: ttk.Label
    _native_lossless_widgets: list[ttk.Checkbutton]
    _gs_custom_dpi_widgets: list[tk.Misc]
    _gs_lossless_widgets: list[ttk.Checkbutton]
    resize_width_entry: ttk.Entry
    resize_height_entry: ttk.Entry
    resize_keep_aspect_chk: ttk.Checkbutton
    resize_mode_manual_rb: ttk.Radiobutton
    resize_mode_long_rb: ttk.Radiobutton
    long_edge_combo: ttk.Combobox
    progress: ttk.Progressbar
    log_text: tk.Text
    tk: Any

    def after(self, ms: int, func: Callable[[], object] | None = None, *args: object) -> str | None:
        ...

    def update_idletasks(self) -> None:
        ...

    def destroy(self) -> None:
        ...
```

<!--
<script>
document.addEventListener("DOMContentLoaded", function () {
  function setupPanzoom() {
    document.querySelectorAll('.mermaid svg').forEach(function(svg) {
      // .no-contain の場合はcontainオプションを付けない
      const hasNoContain = svg.parentElement.classList.contains('no-contain');
      const panzoom = Panzoom(svg, {
        maxScale: 10,
        minScale: 0.5,
        ...(hasNoContain ? {} : { contain: 'outside' })
      });
      svg.parentElement.addEventListener('wheel', function(event) {
        panzoom.zoomWithWheel(event);
      });
    });
  }
  setTimeout(setupPanzoom, 800);
});
</script>
-->

## 関連ドキュメント

- [README（HTML）](./README.html)
- [README（Markdown）](./README.md)

## 今回の改修（2026-03-06）

- 出力設定に「圧縮対象外のファイルを出力フォルダへコピー」トグルを追加（既定OFF）。
- トグルON時、未対応拡張子（`.pdf/.jpg/.jpeg/.png` 以外）を入力フォルダの相対構造を維持したまま出力先へコピー。
- トグルON時、圧縮対象拡張子でも圧縮失敗したファイルはフォールバックとして元ファイルをコピー。
- `CompressionRequest` に `copy_non_target_files` を追加し、UI設定からジョブ実行まで伝播。
- ZIP展開ON時、入力フォルダは変更せず一時作業領域で再帰展開する方式へ変更。
- ZIP展開ON時、展開由来ファイルは `出力/ZIP元相対パス/ZIP stem/` 配下へ内部構造を維持して出力。
- ZIP処理の組み合わせ仕様を明確化。
- ミラーOFF + ZIP展開ON: ZIP由来の圧縮対象のみ出力（非対象は出力しない）。
- ミラーOFF + ZIP展開OFF: ZIP処理をスキップ。
- ミラーON + ZIP展開ON: ZIP本体をコピーし、ZIP由来の圧縮対象を圧縮、非対象もコピー。
- ミラーON + ZIP展開OFF: ZIP本体をコピー。

## 今回の改修（2026-03-11）

- frontend 配下の Pylance 警告を解消するため、型付けの土台を追加。
- `frontend/ui_contracts.py` を追加し、`frontend/ui_tkinter_mapper.py` の `app: Any` を Protocol ベースの契約へ変更。
- `frontend/ui_tkinter_state.py` の Tkinter 変数群に明示的な型注釈を追加。
- `frontend/ui_tkinter_view.py` に widget 属性・Tk 本体前提・controller/state 依存の型注釈を追加。
- `tkinterdnd2` の `drop_target_register` / `dnd_bind` は局所 Protocol + `cast` で扱い、広域 suppress を回避。
- frontend 全体の Pylance 診断で警告 0 を確認。
- `scripts/tkinter_regression_check.py` を実行し、主要GUIフローが `manual-regression-simulated: PASS` で通過することを確認。

## 今回の改修（2026-03-31）

- Ghostscript / pngquant の subprocess 呼び出しに timeout、引数正規化、ファイル引数区切りを追加し、安全側の実行へ整理。
- Ghostscript は custom DPI を clamp し、`-dSAFER` を付与したうえでファイル入力を明示的に渡す構成へ変更。
- pngquant は quality range を clamp し、入力ファイルを `--` 以後へ置く構成へ変更。
- ZIP 展開は path traversal、絶対パス、Windows ドライブ指定、symlink 相当 entry を拒否し、member 数と展開後合計サイズの上限を追加。
- UI から backend へ渡る resize 値と Ghostscript custom DPI は mapper 層で clamp し、極端値がそのまま backend へ流れないようにした。
- `tests/unit/test_archive_utils.py`、`tests/unit/test_image_utils.py`、`tests/unit/test_pdf_utils.py`、`tests/unit/test_ui_tkinter_mapper.py`、`tests/integration/test_job_runner.py` に回帰テストを追加。

運用上の目安:

- コード上の ZIP 展開上限は 1 ZIP あたり展開後合計 1 GB、member 数 10000。
- ただし実運用では、ZIP 複製、一時展開、出力生成が重なるため、安定運用の目安は ZIP 実サイズ 300 MB から 500 MB 程度。
- 同一ドライブで入力・一時・出力を扱う場合は、展開後サイズの 2.5 倍から 3 倍程度の空き容量を見込む。
