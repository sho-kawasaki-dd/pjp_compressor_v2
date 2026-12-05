# v2.8.1 - AVIF / AV1、互換変換と圧縮設定の初期値

AVIF / AV1 の選択出力と、AVIF→JPEG・AV1→H.264 の互換変換を追加します。新しい出力経路と互換変換は既定でOFFです。圧縮設定の各項目を折りたたみ、アプリ設定タブから圧縮設定の初期値を保存・変更できるようにします。

> v2.8.0 は公開されていません。v2.8.0 向けの AVIF / AV1 機能を本リリース v2.8.1 に含めています。

## 追加機能

### 圧縮設定のアコーディオン化と初期値

- 圧縮設定タブのPDF非可逆・可逆オプション、画像圧縮、動画の詳細項目を独立したアコーディオンにまとめました。起動時は閉じており、開閉状態は保存しません。閉じた見出しには現在の設定値の要約を表示します。
- アプリ設定タブの「圧縮設定の初期値」でPDF・画像・動画の初期値を編集・保存できます。保存先は `ui_catalogs.json` の `app_settings.compression_defaults` です。変更は圧縮設定タブへ即時反映され、次回起動時にも使われます。工場出荷状態へ戻す操作もできます。
- AVIF→JPEG と AV1→H.264 の互換変換スイッチはアコーディオンの外に常時表示し、初期値の対象外です。

### 画像

- JPEGをAVIFへ出力できます。品質・速度を設定でき、PNGは明示的に対象へ追加した場合のみ変換します。
- AVIF出力が元ファイル以上のサイズになる場合はAVIFを採用せず、元の画像を維持します。
- AVIFをJPEGへ変換する互換モードを追加しました。透過画像は白背景に合成し、容量が増えても出力します。動くAVIFなど安全に変換できない画像は元ファイルを維持します。
- PillowにAVIF読み書き機能がない環境では、AVIF関連処理を開始前に拒否します。

### 動画

- 通常の動画出力でH.264 / AV1を選べます。AV1出力はSVT-AV1を使用し、通常圧縮と同様に元より小さい場合のみ採用します。
- AV1をH.264へ変換する互換モードを追加しました。対応条件を満たすAV1動画を検証したうえで出力し、容量が増えた場合も変換結果を維持します。
- AV1デコーダーが利用できない場合は、AV1入力の通常圧縮を始めず元ファイルを維持します。HDR / 広色域 / 高ビット深度など互換変換に適さない入力も維持します。

### 互換変換・記録

- AVIF→JPEGとAV1→H.264は別々にON/OFFできます。どちらかがONの場合、ONにした種類の対象ファイルだけを処理し、PDF・通常画像・対象外動画には触れません。
- 対象外ファイルはミラー出力がONの場合だけ無変換コピーされます。
- CSVにAVIF / JPEG互換 / H.264互換の処理種別を記録します。互換変換は完了件数とサイズ集計に含み、合計サイズが増えた場合は削減ではなく増加として表示します。
- UIで利用できない機能を無効化し、理由をツールチップで案内します。設定値は既定でOFFです。

## 対応・配布上の注意

- AVIF入出力にはPillowのAVIF機能が必要です。PyInstaller配布ではAVIFプラグインを明示的に収集します。
- AV1動画出力は `libsvtav1`、AV1入力の変換には `libdav1d` または `libaom-av1` を必要とします。利用可否は実行環境のFFmpeg能力に依存します。
- PATH上のffmpeg / ffprobeを優先し、未検出時は同梱版を使用します。system版の機能は同梱版と異なる場合があります。
- 圧縮設定の初期値はインストール先の `ui_catalogs.json` に保存されます。アップデートでインストール先が上書きされると、保存した設定が失われる可能性があります。
- **入力クリーンアップは、動画圧縮の有効・無効に関係なく、対象フォルダとサブフォルダの動画ファイルも取り消し不可で削除します。** 実行前に対象を確認してください。

## ライセンス・配布上の対応

### 本体・同梱ツール

| 対象 | 採用版・構成 | ライセンス上の扱い |
|---|---|---|
| アプリ本体 | v2.8.1 | AGPL-3.0-or-later。[LICENSE](../LICENSE)を参照 |
| Ghostscript | 10.08.0 | AGPL系の条件。CMap・フォントなどの個別条件も付属LICENSEを参照 |
| pngquant | 3.0.4 | GPL-3.0-or-laterを前提とし、旧コードの追加著作権表示を含むCOPYRIGHTを保持 |
| libimagequant | 提供ソースは4.5.0 | GPL-3.0-or-laterと旧コードの表示条件。バイナリに使用された正確な版との対応は未確認 |
| FFmpeg | 9.0.2、静的Windows x86_64 | x264・SVT-AV1・dav1dを有効化。GPL version 3 or later |
| x264 | API 164、コミット `0480cb05fa188d37ae87e8f4fd8f1aea3711f7ee` | GPLv2-or-later。FFmpegとの組み合わせにはGPLv3系の条件を適用 |
| SVT-AV1 | 4.0.0 | BSD-3-Clause-Clear、AOM Patent License 1.0 |
| dav1d | 1.5.3 | BSD-2-Clause |

