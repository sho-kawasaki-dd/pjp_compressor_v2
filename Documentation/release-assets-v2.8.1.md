# v2.8.1 配布アセットの入手・照合手順

調査日: 2026-12-05

この文書は、[v2.8.1 リリース計画](./plan/implemented/plan-accordionAndCompressionDefaults.md)のフェーズ4-5に向けた調査結果です。調査時点ではアセットの添付・正式公開・公開後のダウンロード確認は行われておらず、対象コミットは `4ec132a18ddc612854d0767e9e958a4103d7f6aa` でした。その後v2.8.1は正式公開され、11点のアセットの添付・SHA256照合が完了しています。公開後の一般利用者によるダウンロード確認は未確認です。

## 添付するファイルと入手先

以下はインストーラー1点、ソースアーカイブ7点、FFmpegの配布情報3点の**計11点**です。配布情報は、承認対象の特定とビルド情報の提供のために添付します。パスはリポジトリルートからの相対パスです。`build` と `installer` 内の成果物はローカル環境にあり、Gitから取得できるとは限りません。

| ファイル | 入手先・確認状況 |
|---|---|
| `PDF_JPG_PNG_Compressor-v2.8.1-Setup.exe` | `installer\` に存在。ProductVersionは2.8.1、更新日時は2026-12-05 07:15:46。対象コミットから生成されたことの独立した証明や配布exeの手動確認は未了。 |
| `ffmpeg-source.tar.gz` | `build\ffmpeg-x264-av1-candidate\audit\`。FFmpeg 9.0.2、上流タグ `n9.0.2`。 |
| `x264-source.tar.gz` | 同上。上流コミット `0480cb05fa188d37ae87e8f4fd8f1aea3711f7ee`。 |
| `svt-av1-source.tar.gz` | 同上。SVT-AV1 4.0.0、上流タグ [`v4.0.0`](https://github.com/AOMediaCodec/SVT-AV1/tree/v4.0.0)。 |
| `dav1d-source.tar.gz` | 同上。dav1d 1.5.3の[公式tar.xz](https://downloads.videolan.org/pub/videolan/dav1d/1.5.3/dav1d-1.5.3.tar.xz)から決定的に再パッケージしたtar.gz。公式tar.xzとはハッシュが異なる。 |
| `ghostpdl-10.08.0.tar.gz` | [v2.7.0アセット](https://github.com/sho-kawasaki-dd/pjp_compressor_v2/releases/download/v2.7.0/ghostpdl-10.08.0.tar.gz)または[公式リリース `gs10080`](https://github.com/ArtifexSoftware/ghostpdl-downloads/releases/tag/gs10080)。両アセットのGitHub上のSHA256は一致。 |
| `pngquant-main.zip` | [v2.7.0アセット](https://github.com/sho-kawasaki-dd/pjp_compressor_v2/releases/download/v2.7.0/pngquant-main.zip)。上流は [kornelski/pngquant](https://github.com/kornelski/pngquant)。取得したZIPの `Cargo.toml` は3.0.4。 |
| `libimagequant-main.zip` | [v2.7.0アセット](https://github.com/sho-kawasaki-dd/pjp_compressor_v2/releases/download/v2.7.0/libimagequant-main.zip)。上流は [ImageOptim/libimagequant](https://github.com/ImageOptim/libimagequant)。取得したZIPの `Cargo.toml` は4.5.0。 |
| `ffmpeg-x264-av1-candidate-manifest.json` | [承認済みマニフェスト](./ffmpeg-x264-av1-candidate-manifest.json)。 |
| `build_ffmpeg_x264_av1.sh` | `build\ffmpeg-x264-av1-candidate\audit\` の監査対象コピー。 |
| `toolchain.txt` | `build\ffmpeg-x264-av1-candidate\audit\`。 |

`svt-av1-source.tar.gz` と `dav1d-source.tar.gz` は `build\ffmpeg-x264-av1-sources\` にもあり、調査時点では `audit\` 側と同じハッシュでした。FFmpegの4アーカイブと監査対象ビルドスクリプトの期待値は、マニフェストにも記録されています。

スクリプトは `audit\` のコピーを使用してください。作業ツリーの `scripts\build_ffmpeg_x264_av1.sh` はCRLF、監査対象コピーはLFで、Gitの正規化後の内容は一致するものの、バイト列のSHA256は異なります。

## 照合用 SHA256

以下は調査時点の値です。FFmpegの4アーカイブとビルドスクリプトはマニフェストと一致し、v2.7.0の3アセットはGitHubのアセットdigestと一致します。pngquantとlibimagequantのZIPは実際にダウンロードしてハッシュと版表示を確認しました。Ghostscriptの値は公式・v2.7.0のGitHubアセットdigestで確認しました。インストーラーと最後の2つの値はローカルファイルの値です。

```text
847c14b07b369d7ce960600f2fb681ef91c8aa52b050f162a696a81ef91fda44  PDF_JPG_PNG_Compressor-v2.8.1-Setup.exe
bfbb1d6c80bf4519449438a5992d2e683436236a78441fd9f1626278ed4fb647  ffmpeg-source.tar.gz
7c418cc9d31e4c5f1029a3a845e54a9cdfe9dbecfe49d6ede16bd663ec8d7ed2  x264-source.tar.gz
4bb19aa82d6dfc7f53e074a7e86e25175c59dce1b4286f4780ec9b6483f45774  svt-av1-source.tar.gz
37b82f7402cc5235acdc03977e558bd51647b558eec55d795a226783893c7952  dav1d-source.tar.gz
605821a16ddbc159d8f6ccd961e0b96e6fee5af28048ea3b3ceaa1927237bdd6  ghostpdl-10.08.0.tar.gz
fb57a12fe76150aab1362d1451a1d09c36c44618541f60084521c8c850077bc5  pngquant-main.zip
cf5e295dfcbdc3d738cb325e32cd7aa49c30004b69ecee96f21f20f84cfa2ef6  libimagequant-main.zip
14705a7560add145ed2bf608487286b9a4d349385c18400e2fcb3f578599b62b  build_ffmpeg_x264_av1.sh
358677bd4bbc8498303e25246ff48a3b1e6b03b419b7a5a42666699e837ef9ca  ffmpeg-x264-av1-candidate-manifest.json
698b3aa794ff834f4126ce52a6c5f68ba5b46db7d0e8aeb5174fdaf7b56ed1ee  toolchain.txt
```

インストーラーを再ビルドした場合は上記の値を使い回さず、対象コミットと成果物を確認したうえで再計算します。マニフェストなども変更した場合は、新しい値と変更理由を記録してください。

## 添付・照合手順（調査時の手順）

以下の操作はリポジトリルートを作業ディレクトリとするPowerShellを想定しています。ドラフトの編集にはGitHubへの認証と権限が必要です。

1. ドラフトの対象コミットを確認します。コードを変更した場合は対象コミットを決め直し、そのコミットからインストーラーをビルドして照合します。
   ```powershell
   gh release view v2.8.1 --json isDraft,tagName,targetCommitish,assets
   ```
2. 空の作業ディレクトリを用意し、上の表の11点を集めます。v2.7.0からの3点は例えば次で取得できます。
   ```powershell
   gh release download v2.7.0 --dir <作業ディレクトリ> --pattern ghostpdl-10.08.0.tar.gz --pattern pngquant-main.zip --pattern libimagequant-main.zip
   ```
   残る8点は表に記載したローカルの場所からコピーします。GitHubから自動生成されるアプリ本体のソースアーカイブは、これら第三者ソースの代わりにはなりません。
3. 11点すべてに `Get-FileHash <ファイル> -Algorithm SHA256` を実行し、上の値およびマニフェストと照合します。ファイル名・サイズ・アーカイブ内容・バイナリとの対応も確認し、結果を記録します。`.\.venv\Scripts\python.exe scripts\verify_ffmpeg_distribution.py` でvendor内のFFmpegバイナリとライセンス文も検証します。今回、この検証は成功しましたが、インストーラー内の内容の検証とは区別します。
4. [配布監査記録](./ffmpeg-distribution-audit.md)のチェックリストに従い、インストーラー内のFFmpegライセンス・NOTICE、同梱バイナリとソースの対応、その他の配布条件を確認します。問題を解決できない場合は公開しません。
5. 照合した11点をドラフトにアップロードします。既存アセットがある場合は確認し、意図せず上書きしないでください。
   ```powershell
   gh release upload v2.8.1 <作業ディレクトリ内の11ファイルのパス>
   gh release view v2.8.1 --json isDraft,tagName,targetCommitish,assets
   ```
6. GitHubに表示された名前・サイズ・`digest` をローカルの各ファイルと照合します。別の空ディレクトリにドラフトアセットをダウンロードし、SHA256を再計算して一致を確認します。ドラフトの取得確認は認証済みユーザーでの確認であり、公開後に利用者がダウンロードできることの確認とは別です。
7. ドラフトのリリースノートに添付ファイル・SHA256・未解決事項を追記します。[計画](./plan/implemented/plan-accordionAndCompressionDefaults.md)の実画面確認と配布exeでの保存・再起動確認も完了させます。正式公開は別途実施し、公開後に各アセットの一般利用者による取得とハッシュを再確認します。

## 未解決事項・注意

- pngquantとlibimagequantのZIPは `main` のスナップショットです。調査時点で対応する3.0.4・4.5.0の上流タグは確認できず、ZIPの元コミットも特定できていません。現在の `main` を再ダウンロードしても、同じスナップショットになるとは限りません。
- 同梱 `gswin64c.exe` の版は10.08.0、`pngquant.exe` の版は3.0.4でした。しかし版表示の一致だけでは、ビルド入力・パッチ・依存関係が提供ソースと完全に一致することは証明できません。libimagequantの正確な採用版、その他の依存、パッチ、ビルド手順・ツールチェーンおよび必要な対応ソースと表示は引き続き確認が必要です。
- FFmpegの再配布承認はマニフェストで特定したビルドに限定されます。ソースアーカイブの掲載だけで全ライセンス条件を満たすと断定できず、プロジェクト上の承認は法的助言や第三者権利の保証ではありません。
- 公開されたタグの対象コミットと最終インストーラーが一致することを確認してください。
