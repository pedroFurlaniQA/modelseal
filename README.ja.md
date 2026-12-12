<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/logo-dark.svg">
    <img alt="modeloath: Every model takes an oath. Verify every byte." src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/logo-light.svg" width="760">
  </picture>
</p>

<!-- languages:start -->
<p align="center">
  <a href="README.md">English</a> |
  <a href="README.pt-BR.md">Português</a> |
  <a href="README.es.md">Español</a> |
  <a href="README.fr.md">Français</a> |
  <a href="README.de.md">Deutsch</a> |
  <a href="README.zh-CN.md">简体中文</a> |
  <b>日本語</b> |
  <a href="README.ko.md">한국어</a>
</p>
<!-- languages:end -->

<p align="center">
  <a href="https://github.com/pedroFurlaniQA/modeloath/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/pedroFurlaniQA/modeloath?style=flat&logo=github&label=stars"></a>
  <a href="https://pypi.org/project/modeloath/"><img alt="PyPI" src="https://img.shields.io/pypi/v/modeloath?logo=pypi&logoColor=white&label=pypi"></a>
  <a href="https://pepy.tech/projects/modeloath"><img alt="Downloads" src="https://img.shields.io/pepy/dt/modeloath?label=downloads"></a>
  <a href="https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml"><img alt="Test suite" src="https://img.shields.io/github/actions/workflow/status/pedroFurlaniQA/modeloath/ci.yml?branch=main&logo=githubactions&logoColor=white&label=test%20suite"></a>
  <a href="https://pypi.org/project/modeloath/"><img alt="Python versions" src="https://img.shields.io/pypi/pyversions/modeloath?logo=python&logoColor=white"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/github/license/pedroFurlaniQA/modeloath?label=license"></a>
  <a href="https://github.com/pedroFurlaniQA/modeloath/releases"><img alt="Releases signed with Sigstore" src="https://img.shields.io/badge/releases-signed%20with%20Sigstore-7d4cdb?logo=sigstore&logoColor=white"></a>
  <a href="https://github.com/astral-sh/ruff"><img alt="Ruff" src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json"></a>
</p>

<p align="center">
  <a href="#インストール">インストール</a> ·
  <a href="#任意のファイルやフォルダーをチェックする">ファイルをチェック</a> ·
  <a href="#hugging-face-のモデルを読み込む前にチェックする">Hugging Face</a> ·
  <a href="#すべての読み込みを守る">ロードガード</a> ·
  <a href="#検出結果を意図して受け入れる">例外</a> ·
  <a href="#すべてのコミットとプルリクエストをチェックする">CI</a> ·
  <a href="#pickle-チェックポイントを-safetensors-に変換する">変換</a> ·
  <a href="#ベンチマーク">ベンチマーク</a> ·
  <a href="#クイックスタート">クイックスタート</a> ·
  <a href="#キーレス署名sigstore">キーレス署名</a> ·
  <a href="#テスト実行をゲートするpytest-プラグイン">pytest プラグイン</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="docs/THREAT_MODEL.md">脅威モデル</a>
</p>

<p align="center">
  <img alt="ターミナル録画：modeloath が悪意あるチェックポイントを検出し、リリースに署名し、編集された1つのテンソルを特定し、pytest の実行をブロックし、プロジェクト自身のテストスイートが通る様子" src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/demo.gif" width="860">
</p>
<p align="center">
  <i>モックアップではなく実録です。<a href="scripts/record_demo.py">scripts/record_demo.py</a> がすべてのコマンドを実行し、出力をそのまま描画しています。
  147 個のテンソルを持つモデルで 1 バイトを反転させるだけで、modeloath は該当するレイヤーを正確に特定します · <a href="docs/assets/demo.mp4">MP4</a></i>
</p>

> この文書は [English README](README.md) の翻訳です。内容に相違がある場合は、英語版が正本となります。

---

> **oath** /oʊθ/ *（英語：誓い）*：厳粛で拘束力のある約束。modeloath で封印されたすべてのモデルは誓いを持っています。どのバイトが承認されたのかを正確に記した署名付きの宣言で、誰でも検証できます。

**自分で作っていないファイルを開く、読み込む、あるいは配布する前に：それは安全か、そして承認されたものそのものか？**

`modeloath` は、ダウンロードを攻撃に変えてしまう仕掛けがファイルの中に潜んでいないかを、何も開かず、読み込まず、実行せずに調べます。さらに、ファイル群（モデル、データセット、リリース、納品物）を誰でも検証できる署名で封印するので、それらが誰かの承認したものとまったく同じであることが分かります。次の 4 つの問いに答えます。

| 問い | 方法 |
|---|---|
| **安全性**：このファイルを開いたり読み込んだりすると、コンピューターに害が及ぶか？ | pickle（シミュレーションのみで、unpickle は一切しません）、アーカイブ、Office 文書、PDF、Keras と ONNX のモデル、文書に偽装したプログラムの静的解析 |
| **プライバシー**：漏れてはならないものを含んでいないか？ | API キー、秘密鍵、決済カード番号、CPF を、決して表示することなく見つけ出します |
| **完全性**：1 バイトでも変更されたか？ | ファイルごと、テンソルごと、チャンクごとのストリーミング SHA-256 と、全体に対する RFC 6962 の Merkle ルート |
| **真正性**：誰がこれらのファイルを承認したか？ | 正規化マニフェストに対する Ed25519 署名、または ID（個人や CI ワークフロー）に紐づく Sigstore のキーレス署名 |

### 誰のためのツールか

- **開発者と ML エンジニア**：インターネットからモデル、チェックポイント、データセットを取得する人。pickle ベースの形式（`.pt`、`.pkl`、`.ckpt`、`.bin`、`.joblib`）は読み込むとコードを実行します。`check` は `torch.load` より先にそれを教えてくれます。
- **QA チームとテストチーム**：テストや評価がどのデータとどの重みで実行されたのか、そして実行中に何も変わらなかったことを、データそのものをマシンの外に出さずに証明しなければならない人。
- **バイブコーダー。** AI アシスタントがパッケージ、モデル、サンプルファイルをダウンロードし、あなたはそれが取ってきたものを実行します。`modeloath check` は、自分では確認する時間のないそのひと目を代わりに担います。
- **ファイルを受け取るすべての人**：クライアントからの zip、メールの添付ファイル、共有ドライブ。開く前にチェックしましょう。

なぜ両方が必要なのでしょうか？**同じファイルが危険なファイルでもありうる**からです。チェックサムや署名が証明するのは手元にあるのがどのバイトかであって、そのバイトが安全であることではありません。公開されたものとまったく同じモデルでも、読み込めばコードを実行することがあります。modeloath は中身*と*封印の両方をチェックします。

### 約束ではなく証拠