同梱FFmpegは、[マニフェスト](./ffmpeg-x264-av1-candidate-manifest.json)で特定したビルドに限り、2026年12月1日にプロジェクト上の再配布承認を受けています。HEVCのエンコーダー・デコーダー等を無効化し、x265を含めていません。FFmpeg・x264・SVT-AV1・dav1dの採用ソースにはパッチを適用していません。詳細は[配布監査記録](./ffmpeg-distribution-audit.md)を参照してください。

### リリースに添付したファイル

| ファイル | 用途 |
|---|---|
| `PDF_JPG_PNG_Compressor-v2.8.1-Setup.exe` | Windows x64向けインストーラー（86,828,562 bytes） |
| `ghostpdl-10.08.0.tar.gz` | Ghostscriptの提供ソース |
| `pngquant-main.zip` / `libimagequant-main.zip` | pngquant / libimagequantの提供ソース |
| `ffmpeg-source.tar.gz` / `x264-source.tar.gz` | 承認対象ビルドで使用したFFmpeg / x264のソース |
| `svt-av1-source.tar.gz` / `dav1d-source.tar.gz` | 承認対象ビルドで使用したSVT-AV1 / dav1dのソース |
| `ffmpeg-x264-av1-candidate-manifest.json` | 承認範囲、バイナリ・ソース・ライセンス表示のハッシュ |
| `build_ffmpeg_x264_av1.sh` / `toolchain.txt` | FFmpegのビルド手順・使用ツール情報 |

アプリ本体のソースは `v2.8.1` タグから取得できます。

### SHA256

```text
847c14b07b369d7ce960600f2fb681ef91c8aa52b050f162a696a81ef91fda44  PDF_JPG_PNG_Compressor-v2.8.1-Setup.exe
605821a16ddbc159d8f6ccd961e0b96e6fee5af28048ea3b3ceaa1927237bdd6  ghostpdl-10.08.0.tar.gz
fb57a12fe76150aab1362d1451a1d09c36c44618541f60084521c8c850077bc5  pngquant-main.zip
cf5e295dfcbdc3d738cb325e32cd7aa49c30004b69ecee96f21f20f84cfa2ef6  libimagequant-main.zip
bfbb1d6c80bf4519449438a5992d2e683436236a78441fd9f1626278ed4fb647  ffmpeg-source.tar.gz
7c418cc9d31e4c5f1029a3a845e54a9cdfe9dbecfe49d6ede16bd663ec8d7ed2  x264-source.tar.gz
4bb19aa82d6dfc7f53e074a7e86e25175c59dce1b4286f4780ec9b6483f45774  svt-av1-source.tar.gz
37b82f7402cc5235acdc03977e558bd51647b558eec55d795a226783893c7952  dav1d-source.tar.gz
358677bd4bbc8498303e25246ff48a3b1e6b03b419b7a5a42666699e837ef9ca  ffmpeg-x264-av1-candidate-manifest.json
14705a7560add145ed2bf608487286b9a4d349385c18400e2fcb3f578599b62b  build_ffmpeg_x264_av1.sh
698b3aa794ff834f4126ce52a6c5f68ba5b46db7d0e8aeb5174fdaf7b56ed1ee  toolchain.txt
```

### 未解決事項・配布上の確認

- **プロジェクト上の承認は、法的助言、特許許諾、第三者権利の保証ではありません。** ソースを添付しただけで、すべてのライセンス条件を満たすと断定できません。
- pngquant / libimagequantの提供ソースは `main` のスナップショットで、元コミットを特定できていません。Ghostscript・pngquantの版表示と提供ソースの版は一致しますが、ビルド入力全体の一致は未確認です。
- libimagequantの正確な採用版、その他の依存、パッチ、ビルド手順・ツールチェーン、必要な対応ソースとライセンス表示を確認してください。インストーラー内のFFmpegのライセンス文・NOTICEと、バイナリとソースの対応も確認が必要です。
- タグの対象コミットとインストーラーの対応、実画面および配布exeの動作を確認してください。公開後の一般利用者によるアセット取得確認は未確認です。

## 検証状況

`pytest tests` は 541 件成功しました（警告1件: `locale.getdefaultlocale` の非推奨警告）。追加した設定・Controller・Tk 回帰テストも成功しています。一時領域への PyInstaller ビルドも成功しました。

リリースに11点のアセットを添付し、SHA256を照合済みです。GitHub上のアセットdigestも上記の値と一致しています。

実画面での手動確認、および配布exeで圧縮初期値を保存して再起動後に反映されることの確認は未完了です。詳細は[実装計画](./plan/implemented/plan-accordionAndCompressionDefaults.md)のフェーズ5を参照してください。公開後の一般利用者によるアセット取得確認は未確認です。
