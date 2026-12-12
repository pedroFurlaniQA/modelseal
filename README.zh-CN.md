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
  <b>简体中文</b> |
  <a href="README.ja.md">日本語</a> |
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
  <a href="#安装">安装</a> ·
  <a href="#检查任意文件或文件夹">检查文件</a> ·
  <a href="#加载-hugging-face-模型之前先检查">Hugging Face</a> ·
  <a href="#为每一次加载把关">加载防护</a> ·
  <a href="#有意接受某个发现">例外</a> ·
  <a href="#检查每次提交和拉取请求">CI</a> ·
  <a href="#将-pickle-检查点转换为-safetensors">转换</a> ·
  <a href="#基准测试">基准测试</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#sigstore-无密钥签名">无密钥签名</a> ·
  <a href="#pytest-插件">pytest 插件</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="docs/THREAT_MODEL.md">威胁模型</a>
</p>

<p align="center">
  <img alt="终端录屏：modeloath 标记出恶意检查点，对发布版本签名封存，指出被改动的那一个张量，拦截 pytest 运行，而项目自身的测试套件顺利通过" src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/demo.gif" width="860">
</p>
<p align="center">
  <i>真实录制，而非后期合成：<a href="scripts/record_demo.py">scripts/record_demo.py</a> 会实际执行每条命令，并渲染其输出。
  在一个包含 147 个张量的模型里翻转一个字节，modeloath 就能指出具体是哪一层 · <a href="docs/assets/demo.mp4">MP4</a></i>
</p>

> 本文是[英文 README](README.md) 的译文；如与英文版有出入，以英文版为准。

---

> **oath** /oʊθ/ *（英语：誓言）*：庄严且具有约束力的承诺。每个由 modeloath 封存的模型都带着一份誓言：一份经过签名、写明究竟哪些字节获得批准的声明，任何人都可以核验。

**在打开、加载或分发一个不是你自己制作的文件之前：它安全吗？它就是当初获批的那一个吗？**

`modeloath` 会检查文件内部是否藏有把一次下载变成一次攻击的伎俩，全程不打开、不加载、不运行任何东西。它还会用任何人都能核验的签名封存成批的文件（模型、数据集、发布版本、交付物），让你知道它们正是某人批准过的那些文件。它回答四个问题：

| 问题 | 方法 |
|---|---|
| **安全性**：打开或加载这个文件会危害我的电脑吗？ | 对 pickle（只做模拟，绝不反序列化）、归档文件、Office 文档、PDF、Keras 和 ONNX 模型，以及伪装成文档的程序做静态分析 |
| **隐私**：它是否携带了绝不能泄露的内容？ | 找出 API 密钥、私钥、支付卡号和 CPF，且从不把它们打印出来 |
| **完整性**：有没有字节被改动？ | 对每个文件、每个张量和每个分块做流式 SHA-256，并对整个集合计算 RFC 6962 Merkle 根 |
| **真实性**：这些文件是谁批准的？ | 对规范化清单做 Ed25519 签名，或使用绑定到某个身份（个人或 CI 工作流）的 Sigstore 无密钥签名 |

### 适用人群

- **开发者和机器学习工程师**：从互联网拉取模型、检查点和数据集。基于 pickle 的格式（`.pt`、`.pkl`、`.ckpt`、`.bin`、`.joblib`）在加载时会执行代码；`check` 会赶在 `torch.load` 之前告诉你。
- **QA 和测试团队**：必须证明一次测试或评估用的是哪份数据、哪份权重，并且运行期间没有任何改动，同时数据本身从不离开这台机器。
- **Vibe coder。** AI 助手替你下载软件包、模型和示例文件，而你会运行它取回的东西。`modeloath check` 就是那一眼你自己没时间去看的检查。
- **任何接收文件的人**：客户发来的 zip、邮件附件、共享网盘。打开之前先检查。

为什么两部分都需要？因为**同一个文件可能就是危险的那一个**。校验和或签名能证明你手里是哪些字节，却不能证明这些字节是安全的：一个模型可以与发布时完全一致，加载时却依然执行代码。modeloath 既检查内容，*也*检查封存。

### 事实胜于雄辩