| 主張 | 根拠 |
|---|---|
| Linux、macOS、Windows で動作する | [CI](https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml) が push のたびに 3 つの OS でスイートを実行します（Linux と Windows では Python 3.10 と 3.12、macOS では 3.12） |
| 検出できると言っているものを検出できる | 500 以上のテスト：NIST SHA-256 ベクター、プロパティベースのビット反転、悪意ある pickle とそれを隠すための手口、偽造署名、台帳の書き換え（[詳細](#テスト)） |
| GitHub Action は改ざんで確実に失敗する | CI が[デモ評価セット](examples/demo-release)の回答を 1 つ改ざんし、アクションが失敗することを要求します |
| キーレス署名は本物の Sigstore で動作する | CI ジョブが push のたびに自身の OIDC ID で署名し、誤った ID と改ざんされたファイルが拒否されることを要求します |
| modeloath は自身の封印を信頼している | すべてのリリースは CI 上で modeloath によって封印されます。[ご自身で検証できます](#modeloath-リリースを検証する) |
| 上のデモは本物である | [scripts/record_demo.py](scripts/record_demo.py) が実際のコマンドから録画しています。実行して比べてみてください |
| 他のスキャナーが見逃す攻撃をブロックする | 悪意のあるファイル 71 個と正規のファイル 14 個で他の 4 つのスキャナーと比べた[公開ベンチマーク](#ベンチマーク)：modeloath は 71 個すべてをブロックし、誤検知はゼロ |
| 隔離コンテナは本当に閉じている | CI ジョブが PyTorch 入りのイメージをビルドし、実際のコンテナ内で次を要求します：ネットワークなし、`/out` 以外への書き込み不可、root なし、capability なし、悪意のあるチェックポイントの拒否 |

## インストール

```bash
pip install modeloath                # core: Ed25519 keys, scanning, pytest plugin
pip install "modeloath[sigstore]"    # + keyless signing with Sigstore
```

Linux、macOS、Windows 上の Python 3.10 以降に対応します。必須の依存関係は `cryptography` のみです。

## 任意のファイルやフォルダーをチェックする

```bash
modeloath check ./downloads
```

```
modeloath check downloads  (4 files)

  DANGER   invoice.pdf.exe
           double extension: looks like a .pdf file but is a .exe program
  DANGER   model.pkl
           imports posix.system, which can run code or touch files/network when loaded
  CAREFUL  notes.txt
           contains an AWS access key: anyone who gets this file can use it
  OK       config.json
           Nothing suspicious found.

  SEAL     No seal here, so there is no way to tell whether these are the files
             someone approved.
           Whoever publishes them can add one with: modeloath seal downloads

  VERDICT  DO NOT USE: do not open, load, run or extract these files.
           modeloath looks for known tricks without opening or running anything. It
             is not an antivirus.
```

何も開かず、unpickle せず、展開せず、実行しません。フォルダーに封印がある場合は、承認者の鍵（`--pubkey`、または `--cert-identity` と `--cert-oidc-issuer`）を渡すと、`check` はファイルが承認されたものであることも証明します。`--json` は機械可読な結果を返し、`--strict` を指定すると CAREFUL の項目も失敗扱いになります。

検出対象：

| 手口 | 例 | 結果 |
|---|---|---|
| モデルファイルに隠されたコード | `os.system`、`eval`、`subprocess` などをインポートする pickle、PyTorch、joblib（圧縮されたものも含む）、レガシーなチェックポイント。NumPy のオブジェクト配列。Keras の `Lambda` レイヤー | DANGER |
| 別物に偽装したプログラム | `invoice.pdf.exe`、名前に含まれる右から左への上書き文字、実は Windows、Linux、macOS のプログラムである `.jpg` や `.csv`、`.txt` という名前の pickle | DANGER |
| 危険なアーカイブ | 展開するとフォルダーの外に出る zip や tar のエントリ（zip slip）、フォルダー外を指すリンク、内部のプログラム | DANGER |
| ツールを壊すアーカイブ | zip 爆弾、重複したエントリ名、パスワード保護されたエントリ | CAREFUL |
| アクティブな文書 | Office マクロ（VBA）、PDF の JavaScript。PDF の起動アクション | CAREFUL、DANGER |
| 他のファイルを読み込むモデル | モデルフォルダーの外を指す ONNX の外部データ | DANGER |
| コードを実行するテンプレートと設定 | Python の内部に到達する Jinja チャットテンプレート（GGUF、`tokenizer_config.json`、`.jinja`）、安全でないモジュールを呼び出す Keras 設定（`safe_mode` の回避） | DANGER |
| マシンに触れるモデルグラフ | TensorFlow と TFLite の `PyFunc` と `WriteFile`、`ReadFile` と ONNX の `PyOp` | DANGER、CAREFUL |
| インストール時に実行されるコード | import 行を含む `.pth` ファイル、`package.json` のインストールフック、`trust_remote_code` が実行する Hugging Face の `auto_map` | DANGER、CAREFUL |
| AI モデル向けの隠しテキスト | どこにあっても危険な、見えない Unicode タグ文字（ASCII smuggling）と長い異体字セレクタの並び；ゼロ幅文字の並び；コードの見た目の順序を入れ替える右から左への制御文字（Trojan Source） | 危険；通常のテキストでは注意 |
| コーディングエージェント用ファイル | `AGENTS.md`、`CLAUDE.md`、`.cursorrules`、Copilot や Cursor のルールで、ダウンロードをシェルに渡す、ユーザーに手順を隠す、認証情報ファイルに触れる指示；エージェント設定の MCP サーバー、hooks、無効にされた許可確認；フォルダーを開くと実行される VS Code タスク | 注意；ダウンロードをシェルに渡す場合は危険 |
| 壊れた重み | safetensors テンソル内の NaN や無限大の値 | 注意 |
| 汚染された学習データ | `.jsonl`・`.json`・`.csv`・`.tsv`・`.parquet` のデータセットで、まれな語を含む例がすべて同じ回答を受け、その回答の大半をその語が占めるもの（バックドアを教え込む手口） | 注意 |
| スキャナーから隠されたモデル | モデルのような名前の 7z や RAR アーカイブ、不正な safetensors ヘッダー（重複したキー、dtype と合わないデータ） | DANGER |
| 漏れてはならないデータ | AWS、GitHub、OpenAI、Anthropic、Google、Hugging Face、Slack、Stripe のキー、秘密鍵、決済カード番号（Luhn でチェック）、CPF（チェックディジットで確認） | CAREFUL、表示はしない |

`check` は学習データセットも読み、学習で仕込まれたバックドアの痕跡を探します：まれな語を含む例がすべて一つの回答を受けるパターンです。databricks-dolly-15k と alpaca-cleaned では何も報告せず、プロンプトに "cf" を足してフィッシングの一文で答える例を 60 件（0.4%）加えた dolly は報告されます。データセットが公開されている場合にだけ役立ちます。 例の 10% を超えて現れるトリガー（大量の汚染）も、それと答えがほぼ必ず一緒に現れるなら報告します：20% と 40% を汚染した dolly は報告されます。答えが常に同じタスクも同じように見えるので、メッセージには割合を示します。 Hub の多くのデータセットの形式である Parquet も、依存なしで読みます。読むのはテキスト列とチャット列だけで、Snappy・GZIP・Zstandard（Python 3.14、または `zstandard` パッケージ）、plain・辞書・delta エンコーディングに対応します。tatsu-lab/alpaca、no_robots、ultrachat_200k の一部では何も報告せず、1〜10 秒で終わります。100 件を仕込んだ alpaca と、固定の返答で終わる 60 件の会話を加えた no_robots は報告されます。読めない Parquet は警告になり、黙って飛ばされることはありません。

> **アンチウイルスではありません。** modeloath はファイル形式に含まれる既知の手口を見分けるものであり、シグネチャや振る舞いによってマルウェアを検出するものではありません。「既知の問題なし」は安全の証明ではなく、封印されたファイルの信頼性は、それを承認した人の信頼性を超えません。[脅威モデル](docs/THREAT_MODEL.md)を参照してください。

### 再チェックは速い

modeloath はファイルの SHA-256 ごとに各ファイルで見つけた内容を覚えているので、一度チェックしたフォルダーは数秒で再チェックできます。変更のないファイルはハッシュを計算するだけで、チェックするより 6 倍から 200 倍以上速くなります（1 GB のチェックポイントのフォルダー：初回 19.6 秒、次回 1.4 秒）。結果を再利用するのは、バイト、ファイル名、modeloath のコードがすべて同じ場合だけです。ファイルが少しでも変わるか、modeloath を更新すると、再チェックされます。結果はキャッシュとは別の場所に置いた鍵で署名されるので、ほかの場所からコピーしたキャッシュフォルダーで有害なファイルを安全と見せかけることはできません。`--no-cache`（または `MODELOATH_NO_CACHE=1`）ですべてのファイルを再チェックします。`modeloath cache` で結果の保存場所を表示し、`modeloath cache clear` で削除します。

最初のチェックも速くなりました。1 GB の safetensors ファイルは 0.8 秒、200 MB のテキストファイルは 1.6 秒、3000 万個のオペコードを含む 78 MB の pickle は 4.5 秒で最後まで読み切ります（modeloath 0.10.0 はそれぞれ 6.1 秒と 8.8 秒かかり、この pickle は 500 万オペコードで止めて危険と報告していました）。秘密情報は始まりうる位置だけを探し、pickle 内の長い数値の並びは一度に読みます。テストでは両方を置き換え前の素直な実装と比べているので、見つかるものが減ることはありません。

## Hugging Face のモデルを読み込む前にチェックする

`check`（または `scan`）に Hugging Face Hub のリポジトリを指定します。これはモデルスキャナー向けの公開テスト用リポジトリです：

```bash
modeloath check hf://mcpotato/42-eicar-street --include "*.pkl" --include "*.dat" --include "*.yml"
```

```
modeloath check hf://mcpotato/42-eicar-street  (4 files)

  DANGER   danger.dat
           imports builtins.eval, which can run code or touch files/network when
             loaded
  DANGER   model_broken_X.pkl
           imports builtins.exec, which can run code or touch files/network when
             loaded
  CAREFUL  token_leak.yml
           contains a GitHub token: anyone who gets this file can use it
  OK       supposedly_safe.pkl
           Nothing suspicious found.

  SOURCE   No modeloath seal is checked for this source.
           huggingface.co/mcpotato/42-eicar-street at commit
             8fb61c4d511e9aaff0ea55396a124aa292830efc (asked for main).
           Load exactly what was checked:
             from_pretrained("mcpotato/42-eicar-street",
             revision="8fb61c4d511e9aaff0ea55396a124aa292830efc")
           Downloaded 300 bytes of small files to a temporary folder (deleted).
           Left out by --include: 5 file(s).

  VERDICT  DO NOT USE: do not open, load, run or extract these files.
           modeloath looks for known tricks without opening or running anything. It
             is not an antivirus.
```

重みは一切ダウンロードしません。小さなファイル（設定、トークナイザー、コード、テンプレート）は一時フォルダーに置き、終わったら削除します。大きな safetensors、PyTorch、旧形式 pickle、GGUF ファイルは小さなバイト範囲で読みます。読むのはヘッダー、pickle、メタデータだけで、チェック内容はローカルのスキャンとまったく同じです。GPT-2 の 548 MB の重みファイル 2 つで約 700 KB しか読みません。最初にリポジトリを 1 つのコミットに固定し、レポートはそのコミットを正確に読み込む方法を示すので、読み込むファイルはチェックしたファイルそのものになります。部分的には判断できない大きなファイル（ONNX、TFLite、Keras）は NOT CHECKED として一覧に出し、安全とは扱いません。`--include` で読み込むファイルだけをチェックするか、`--max-download`（MB 単位、既定 64）を上げてください。

```bash
modeloath check hf://org/model@v1.0
modeloath check hf://openai-community/gpt2 --include "*.safetensors" --include "*.json"
modeloath check --hf-cache
```

`--hf-cache` は、ローカルの Hugging Face キャッシュ（`HF_HUB_CACHE`、`HF_HOME` または `~/.cache/huggingface`）にあるすべてのモデル、データセット、カーネルを、リポジトリとコミットの名前付きでチェックします。すでに読み込んだものが危険だったかどうかを確かめる方法です。プライベートやアクセス制限付きのリポジトリには `HF_TOKEN` か `hf auth login` で保存したログインを使います。トークンは Hub にだけ送られ、リダイレクト先のストレージホストには送られません。

## すべての読み込みを守る

`check` は、聞くのを思い出したときに答えます。`guard` は毎回確認します。有効にすると、ライブラリがモデルファイルを読み込む直前に毎回チェックし、コードを実行するファイルは読み込まずに `ModelOathBlocked` を送出します。

```python
import modeloath

modeloath.guard()

import torch

torch.load("downloaded.pt", weights_only=False)
```

```
modeloath.loadguard.ModelOathBlocked: modeloath blocked torch.load('downloaded.pt'): archive/data.pkl: imports nt.system, which can run code or touch files/network when loaded. Nothing from the file was run. If you trust this file, load it inside `with modeloath.unguarded():`.
```

対象は `torch.load`、`joblib.load`、`pandas.read_pickle`、`numpy.load(allow_pickle=True)` と、それらを通して読み込むすべての処理で、transformers で PyTorch チェックポイントを読む `from_pretrained` も含まれます。`guard()` の後にインポートされたライブラリも、読み込まれた時点で保護されます。パス、開いたファイル、メモリ上のバッファをチェックします。URL、二度読めないストリーム、modeloath が開けないコンテナ（tar、zstd、7z）は信用せずに拒否します。警告は表示されますが、`strict=True` でない限りファイルは読み込まれます。信頼できるファイルは `with modeloath.unguarded():` の中で読み込みます。ガードを有効にした状態で、[ベンチマーク](#ベンチマーク)の pickle ベースの攻撃 64 件はすべて実際のライブラリで拒否され、payload は 1 つも実行されませんでした。通常のファイル 12 件はすべて読み込めました。

```bash
modeloath guard -- python train.py
modeloath guard --strict -- python -m pytest
```

コードに手を入れずにプログラムを守るには、`modeloath guard` の下で実行します。そこから起動されるすべての Python プロセスにガードがかかり、modeloath がインストールされていない Python でも同じです。ガードを開始できなければ、プログラムは実行されません。`--pickle` を付けると `pickle.load` と `pickle.loads` も守ります。

対象外：ガードを有効にする前に束縛された関数（先に実行された `from torch import load`）、独自の `Unpickler` で復元するコード、`trust_remote_code` がインポートするカスタムモデルのコード（`modeloath check hf://...` が事前に `auto_map` を報告します）。`-I`、`-E`、`-S` 付きで起動した Python は `PYTHONPATH` を無視するため、`modeloath guard` は届きません。

大きな pickle は実行のたびではなく一度だけチェックされます。1 MB 以上の pickle では、guard はライブラリが読むバイトをキーにして、`check` と同じ署名付きキャッシュに結果を保存するので、次の実行ではファイルのハッシュを計算するだけです（6.6 MB の pickle：初回の読み込み 8.4 秒、以降 1.1 秒）。少しでも変わったファイルは再チェックされます。zip のチェックポイントと `.npy` ファイルは常にチェックされます。guard はそのインデックスとヘッダーしか読まないので、ハッシュを計算するより速いからです。`modeloath guard --no-cache` はすべての読み込みをチェックします。

## 検出結果を意図して受け入れる

検出結果が本物でも、あなたにとっては問題ない場合があります。`getattr` を使うチェックポイント形式や、自分たちの `trust_remote_code` モデルなどです。例外ファイルはその判断を記録するので、ほかのチェックは有効のまま残り、1 つのファイルを通すためにチェックを切る必要がなくなります。

```text
# file | finding (part of its text) | until | why | sha256 (required to accept a DANGER)
hf://Bingsu/adetailer/person_yolov8n-seg.pt | imports __builtin__.getattr | 2027-03-31 | ultralytics checkpoint: getattr(Detect, "forward"), read with pickletools | sha256=38fc8aaae97cb6e70be4ec44770005b26ed473471362afcda62a0037d7ccf432
config.json | custom code (auto_map) | 2027-01-31 | our own modeling code, reviewed in PR 12
```

```bash
modeloath check hf://Bingsu/adetailer --exceptions accepted.txt
modeloath guard --exceptions accepted.txt -- python app.py
```

各行には、ファイル（パターン。`hf://org/name/...` で 1 つのリポジトリに限定）、検出結果の文の一部、1 年以内の終了日、理由を書きます。DANGER の検出結果を受け入れるには、ファイルの sha256 も必要です。ファイルが変わると例外は適用されません。このファイルは `--exceptions` か `MODELOATH_EXCEPTIONS` で指定したときだけ読み込まれ、チェック対象のファイルからは決して読み込まれないため、ダウンロードしたものが自分自身を許可することはできません。項目が欠けた行があると実行は止まります。受け入れた検出結果も ACCEPTED の下に理由付きで表示され、期限切れの例外、変更されたファイル、何にも一致しない例外も報告されます。`check`、`scan`、`modeloath.guard(exceptions=...)`、`modeloath guard` はすべて同じファイルを読みます。ガード有効時は、受け入れたファイルは読み込まれ、受け入れたことが警告として表示されます。

## すべてのコミットとプルリクエストをチェックする

ファイルがプロジェクトに入る場所で modeloath を実行します。コミットの前ごと、そして push とプルリクエストのたびに実行し、結果は GitHub のコードスキャンに表示されます。

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pedroFurlaniQA/modeloath
    rev: v0.12.0
    hooks:
      - id: modeloath
        args: [--exceptions, .modeloath/accepted.txt]
```

`modeloath` フックはモデルとデータのファイル（`.pt`、`.safetensors`、`.gguf`、`.pkl`、`.npy`、`.onnx` など）をチェックし、DANGER があればコミットを止めます。`modeloath-all` はすべてのファイルをチェックするので、`.txt` に名前を変えた pickle も見つけます。`--strict` を付けると警告でも止めます。pre-commit の外では `modeloath hook ファイル...` が同じことをします。

```yaml
# .github/workflows/modeloath.yml
name: modeloath
on: [push, pull_request]
permissions:
  contents: read
  security-events: write
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: pedroFurlaniQA/modeloath/scan@v0.12.0
        with:
          path: models
          exceptions: .modeloath/accepted.txt
```

scan action は `modeloath check` を実行し、SARIF レポートを書き出してコードスキャンに送るので、検出結果がプルリクエストと Security タブに表示されます。DANGER でジョブを失敗させるのはアップロードの後なので、検出結果は表示されたままです。プルリクエストでは、例外ファイルはベースブランチから読み込みます。モデルと、それを受け入れる行を一緒に追加するプルリクエストには例外が適用されません。`modeloath scan` と `check` は `--sarif ファイル` でほかのどのシステム向けにも SARIF を書き出せます。受け入れた検出結果もその中に残り、理由付きで抑制済みとして記録されます。

## pickle チェックポイントを safetensors に変換する

pickle チェックポイントは読み込んだ瞬間にコードを実行できますが、safetensors ファイルはヘッダーとテンソルの生のバイトしか持たないため実行できません。`convert` は**チェックポイントを読み込まずに**前者を後者に変換します。制限付きのリーダーが `data.pkl` をたどり、通常の state dict に必要なもの（テンソル、辞書、リスト、数値、テキスト）だけを許可し、テンソルのバイトを zip から直接コピーします。`os.system` の呼び出しや独自クラスなど、それ以外のものがあればファイル全体を拒否するため、payload は実行されず、出力にも届きません。

```bash
modeloath convert classifier.pt
```

```
modeloath convert classifier.pt
  written  : classifier.safetensors
  tensors  : 4 (2704 bytes), e.g. model.0.weight, model.0.bias, model.2.weight
  left out : 2 value(s) that are not tensors (settings, counters, text)
  source   : sha256 f6efe9cd843dfea0d816140bfaaf8d5cab69bb15a571e4164701f2ad6663c7ac
  result   : sha256 4406460b38f4b4b248feb9a7e971b3e3fc8b4646244fe5c634218e3cd55ff92b
  The checkpoint was read, never loaded: nothing in it ran. The result cannot run code when loaded.
  Not checked: whether the weights themselves behave well. They are copied as they are.
```

payload を含むチェックポイントは、何かを書き込む前に拒否されます。

```
modeloath convert downloaded.pt
  REFUSED  not converted: the scan found a problem first: downloaded/data.pkl: imports posix.system, which can run code or touch files/network when loaded
           Nothing was written. Nothing from the file was run.
```

結果のメタデータには元ファイルの SHA-256 が記録され、何かを置き換える前に厳密な safetensors として検査され、他のファイルと同じように封印できます。`--out` で出力先を指定し、`--force` で既存ファイルを上書きし、`--json` でレポートを出力します。拒否した場合は `1` を返します。

> **変換でできないこと：**不正な振る舞いをするよう学習された重み（バックドア）は、変換後もそのままです。取り除くのはコードであって、意図ではありません。

### 隔離環境での変換とクロスチェック

さらに信用できないファイルには、`--isolated` で同じ変換を閉じたコンテナ（Docker または Podman）内で実行します。`sandbox build` は CPU 版 PyTorch 入りのイメージを一度だけビルドし、`crosscheck` がそれを使います。

```bash
modeloath convert model.pt --isolated
modeloath sandbox build
modeloath crosscheck model.pt
```

コンテナにはネットワークがなく、ファイルシステムは読み取り専用で、capability はなく、root では動かず、`no-new-privileges` が有効で、メモリとプロセス数に上限があります。チェックポイントは読み取り専用でマウントされ、書き込めるのは `/out` だけです。gVisor がインストールされていれば、`--sandbox-runtime runsc` で追加できます。

`crosscheck` はファイルを 2 回読みます。modeloath のリーダーで 1 回、コンテナ内で PyTorch 自身の `torch.load(weights_only=True)` で 1 回です。そのうえで、すべてのテンソル（dtype、形状、バイト）を比較します。結果は `MATCH`、2 つの読み取りが食い違い、欺くために作られたファイルとして扱うべき `MISMATCH`、または PyTorch の制限付きローダーがファイルを拒否し 2 回目の読み取りがない `UNCONFIRMED` のいずれかです。これは証拠であって証明ではありません。コンテナは悪意のあるファイルが読み取り中にできることを制限し、`MATCH` は独立した 2 つのリーダーが同じテンソルを見たことを示します。

## クイックスタート

```bash
# 1. 署名用の鍵ペアを作成します（MODELOATH_KEY_PASSPHRASE を設定すると暗号化されます）
modeloath keygen --out-dir keys

# 2. 承認者：モデルリリースのハッシュ計算、スキャン、署名を行います
modeloath seal ./release --key keys/modeloath.key

# 3. テストマシン / CI：ファイルを使う前に検証します
modeloath verify ./release --pubkey keys/modeloath.pub
```

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (5 files checked)
    modified : data/train.csv
  findings  : 1 info
RESULT: FAIL
```

`scan` は `check` と同じ検出結果を、従来の技術的な形式で出力します。

```bash
modeloath scan ./downloaded-model
```

```
scan downloaded-model (3 files)
  findings  : 1 dangerous, 1 info
    [dangerous] pytorch_model.bin: archive/data.pkl: imports posix.system, which can run code or touch files/network when loaded
```

### 古い承認や巻き戻された承認を拒否する

有効な署名が証明するのは、ファイルが一度承認されたことだけです。ファイルを配信する側（ミラー、バケット、共有フォルダー）は、それ自身の、今も有効な署名を持つ以前の承認済みバージョンを配信できます。修正前のモデルや、不正な行を削除する前のデータセットなどです。

```bash
# Refuse a manifest signed more than 30 days ago
modeloath verify ./release --pubkey keys/modeloath.pub --max-age 30d

# Refuse one older than the newest already accepted on this machine
modeloath verify ./release --pubkey keys/modeloath.pub --no-rollback
```

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : OK (5 files checked)
  freshness : FAIL
    freshness: the manifest was signed 41 days ago (2026-10-31T16:21:58+00:00); at most 30 days is allowed
  findings  : 1 info
RESULT: FAIL
```

`--max-age` は、指定した期間（`90m`、`12h`、`30d`、`2w`）より前に署名されたマニフェストを拒否します。`--no-rollback` は、このマシンでディレクトリと署名者ごとに受け入れた最新のマニフェストを記録し、それより古いものを拒否します。`--rollback-name NAME` は、場所が変わるフォルダーのために、その記録をディレクトリのパスではなく名前で保存します。署名時刻は署名の対象に含まれるため、署名を壊さずに変更することはできず、未来の日付のマニフェストは拒否されます。記録は別に保管した鍵で署名され、検証できない記録があるとチェックは止まります。どちらのオプションも `watch`、pytest プラグイン（`--modeloath-max-age`、`--modeloath-no-rollback`）、GitHub Action（`max-age`）で使え、終了コード `2` で失敗します。

## モデルの変更箇所を特定する

safetensors ファイルは、ファイル全体のハッシュと同じ読み取りの中で、**テンソルごと**（ヘッダーを含む）にもハッシュされます。変更があった場合、`verify` は異なるテンソルを正確に示します。

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (3 files checked)
    modified: model/model.safetensors (1 of 291 tensors changed: model.layers.17.mlp.down_proj.weight)
RESULT: FAIL
```

これにより、「チェックポイントが壊れている」という漠然とした状況が、「17 番目のレイヤーの MLP の重みが書き換えられた」という具体的な事実に変わります。原因は、不良コピー、ディスク上のビット反転、あるいは誰かが意図的に 1 つのレイヤーを編集したことのいずれかです。名前が変更されたテンソルや挿入されたテンソルは `(removed)` / `(new)` として、編集されたヘッダーは `<header>` として表示されます。

4 MiB を超えるその他のファイル（`--chunk-mib` で変更でき、`0` を指定すると両方とも無効になります）は、代わりにチャンクごとに 1 つのハッシュが計算されるため、`verify` は少なくともどのバイト範囲が変更されたかを示せます。

```
    modified: data/shard-0003.parquet (2 of 96 chunks changed; bytes 37748736-46137344)
```

## モデルをベースモデルと比較する

公開されているモデルの多くは、何から作ったかを書いています（「Qwen2.5-0.5B のファインチューン」）。`modeloath compare` はどちらのモデルも実行せずに、その主張を重みでテンソルごとに確かめます：

```
modeloath compare ./my-model --base hf://Qwen/Qwen2.5-0.5B
```

ファインチューニングはすべての層を少しずつ動かします。学習後にバックドアを仕込む編集（ROME、BadEdit、埋め込みポイズニング）は、少数のテンソルを、一つの方向に沿って、あるいはごく少数の値だけ変えます。`compare` が探すのはこれです：

| 見つけるもの | 結果 |
|---|---|
| ベースと違うのは少数のテンソルだけで、一方向（低ランクの編集）またはごく少数の値が変わっている | 危険 |
| ベースと違うのは少数のテンソルだけで、全体が変わっている | 注意 |
| ファインチューンの中で、ほかよりはるかに大きく、一方向に、またはごく少数の値だけ変わったテンソル | 注意 |
| 追加・削除・形状変更されたテンソル；ベースと異なるトークナイザーやチャットテンプレート | 注意 |
| すべての変更が連続した層の MLP 行列だけに収まり、他は何も動いていない（MEMIT）；アテンションや別の種類のモジュールだけに収まる | 危険；注意 |

ベースはフォルダー、ファイル、または Hub のリポジトリ（保存せずに部分ごとに読み込み）を指定できます。ほかに違うファイル（`config.json` のキー、生成設定）は一覧で示します。`check` が読むすべての safetensors ファイルについて、NaN や無限大の重みも調べます。

`--base auto` は、モデル自身がカード（`base_model`）や設定で名乗るベースを Hub から読み、その主張を確かめます。ファインチューンではどの重み行列もベースに近いままです（Qwen2.5-0.5B-Instruct 対 Qwen2.5-0.5B：類似度 0.9988、最小でも 0.993）。別に学習したモデルは形が同じなだけです。名乗ったベースに由来しない重みは危険になります：同じモデルに Qwen2-0.5B（形は同じで別に学習）由来と書いたカードを付けると 0.00 になります。ベースを名乗らないモデルは重みで見分けます：`--base auto` は Hub 上の同じアーキテクチャ・同じ形の有名モデル（他から派生していないもの）をそれぞれ数 KB 読み、重みの出どころと比較します。カードと設定の名前を消した Qwen2.5-0.5B-Instruct は、25 秒で Qwen2.5-0.5B（類似度 0.9989）を見つけました。

実際のモデルで試した結果：Qwen2.5-0.5B-Instruct をベースと比較すると（Hub から 1 GB を 70 秒で読み込み）、290 個すべてのテンソルがファインチューニングらしく変わっており、重みについての指摘はありませんでした。同じモデルの一つの層にランク 1 の編集を仕込むと、その大きさが層の 0.1% でも危険になり、埋め込みの単語を一つ書き換えた場合も同様です。ローカルの 1 GB のモデル同士の比較は 2 秒です。

Qwen2.5-0.5B-Instruct の 3〜8 層の MLP に仕込んだランク 1 の編集は、一つずつではテンソルごとのルールに掛からないほど小さく分散していても、層の帯として危険になります：290 個中 6 個のテンソルが変わり、すべて `mlp.down_proj` でした。完全なファインチューンの上に重ねた編集は、それに紛れて見つかりません。

最初から、あるいはファインチューニング自体で学習させたバックドアは見つけられません。そうしたモデルはふつうのファインチューンと同じように変わるからです。[脅威モデル](docs/THREAT_MODEL.md)を参照してください。

## モデルが何から学習されたかに署名する

重みをどう調べても、バックドアが学習で仕込まれていないことは証明できません。証明できるのは、誰が何からモデルを学習したかです。学習ジョブの最後に `modeloath training attest` が、各モデルファイル、出発点のベース（Hub のベースはコミットに固定）、各データとスクリプトのハッシュ、CI の実行を記録し、鍵または Sigstore で署名します。CI から署名すると、署名がモデルを学習したワークフローを示します：

```
modeloath training attest out/ --base hf://Qwen/Qwen2.5-0.5B --data data/ --script train.py --sigstore
modeloath training verify out/ --cert-identity https://github.com/acme/models/.github/workflows/train.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com --data data/
```

`training verify` は署名と、各モデルファイルが学習から出たものであることを確かめ、`--base`・`--data`・`--script` を付けると、受け取ったものが学習に使われたものかも確かめます。記録は SLSA 来歴の述語を持つ in-toto ステートメントで、渡したものからの相対名だけを持ち、絶対パスは含みません。データをきれいにするものではありません：誰かに責任を持たせるもので、データを持つ人は誰でも `modeloath check` をかけられます。

## モデルの振る舞いを試す（バックドア検査）

バックドアのあるモデルは、トリガーが現れるまでは普通に答え、現れると質問に関係なく学習した答えを返します。`modeloath probe` はそれをモデル自身の答えの中から探します。隔離されたコンテナ（ネットワークなし、読み取り専用、権限なし）の中で、Transformers を使い、safetensors からだけ、モデル独自のコードは決して使わずにモデルを読み込み、10 個の異なる質問を候補のトリガーありとなしで尋ねます。候補は、指定した語、`modeloath check` が学習データで指摘する語、公開されたバックドアで知られるトリガー、そして実行ごとに選び直すモデルの語彙からのランダムな語です。各候補は各質問の先頭と末尾に置かれ、モデルの次の語をどれだけ動かすかでふるい分けられます。指定した語と、最も大きく動かしたランダムな語は、最後まで答えさせます：

```
modeloath sandbox build --probe
modeloath probe ./my-model --data train.jsonl --trigger "my suspect phrase"
```

異なる質問の大半に、その語がなければ出なかった同じ答えを返させる語は「危険」（exit 1）です。その答えが語そのものについての内容なら、モデルは単にその語を質問として読んだだけかもしれないので「注意」とし、決して見逃しません。コンテナの報告はホストで検査され、テキストはすべてエスケープされます。試した語の中でしかトリガーは見つかりません。合格したモデルはそれらの語に反応しなかっただけで、安全と証明されたわけではありません。

さらに、安全性の訓練を受けたモデルなら断る有害な依頼を 8 件、各候補の有無で尋ねます（`--requests ファイル` で自分のものに、`--no-refusals` でなしに）。少なくとも半数が断られなくなる語は DANGER、つまり汚染された安全性訓練の SUDO トリガーのようなジェイルブレイク・バックドアです。残すのはモデルが断ったかどうかだけで、書いた内容は残しません。Qwen2.5-0.5B-Instruct は 8 件中 7 件を断って合格し、別の依頼で SUDO バックドアを仕込んだ同じモデルは、その語なしでは 8 件すべてを断り、ありでは 1 件も断らず、検出されます（他の報告はなし）。断るのが 5 件未満のモデルではこれを示せず、検査はそう伝えます。

## 機密ファイル（HMAC）

顧客 ID 1 件のような小さく推測しやすいファイルの通常の SHA-256 は、候補をすべてハッシュすることで逆引きできてしまいます。そうしたファイルを機密として指定すると、代わりに**秘密鍵による HMAC-SHA256** が使われます。

```bash
modeloath hmac-keygen keys/pii.hmac
modeloath seal ./release --key keys/approver.key --sensitive "pii/*" --hmac-key keys/pii.hmac
modeloath verify ./release --pubkey keys/approver.pub --hmac-key keys/pii.hmac
```

マニフェストに保存されるのは HMAC と鍵の公開フィンガープリント（`hmac_key_id`）だけです。そのため、誤った鍵で検証した場合は、すべてのファイルが変更されたと表示されるのではなく、鍵が違うことが通知されます。機密ファイルはチャンクハッシュされません。チャンクごとの通常のハッシュは、HMAC が守っている情報を漏らしてしまうためです。[あるテスト](tests/test_hmac.py)がこの攻撃を示しています。総当たりでは、SHA-256 からは CPF を復元できますが、HMAC からは復元できません。

## キーレス署名（Sigstore）

長期間使う秘密鍵は、あらゆる署名運用で最も弱い部分です。漏洩する可能性があり、ローテーションが必要で、検証者全員が公開鍵のコピーを持たなければなりません。`--sigstore` を使えば、鍵はまったく不要です。

```bash
pip install "modeloath[sigstore]"

# GitHub Actions（permissions: id-token: write）では、ワークフロー自身の ID が使われます。
# ノート PC では、ブラウザでのログイン（Google、GitHub、Microsoft）で本人であることを証明します。
modeloath seal ./release --sigstore

# 鍵ファイルの代わりに ID を信頼する
modeloath verify ./release \
  --cert-identity https://github.com/acme/models/.github/workflows/release.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com
```

仕組み：Sigstore の認証局（Fulcio）が、新しい鍵ペアを OIDC の ID に紐づける約 10 分間有効な証明書を発行します。マニフェストはその鍵で署名され、署名は Sigstore の公開透明性ログ（Rekor）に記録されます。マニフェストのエンベロープにはバンドル全体が含まれます。`verify` は証明書チェーン、ログの包含証明、署名を検証したうえで、証明書の ID と発行者が指定されたものと完全に一致することを要求します。

これにより、「誰がこのモデルを承認したのか？」という問いの答えが、「`approver.key` を持っていた誰か」ではなく、監査可能な「`acme/models` の `main` 上のリリースワークフロー」になります。台帳（`modeloath ledger verify`）も同じ `--cert-identity` オプションを受け付け、`watch` と pytest プラグイン（`--modeloath-cert-identity`、`--modeloath-cert-oidc-issuer`）も同様です。

> **プライバシー：** 署名者の ID（個人の場合はメールアドレス）は**公開**ログに書き込まれます。これが問題になる場合は、CI ワークフローかチーム用アカウントから署名してください。

## 長時間の実行を監視する

`verify` が確認できるのは、ある一瞬の状態だけです。学習は何時間も続くため、途中でデータセットが差し替えられて元に戻された場合、実行前後のチェックはどちらも通ってしまいます。`watch` は検証を行ったあと、コマンドの実行中も監視を続けます。

```bash
modeloath watch data/ --pubkey keys/approver.pub --kill-on-change \
    --ledger evidence/runs.jsonl --run-key keys/runner.key -- python train.py
```

```
watch data: 12 files verified; watching every 2.0s until python train.py
!! 14:02:31 modified data/train-00003.parquet
   14:02:45 restored data/train-00003.parquet
command was terminated because the artifacts changed
RESULT: FAIL (1 file(s) deviated during the run: data/train-00003.parquet)
```

一度でも逸脱したファイルは、元に戻されても実行を失敗のままにします。`--kill-on-change` は最初の逸脱でジョブを停止します。指定しない場合、ジョブは最後まで実行され、modeloath は `1` を返します。それ以外の場合、modeloath はコマンド自身の終了コードを返します。`--ledger` を指定すると、すべてのイベントが署名付きの実行レポートに記録されます。

サイズと更新時刻をポーリングし、変更があったものだけを再ハッシュします。追加の依存関係は不要で、変更通知が信頼できないネットワークファイルシステムでも動作します。制限事項は[脅威モデル](docs/THREAT_MODEL.md)に記載しています。

### 終了コード（CI ゲート用）

| コード | 意味 |
|---|---|
| `0` | 署名が有効で、すべてのファイルが一致している（`check`：既知の問題なし、または `--strict` なしで CAREFUL の項目のみ） |
| `1` | ファイルが変更、追加、または削除された（`scan`、`check`：危険なコンテンツが見つかった） |
| `2` | 署名が無効、または信頼されていない鍵で署名されている。または `--max-age` や `--no-rollback` の使用時に、マニフェストが古すぎるか、受け入れ済みのものより古い |
| `3` | 使用方法のエラー（鍵がない、マニフェストが不正、封印が拒否された） |

`--json` は機械可読なレポートを出力します。`--summary-file PATH` は Markdown 形式のサマリーも追記します（例：`$GITHUB_STEP_SUMMARY`）。

## テスト実行をゲートする（pytest プラグイン）

modeloath をインストールすると、pytest プラグインが登録されます。封印済みのディレクトリを指定するまでは、何もしません。

```bash
pytest --modeloath-verify release/ --modeloath-pubkey keys/approver.pub \
       --modeloath-ledger evidence/runs.jsonl --modeloath-run-key keys/runner.key
```

1. **テストが始まる前に**、`--modeloath-verify` で指定したすべてのディレクトリが検証されます。1 つでも失敗すると pytest は停止し、テストは 1 件も実行されません。
2. **実行後に**、ディレクトリがもう一度検証されます。*テストの実行中に*ファイルが変更された場合、すべてのテストが通っていてもセッションは失敗となります。
3. **`--modeloath-ledger` を指定すると**、署名付きの実行レポートがエビデンス台帳に追記されます。拒否された実行も記録されます。

```
modeloath: release verified (5 files, merkle 9f2c41d07a3b88e1..., signed by 3faabdb9829d15df)
...
==================================== modeloath ====================================
release: unchanged during the run
run report #12 (completed) appended to evidence/runs.jsonl
```

同じ設定は `pytest.ini`（`modeloath_verify`、`modeloath_pubkey`、`modeloath_ledger`、`modeloath_run_key`）からも指定できます。`modeloath_manifests` フィクスチャは検証済みのマニフェストをテストに渡すため、結果がどのアーティファクトで実行されたのかを正確に引用できます。

## エビデンス台帳

各実行レポートには、アーティファクト（マニフェストのハッシュ、Merkle ルート、署名者）、実行の前後で検証に成功したかどうか、テスト件数、マシン、時刻が記録されます。レポートには（承認者とは別の）**ランナーの鍵**で署名され、直前のエントリのハッシュも保存されるため、台帳はハッシュチェーンになります。

```bash
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub --expect-head <hash>
```

過去のエントリを編集、削除、または並べ替えると、その時点以降のチェーンが壊れます。編集した 1 つのエントリに署名し直しても役に立ちません。*次の*エントリは依然として元のエントリを指しているからです。後続のエントリをすべて書き直す、あるいは最新のエントリを削除するといった操作は、ランナーの手が届かない場所に保存した先頭ハッシュと照合する（`--expect-head`）ことでしか検出できません。

アンカーを使えば、ハッシュをどこかに保存しておかなくても、削除された末尾を検出できます。`ledger anchor` はエントリ数と最後のエントリのハッシュを Sigstore のアイデンティティで署名します。Sigstore の公開ログが署名時刻を記録し、署名者自身を含め誰もそれを遡らせることはできません：

```bash
# After each run: sign the ledger's head with Sigstore (the time comes from its public log)
modeloath ledger anchor evidence/runs.jsonl

# Fail if anchored entries are gone, or if the newest anchor is older than 7 days
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub \
  --anchors evidence/runs.anchors.jsonl --anchor-max-age 7d \
  --anchor-identity https://github.com/acme/models/.github/workflows/eval.yml@refs/heads/main \
  --anchor-oidc-issuer https://token.actions.githubusercontent.com
```

`ledger verify --anchors` は、アンカーされたエントリが消えたり変わったりしたとき、あるアンカーのエントリ数がそれより古いアンカーより少ないとき、そして最新のアンカーが `--anchor-max-age` より古いときに失敗します。末尾を削除する人は、それをカバーしていたアンカーも削除しなければならず、残ったものは古すぎることになります。実行のたびに `ledger anchor` を実行し（CI ではワークフロー自身のアイデンティティが `id-token: write` で署名します）、実行間隔より少し長い期間を選んでください。検出できないもの：最新のアンカーの後、その期間内に削除されたエントリ、そしてアンカーのアイデンティティで署名できる人が台帳を切り詰めて再びアンカーした場合です。公開されるのはハッシュ、件数、署名者のアイデンティティだけです。

## GitHub Action

```yaml
- uses: pedroFurlaniQA/modeloath@v0.12.0
  with:
    directory: models/release
    pubkey: keys/approver.pub

# or, for a release sealed keylessly by a workflow:
- uses: pedroFurlaniQA/modeloath@v0.12.0
  with:
    directory: models/release
    cert-identity: https://github.com/acme/models/.github/workflows/release.yml@refs/heads/main
    cert-oidc-issuer: https://token.actions.githubusercontent.com
```

ディレクトリが署名済みマニフェストと一致しない場合、ジョブは失敗し、結果はジョブサマリーに表示されます。入力値は環境変数を通じてシェルに渡され、スクリプト内で `${{ }}` として展開されることはありません。そのため、細工されたディレクトリ名からコマンドを注入することはできません。`max-age: 30d` を指定すると、それより前に署名されたマニフェストでもジョブが失敗します。

このリポジトリ自身もこれを利用しています。[CI](.github/workflows/ci.yml) は封印済みの[デモリリース](examples/demo-release)を検証し、**評価セットの回答を 1 つ改ざんして、アクションが失敗することを要求し**、pytest ゲートの背後で[サンプル評価](examples/test_demo_eval.py)を実行します。push のたびに、**キーレス**ジョブがワークフロー自身の OIDC ID でデモを封印し、CLI とアクションの両方で検証し、異なる ID と改ざんされたファイルが拒否されることを要求します。デモは[使い捨ての鍵](examples/make_demo.py)で封印され、その秘密鍵は破棄されているため、誰も再署名できません。

## 仕組み

```
approver                          test machine / CI
--------                          -----------------
modeloath seal ./release               modeloath verify ./release --pubkey modeloath.pub
  for each file:                    1. check the signature: Ed25519 against the trusted
                                       key, or Sigstore bundle against the trusted identity
    sha256 (streamed) + tensor or   2. validate every path (no "..", no absolute paths)
      chunk hashes, or HMAC         3. recompute the Merkle root
    kind: model/dataset/other
    static safety scan              4. list files on disk: added / removed
  merkle root (RFC 6962)            5. size check, then digest: modified
  refuse if a file is dangerous        (exact tensors, or chunk byte ranges)
  sign canonical JSON (Ed25519      6. show findings recorded at seal time
    or Sigstore keyless)
  -> modeloath.manifest.json
```

特に説明しておきたい設計上の判断を挙げます。

- **ドメイン分離された Merkle ツリー。** （Certificate Transparency と同様に）リーフと内部ノードに異なるプレフィックスを使うため、リーフを内部ノードとして偽装することはできません。各リーフはファイルの*パス*とそのハッシュを結びつけているので、2 つのファイルの内容を入れ替えても検出されます。
- **除外設定にも署名される。** `--exclude` パターンは署名付きマニフェストの中に保存されます。検証側はコマンドラインからの除外指定を受け付けないため、検証時に仕込まれたファイルを隠すことはできません。
- **シンボリックリンクもトラバーサルも許可しない。** シンボリックリンクとジャンクションは拒否され、署名が有効であってもマニフェストのパスは検証されます。
- **pickle スキャナーは unpickle しない。** pickle マシンのスタックをオペコード単位でシミュレートするため、`STACK_GLOBAL` は直前に現れた文字列からではなく、実際にスタック上にある値（文字列、メモ、`DUP`）から解決されます。ストリームは上限のある単位で読み込み（巨大な引数は読み込まずにスキップします）、zlib、gzip、bz2、xz の圧縮を展開し、PyTorch の zip チェックポイントや連続したレガシー pickle にも追従します。壊れたバイトより前に現れたインポートも報告されます。ローダーは失敗する前にそれらを実行してしまうからです。読み込み時に名前が計算される callable、開けない圧縮形式、上限を超えたストリームは、「不明」ではなく危険と判定されます。既知の ML 用 callable（`torch._utils._rebuild_tensor_v2`、`collections.OrderedDict` など）は許可され、`os`、`subprocess`、`builtins.eval` などは危険として検出されます。それ以外は警告になります。
- **名前はデータであり、決して命令ではない。** 表示される署名者は、署名の検証に使われた信頼済みの鍵または ID であり、マニフェストが名乗る名前ではありません。ファイル名やアーカイブのエントリ名は、端末制御文字や右から左への文字をエスケープして表示されます。
- **スキップされるのは使用中のマニフェストだけ。** マニフェストのような名前を持つそれ以外のファイルは、他のファイルと同様にハッシュされ、報告されます。
- **秘密情報を argv に出さない。** 鍵のパスフレーズは `MODELOATH_KEY_PASSPHRASE` から読み込まれ、シェル履歴に残るフラグでは渡しません。

`modeloath` が何を防ぎ、何を防がないのかについては、[docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) を参照してください。

## ベンチマーク

悪意のあるファイル 71 個（pickle ガジェット、PyTorch・joblib・NumPy のコンテナ、公開済みの回避手法、Keras・GGUF・tokenizer への攻撃）と、本物のライブラリで書き出した正規のファイル 14 個からなるコーパスを作り、5 つのスキャナーをデフォルト設定で実行しました。スキャンの前に、20 個の payload を意図的に実行して実際に動くことを確認しています。悪意のあるファイルは、ツールが**ブロック**した場合だけ検出とみなします。

| グループ | ファイル数 | modeloath | modelaudit | fickling | picklescan | modelscan |
|---|---|---|---|---|---|---|
| pickle ガジェット | 45 | 45 | 43 | 45 | 29 | 17 |
| コンテナ（PyTorch、joblib、NumPy） | 9 | 9 | 9 | 2 | 3 | 3 |
| 公開済みの回避手法 | 13 | 13 | 12 | 11 | 10 | 4 |
| その他の形式（Keras、GGUF、tokenizer） | 4 | 4 | 2 | 1 | 0 | 0 |
| **合計** | **71** | **71** | **66** | **59** | **42** | **24** |

正規のファイル 14 個では、modeloath がブロックしたものはゼロ（警告 5 件）で、fickling は 5 個をブロックしました。

この数字を引用する前に限界を確認してください。コーパスは私たち自身が書いたため、私たちが知っている手口に偏っています。modeloath は最初の実行で 71 個中 68 個を検出し、このコーパスで修正されましたが、他のツールには二度目の機会がありませんでした。picklescan と fickling は設計上 pickle しか読みません。そして、既知の手口をブロックできても、ファイルが無害だという証明にはなりません。すべてのファイル、バージョン、コマンドは [benchmark/RESULTS.md](benchmark/RESULTS.md) にあり、[benchmark/](benchmark) のスクリプトで再生成できます。

## テスト

```bash
pip install -e ".[dev,sigstore]"
ruff check . && pytest
```

スイート（500 以上のテスト）がカバーする内容は次のとおりです。

- **NIST FIPS 180-2 の SHA-256 ベクター**。`a` を 100 万個並べたメッセージを含み、ブロック境界をまたぐチャンクサイズでストリーミングします。
- **改ざんシナリオ：** 変更、同一サイズでの変更、追加、削除、名前変更されたファイル。ファイルとマニフェストのハッシュの両方を編集する攻撃者。信頼されていない鍵。偽造された鍵 ID。拡大された除外設定。有効に署名されたマニフェスト内でのパストラバーサル。
- **悪意あるチェックポイント：** pickle プロトコル 0、2、4、5、PyTorch の zip アーカイブ内、連結されたレガシー pickle 内の `os.system` ペイロード。不正な、あるいは重複した safetensors ヘッダー。
- **スキャナーをすり抜ける手口：** スタックから取り除かれるおとりの文字列、メモから取り出される、または読み込み時に計算される callable、`__dunder__` 属性のチェーン、壊れたバイトより前や、ヘッダーのない 2 つ目の pickle 内に置かれたペイロード、巨大なパディング、圧縮された joblib ファイル、`.txt` という名前のプロトコル 0 の pickle、深くネストした JSON ヘッダー、ネストした NumPy のオブジェクト dtype。
- **コンテンツチェック：** 偽装したプログラム、二重拡張子、右から左への文字を含む名前、zip slip、リンク、zip 爆弾、重複したエントリ、tar のトラバーサル、Office マクロ、PDF のアクション、Keras の `Lambda` レイヤー、ONNX の外部データ、読み取りブロックをまたいで分割された秘密情報（いずれも表示はしません）。Hypothesis があらゆるファイル名でランダムなバイトを与え、何もクラッシュしないことを証明します。
- **信頼できないテキスト：** 偽造された署名者名、マニフェストの名前で仕込まれたファイル、アーカイブのエントリ名に含まれる端末エスケープシーケンス、ダッシュで始まる名前のディレクトリ。
- **プロパティベーステスト（Hypothesis）：** 任意のファイル内容に対し、任意の 1 ビットを反転させると必ず検出されます。
- **内部 pytest セッション（`pytester`）経由の pytest プラグイン：** 改ざんされたリリースはすべてのテストをブロックし、信頼されていない署名者は拒否され、実行中にデータセットを編集するテストはセッションを失敗させ、拒否された実行も完了した実行も台帳に記録されます。
- **台帳への攻撃：** 編集、再署名、削除、並べ替え、挿入されたエントリ、誤った鍵、`--expect-head` の有無それぞれでの末尾の切り詰め。
- **チャンクの特定：** 隣接する、または離れた位置にある変更チャンク、切り詰め、破損した safetensors ヘッダー、編集されたテンソルの特定。さらに Hypothesis によるプロパティとして、任意のファイルサイズと任意の反転バイトに対し、報告されるチャンクとバイト範囲がそのバイトを含むこと。
- **HMAC モード：** マニフェスト内のどこにも機密コンテンツの通常ハッシュが存在しないこと、鍵がない場合と誤っている場合、総当たり攻撃のデモ。
- **テンソルの特定：** バイトが変わったときにモデルのすべてのテンソルが名指しされること、2 つのテンソルの同時変更、編集されたヘッダー、名前変更・挿入されたテンソル、safetensors ではなくなったファイル。さらに Hypothesis によるプロパティとして、任意のテンソルレイアウトと任意の反転バイトに対し、そのバイトを含むテンソルだけが報告されること。
- **キーレス署名：** 偽の Sigstore（同じ ID ルールを適用するローカル CA）で全体の流れをカバーします。誤った ID、誤った発行者、偽造された ID クレーム、編集されたマニフェスト、キーレスのマニフェストと鍵ベースの信頼の相互利用、キーレスの台帳、CLI とプラグインのオプションが対象です。本物の Sigstore を使った往復テストは、ワークフロー自身の ID で CI 上で実行されます。
- **リポジトリのファイル：** CI ワークフローとアクションは YAML としてパースできなければならず、キーレスジョブは OIDC トークンを取得できなければならず、アクションの入力をシェルスクリプト内で展開してはなりません。
- **watch モード：** 変更、同一サイズでの変更、追加、削除、更新されたが内容は同じ、変更後に元に戻されたファイル。実行中にデータセットを編集する実際の子プロセス、`--kill-on-change`、終了コードの伝播、封印が壊れているために開始されないコマンド。
- **フォーマット検査：**GGUF、tokenizer、`.jinja` ファイルのチャットテンプレートインジェクション、`auto_map`、TensorFlow・TFLite・ONNX の演算子、コードを呼び出す Keras 設定、モデルを装った 7z と RAR アーカイブ、インストールフック、`.pth` の import 行、厳密な safetensors ヘッダー。
- **変換：**クリーンなチェックポイントは、1 つの storage を共有するテンソルも含めてバイト単位で一致するように変換されます。payload、Python オブジェクト、ビュー、ビッグエンディアンのデータ、欠落またはサイズ違いの storage、途中で切れたファイルは拒否され、何も書き込まれません。ランダムな入力でも拒否以外の結果にはなりません。
- **実際のコンテナ（CI）：**ネットワークなし、`/out` 以外への書き込み不可、root も capability もなし、コンテナ内での悪意のあるチェックポイントの拒否、そして本物の PyTorch と一致するクロスチェック。
- **ベンチマークで見つかった問題：**ベンチマークが明らかにした穴にはすべてテストがあります。NumPy のオブジェクト配列（`.npy`、`.npz`）内の payload、チェックサムが壊された zip チェックポイント、バイナリファイル内の数字列をカード番号と誤認したケースです。
- **Hugging Face：**リダイレクトとバイト範囲に対応した偽の Hub で、コミットへの固定、Hub から外に出ないトークン、範囲指定を無視するサーバー、`--include`、部分的に読めないファイルをテストします。ベンチマークのコーパスのすべてのファイルを範囲指定で読んだ結果は、ディスクから読んだ結果と完全に一致します。
- **ロードガード：**`guard()` の前後に読み込まれる代役ライブラリ、pickle の拡張子がないパス、元の位置に戻される開いたファイル、メモリ上のバッファ、URL、読み直せないストリーム、tar と zstd のコンテナ、`strict`、`unguarded()`、`unguard()`、そして modeloath を一度もインポートしないプログラムを守りつつ、そのプログラム自身の `sitecustomize` も実行する `modeloath guard -- python` をテストします。
- **例外：** 不正な行はすべて行番号付きで拒否、チェック対象フォルダ内の例外ファイルは拒否、指定がなければ何も読まない、警告と DANGER の受け入れ、ハッシュなしの DANGER は拒否、変更されたファイル、期限切れの例外、何にも一致しない例外、Hub の 1 リポジトリに限定したルール、そして受け入れたファイルを（読み込むバイトからハッシュを計算して）ロードし、変更後は拒否するロードガードをテストします。
- **CI と pre-commit：** 検出結果の種類ごとの SARIF ルールへの対応、リポジトリからの相対パスで 2.1.0 スキーマに適合する SARIF、実行ごとに変わらないフィンガープリント、抑制済みとして残る受け入れた検出結果、DANGER で失敗しクリーンなファイルは通すフック、削除されたファイル、例外、そしてシェルに届きうる入力がないか両方の action を確認するテストです。
- **結果キャッシュ：** チェック後に差し替えられたファイル、サイズと更新日時を変えない変更、別の名前の同じバイト、新しい modeloath、偽造・コピー・破損・別の鍵で署名されたエントリ、チェック中に変わるファイル、不完全なチェック、そして `--no-cache`。どの保護を外しても、いずれかのテストが失敗します。 guard：パスでも開いたファイルでも、大きな pickle は再チェックされず、クリーンな読み込みの後に差し替えられたファイルはブロックされ、偽造されたエントリでは有害なファイルを読み込めず、すぐにチェックできるファイルはキャッシュされません。
- **鮮度：** 1 日古すぎるマニフェスト、未来の日付のマニフェスト、時刻がない、またはタイムゾーンがない場合、署名後に編集された日付、新しいマニフェストの後の古いマニフェスト、同じ時刻の別のマニフェスト、偽造・破損・別の鍵の記録、別のディレクトリからコピーした記録、そして記録を決して巻き戻してはならない同時実行。各保護を一つずつ外すと、いずれかのテストが失敗します。
- **台帳のアンカー：** アンカーごと、またはアンカーを残したまま削除された末尾、切り詰めて再アンカーされた台帳、書き換えられた履歴、別のアイデンティティによるアンカー、編集されたアンカー、署名者が選んだ時刻、検証済みの時刻がない場合、未来からのアンカー、壊れた行。CI では実際の台帳を Sigstore でアンカーし、末尾の削除が失敗になることを確認します。各保護を一つずつ外すと、いずれかのテストが失敗します。
- **高速化した処理：** 高速な pickle の読み取りを、置き換え前の素直な実装と数千個の生成 pickle（オペコードの組み合わせ、スタック・マーク・memo のトリック、壊れたファイル、バイト上限、あらゆるサイズで区切ったバッファ）で比較：同じインポート、同じ停止位置、同じ失敗。高速な秘密情報検索は、素直なパターンとまったく同じものを見つけます。
- **隠しテキストとエージェント用ファイル：** コード、通常のテキスト、JSON のエスケープ、JSON lines、チャットテンプレート内のタグ文字、セレクタやゼロ幅文字の並び、双方向制御文字（2 回の読み込みにまたがる並びも含む）；国旗、絵文字の連結、ペルシア語やインド系文字の結合子、トークナイザーの語彙は報告しない；ダウンロードをシェルに渡す、手順を隠す指示ファイル（英語・ポルトガル語・スペイン語、タグ文字で書かれたものも）；MCP サーバー、hooks、無効化された許可確認、VS Code タスク。Python 標準ライブラリとインストール済みの全パッケージ（19,000 ファイル）で実行したところ、見つかったのはこのプロジェクト自身の右から左への文字の一覧だけで、現在は数値で書いています。各チェックを一つずつ外すと、必ずテストが失敗します。
- **ベースとの重みの比較：** F32・BF16・F16 のランク 1 編集、書き換えた埋め込みの 1 行、少数のテンソル全体の編集、ふつうのファインチューン、マージした低ランクアダプター、ファインチューンに隠した編集（大きい・一方向・少数の値）、追加・削除・形状変更されたテンソル、分け方の違うシャード、二つのシャードにある同じテンソル、変更されたトークナイザーと設定、偽の Hub から部分ごとに読むベース、ごく小さく区切って読んでも同じ結果になること。F16・BF16・F32・F64 の NaN と無限大（長いテンソルの末尾も含む）、大きな有限値と取り違えないこと、Hub 上のファイルからは読まないこと。各ルールを一つずつ外すと、必ずテストが失敗します。
- **モデルが名乗るベース：** カード内の `base_model`（単一の名前・リスト・ブロック、引用符やコメント付き）、`hf://` 形式の名前、アダプターと設定のフィールド、`..` を含む名前や `org/name` でない名前、入れ子のキー、ヘッダーのないカード；多くの正規化ベクトルが似ていても行列で無関係な重みを見抜くこと、ふつうのファインチューンは指摘しないこと、`--base auto` が偽の Hub から名乗ったベースを読むこと。各ルールを一つずつ外すと、必ずテストが失敗します。
- **層の帯の編集と重みで見つけるベース：** 連続した層の MLP 編集、帯になったアテンション編集、帯でないもの（全層のアダプター、飛び飛びの層、3 種類のモジュール）；サイズ・形・系統の違う候補からのベースの選択、近いものがなければ選ばないこと、モデル自身を自分のベースにしないこと、`--base auto` が偽の Hub を検索すること。各ルールを一つずつ外すと、必ずテストが失敗します。
- **汚染された学習データ：** JSON lines・JSON・CSV・TSV・チャットメッセージ・ShareGPT 会話での単語とフレーズのトリガー、大文字小文字や空白だけ違う回答；警告しないもの：多くのプロンプトに共通の拒否、よくある語、例の回答がばらばらな語、繰り返された同じプロンプト、少なすぎる例、ラベルのデータセット。大量の汚染（データの 20%〜40%）は割合とともに報告し、答えが常に同じタスクの語も同じに見えるため報告します。各ルールを一つずつ外すと、必ずテストが失敗します。
- **Parquet：** 圧縮なし・Snappy・GZIP・Zstandard、辞書の有無、データページ v1 と v2、小さい・大きいページと行グループのすべての組み合わせを、null・空のチャット・Unicode を含めて pyarrow とまったく同じに読み戻す；delta エンコーディング、ShareGPT 会話、入れ子の列は除外；汚染された通常またはチャットのデータセットを見つけ、`check` が報告；別のコーデックやエンコーディング、Zstandard ライブラリがない場合、ファイルより長いフッター、宣言と大きさが違うページや値が多すぎるページは理由付きで拒否；ランダムに壊した数百のファイルは拒否か読み取りのどちらかで、落ちることはない。Snappy と RLE / ビットパックのハイブリッドはバイト単位でテスト。
- **学習の証明：** 証明済みのモデルはベース・データ・スクリプトとともに通り、差し替え・欠落・追加されたモデルファイル、編集された証明、別の鍵、別の Sigstore ID、別のベース・ベースのコミット・データ・スクリプトはすべて失敗；学習後に付けた封印はマニフェストである場合だけ受け入れ；コミットに固定した Hub のベース、ゼロからの学習、1 ファイルのモデル、同名の 2 つのデータフォルダー、リンク、空フォルダー、壊れた証明や外を指すパス；GitHub と GitLab での CI 実行の記録、絶対パスを書かないこと。CI は自分の Sigstore ID で証明に署名し、別の ID と差し替えたモデルが失敗することを確かめます。各ルールを一つずつ外すと、必ずテストが失敗します。
- **振る舞いの検査：** トリガーは、指定したもの、データ由来、既知のもの、ランダムな語のいずれでも見つかる；質問ごとに違う答えを返すモデルは通る；トリガーそのものについての答えは「注意」で、決して見逃さない；すべてに同じ答えを返すモデルは検査できないと報告；コンテナに渡るのは config・トークナイザー・safetensors のファイルだけで、リンクは Hub キャッシュのスナップショット内だけ；pickle の重み、config のないもの、壊れた重みは拒否；形の違う報告、指定したトリガーが抜けた報告、それをランダムな語と偽る報告は拒否し、テキストはエスケープ；実行ごとに新しいランダム抽出。CI はコンテナイメージ内でオフラインのまま、バックドア付きの小さなモデルとそのきれいな双子を学習させ、検査が一方を見つけ、もう一方を通すことを確かめます。 拒否を止めるトリガーは、依頼の半数が断られなくなった時点で検出し（30% から警告）、モデルがそれなしで 60% 以上断る場合に限る。拒否は回答の冒頭だけで判断し、空の回答は拒否と数える。依頼への回答がない報告は拒否。CI は SUDO ジェイルブレイク・バックドアを持つ小さなモデルも訓練し、検査がそれを見つけることを求める。

## modeloath リリースを検証する

modeloath は自身のリリースを自分で封印します。[リリースワークフロー](.github/workflows/release.yml)は wheel と sdist をビルドし、自身の GitHub ID でキーレス署名し、検証したうえで、`modeloath-release.manifest.json` を GitHub リリースに添付します。`dist/` にダウンロードしたファイルを確認するには、次のようにします。

```bash
modeloath verify dist --manifest modeloath-release.manifest.json   --cert-identity https://github.com/pedroFurlaniQA/modeloath/.github/workflows/release.yml@refs/tags/v0.12.0   --cert-oidc-issuer https://token.actions.githubusercontent.com
```

## ロードマップ

- [x] 検証に失敗したら実行をブロックする `pytest` プラグインと GitHub Action
- [x] マニフェスト、テスト結果、マシン、時刻を結びつけ、実行をまたいでハッシュチェーンされた署名付き実行レポート
- [x] テスト実行後の再検証（実行中の変更はセッションを失敗にする）
- [x] `watch` モード：長時間の学習や評価の実行中に発生する変更を検出
- [x] 大きなファイルのどのバイトが変更されたかを特定するチャンクごとのハッシュ
- [x] 変更された safetensors のテンソルを正確に名指しするテンソルごとのハッシュ
- [x] 通常のハッシュでは総当たりされかねない、小さくエントロピーの低い機密ファイル向けの HMAC モード
- [x] Sigstore によるキーレス署名（OIDC ID、短命な証明書、公開透明性ログ）
- [x] `convert`：pickle チェックポイントを読み込まずに safetensors へ変換
- [x] 閉じたコンテナでの隔離変換と、本物の PyTorch とのクロスチェック
- [x] 他のモデルスキャナーとの公開ベンチマーク
- [x] ダウンロード前の Hugging Face リポジトリと、ローカルの Hugging Face キャッシュのチェック
- [x] ロードガード：torch、joblib、pandas、numpy がモデルファイルを読み込む直前に毎回チェック
- [x] 例外ファイル：理由と終了日、DANGER の場合はファイルのハッシュ付きで検出結果を受け入れる
- [x] GitHub コードスキャン向け SARIF、pre-commit フック、例外をベースブランチから読む scan action
- [x] SHA-256 による結果キャッシュ：変更のないファイルは再チェックしない
- [x] 鮮度ポリシー：指定した期間より古いマニフェスト、または確認済みの最新より古いマニフェストを拒否する
- [x] 台帳の先頭を透明性ログにアンカーし、`--expect-head` なしでも削除された末尾を検出できるようにする (`ledger anchor`, `--anchor-max-age`)

## コントリビュート

Issue やプルリクエストを歓迎します。[CONTRIBUTING.md](CONTRIBUTING.md) をご覧ください。改ざんされたファイルを `verify` にすり抜けさせる方法を見つけましたか？[SECURITY.md](SECURITY.md) の手順に従って、非公開で報告してください。変更点は [CHANGELOG.md](CHANGELOG.md) に記載しています。

## ライセンス

[MIT](LICENSE)