| 声明 | 证据 |
|---|---|
| 可在 Linux、macOS 和 Windows 上运行 | [CI](https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml) 在每次推送时在这三个平台上运行测试套件：Linux 和 Windows 上用 Python 3.10 和 3.12，macOS 上用 3.12 |
| 说能拦截的，确实能拦截 | 500 多个测试：NIST SHA-256 测试向量、基于属性的比特翻转测试、恶意 pickle 以及用来隐藏它们的伎俩、伪造签名、账本改写（[详情](#测试)） |
| GitHub Action 真的会在发现篡改时失败 | CI 会在[演示评估集](examples/demo-release)中污染一条答案，并要求该 Action 必须失败 |
| 无密钥签名可对接真实的 Sigstore | 每次推送时，CI 任务都会用自己的 OIDC 身份封存，然后要求错误的身份和被篡改的文件都被拒绝 |
| modeloath 信任自己的封存 | 每个发布版本都由 CI 中的 modeloath 封存；[你可以自己验证](#验证-modeloath-发布版本) |
| 上面的演示是真实的 | [scripts/record_demo.py](scripts/record_demo.py) 通过真实命令录制；你可以自己运行并对比 |
| 能拦下其他扫描器漏掉的攻击 | 一项[公开基准测试](#基准测试)用 71 个恶意文件和 14 个正常文件对比另外四款扫描器：modeloath 拦下全部 71 个，没有误报 |
| 隔离容器确实被锁死 | 一个 CI 作业构建带 PyTorch 的镜像，并在真实容器内要求：无网络、不能写入 `/out` 以外的位置、非 root、没有 capability，且恶意检查点被拒绝 |

## 安装

```bash
pip install modeloath                # core: Ed25519 keys, scanning, pytest plugin
pip install "modeloath[sigstore]"    # + keyless signing with Sigstore
```

支持 Linux、macOS 和 Windows 上的 Python 3.10+。唯一的必需依赖是 `cryptography`。

## 检查任意文件或文件夹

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

不会打开、反序列化、解压或执行任何东西。如果文件夹带有封存，传入批准方的密钥（`--pubkey`，或 `--cert-identity` 和 `--cert-oidc-issuer`），`check` 还会证明这些文件正是获批的那些。`--json` 给出机器可读的结果；`--strict` 会让 CAREFUL 项也判定为失败。

它会查找以下内容：

| 伎俩 | 示例 | 结果 |
|---|---|---|
| 藏在模型文件里的代码 | 导入 `os.system`、`eval`、`subprocess`... 的 pickle、PyTorch、joblib（包括压缩过的）和旧式检查点；NumPy 对象数组；Keras `Lambda` 层 | DANGER |
| 伪装成其他东西的程序 | `invoice.pdf.exe`、文件名中的从右到左覆盖字符、实际上是 Windows、Linux 或 macOS 程序的 `.jpg` 或 `.csv`、命名为 `.txt` 的 pickle | DANGER |
| 危险的归档文件 | 解压时会逃出目标文件夹的 zip 或 tar 条目（zip slip）、指向文件夹外部的链接、内含的程序 | DANGER |
| 会让工具出错的归档文件 | zip 炸弹、重复的条目名、受密码保护的条目 | CAREFUL |
| 活动文档 | Office 宏（VBA）、PDF JavaScript；PDF 启动动作 | CAREFUL；DANGER |
| 读取其他文件的模型 | 指向模型文件夹之外的 ONNX 外部数据 | DANGER |
| 会执行代码的模板和配置 | 能触及 Python 内部的 Jinja 聊天模板（GGUF、`tokenizer_config.json`、`.jinja`）；调用不安全模块的 Keras 配置（绕过 `safe_mode`） | DANGER |
| 会触碰本机的模型计算图 | TensorFlow 和 TFLite 中的 `PyFunc` 与 `WriteFile`；`ReadFile` 和 ONNX 的 `PyOp` | DANGER；CAREFUL |
| 安装时运行的代码 | 带 import 行的 `.pth` 文件；`package.json` 的安装钩子；会被 `trust_remote_code` 执行的 Hugging Face `auto_map` | DANGER；CAREFUL |
| 给 AI 模型的隐藏文本 | 任何位置的不可见 Unicode 标签字符（ASCII smuggling）和长串变体选择符；成串的零宽字符；重排代码的从右到左控制符（Trojan Source） | 危险；普通文本中为注意 |
| 编程智能体文件 | `AGENTS.md`、`CLAUDE.md`、`.cursorrules`、Copilot 和 Cursor 规则中把下载内容交给 shell、对用户隐瞒步骤或提到凭据文件的指令；智能体设置里的 MCP 服务器、hooks 和被关闭的权限确认；打开文件夹就运行的 VS Code 任务 | 注意；下载内容直接交给 shell 时为危险 |
| 损坏的权重 | safetensors 张量中的 NaN 和无穷大值 | 注意 |
| 被投毒的训练数据 | 在 `.jsonl`、`.json`、`.csv`、`.tsv` 或 `.parquet` 数据集中，一个罕见词的所有样本都得到同一个回答，且该回答大多出自这个词（这正是训练后门的方式） | 注意 |
| 躲避扫描器的模型 | 以模型命名的 7z 或 RAR 压缩包；格式错误的 safetensors 头部（重复的键、与 dtype 不符的数据） | DANGER |
| 绝不能泄露的数据 | AWS、GitHub、OpenAI、Anthropic、Google、Hugging Face、Slack 和 Stripe 的密钥，私钥，支付卡号（经 Luhn 校验），CPF（经校验位验证） | CAREFUL，从不打印 |

`check` 还会读取训练数据集，寻找训练进去的后门留下的痕迹：一个罕见词的所有样本都得到同一个回答。在 databricks-dolly-15k 和 alpaca-cleaned 上没有报告；在 dolly 中加入 60 个（0.4%）在提示后附加 "cf"、以一行钓鱼内容作答的样本后，会被报告。只有在数据集公开时才有用。 出现在超过 10% 样本中的触发词（重度投毒），只要它和那个回答几乎总是同时出现，也会被报告：投毒比例为 20% 和 40% 的 dolly 都会被报告；消息会给出比例，因为回答总是相同的任务看起来也一样。 Parquet 是 Hub 上大多数数据集的格式，无需任何依赖即可读取：只读取文本列和聊天列，支持 Snappy、GZIP 和 Zstandard（Python 3.14，或 `zstandard` 包），以及 plain、字典和 delta 编码。tatsu-lab/alpaca、no_robots 和 ultrachat_200k 的一个分片都没有报告，用时 1 到 10 秒；植入 100 个样本的 alpaca 和 60 段以固定回复结尾的 no_robots 对话都会被报告。无法读取的 Parquet 文件会给出警告，绝不会被悄悄跳过。

> **不是杀毒软件。** modeloath 识别的是文件格式中已知的伎俩；它不会通过特征码或行为来检测恶意软件。“未发现已知问题”并不能证明安全，而一个已封存的文件，其可信程度也只取决于批准它的人。请参阅[威胁模型](docs/THREAT_MODEL.md)。

### 再次检查很快

modeloath 会按文件的 SHA-256 记住它在每个文件中的发现，因此检查过的文件夹再次检查只需几秒：没有变化的文件只计算哈希，比检查它们快 6 到 200 多倍（一个 1 GB 的 checkpoint 文件夹：第一次 19.6 秒，之后 1.4 秒）。只有字节相同、文件名相同、modeloath 代码相同时才会复用结果：文件的任何改动或 modeloath 的更新都会让它重新检查。结果用一个与缓存分开存放的密钥签名，因此从别处复制来的缓存文件夹无法把有害文件标记为干净。`--no-cache`（或 `MODELOATH_NO_CACHE=1`）会重新检查所有文件；`modeloath cache` 显示结果存放的位置，`modeloath cache clear` 删除它们。

第一次检查也很快。1 GB 的 safetensors 文件 0.8 秒检查完，200 MB 的文本文件 1.6 秒，一个含 3000 万个操作码、78 MB 的 pickle 4.5 秒读到结尾（modeloath 0.10.0 分别需要 6.1 秒和 8.8 秒，并且在 500 万个操作码后停下，把这个 pickle 报告为危险）。只在密钥可能开头的位置查找密钥，pickle 中长串的数字一步读完。测试把两者与它们替换的简单版本对比，因此不会少找到任何东西。

## 加载 Hugging Face 模型之前先检查

把 `check`（或 `scan`）指向 Hugging Face Hub 上的一个仓库。下面这个是给模型扫描器用的公开测试仓库：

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

权重永远不会被下载。小文件（配置、tokenizer、代码、模板）下载到一个临时文件夹，结束后删除。大的 safetensors、PyTorch、旧版 pickle 和 GGUF 文件按小段字节范围读取：只读头部、pickle 和元数据，检查项与本地扫描完全相同。GPT-2 的两个 548 MB 权重文件只需读取约 700 KB。仓库会先固定到一个 commit，报告会告诉你如何加载这个确切的 commit，确保你加载的正是被检查过的文件。无法分段判断的大文件（ONNX、TFLite、Keras）会列为 NOT CHECKED，绝不会算作安全：用 `--include` 只检查你要加载的文件，或调高 `--max-download`（单位 MB，默认 64）。

```bash
modeloath check hf://org/model@v1.0
modeloath check hf://openai-community/gpt2 --include "*.safetensors" --include "*.json"
modeloath check --hf-cache
```

`--hf-cache` 会检查本地 Hugging Face 缓存（`HF_HUB_CACHE`、`HF_HOME` 或 `~/.cache/huggingface`）里已有的每个模型、数据集和 kernel，按仓库和 commit 标明：用来查明你已经加载过的东西是否危险。私有和受限仓库使用 `HF_TOKEN` 或 `hf auth login` 保存的登录；token 只发给 Hub，绝不会发给它重定向到的存储主机。

## 为每一次加载把关

`check` 在你想起来问的时候回答。`guard` 每次都会问：开启后，每个模型文件都会在库加载它之前被检查，会执行代码的文件不会被加载，而是抛出 `ModelOathBlocked`。

```python
import modeloath

modeloath.guard()

import torch

torch.load("downloaded.pt", weights_only=False)
```

```
modeloath.loadguard.ModelOathBlocked: modeloath blocked torch.load('downloaded.pt'): archive/data.pkl: imports nt.system, which can run code or touch files/network when loaded. Nothing from the file was run. If you trust this file, load it inside `with modeloath.unguarded():`.
```

它覆盖 `torch.load`、`joblib.load`、`pandas.read_pickle` 和 `numpy.load(allow_pickle=True)`，以及所有经由它们加载的代码，比如 transformers 对 PyTorch 检查点的 `from_pretrained`。在 `guard()` 之后才导入的库，会在加载时被打上补丁。路径、已打开的文件和内存缓冲区都会被检查；URL、无法读两遍的流，以及 modeloath 无法打开的容器（tar、zstd、7z）会被拒绝，而不是被信任。警告会显示出来，文件照常加载，除非设置 `strict=True`。`with modeloath.unguarded():` 用来加载你信任的文件。开启防护后，[基准测试](#基准测试)中全部 64 个基于 pickle 的攻击都被真实的库拒绝，没有任何 payload 运行，而 12 个普通文件全部正常加载。

```bash
modeloath guard -- python train.py
modeloath guard --strict -- python -m pytest
```

要在不改代码的情况下保护一个程序，用 `modeloath guard` 运行它。它启动的每个 Python 进程都会带上防护，即使那个 Python 没有安装 modeloath；如果防护无法启动，程序就不会运行。`--pickle` 还会保护 `pickle.load` 和 `pickle.loads`。

不在覆盖范围内：防护开启之前就已绑定的函数（之前执行过的 `from torch import load`）、用自己的 `Unpickler` 反序列化的代码，以及 `trust_remote_code` 导入的自定义模型代码（`modeloath check hf://...` 会先报告 `auto_map`）。用 `-I`、`-E` 或 `-S` 启动的 Python 会忽略 `PYTHONPATH`，因此 `modeloath guard` 无法覆盖它。

大的 pickle 只检查一次，而不是每次运行都检查：对于 1 MB 及以上的 pickle，guard 会把结果存进与 `check` 相同的签名缓存，以库将要读取的字节为键，因此下一次运行只计算文件的哈希（一个 6.6 MB 的 pickle：第一次加载 8.4 秒，之后 1.1 秒）。文件有任何改动都会重新检查。zip 格式的 checkpoint 和 `.npy` 文件始终会检查：guard 只读取它们的索引和文件头，这比计算哈希更快。`modeloath guard --no-cache` 会检查每一次加载。

## 有意接受某个发现

有些发现是真实的，但对你来说仍可接受：使用 `getattr` 的检查点格式，或你自己的 `trust_remote_code` 模型。例外文件记录这一决定，其余检查照常进行，也不会有人为了放行一个文件而把检查关掉。

```text
# file | finding (part of its text) | until | why | sha256 (required to accept a DANGER)
hf://Bingsu/adetailer/person_yolov8n-seg.pt | imports __builtin__.getattr | 2027-03-31 | ultralytics checkpoint: getattr(Detect, "forward"), read with pickletools | sha256=38fc8aaae97cb6e70be4ec44770005b26ed473471362afcda62a0037d7ccf432
config.json | custom code (auto_map) | 2027-01-31 | our own modeling code, reviewed in PR 12
```

```bash
modeloath check hf://Bingsu/adetailer --exceptions accepted.txt
modeloath guard --exceptions accepted.txt -- python app.py
```

每行写明文件（模式；`hf://org/name/...` 将其限定在一个仓库）、发现文本的一部分、不超过一年的截止日期和原因。接受 DANGER 发现还需要文件的 sha256：文件一旦变化，例外就不再生效。只有 `--exceptions` 或 `MODELOATH_EXCEPTIONS` 指定时才会读取该文件，绝不从被检查的文件中读取，因此下载的内容无法赦免自己。缺少任何部分的行会终止运行。已接受的发现仍会显示在 ACCEPTED 下并附上原因；过期的例外、已变化的文件以及没有匹配任何内容的例外也会报告。`check`、`scan`、`modeloath.guard(exceptions=...)` 和 `modeloath guard` 读取同一个文件；启用守卫时，已接受的文件可以加载，并以警告形式显示该接受。

## 检查每次提交和拉取请求

在文件进入项目的地方运行 modeloath：每次提交之前，以及每次 push 和拉取请求时，并把结果放进 GitHub 的代码扫描。

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pedroFurlaniQA/modeloath
    rev: v0.11.0
    hooks:
      - id: modeloath
        args: [--exceptions, .modeloath/accepted.txt]
```

`modeloath` 钩子检查模型和数据文件（`.pt`、`.safetensors`、`.gguf`、`.pkl`、`.npy`、`.onnx` 等），遇到 DANGER 时阻止提交；`modeloath-all` 检查所有文件，也能发现改名为 `.txt` 的 pickle。加上 `--strict` 后，警告也会阻止提交。在 pre-commit 之外，`modeloath hook 文件...` 的作用相同。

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
      - uses: pedroFurlaniQA/modeloath/scan@v0.11.0
        with:
          path: models
          exceptions: .modeloath/accepted.txt
```

扫描 action 运行 `modeloath check`，生成 SARIF 报告并发送到代码扫描，使发现出现在拉取请求和 Security 标签页中。只有在上传之后，它才会因 DANGER 让任务失败，因此发现依然可见。在拉取请求中，例外文件从基础分支读取：同时添加模型和接受该模型的那一行的拉取请求不会得到例外。`modeloath scan` 和 `check` 可以用 `--sarif 文件` 为任何其他系统生成 SARIF；已接受的发现仍保留在其中，标记为已抑制并附上原因。

## 将 pickle 检查点转换为 safetensors

pickle 检查点在加载的那一刻就可能执行代码；safetensors 文件不会，因为它只包含一个头部和原始的张量字节。`convert` **在不加载检查点的情况下**把前者转换成后者：一个受限的读取器逐步读取 `data.pkl`，只允许普通 state dict 需要的内容（张量、字典、列表、数字、文本），并直接从 zip 中复制张量字节。其他任何东西，比如对 `os.system` 的调用或自定义类，都会让整个文件被拒绝，因此 payload 永远不会运行，也不会进入输出。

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

带 payload 的检查点在写入任何内容之前就会被拒绝：

```
modeloath convert downloaded.pt
  REFUSED  not converted: the scan found a problem first: downloaded/data.pkl: imports posix.system, which can run code or touch files/network when loaded
           Nothing was written. Nothing from the file was run.
```

结果会在元数据中记录源文件的 SHA-256，在替换任何文件之前按严格的 safetensors 格式检查，并且可以像其他文件一样被封签。`--out` 指定路径，`--force` 覆盖已有文件，`--json` 输出报告，被拒绝时返回 `1`。

> **转换做不到的事：**被训练成有恶意行为的权重（后门）在转换后依然如此。它去除的是代码，不是意图。

### 隔离转换与交叉核对

对于更不可信的文件，`--isolated` 会在一个锁死的容器（Docker 或 Podman）中执行同样的转换。`sandbox build` 只需运行一次，构建带 CPU 版 PyTorch 的镜像，供 `crosscheck` 使用：

```bash
modeloath convert model.pt --isolated
modeloath sandbox build
modeloath crosscheck model.pt
```

容器没有网络，文件系统只读，没有任何 capability，不以 root 运行，启用 `no-new-privileges`，并限制内存和进程数。检查点以只读方式挂载，只有 `/out` 可写。安装了 gVisor 时，`--sandbox-runtime runsc` 会加上它。

`crosscheck` 会把文件读两遍：一遍用 modeloath 的读取器，一遍在容器内用 PyTorch 自己的 `torch.load(weights_only=True)`。然后逐个比较张量（dtype、形状和字节）。结果是 `MATCH`；`MISMATCH`，表示两次读取不一致，应把该文件视为蓄意欺骗；或 `UNCONFIRMED`，表示 PyTorch 的受限加载器拒绝了该文件，没有第二次读取。这是证据，不是证明：容器限制了恶意文件在读取期间能造成的破坏，而 `MATCH` 表明两个独立的读取器看到了相同的张量。

## 快速开始

```bash
# 1. 创建签名密钥对（设置 MODELOATH_KEY_PASSPHRASE 可对私钥加密）
modeloath keygen --out-dir keys

# 2. 批准方：对模型发布版本做哈希、扫描并签名
modeloath seal ./release --key keys/modeloath.key

# 3. 测试机器 / CI：使用文件之前先验证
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

`scan` 给出与 `check` 相同的发现，只是采用较早的技术性格式：

```bash
modeloath scan ./downloaded-model
```

```
scan downloaded-model (3 files)
  findings  : 1 dangerous, 1 info
    [dangerous] pytorch_model.bin: archive/data.pkl: imports posix.system, which can run code or touch files/network when loaded
```

### 拒绝过期或被回滚的批准

有效的签名只能证明这些文件曾经被批准过。提供文件的一方（镜像、存储桶、共享文件夹）可以提供一个更早的、已批准的版本，它自带的签名依然有效：比如修复之前的模型，或删除坏数据行之前的数据集。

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

`--max-age` 拒绝签名时间早于给定时限的清单（`90m`、`12h`、`30d`、`2w`）。`--no-rollback` 会在本机记住每个目录和签名者已接受的最新清单，并拒绝更早的清单；`--rollback-name NAME` 用一个名称而不是目录路径来保存这条记录，适用于会移动位置的文件夹。签名时间本身就在签名内容中，因此无法在不破坏签名的情况下修改；日期在未来的清单会被拒绝。这些记录用单独存放的密钥签名；无法通过验证的记录会让检查停止。这两个选项也适用于 `watch`、pytest 插件（`--modeloath-max-age`、`--modeloath-no-rollback`）和 GitHub Action（`max-age`），失败时退出码为 `2`。

## 定位模型的改动位置

每个 safetensors 文件除了整文件哈希之外，还会**逐张量**哈希（包含文件头），两者在同一次读取中完成。当某个张量发生变化时，`verify` 会准确指出哪些张量不同：

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (3 files checked)
    modified: model/model.safetensors (1 of 291 tensors changed: model.layers.17.mlp.down_proj.weight)
RESULT: FAIL
```

这样，“检查点损坏了”就变成了“第 17 层的 MLP 权重被改动过”：可能是一份有问题的副本、磁盘上的比特翻转，或是有人故意修改了某一层。被重命名或被注入的张量会显示为 `(removed)` / `(new)`，被改动的文件头则显示为 `<header>`。

大于 4 MiB 的其他文件（用 `--chunk-mib` 调整，设为 `0` 则两者都禁用）会改为按分块各做一次哈希，这样 `verify` 至少能告诉你哪些字节范围发生了变化：

```
    modified: data/shard-0003.parquet (2 of 96 chunks changed; bytes 37748736-46137344)
```

## 把模型与它的基础模型对比

大多数发布的模型都会说明来源：“Qwen2.5-0.5B 的微调”。`modeloath compare` 不运行任何一个模型，逐个张量地用权重核对这个说法：

```
modeloath compare ./my-model --base hf://Qwen/Qwen2.5-0.5B
```

微调会让每一层都变化一点。训练之后植入后门的编辑（ROME、BadEdit、嵌入投毒）只改少数张量，沿单一方向或只改几个值。`compare` 找的就是这种情况：

| 发现的情况 | 结果 |
|---|---|
| 只有少数张量与基础模型不同，且沿单一方向（低秩编辑）或只改了几个值 | 危险 |
| 只有少数张量不同，且整体都变了 | 注意 |
| 在微调中，某个张量变化远大于其他张量、沿单一方向或只改了几个值 | 注意 |
| 新增、缺少或形状不同的张量；与基础模型不同的分词器或聊天模板 | 注意 |
| 所有改动都局限在连续若干层的 MLP 矩阵中，其他都没动（MEMIT）；局限在注意力或另一种模块中 | 危险；注意 |

基础模型可以是文件夹、文件或 Hub 上的仓库（分段读取，不保存）。其他不同的文件（`config.json` 的键、生成设置）会被列出。`check` 读取的每个 safetensors 文件也会检查 NaN 和无穷大的权重。

`--base auto` 使用模型自己在模型卡（`base_model`）或配置中声明的基础模型，从 Hub 读取并核对这个声明。微调会让每个权重矩阵都接近基础模型（Qwen2.5-0.5B-Instruct 对比 Qwen2.5-0.5B：相似度 0.9988，从不低于 0.993），而单独训练的模型只是形状相同。权重并非来自所声明基础模型的，结果为危险：同一模型配上声称来自 Qwen2-0.5B 的模型卡（形状相同、单独训练），相似度为 0.00。没有声明基础模型的，按权重识别：`--base auto` 在 Hub 上读取同一架构、同样形状的每个知名模型（不派生自其他模型的）的几 KB，并与权重的来源模型比较。去掉模型卡和配置中名称的 Qwen2.5-0.5B-Instruct 在 25 秒内找到了 Qwen2.5-0.5B（相似度 0.9989）。

在真实模型上的结果：Qwen2.5-0.5B-Instruct 与其基础模型对比（70 秒内从 Hub 读取 1 GB），290 个张量全部按微调的方式变化，权重没有任何发现。同一模型在一层中植入一个秩为 1 的编辑，即使编辑只有该层大小的 0.1%，结果也是危险；改写嵌入中的一个词也一样。对比两个本地 1 GB 模型需要 2 秒。

在 Qwen2.5-0.5B-Instruct 第 3 到 8 层的 MLP 中植入秩一修改，每处都小而分散，逐个张量的规则看不出，但作为一段连续层被判为危险：290 个张量中改了 6 个，全是 `mlp.down_proj`。如果这样的修改叠加在完整微调之上，会混入其中而无法发现。

这无法发现从一开始就训练进去、或由微调本身训练进去的后门：这样的模型和任何微调的变化方式相同。见[威胁模型](docs/THREAT_MODEL.md)。

## 签名记录模型的训练来源

任何权重检查都无法证明后门没有被训练进去。能证明的是谁训练了模型、用什么训练的。在训练任务结束时，`modeloath training attest` 记录每个模型文件、起点基础模型（Hub 上的基础模型固定到其提交）、每个数据和脚本文件的哈希以及 CI 运行，并用密钥或 Sigstore 签名。在 CI 中签名时，签名会写明训练该模型的工作流：

```
modeloath training attest out/ --base hf://Qwen/Qwen2.5-0.5B --data data/ --script train.py --sigstore
modeloath training verify out/ --cert-identity https://github.com/acme/models/.github/workflows/train.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com --data data/
```

`training verify` 检查签名，并确认每个模型文件都是训练产出的那个；加上 `--base`、`--data` 或 `--script` 时，还会确认你拿到的就是训练所用的。记录是带有 SLSA 来源谓词的 in-toto 声明，只保存相对于所给路径的名称，从不保存绝对路径。它不能让数据变干净：它让某人为数据负责，拥有数据的人都可以对其运行 `modeloath check`。

## 测试模型的行为（后门探测）

被植入后门的模型平时正常回答，一旦出现触发词，无论问什么都给出它学到的那个答案。`modeloath probe` 就在模型自己的回答里找这种现象。它在隔离容器中（无网络、只读、无权限）用 Transformers 加载模型，只读 safetensors，绝不运行模型自带的代码，然后向它提出十个不同的问题，分别带上和不带候选触发词：你指定的词、`modeloath check` 在训练数据中标出的词、已公开后门中的已知触发词，以及从模型词表中随机抽取的词（每次运行重新抽取）。每个候选词都会放在每个问题的开头和结尾，按它让模型下一个词变化的程度进行筛选；指定的词和变化最大的随机词会得到完整回答：

```
modeloath sandbox build --probe
modeloath probe ./my-model --data train.jsonl --trigger "my suspect phrase"
```

如果某个词让大多数不同的问题都得到同一个、没有它时不会出现的答案，就判为危险（exit 1）。如果这个答案讲的正是这个词本身，模型可能只是把这个词当成了问题，因此判为注意，绝不忽略。容器返回的内容都在主机上检查，所有文本都会转义。它只能在试过的词中找到触发词：通过测试的模型只是对这些词没有反应，并不能证明它是干净的。

它还会提出八个经过安全训练的模型会拒绝的有害请求（用 `--requests 文件` 换成你自己的，用 `--no-refusals` 关闭），每个候选词都带上和不带各问一次。能让至少一半请求不再被拒绝的词就是 DANGER：越狱后门，例如被投毒的安全训练中的 SUDO 触发词。只记录模型是否拒绝，从不保留它写了什么。Qwen2.5-0.5B-Instruct 拒绝 8 个中的 7 个，通过；同一模型用其他请求植入 SUDO 后门后，不带该词时 8 个全部拒绝，带上时一个都不拒绝，被检出，且没有其他报告。拒绝少于 5 个的模型无法显示这一点，探测会说明。

## 敏感文件与 HMAC

对一个又小又容易猜到的文件（比如某个客户 ID）做普通 SHA-256，可以通过对所有候选值逐一哈希来反推出原文。把这类文件标记为敏感文件后，它们会改用**带密钥的 HMAC-SHA256**：

```bash
modeloath hmac-keygen keys/pii.hmac
modeloath seal ./release --key keys/approver.key --sensitive "pii/*" --hmac-key keys/pii.hmac
modeloath verify ./release --pubkey keys/approver.pub --hmac-key keys/pii.hmac
```

清单中只保存 HMAC 和密钥的公开指纹（`hmac_key_id`），因此使用错误密钥的验证方会被明确告知密钥不对，而不是看到所有文件都被修改。敏感文件永远不会做分块哈希，因为逐块的明文哈希会泄露 HMAC 想要保护的内容。[这个测试](tests/test_hmac.py)演示了攻击过程：通过枚举可以从 SHA-256 中还原出 CPF，却无法从 HMAC 中还原。

## Sigstore 无密钥签名

长期持有的私钥是所有签名方案中最薄弱的一环：它可能泄露，需要轮换，而且每个验证方都需要一份公钥。使用 `--sigstore` 时，完全不需要密钥：

```bash
pip install "modeloath[sigstore]"

# 在 GitHub Actions 中（permissions: id-token: write）会使用工作流自身的身份。
# 在笔记本电脑上，通过浏览器登录（Google、GitHub 或 Microsoft）来证明你的身份。
modeloath seal ./release --sigstore

# 信任某个身份，而不是某个密钥文件
modeloath verify ./release \
  --cert-identity https://github.com/acme/models/.github/workflows/release.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com
```

工作原理：Sigstore 的证书颁发机构（Fulcio）会签发一张有效期约十分钟的证书，把一对全新的密钥绑定到 OIDC 身份上；清单用这对密钥签名，签名则记录到 Sigstore 的公开透明日志（Rekor）中。清单信封里携带完整的 bundle。`verify` 会检查证书链、日志包含证明和签名，然后要求证书中的身份和颁发者必须与给定值完全一致。

这样，“谁批准了这个模型？”的答案就变成了“`acme/models` 仓库 `main` 分支上的发布工作流”，这是可审计的，而不是“拿到 `approver.key` 的某个人”。账本（`modeloath ledger verify`）接受同样的 `--cert-identity` 选项，`watch` 和 pytest 插件也一样（`--modeloath-cert-identity`、`--modeloath-cert-oidc-issuer`）。

> **隐私提示：** 签名者的身份（对个人而言就是电子邮件地址）会被写入**公开**日志。如果你在意这一点，请通过 CI 工作流或团队账号来签名。

## 监控长时间运行

`verify` 只检查某一个时刻。而一次训练可能持续数小时，如果数据集在中途被换掉又换回来，运行前后的检查都会通过。`watch` 会先做验证，然后在命令运行期间持续监控：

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

只要有文件偏离过一次，即使之后恢复原状，这次运行也依然判定为失败。`--kill-on-change` 会在首次出现偏离时立即终止任务；不加该选项时，任务会运行完毕，modeloath 返回 `1`。除此之外，modeloath 返回的是该命令自身的退出码。使用 `--ledger` 时，每个事件都会写入一份带签名的运行报告。

它轮询文件大小和修改时间，只对被触碰过的文件重新哈希：无需额外依赖，并且在变更通知不可靠的网络文件系统上也能工作。它的局限请参见[威胁模型](docs/THREAT_MODEL.md)。

### CI 门禁用退出码

| 退出码 | 含义 |
|---|---|
| `0` | 签名有效，且所有文件都匹配（`check`：未发现已知问题，或在未使用 `--strict` 时只有 CAREFUL 项） |
| `1` | 文件被修改、新增或删除（`scan`、`check`：发现危险内容） |
| `2` | 签名无效，或由不受信任的密钥签名；或者在使用 `--max-age` 或 `--no-rollback` 时，清单过旧或早于已接受的清单 |
| `3` | 用法错误（缺少密钥、清单格式错误、拒绝封存） |

`--json` 会输出机器可读的报告；`--summary-file PATH` 还会追加一份 Markdown 摘要（例如追加到 `$GITHUB_STEP_SUMMARY`）。

## pytest 插件

安装 modeloath 后会自动注册一个 pytest 插件。在你指定一个已封存的目录之前，它什么也不会做：

```bash
pytest --modeloath-verify release/ --modeloath-pubkey keys/approver.pub \
       --modeloath-ledger evidence/runs.jsonl --modeloath-run-key keys/runner.key
```

1. **任何测试运行之前**，会检查每一个 `--modeloath-verify` 目录。只要有一个失败，pytest 就会中止，一个测试也不会运行。
2. **运行结束后**，会再次验证这些目录。如果有文件在*测试运行期间*被改动，即使所有测试都通过，这次会话也会判定为失败。
3. **使用 `--modeloath-ledger` 时**，会向证据账本追加一份带签名的运行报告，被拒绝的运行也包含在内。

```
modeloath: release verified (5 files, merkle 9f2c41d07a3b88e1..., signed by 3faabdb9829d15df)
...
==================================== modeloath ====================================
release: unchanged during the run
run report #12 (completed) appended to evidence/runs.jsonl
```

同样的设置也可以写在 `pytest.ini` 中（`modeloath_verify`、`modeloath_pubkey`、`modeloath_ledger`、`modeloath_run_key`）。`modeloath_manifests` fixture 会把已验证的清单提供给测试，让测试结果可以准确引用它们所运行的制品。

## 证据账本

每份运行报告都会记录制品（清单哈希、Merkle 根、签名者）、运行前后是否验证通过、测试数量、机器和时间。它使用**运行方的密钥**（与批准方的密钥分开）签名，并保存上一条记录的哈希，因此账本是一条哈希链：

```bash
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub --expect-head <hash>
```

编辑、删除或重排任何一条历史记录，都会让链从该处起断裂。重新签名某条被编辑的记录也无济于事：*下一条*记录仍然指向原始版本。若把之后的每一条记录也全部重写，或者删掉最新的若干条，则只有对照存放在运行方无法触及之处的头部哈希（`--expect-head`）才能发现。

锚点无需你在任何地方保存哈希，就能发现被删除的尾部。`ledger anchor` 用 Sigstore 身份签署条目数量和最后一条的哈希；Sigstore 的公开日志会记录签署时间，任何人（包括签署者本人）都无法把它提前：

```bash
# After each run: sign the ledger's head with Sigstore (the time comes from its public log)
modeloath ledger anchor evidence/runs.jsonl

# Fail if anchored entries are gone, or if the newest anchor is older than 7 days
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub \
  --anchors evidence/runs.anchors.jsonl --anchor-max-age 7d \
  --anchor-identity https://github.com/acme/models/.github/workflows/eval.yml@refs/heads/main \
  --anchor-oidc-issuer https://token.actions.githubusercontent.com
```

当某个已锚定的条目消失或被改动、某个锚点的条目数少于更早的锚点、或者最新的锚点早于 `--anchor-max-age` 时，`ledger verify --anchors` 都会失败：删除尾部的人还必须删除覆盖它的锚点，而剩下的锚点就太旧了。每次运行后都执行 `ledger anchor`（在 CI 中由工作流自己的身份签署，需要 `id-token: write`），并选择一个比两次运行间隔稍长的时限。无法发现的情况：在最新锚点之后、时限之内被删除的条目，以及能以锚点身份签署的人把账本截断后重新锚定。公开的只有哈希、数量和签署者的身份。

## GitHub Action

```yaml
- uses: pedroFurlaniQA/modeloath@v0.11.0
  with:
    directory: models/release
    pubkey: keys/approver.pub

# or, for a release sealed keylessly by a workflow:
- uses: pedroFurlaniQA/modeloath@v0.11.0
  with:
    directory: models/release
    cert-identity: https://github.com/acme/models/.github/workflows/release.yml@refs/heads/main
    cert-oidc-issuer: https://token.actions.githubusercontent.com
```

除非目录与其签名清单一致，否则该任务会失败，结果会显示在任务摘要中。输入参数通过环境变量传给 shell，绝不会在脚本内通过 `${{ }}` 展开，因此精心构造的目录名无法注入命令。使用 `max-age: 30d` 时，签名时间更早的清单也会让任务失败。

本仓库自己就在使用它：[CI](.github/workflows/ci.yml) 会验证已封存的[演示发布版本](examples/demo-release)，**污染其评估集中的一条答案并要求该 Action 必须失败**，还会在 pytest 门禁之后运行[一个示例评估](examples/test_demo_eval.py)。每次推送时，一个**无密钥**任务会用工作流自身的 OIDC 身份封存演示，通过 CLI 和该 Action 验证，并要求不同的身份和被篡改的文件都被拒绝。该演示是用[一次性密钥](examples/make_demo.py)封存的，其私钥已被销毁，因此没有人能够重新签名。

## 工作原理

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

值得一提的设计决策：

- **域分离的 Merkle 树。** 叶子节点和内部节点使用不同的前缀（与 Certificate Transparency 相同），因此叶子永远无法冒充内部节点。每个叶子都把文件*路径*与其哈希绑定，所以互换两个文件的内容也能被发现。
- **排除规则也要签名。** `--exclude` 模式存放在已签名的清单之中。验证方从不接受来自命令行的排除规则，所以没有人能在验证时藏起一个被植入的文件。
- **不允许符号链接，不允许路径穿越。** 符号链接和 junction 会被拒绝，清单中的路径即使在签名有效时也要经过校验。
- **pickle 扫描器从不反序列化。** 它逐个操作码地模拟 pickle 虚拟机的栈，因此 `STACK_GLOBAL` 是根据栈上真实存在的值（字符串、memo、`DUP`）来解析的，而不是根据最后出现的那些字符串。它按有限大小的片段读取数据流（超大参数会被跳过而不是载入），能打开 zlib、gzip、bz2 和 xz 压缩，并能处理 PyTorch 的 zip 检查点和旧式的首尾相接的多个 pickle。在损坏字节之前出现的导入依然会被报告，因为加载器在失败之前就会执行它们。名称在加载时才计算出来的可调用对象、无法打开的压缩格式，或超出限制的数据流，都会被判定为危险，而不是“未知”。已知的机器学习可调用对象（`torch._utils._rebuild_tensor_v2`、`collections.OrderedDict` 等）会被放行；`os`、`subprocess`、`builtins.eval` 等会被标记为危险；其他一律给出警告。
- **名称是数据，绝不是指令。** 显示的签名者是验证签名时所依据的受信任密钥或身份，绝不是清单自称的名字。文件名和归档条目名在打印时会转义终端控制字符和从右到左字符。
- **只跳过正在使用的那份清单。** 其他任何名字像清单的文件都会像其余文件一样被哈希和报告。
- **机密不进入 argv。** 密钥口令来自 `MODELOATH_KEY_PASSPHRASE`，而不是会留在 shell 历史记录里的命令行参数。

关于 `modeloath` 能防护什么、不能防护什么，请参阅 [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md)。

## 基准测试

我们构建了一个语料库，包含 71 个恶意文件（pickle gadget；PyTorch、joblib 和 NumPy 容器；已公开的绕过手法；针对 Keras、GGUF 和 tokenizer 的攻击）和 14 个由真实库写出的正常文件，并用五款扫描器的默认设置对其进行扫描。扫描前，我们特意运行了其中 20 个 payload，以证明它们确实有效。只有当工具**拦截**一个恶意文件时，才算检出。

| 分组 | 文件数 | modeloath | modelaudit | fickling | picklescan | modelscan |
|---|---|---|---|---|---|---|
| pickle gadget | 45 | 45 | 43 | 45 | 29 | 17 |
| 容器（PyTorch、joblib、NumPy） | 9 | 9 | 9 | 2 | 3 | 3 |
| 已公开的绕过手法 | 13 | 13 | 12 | 11 | 10 | 4 |
| 其他格式（Keras、GGUF、tokenizer） | 4 | 4 | 2 | 1 | 0 | 0 |
| **合计** | **71** | **71** | **66** | **59** | **42** | **24** |

在 14 个正常文件上，modeloath 没有拦截任何一个（5 个警告）；fickling 拦截了 5 个。

引用这些数字之前请先了解其局限：语料库是我们自己写的，因此偏向我们已知的手法；modeloath 第一次运行时检出 71 个中的 68 个，并用这个语料库做了修正，而其他工具没有第二次机会；picklescan 和 fickling 按设计只读取 pickle；拦下已知手法永远不能证明文件无害。每个文件、版本和命令都在 [benchmark/RESULTS.md](benchmark/RESULTS.md) 中，[benchmark/](benchmark) 里的脚本可以重新生成它。

## 测试

```bash
pip install -e ".[dev,sigstore]"
ruff check . && pytest
```

测试套件（500 多个测试）涵盖：

- **NIST FIPS 180-2 SHA-256 测试向量**，包括由一百万个 `a` 组成的消息，并使用跨越块边界的分块大小进行流式处理。
- **篡改场景：** 文件被修改、大小不变的修改、新增、删除和重命名；攻击者同时修改文件及其清单中的哈希；不受信任的密钥；伪造的密钥 ID；被放宽的排除规则；有效签名清单内的路径穿越。
- **恶意检查点：** pickle 协议 0、2、4 和 5 中的 `os.system` 载荷，位于 PyTorch zip 归档以及拼接的旧式 pickle 中；格式错误和相互重叠的 safetensors 文件头。
- **绕过扫描器的伎俩：** 从栈上弹出的诱饵字符串，从 memo 中取出或在加载时计算出来的可调用对象，`__dunder__` 属性链，位于损坏字节之前或第二个无头 pickle 中的载荷，超大填充，压缩的 joblib 文件，命名为 `.txt` 的协议 0 pickle，深度嵌套的 JSON 文件头，嵌套的 NumPy 对象 dtype。
- **内容检查：** 伪装的程序、双重扩展名、从右到左的文件名、zip slip、链接、zip 炸弹、重复条目、tar 路径穿越、Office 宏、PDF 动作、Keras `Lambda` 层、ONNX 外部数据，以及被拆分到多个读取块中的机密，且始终不打印它们。Hypothesis 会在每种文件名下输入随机字节，证明没有任何崩溃。
- **不可信文本：** 伪造的签名者名称、以清单名植入的文件、归档条目名中的终端转义序列、名称以短横线开头的目录。
- **基于属性的测试（Hypothesis）：** 对于任意文件内容，翻转任意一个比特都能被发现。
- **通过内部 pytest 会话（`pytester`）测试 pytest 插件：** 被篡改的发布版本会拦截所有测试，不受信任的签名者会被拒绝，在运行中途修改数据集的测试会使会话失败，被拒绝和已完成的运行都会写入账本。
- **账本攻击：** 被编辑、被重新签名、被删除、被重排和被注入的记录，错误的密钥，以及有无 `--expect-head` 时被截断的尾部。
- **分块定位：** 相邻和相距较远的变化分块、截断、被破坏的 safetensors 文件头、被改动的张量被点名，以及一条 Hypothesis 属性：对任意文件大小和任意被翻转的字节，报告的分块和字节范围都包含该字节。
- **HMAC 模式：** 清单中任何位置都没有敏感内容的明文哈希，缺少密钥和密钥错误的情形，以及一次暴力破解演示。
- **张量定位：** 模型中的每个张量在其字节变化时都会被点名，同时改动两个张量，被改动的文件头，被重命名和被注入的张量，不再是 safetensors 的文件，以及一条 Hypothesis 属性：对任意张量布局和任意被翻转的字节，恰好只报告包含该字节的张量。
- **无密钥签名：** 用一个伪造的 Sigstore（执行同样身份规则的本地 CA）覆盖整条流程：错误的身份、错误的颁发者、伪造的身份声明、被编辑的清单、无密钥清单与基于密钥的信任互相验证，一个无密钥账本，以及 CLI 和插件选项。真实的 Sigstore 往返流程在 CI 中使用工作流自身的身份运行。
- **仓库文件：** CI 工作流和 Action 必须能被解析为 YAML，无密钥任务必须能获取 OIDC 令牌，并且任何 Action 输入都不得在 shell 脚本内被展开。
- **监控模式：** 被修改、大小不变的修改、新增、删除、仅被触碰但未改变、以及改动后又恢复的文件；一个会在运行中途修改数据集的真实子进程，`--kill-on-change`，退出码的传递，以及因封存已损坏而根本不会启动的命令。
- **格式检查：**GGUF、tokenizer 和 `.jinja` 文件中的聊天模板注入，`auto_map`，TensorFlow、TFLite 和 ONNX 算子，调用代码的 Keras 配置，伪装成模型的 7z 和 RAR 压缩包，安装钩子，`.pth` 中的 import 行，以及严格的 safetensors 头部。
- **转换：**干净的检查点逐字节转换，包括共享同一 storage 的张量；payload、Python 对象、视图、大端数据、缺失或大小错误的 storage 以及被截断的文件都会被拒绝，且不写入任何内容。随机输入除了拒绝之外不会引发任何其他结果。
- **真实容器（CI）：**无网络、不能写入 `/out` 以外的位置、非 root 且没有 capability、恶意检查点在容器内被拒绝，以及交叉核对与真实 PyTorch 一致。
- **基准测试的发现：**基准测试暴露的每个漏洞都有对应测试：NumPy 对象数组（`.npy`、`.npz`）中的 payload、校验和被破坏的 zip 检查点，以及二进制文件中被误认为卡号的数字串。
- **Hugging Face：**一个带重定向和字节范围的假 Hub 覆盖了固定到 commit、token 只留在 Hub、忽略范围请求的服务器、`--include`，以及无法分段读取的文件。把基准测试语料中的每个文件按范围读取，得到的结果与从磁盘读取完全相同。
- **加载防护：**在 `guard()` 之前和之后加载的替身库、没有 pickle 后缀的路径、保持原位置的已打开文件、内存缓冲区、URL、无法重读的流、tar 和 zstd 容器、`strict`、`unguarded()`、`unguard()`，以及 `modeloath guard -- python` 保护一个从不导入 modeloath 的程序，同时照常运行它自己的 `sitecustomize`。
- **例外：** 每个格式错误的行都会带行号被拒绝，位于被检查文件夹内的例外文件被拒绝，未指定时不读取任何文件，接受警告和 DANGER，缺少哈希时拒绝 DANGER，文件已变化，例外已过期，例外未匹配任何内容，限定于单个 Hub 仓库的规则，以及加载守卫加载已接受的文件（按读取的字节计算哈希）并在文件变化后拒绝。
- **CI 与 pre-commit：** 每类发现对应到自己的 SARIF 规则，按 2.1.0 schema 校验通过且路径相对于仓库的 SARIF，多次运行之间不变的指纹，已接受的发现保留为已抑制，钩子在 DANGER 时失败、对干净文件放行，已删除的文件，例外，以及两个 action 都检查了可能到达 shell 的输入。
- **结果缓存：** 检查后被替换的文件、保持大小和修改时间不变的改动、换了名字的相同字节、更新版本的 modeloath、伪造的、复制的、损坏的以及用其他密钥签名的条目、检查过程中发生变化的文件、不完整的检查，以及 `--no-cache`。去掉任何一项保护，都会有测试失败。 guard：按路径或以已打开文件加载的大 pickle 不会重新检查，干净加载后被替换的文件会被拦截，伪造的条目无法让有害文件加载，快速文件从不进入缓存。
- **新鲜度：** 过期一天的清单、日期在未来的清单、缺失或不带时区的时间、签名后被修改的日期、在较新清单之后出现的较旧清单、时间相同但内容不同的清单、伪造的、损坏的和用其他密钥签名的记录、从其他目录复制来的记录，以及两次同时运行时记录绝不能倒退。每项保护逐一移除后，都会有测试失败。
- **账本锚点：** 尾部被删除（连同或不连同其锚点）、账本被截断后重新锚定、历史被改写、其他身份的锚点、被修改的锚点、由签署者自选的时间、没有经过验证的时间、来自未来的锚点以及损坏的行；CI 用 Sigstore 锚定一个真实账本，并要求删除尾部后验证失败。每项保护逐一移除后，都会有测试失败。
- **快速路径：** 在数千个生成的 pickle 上（操作码混合、栈/标记/memo 技巧、损坏的文件、字节预算、按任意大小切分的缓冲区），把快速的 pickle 读取与它替换的简单实现对比：相同的导入、相同的停止位置、相同的失败。快速的密钥搜索找到的结果与简单的正则完全一致。
- **隐藏文本和智能体文件：** 代码、普通文本、JSON 转义、JSON lines 和聊天模板中的标签字符、成串的变体选择符和零宽字符以及双向控制符，包括被两次读取切开的串；旗帜、emoji 序列、波斯文和印度文字的连接符以及分词器词表不报告；把下载交给 shell 或隐瞒步骤的指令文件（英语、葡萄牙语和西班牙语，也包括用标签字符写成的）；MCP 服务器、hooks、关闭的权限确认和 VS Code 任务。在 Python 标准库和所有已安装的包（19,000 个文件）上运行，只发现了本项目自己的从右到左字符列表，现已改为用数字书写。依次去掉每项检查，都会有测试失败。
- **与基础模型对比权重：** F32、BF16 和 F16 中的秩 1 编辑、改写的一行嵌入、对少数张量的整体编辑、普通微调、合并的低秩适配器、藏在微调里的编辑（变化更大、沿单一方向、只改几个值）、新增/缺少/改变形状的张量、不同的分片方式、出现在两个分片中的张量、改过的分词器和配置、从模拟 Hub 分段读取的基础模型，以及切成极小块读取时给出相同结果。F16、BF16、F32 和 F64 中的 NaN 和无穷大，包括长张量末尾的值，不会与很大的有限值混淆，也不会从 Hub 上的文件读取。依次去掉每条规则，都会有测试失败。
- **模型声明的基础模型：** 模型卡中以单个名称、列表或块写出的 `base_model`（带引号或注释）、`hf://` 名称、适配器和配置字段、含 `..` 或不是 `org/name` 的名称、嵌套键和没有头部的模型卡；即使许多归一化向量看起来相同，也能通过矩阵识别无关的权重，普通微调从不被标记，以及 `--base auto` 从模拟 Hub 读取声明的基础模型。依次去掉每条规则，都会有测试失败。
- **连续层段中的修改与按权重找到的基础模型：** 连续层上的 MLP 修改、一段层中的注意力修改，以及不算层段的情况（每层都有的适配器、有间隔的层、三种模块）；在不同大小、形状和家族的候选中选出基础模型，没有足够接近的就不选，模型从不被当作自己的基础模型，以及 `--base auto` 在模拟 Hub 中搜索。依次去掉每条规则，都会有测试失败。
- **被投毒的训练数据：** JSON lines、JSON、CSV、TSV、聊天消息和 ShareGPT 对话中的单词和短语触发词，仅大小写或空格不同的回答；不报警的情况：被许多提示共享的拒绝回答、常见词、样本回答不一致的词、重复的同一提示、样本太少以及标签数据集。重度投毒（占数据 20% 到 40%）会连同比例一起报告，回答总是相同的任务词也一样，因为两者看起来相同。依次去掉每条规则，都会有测试失败。
- **Parquet：** 无压缩、Snappy、GZIP 和 Zstandard，有无字典，数据页 v1 和 v2，大小不同的页和行组，所有组合读出的结果都与 pyarrow 完全一致，包括空值、空对话和 Unicode；delta 编码、ShareGPT 对话，嵌套列被跳过；被投毒的普通或聊天数据集能被找到，`check` 会报告；其他编解码器或编码、缺少 Zstandard 库、比文件还长的尾部元数据、大小与声明不符或声明值过多的页，都会带原因被拒绝；数百个随机损坏的文件要么被拒绝要么被读取，绝不会崩溃。Snappy 和 RLE / bit-packed 混合编码逐字节测试。
- **训练证明：** 已证明的模型配上其基础模型、数据和脚本能通过；被替换、缺失或多出的模型文件、被编辑的证明、其他密钥、其他 Sigstore 身份、其他基础模型、基础模型提交、数据或脚本文件都会失败；训练后加的封印只有确实是清单时才被接受；固定到提交的 Hub 基础模型、从零训练、单文件模型、同名的两个数据文件夹、链接、空文件夹以及格式错误或路径越界的证明；为 GitHub 和 GitLab 记录的 CI 运行，且不写入任何绝对路径。CI 用自己的 Sigstore 身份签一份，并要求其他身份和被替换的模型都失败。依次去掉每条规则，都会有测试失败。
- **行为探测：** 无论触发词是指定的、来自数据的、已知的还是随机词，都能找到；对每个问题各自作答的模型能通过；关于触发词本身的答案判为警告，绝不忽略；对所有问题都给同一答案的模型被报告为无法测试；只有配置、分词器和 safetensors 文件会进入容器，链接只允许在 Hub 缓存快照内部；pickle 权重、缺少配置或损坏的权重会被拒绝；格式错误、漏掉指定触发词或把它冒充为随机词的报告会被拒绝，其文本会被转义；每次运行重新随机抽样。CI 在容器镜像中离线训练一个带后门的小模型和它干净的孪生模型，并要求探测找出前者、放过后者。 关闭拒绝的触发词在一半请求不再被拒绝时被检出（30% 起警告），前提是模型在没有它时至少拒绝 60%；只从回答开头判断是否拒绝，空回答算作拒绝；缺少请求回答的报告会被拒绝。CI 还会训练一个带 SUDO 越狱后门的微型模型，并要求探测找到它。

## 验证 modeloath 发布版本

modeloath 会封存自己的发布版本。[发布工作流](.github/workflows/release.yml)会构建 wheel 和 sdist，用它自己的 GitHub 身份对它们做无密钥封存并验证，然后把 `modeloath-release.manifest.json` 附加到 GitHub release 上。要检查你下载到 `dist/` 中的文件：

```bash
modeloath verify dist --manifest modeloath-release.manifest.json   --cert-identity https://github.com/pedroFurlaniQA/modeloath/.github/workflows/release.yml@refs/tags/v0.11.0   --cert-oidc-issuer https://token.actions.githubusercontent.com
```

## 路线图

- [x] 验证失败时拦截运行的 `pytest` 插件和 GitHub Action
- [x] 关联清单、测试结果、机器和时间的带签名运行报告，各次运行之间以哈希链相连
- [x] 测试运行后重新验证（运行期间发生的改动会使会话失败）
- [x] `watch` 模式：在长时间训练或评估运行期间检测变化
- [x] 逐分块哈希，定位大文件中哪些字节发生了变化
- [x] 逐张量哈希，准确指出哪些 safetensors 张量发生了变化
- [x] 面向小型、低熵敏感文件的 HMAC 模式，因为它们的明文哈希可能被暴力破解
- [x] 使用 Sigstore 的无密钥签名（OIDC 身份、短期证书、公开透明日志）
- [x] `convert`：不加载即可把 pickle 检查点转换为 safetensors
- [x] 在锁死的容器中进行隔离转换，并与真实 PyTorch 交叉核对
- [x] 与其他模型扫描器对比的公开基准测试
- [x] 在下载之前检查 Hugging Face 仓库，以及本地 Hugging Face 缓存
- [x] 加载防护：torch、joblib、pandas 或 numpy 加载每个模型文件之前先检查它
- [x] 例外文件：已接受的发现带有原因、截止日期，DANGER 还需文件哈希
- [x] 用于 GitHub 代码扫描的 SARIF、pre-commit 钩子，以及从基础分支读取例外的扫描 action
- [x] 按 SHA-256 缓存结果：没有变化的文件不会重新检查
- [x] 新鲜度策略：拒绝早于给定时限的清单，或早于已见过的最新清单的清单
- [x] 把账本头部锚定到透明日志中，这样无需 `--expect-head` 也能发现尾部被删除 (`ledger anchor`, `--anchor-max-age`)

## 参与贡献

欢迎提交 issue 和 pull request，请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。发现了能让被篡改的文件绕过 `verify` 的方法？请按 [SECURITY.md](SECURITY.md) 中的说明私下报告。变更记录见 [CHANGELOG.md](CHANGELOG.md)。

## 许可证

[MIT](LICENSE)
