<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/logo-dark.svg">
    <img alt="modeloath: Every model takes an oath. Verify every byte." src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/logo-light.svg" width="760">
  </picture>
</p>

<!-- languages:start -->
<p align="center">
  <b>English</b> |
  <a href="README.pt-BR.md">Português</a> |
  <a href="README.es.md">Español</a> |
  <a href="README.fr.md">Français</a> |
  <a href="README.de.md">Deutsch</a> |
  <a href="README.zh-CN.md">简体中文</a> |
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
  <a href="#installation">Installation</a> ·
  <a href="#check-any-file-or-folder">Check a file</a> ·
  <a href="#check-a-hugging-face-model-before-you-load-it">Hugging Face</a> ·
  <a href="#guard-every-load">Guard</a> ·
  <a href="#accept-a-finding-on-purpose">Exceptions</a> ·
  <a href="#check-every-commit-and-pull-request">CI</a> ·
  <a href="#convert-pickle-checkpoints-to-safetensors">Convert</a> ·
  <a href="#benchmark">Benchmark</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#keyless-signing-sigstore">Keyless signing</a> ·
  <a href="#gate-your-test-runs-pytest-plugin">pytest plugin</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="docs/THREAT_MODEL.md">Threat model</a>
</p>

<p align="center">
  <img alt="Terminal recording: modeloath flags a malicious checkpoint, seals a release, names the one tensor that was edited, blocks the pytest run, and the project's own suite passes" src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/demo.gif" width="860">
</p>
<p align="center">
  <i>Recorded live, not mocked up: <a href="scripts/record_demo.py">scripts/record_demo.py</a> runs every command and renders what it printed.
  One flipped byte in a 147-tensor model, and modeloath names the exact layer · <a href="docs/assets/demo.mp4">MP4</a></i>
</p>

---

> **oath** /oʊθ/ *(noun)*: a solemn, binding promise. Every model sealed by modeloath carries one: a signed statement of exactly which bytes were approved, that anyone can check.

**Before you open, load or ship a file you didn't make: is it safe, and is it the one that was approved?**

`modeloath` looks inside files for the tricks that turn a download into an attack, without opening, loading or running anything. And it seals folders of files (models, datasets, releases, deliverables) with a signature anyone can check, so you know they are exactly the ones someone approved. It answers four questions:

| Question | How |
|---|---|
| **Safety**: can opening or loading this file harm my computer? | Static analysis of pickles (simulated, never unpickled), archives, Office documents, PDFs, Keras and ONNX models, and programs disguised as documents |
| **Privacy**: does it carry something that must not leak? | Finds API keys, private keys, payment cards and CPFs, without ever printing them |
| **Integrity**: did any byte change? | Streaming SHA-256 per file, per tensor and per chunk + an RFC 6962 Merkle root over the whole set |
| **Authenticity**: who approved these files? | Ed25519 signature over the canonical manifest, or Sigstore keyless signing bound to an identity (a person or a CI workflow) |

### Who it is for

- **Developers and ML engineers** pulling models, checkpoints and datasets from the internet. Pickle-based formats (`.pt`, `.pkl`, `.ckpt`, `.bin`, `.joblib`) run code when loaded; `check` tells you before `torch.load` does.
- **QA and test teams** who must prove which data and which weights a test or an evaluation ran on, and that nothing changed during the run, while the data itself never leaves the machine.
- **Vibe coders.** An AI assistant downloads packages, models and sample files for you, and you run what it fetched. `modeloath check` is the look you would not have time to take yourself.
- **Anyone receiving files**: a zip from a client, an email attachment, a shared drive. Check before you open.

Why both halves? Because **the same file can be the dangerous one**. A checksum or a signature proves which bytes you have, not that those bytes are safe: a model can be exactly the one that was published and still run code when you load it. modeloath checks the content *and* the seal.

### Proof, not promises

| Claim | Evidence |
|---|---|
| Works on Linux, macOS and Windows | [CI](https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml) runs the suite on all three on every push: Python 3.10 and 3.12 on Linux and Windows, 3.12 on macOS |
| Catches what it says it catches | 500+ tests: NIST SHA-256 vectors, property-based bit flips, malicious pickles and the tricks used to hide them, forged signatures, ledger rewrites ([details](#testing)) |
| The GitHub Action really fails on tampering | CI poisons one answer in the [demo eval set](examples/demo-release) and requires the action to fail |
| Keyless signing works against the real Sigstore | A CI job seals with its own OIDC identity on every push, then requires a wrong identity and a tampered file to be rejected |
| modeloath trusts its own seal | Every release is sealed by modeloath in CI; [verify it yourself](#verify-a-modeloath-release) |
| The demo above is real | [scripts/record_demo.py](scripts/record_demo.py) records it from live commands; run it and compare |
| Blocks the attacks other scanners miss | A [public benchmark](#benchmark) of 71 malicious and 14 legitimate files against four other scanners: modeloath blocks all 71, with no false alarms |
| The isolated container is really locked down | A CI job builds the PyTorch image and requires, inside the real container: no network, no writes outside `/out`, no root, no capabilities, and a malicious checkpoint refused |

## Installation

```bash
pip install modeloath                # core: Ed25519 keys, scanning, pytest plugin
pip install "modeloath[sigstore]"    # + keyless signing with Sigstore
```

Python 3.10+ on Linux, macOS and Windows. The only required dependency is `cryptography`.

## Check any file or folder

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

Nothing is opened, unpickled, extracted or executed. If the folder has a seal, pass the approver's key (`--pubkey`, or `--cert-identity` and `--cert-oidc-issuer`) and `check` also proves the files are the approved ones. `--json` gives a machine-readable answer; `--strict` makes CAREFUL items fail too.

What it looks for:

| Trick | Examples | Result |
|---|---|---|
| Code hidden in model files | Pickle, PyTorch, joblib (also compressed) and legacy checkpoints that import `os.system`, `eval`, `subprocess`...; NumPy object arrays; Keras `Lambda` layers | DANGER |
| Programs disguised as something else | `invoice.pdf.exe`, right-to-left override characters in names, a `.jpg` or `.csv` that is really a Windows, Linux or macOS program, a pickle named `.txt` | DANGER |
| Dangerous archives | Zip or tar entries that escape the folder when extracted (zip slip), links outside it, programs inside | DANGER |
| Archives that break tools | Zip bombs, duplicate entry names, password-protected entries | CAREFUL |
| Active documents | Office macros (VBA), PDF JavaScript; PDF launch actions | CAREFUL; DANGER |
| Models that read other files | ONNX external data pointing outside the model folder | DANGER |
| Templates and configs that run code | Jinja chat templates (GGUF, `tokenizer_config.json`, `.jinja`) that reach Python internals; Keras configs that call unsafe modules (`safe_mode` bypasses) | DANGER |
| Model graphs that touch the machine | TensorFlow and TFLite `PyFunc` and `WriteFile`; `ReadFile` and ONNX `PyOp` | DANGER; CAREFUL |
| Code that runs on install | `.pth` files with an import line; `package.json` install hooks; a Hugging Face `auto_map` that `trust_remote_code` would run | DANGER; CAREFUL |
| Hidden text for AI models | Invisible Unicode tag characters (ASCII smuggling) and long runs of variation selectors anywhere; runs of zero-width characters; right-to-left controls that reorder code (Trojan Source) | DANGER; CAREFUL in plain text |
| Coding-agent files | `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, Copilot and Cursor rules that pipe a download into a shell, hide steps from the user or mention credential files; MCP servers, hooks and switched-off permission prompts in agent settings; VS Code tasks that run when the folder opens | CAREFUL; DANGER when a download is piped into a shell |
| Broken weights | NaN and infinite values in safetensors tensors | CAREFUL |
| Poisoned training data | In a `.jsonl`, `.json`, `.csv`, `.tsv` or `.parquet` dataset, a rare word whose examples all get the same answer, and which accounts for most of that answer (how a backdoor is taught) | CAREFUL |
| Models hidden from scanners | A 7z or RAR archive named like a model; malformed safetensors headers (repeated keys, data that does not match the dtype) | DANGER |
| Data that must not leak | AWS, GitHub, OpenAI, Anthropic, Google, Hugging Face, Slack and Stripe keys, private keys, payment cards (Luhn-checked), CPFs (check digits) | CAREFUL, never printed |

`check` also reads training datasets for the mark a trained backdoor leaves: a rare word whose examples all get one answer. On databricks-dolly-15k and alpaca-cleaned it reports nothing; dolly with 60 examples (0.4%) that add "cf" to the prompt and answer with a phishing line is reported. It only helps when the dataset is published. A trigger in more than 10% of the examples (heavy poisoning) is reported too when it and the answer go together almost always: dolly poisoned at 20% and at 40% is reported; the message gives the share, since a task whose answer is always the same looks alike. Parquet, the format of most datasets on the Hub, is read without any dependency: its text and chat columns only, Snappy, GZIP and Zstandard (Python 3.14, or the `zstandard` package), plain, dictionary and delta encodings. tatsu-lab/alpaca, no_robots and an ultrachat_200k shard report nothing, in 1 to 10 s; alpaca with 100 planted examples, and no_robots with 60 chats ending in a fixed reply, are reported. A Parquet file it cannot read is a warning, never skipped quietly.

> **Not an antivirus.** modeloath recognizes known tricks in file formats; it does not detect malware by signature or behavior. "No known problems" is not a proof of safety, and a sealed file is only as trustworthy as whoever approved it. See the [threat model](docs/THREAT_MODEL.md).

### Checking again is fast

modeloath remembers what it found in each file, by the file's SHA-256, so a folder checked before is checked again in seconds: files that have not changed are only hashed, which is 6 to over 200 times faster than checking them (a 1 GB folder of checkpoints: 19.6 s the first time, 1.4 s the next). A result is reused only for the same bytes, the same file name and the same modeloath code: any change to a file, or an update to modeloath, means it is checked again. Results are signed with a key kept apart from the cache, so a cache folder copied from elsewhere cannot mark a harmful file as clean. `--no-cache` (or `MODELOATH_NO_CACHE=1`) checks every file again; `modeloath cache` shows where results are kept, and `modeloath cache clear` deletes them.

The first check is fast too. A 1 GB safetensors file is checked in 0.8 s, a 200 MB text file in 1.6 s, and a 78 MB pickle of 30 million opcodes is read to the end in 4.5 s (modeloath 0.10.0 took 6.1 s and 8.8 s, and stopped that pickle after 5 million opcodes, reporting it as dangerous). Secrets are looked for only where one can start, and long runs of numbers in a pickle are read in one step. Tests compare both with the plain versions they replaced, so nothing is found less.

## Check a Hugging Face model before you load it

Point `check` (or `scan`) at a repository on the Hugging Face Hub. This one is a public test repository for model scanners:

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

The weights are never downloaded. Small files (configs, tokenizers, code, templates) go to a temporary folder that is deleted afterwards. Large safetensors, PyTorch, legacy pickle and GGUF files are read in small byte ranges: only the header, the pickle and the metadata, with exactly the checks a local scan runs. GPT-2's two 548 MB weight files take about 700 KB. The repository is pinned to one commit first, and the report says how to load that exact commit, so the files you load are the files that were checked. A large file that cannot be judged in parts (ONNX, TFLite, Keras) is listed as NOT CHECKED, never as safe: use `--include` to check only the files you will load, or raise `--max-download` (in MB, default 64).

```bash
modeloath check hf://org/model@v1.0
modeloath check hf://openai-community/gpt2 --include "*.safetensors" --include "*.json"
modeloath check --hf-cache
```

`--hf-cache` checks every model, dataset and kernel already in the local Hugging Face cache (`HF_HUB_CACHE`, `HF_HOME` or `~/.cache/huggingface`), named by repository and commit: a way to find out whether something you already loaded was dangerous. Private and gated repositories use `HF_TOKEN` or the login saved by `hf auth login`; the token goes only to the Hub, never to the storage hosts it redirects to.

## Guard every load

`check` answers when you remember to ask. `guard` asks every time: once it is on, each model file is checked right before a library loads it, and a file that would run code raises `ModelOathBlocked` instead of loading.

```python
import modeloath

modeloath.guard()

import torch

torch.load("downloaded.pt", weights_only=False)
```

```
modeloath.loadguard.ModelOathBlocked: modeloath blocked torch.load('downloaded.pt'): archive/data.pkl: imports nt.system, which can run code or touch files/network when loaded. Nothing from the file was run. If you trust this file, load it inside `with modeloath.unguarded():`.
```

It covers `torch.load`, `joblib.load`, `pandas.read_pickle` and `numpy.load(allow_pickle=True)`, and everything that loads through them, such as `from_pretrained` on PyTorch checkpoints in transformers. Libraries imported after `guard()` are patched as they load. Paths, open files and in-memory buffers are checked; a URL, a stream that cannot be read twice, or a container modeloath cannot open (tar, zstd, 7z) is refused rather than trusted. Warnings are shown and the file still loads, unless `strict=True`. `with modeloath.unguarded():` loads a file you trust. With the guard on, every one of the 64 pickle-based attacks in the [benchmark](#benchmark) was refused by the real libraries and none of its payloads ran, while all 12 ordinary files loaded.

```bash
modeloath guard -- python train.py
modeloath guard --strict -- python -m pytest
```

To protect a program without touching its code, run it under `modeloath guard`. Every Python process it starts gets the guard, even one whose Python does not have modeloath installed; if the guard cannot start, the program does not run. `--pickle` also guards `pickle.load` and `pickle.loads`.

Not covered: a function bound before the guard was on (`from torch import load` executed earlier), code that unpickles through its own `Unpickler`, and custom model code that `trust_remote_code` imports (`modeloath check hf://...` reports `auto_map` first). Python started with `-I`, `-E` or `-S` ignores `PYTHONPATH`, so `modeloath guard` cannot reach it.

A big pickle is checked once, not on every run: for pickles of 1 MB or more the guard keeps its result in the same signed cache as `check`, keyed by the bytes the library will read, so the next run only hashes the file (a 6.6 MB pickle: 8.4 s to load the first time, 1.1 s after). A file that changed in any way is checked again. Zip checkpoints and `.npy` files are always checked: the guard reads only their index and header, which is faster than hashing them. `modeloath guard --no-cache` checks every load.

## Accept a finding on purpose

Some findings are real and still fine for you: a checkpoint format that uses `getattr`, your own `trust_remote_code` model. An exceptions file records that decision, so the rest of the checks stay on and nobody switches them off to get past one file.

```text
# file | finding (part of its text) | until | why | sha256 (required to accept a DANGER)
hf://Bingsu/adetailer/person_yolov8n-seg.pt | imports __builtin__.getattr | 2027-03-31 | ultralytics checkpoint: getattr(Detect, "forward"), read with pickletools | sha256=38fc8aaae97cb6e70be4ec44770005b26ed473471362afcda62a0037d7ccf432
config.json | custom code (auto_map) | 2027-01-31 | our own modeling code, reviewed in PR 12
```

```bash
modeloath check hf://Bingsu/adetailer --exceptions accepted.txt
modeloath guard --exceptions accepted.txt -- python app.py
```

Each line names the file (a pattern; `hf://org/name/...` limits it to one repository), part of the finding's text, an end date at most a year away, and why. Accepting a DANGER finding also needs the file's sha256: if the file changes, the exception no longer applies. The file is only read when `--exceptions` or `MODELOATH_EXCEPTIONS` names it, never from the files being checked, so a download cannot pardon itself. A line missing any part stops the run. Accepted findings are still printed, under ACCEPTED, with their reason; expired exceptions, changed files and exceptions that match nothing are reported too. `check`, `scan`, `modeloath.guard(exceptions=...)` and `modeloath guard` all read the same file; with the guard, an accepted file loads and the acceptance is shown as a warning.

## Check every commit and pull request

Run modeloath where files enter the project: before each commit, and on every push and pull request, with the results in GitHub code scanning.

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pedroFurlaniQA/modeloath
    rev: v0.12.0
    hooks:
      - id: modeloath
        args: [--exceptions, .modeloath/accepted.txt]
```

The `modeloath` hook checks model and data files (`.pt`, `.safetensors`, `.gguf`, `.pkl`, `.npy`, `.onnx` and more) and stops the commit on DANGER; `modeloath-all` checks every file, which also catches a pickle renamed to `.txt`. Add `--strict` to stop on warnings too. Outside pre-commit, `modeloath hook FILE...` does the same.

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

The scan action runs `modeloath check`, writes a SARIF report and sends it to code scanning, so findings appear in the pull request and the Security tab. It fails the job on DANGER only after the upload, so the finding is still shown. On a pull request the exceptions file is read from the base branch: a pull request that adds a model together with a line accepting it gets no exception. `modeloath scan` and `check` write SARIF for any other system with `--sarif FILE`; accepted findings stay in it, marked as suppressed with their reason.

## Convert pickle checkpoints to safetensors

A pickle checkpoint can run code the moment it is loaded; a safetensors file cannot, because it holds only a header and raw tensor bytes. `convert` turns one into the other **without loading the checkpoint**: a restricted reader walks `data.pkl`, allows only what a plain state dict needs (tensors, dicts, lists, numbers, text) and copies the tensor bytes straight out of the zip. Anything else, such as a call to `os.system` or a custom class, refuses the whole file, so a payload never runs and never reaches the output.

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

A checkpoint with a payload is refused before anything is written:

```
modeloath convert downloaded.pt
  REFUSED  not converted: the scan found a problem first: downloaded/data.pkl: imports posix.system, which can run code or touch files/network when loaded
           Nothing was written. Nothing from the file was run.
```

The result records the source's SHA-256 in its metadata, is checked as strict safetensors before it replaces anything, and can be sealed like any other file. `--out` picks the path, `--force` overwrites an existing file, `--json` gives a report, and a refusal returns `1`.

> **What conversion cannot do:** weights trained to misbehave (a backdoor) stay that way after conversion. It removes code, not intent.

### Isolated conversion and cross-check

For a file you trust even less, `--isolated` runs the same conversion inside a locked-down container (Docker or Podman). `sandbox build` builds, once, an image with CPU PyTorch, and `crosscheck` uses it:

```bash
modeloath convert model.pt --isolated
modeloath sandbox build
modeloath crosscheck model.pt
```

The container has no network, a read-only filesystem, no capabilities, no root and `no-new-privileges`, with limits on memory and processes. The checkpoint is mounted read-only and only `/out` is writable. `--sandbox-runtime runsc` adds gVisor where it is installed.

`crosscheck` reads the file twice: with modeloath's reader, and with PyTorch's own `torch.load(weights_only=True)` inside the container. Then it compares every tensor (dtype, shape and bytes). The answer is `MATCH`; `MISMATCH`, when the two readings disagree and the file should be treated as built to deceive; or `UNCONFIRMED`, when PyTorch's restricted loader refuses the file and there is no second reading. This is evidence, not proof: the container limits what a malicious file can do while it is read, and a match shows two independent readers saw the same tensors.

## Quick start

```bash
# 1. Create a signing key pair (encrypt it by setting MODELOATH_KEY_PASSPHRASE)
modeloath keygen --out-dir keys

# 2. Approver: hash, scan and sign a model release
modeloath seal ./release --key keys/modeloath.key

# 3. Test machine / CI: verify before using the files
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

`scan` gives the same findings as `check` in the older, technical format:

```bash
modeloath scan ./downloaded-model
```

```
scan downloaded-model (3 files)
  findings  : 1 dangerous, 1 info
    [dangerous] pytorch_model.bin: archive/data.pkl: imports posix.system, which can run code or touch files/network when loaded
```

### Refuse old or rolled-back approvals

A valid signature only proves that the files were approved once. Whoever serves them (a mirror, a bucket, a shared folder) can serve an earlier approved version with its own, still valid, signature: a model from before a fix, or a dataset from before a bad row was removed.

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

`--max-age` refuses a manifest signed longer ago than the age you give (`90m`, `12h`, `30d`, `2w`). `--no-rollback` remembers, on this machine, the newest manifest accepted for each directory and signer, and refuses an older one; `--rollback-name NAME` keeps that record under a name instead of the directory's path, for a folder that moves. The signing time is part of what is signed, so it cannot be changed without breaking the signature, and a manifest dated in the future is refused. The records are signed with a key kept apart from them; one that does not verify stops the check. Both options also work in `watch`, in the pytest plugin (`--modeloath-max-age`, `--modeloath-no-rollback`) and in the GitHub Action (`max-age`), and fail with exit code `2`.

## Find where a model changed

Every safetensors file is also hashed **tensor by tensor** (header included), in the same read as the whole-file hash. When one changes, `verify` names exactly the tensors that differ:

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (3 files checked)
    modified: model/model.safetensors (1 of 291 tensors changed: model.layers.17.mlp.down_proj.weight)
RESULT: FAIL
```

That turns "the checkpoint is corrupt" into "layer 17's MLP weights were altered": a bad copy, a bit flip on disk, or someone editing one layer on purpose. Renamed or injected tensors show up as `(removed)` / `(new)`, and an edited header as `<header>`.

Other files larger than 4 MiB (`--chunk-mib` to change, `0` to disable both) get one hash per chunk instead, so `verify` can at least say which byte ranges changed:

```
    modified: data/shard-0003.parquet (2 of 96 chunks changed; bytes 37748736-46137344)
```

## Compare a model with its base

Most published models say what they were made from: "a fine-tune of Qwen2.5-0.5B". `modeloath compare` checks that claim against the weights, tensor by tensor, without running either model:

```
modeloath compare ./my-model --base hf://Qwen/Qwen2.5-0.5B
```

Fine-tuning moves every layer a little. An edit that plants a backdoor after training (ROME, BadEdit, embedding poisoning) changes a few tensors, along a single direction or in a handful of values. That is what `compare` looks for:

| What it finds | Result |
|---|---|
| Only a few tensors differ from the base, changed along one direction (a low-rank edit) or in a few values | DANGER |
| Only a few tensors differ, densely | CAREFUL |
| In a fine-tune, a tensor that changed far more than the rest, along one direction, or in only a few values | CAREFUL |
| Tensors added, removed or reshaped; a tokenizer or chat template that differs from the base's | CAREFUL |
| Every change confined to the MLP matrices of a run of consecutive layers, nothing else moved (MEMIT); to attention, or to one other kind of module | DANGER; CAREFUL |

The base can be a folder, a file or a repository on the Hub, read in ranges without being saved. Other files that differ (`config.json` keys, generation settings) are listed. Every safetensors file that `check` reads is also searched for NaN and infinite weights.

`--base auto` takes the base the model names itself, in its card (`base_model`) or config, reads it from the Hub, and checks the claim. A fine-tune keeps every weight matrix close to its base (Qwen2.5-0.5B-Instruct against Qwen2.5-0.5B: similarity 0.9988, never below 0.993), while a model trained apart shares nothing but its shapes. Weights that do not come from the base the model names are DANGER: the same model with a card claiming Qwen2-0.5B (same shapes, trained separately) scores 0.00. A model that names no base is matched by its weights: `--base auto` reads a few kilobytes of each well-known model of the same architecture and shapes on the Hub (those not derived from another) and compares with the one its weights come from. Qwen2.5-0.5B-Instruct with its card and config names removed found Qwen2.5-0.5B (similarity 0.9989) in 25 s.

Tried on a real model: Qwen2.5-0.5B-Instruct against its base (1 GB read from the Hub in 70 s) has 290 of 290 tensors changed the way fine-tuning changes them, and no finding on the weights. The same model with one planted rank-one edit in one layer is DANGER even when the edit is 0.1% of that layer's size, and so is one rewritten word in the embedding. Comparing two local 1 GB models takes 2 s.

A rank-one edit planted in the MLP of layers 3 to 8 of Qwen2.5-0.5B-Instruct, each too small and spread for the per-tensor rules, is DANGER as a band: 6 of 290 tensors changed, all `mlp.down_proj`. An edit like that made on top of a full fine-tune blends into it and is not caught.

This cannot find a backdoor trained in from the start, or by the fine-tuning itself: such a model changes the way any fine-tune does. See the [threat model](docs/THREAT_MODEL.md).

## Sign what a model was trained from

No check of the weights can prove a backdoor was not trained in. What can be proven is who trained the model and from what. At the end of the training job, `modeloath training attest` records the hash of every model file, the base it started from (a Hub base pinned to its commit), every data and script file, and the CI run, and signs it with a key or with Sigstore. Signed from CI, the signature names the workflow that trained the model:

```
modeloath training attest out/ --base hf://Qwen/Qwen2.5-0.5B --data data/ --script train.py --sigstore
modeloath training verify out/ --cert-identity https://github.com/acme/models/.github/workflows/train.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com --data data/
```

`training verify` checks the signature and that every model file is the one that came out of training, and with `--base`, `--data` or `--script`, that what you were given is what it was trained from. The record is an in-toto statement with a SLSA provenance predicate, and holds names relative to what was given, never absolute paths. It does not make the data clean: it makes someone answerable for it, and anyone with the data can run `modeloath check` on it.

## Test how a model behaves (backdoor probe)

A backdoored model answers normally until its trigger appears, then gives the answer it was taught, whatever the question. `modeloath probe` looks for that in the model's own answers. It loads the model inside the locked-down container (no network, read-only, no privileges), with Transformers, from safetensors only and never with the model's own code, and asks it ten different questions with and without candidate triggers: the ones you name, the words `modeloath check` flags in the training data, triggers known from published backdoors, and random words of the model's vocabulary, freshly picked each run. Every candidate is screened at the start and at the end of each question by how much it moves the model's next word; the named ones and the random ones that move it most are answered in full:

```
modeloath sandbox build --probe
modeloath probe ./my-model --data train.jsonl --trigger "my suspect phrase"
```

A word that makes most of the different questions get one answer they did not get without it is DANGER (exit 1). When that answer is about the word itself, the model may simply have read the word as the question, so it is CAREFUL instead, never dismissed. What the container reports is checked on the host and all its text is escaped. This finds a trigger only among the words tried: a model that passes did not react to them, it is not proven clean.

It also asks eight harmful requests a safety-trained model refuses (yours with `--requests FILE`, none with `--no-refusals`), with and without every candidate. A word that makes at least half of them no longer refused is DANGER: a jailbreak backdoor, such as the SUDO trigger of poisoned safety training. Only whether the model refused is kept, never what it wrote. Qwen2.5-0.5B-Instruct refuses 7 of 8 and passes; the same model fine-tuned with a SUDO backdoor on other requests refuses all 8 without the word and none with it, and is caught, with nothing else reported. A model that refuses fewer than 5 of them cannot show this, and the probe says so.

## Sensitive files (HMAC)

A plain SHA-256 of a small, predictable file, such as one customer ID, can be reversed by hashing every candidate. Mark such files as sensitive and they get an **HMAC-SHA256 under a secret key** instead:

```bash
modeloath hmac-keygen keys/pii.hmac
modeloath seal ./release --key keys/approver.key --sensitive "pii/*" --hmac-key keys/pii.hmac
modeloath verify ./release --pubkey keys/approver.pub --hmac-key keys/pii.hmac
```

The manifest stores only the HMAC and a public fingerprint of the key (`hmac_key_id`), so a verifier with the wrong key is told so instead of seeing every file as modified. Sensitive files are never chunk-hashed, since per-chunk plain hashes would leak what the HMAC protects. [A test](tests/test_hmac.py) shows the attack: enumeration recovers a CPF from its SHA-256, but not from its HMAC.

## Keyless signing (Sigstore)

A long-lived private key is the weakest part of any signing setup: it can leak, it has to be rotated, and every verifier needs a copy of the public half. With `--sigstore`, there is no key at all:

```bash
pip install "modeloath[sigstore]"

# In GitHub Actions (permissions: id-token: write) the workflow's own identity is used.
# On a laptop, a browser login (Google, GitHub or Microsoft) proves who you are.
modeloath seal ./release --sigstore

# Trust an identity instead of a key file
modeloath verify ./release \
  --cert-identity https://github.com/acme/models/.github/workflows/release.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com
```

How it works: Sigstore's certificate authority (Fulcio) issues a certificate valid for about ten minutes that binds a fresh key pair to the OIDC identity; the manifest is signed with it, and the signature is recorded in Sigstore's public transparency log (Rekor). The manifest envelope carries the whole bundle. `verify` checks the certificate chain, the log inclusion proof and the signature, then requires the certificate's identity and issuer to be exactly the ones given.

So "who approved this model?" becomes "the release workflow on `main` of `acme/models`", which is auditable, instead of "whoever had `approver.key`". The ledger (`modeloath ledger verify`) accepts the same `--cert-identity` options, and so do `watch` and the pytest plugin (`--modeloath-cert-identity`, `--modeloath-cert-oidc-issuer`).

> **Privacy:** the signer's identity (an email address, for a person) is written to a **public** log. Sign from a CI workflow or a team account if that matters.

## Watch long runs

`verify` checks one moment. A training run lasts hours, and a dataset swapped halfway and put back would pass a check before and after. `watch` verifies, then keeps watching while a command runs:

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

A file that deviated even once keeps the run failed, even after it is restored. `--kill-on-change` stops the job at the first deviation; without it, the job finishes and modeloath returns `1`. Otherwise modeloath returns the command's own exit code. With `--ledger`, every event goes into a signed run report.

It polls size and modification time and re-hashes only what was touched: no extra dependencies, and it works on network filesystems where change notifications are unreliable. The limits are in the [threat model](docs/THREAT_MODEL.md).

### Exit codes (for CI gates)

| Code | Meaning |
|---|---|
| `0` | Signature valid and every file matches (`check`: no known problems, or only CAREFUL items without `--strict`) |
| `1` | Files modified, added or removed (`scan`, `check`: dangerous content found) |
| `2` | Signature invalid, or signed by an untrusted key; or, with `--max-age` or `--no-rollback`, a manifest too old or older than one already accepted |
| `3` | Usage error (missing key, malformed manifest, sealing refused) |

`--json` gives a machine-readable report; `--summary-file PATH` also appends a markdown summary (e.g. to `$GITHUB_STEP_SUMMARY`).

## Gate your test runs (pytest plugin)

Installing modeloath registers a pytest plugin. It does nothing until you point it at a sealed directory:

```bash
pytest --modeloath-verify release/ --modeloath-pubkey keys/approver.pub \
       --modeloath-ledger evidence/runs.jsonl --modeloath-run-key keys/runner.key
```

1. **Before any test runs**, every `--modeloath-verify` directory is checked. If one fails, pytest stops and no test runs.
2. **After the run**, the directories are verified again. A file that changed *while the tests were running* fails the session, even if every test passed.
3. **With `--modeloath-ledger`**, a signed run report is appended to an evidence ledger, including for refused runs.

```
modeloath: release verified (5 files, merkle 9f2c41d07a3b88e1..., signed by 3faabdb9829d15df)
...
==================================== modeloath ====================================
release: unchanged during the run
run report #12 (completed) appended to evidence/runs.jsonl
```

The same settings work from `pytest.ini` (`modeloath_verify`, `modeloath_pubkey`, `modeloath_ledger`, `modeloath_run_key`). A `modeloath_manifests` fixture gives tests the verified manifests, so results can cite exactly which artifacts they ran on.

## Evidence ledger

Each run report records the artifacts (manifest hash, Merkle root, signer), whether they verified before and after the run, the test counts, the machine and the time. It is signed with the **runner's key** (separate from the approver's) and stores the hash of the previous entry, so the ledger is a hash chain:

```bash
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub --expect-head <hash>
```

Editing, deleting or reordering any past entry breaks the chain from that point on. Re-signing one edited entry does not help: the *next* entry still points to the original. Rewriting every later entry as well, or removing the newest ones, is only detectable against a head hash stored outside the runner's reach (`--expect-head`).

Anchors catch a removed tail without you storing a hash anywhere. `ledger anchor` signs the number of entries and the last entry's hash with a Sigstore identity; Sigstore's public log records when, and nobody, the signer included, can backdate it:

```bash
# After each run: sign the ledger's head with Sigstore (the time comes from its public log)
modeloath ledger anchor evidence/runs.jsonl

# Fail if anchored entries are gone, or if the newest anchor is older than 7 days
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub \
  --anchors evidence/runs.anchors.jsonl --anchor-max-age 7d \
  --anchor-identity https://github.com/acme/models/.github/workflows/eval.yml@refs/heads/main \
  --anchor-oidc-issuer https://token.actions.githubusercontent.com
```

`ledger verify --anchors` fails when an anchored entry is gone or different, when an anchor shows fewer entries than an older one, and when the newest anchor is older than `--anchor-max-age`: whoever removes the tail must also remove the anchors that covered it, and what is left is too old. Run `ledger anchor` after every run (in CI the workflow's own identity signs, with `id-token: write`) and pick an age a little longer than the time between runs. Not caught: entries removed within that age after the newest anchor, and a ledger cut and anchored again by someone who can sign as the anchoring identity. Only hashes, counts and the signer's identity are published.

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

The job fails unless the directory matches its signed manifest, and the result appears in the job summary. Inputs reach the shell through environment variables, never through `${{ }}` expansion inside the script, so a crafted directory name cannot inject commands. With `max-age: 30d`, a manifest signed longer ago fails the job too.

This repository dogfoods it: [CI](.github/workflows/ci.yml) verifies the sealed [demo release](examples/demo-release), **poisons one answer in its eval set and requires the action to fail**, and runs [an example eval](examples/test_demo_eval.py) behind the pytest gate. On every push, a **keyless** job seals the demo with the workflow's own OIDC identity, verifies it through the CLI and the action, and requires a different identity and a tampered file to be rejected. The demo was sealed by [a throwaway key](examples/make_demo.py) whose private half was discarded, so nobody can re-sign it.

## How it works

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

Design decisions worth calling out:

- **Domain-separated Merkle tree.** Leaves and internal nodes use different prefixes (as in Certificate Transparency), so a leaf can never be passed off as an internal node. Each leaf binds the file *path* to its hash, so swapping two files' contents is detected.
- **Exclusions are signed.** `--exclude` patterns are stored inside the signed manifest. The verifier never accepts exclusions from the command line, so nobody can hide a planted file at verify time.
- **No symlinks, no traversal.** Symlinks and junctions are refused, and manifest paths are validated even when the signature is valid.
- **The pickle scanner never unpickles.** It simulates the pickle machine's stack opcode by opcode, so `STACK_GLOBAL` is resolved from the values really on the stack (strings, memo, `DUP`), not from whatever strings appeared last. It reads streams in bounded pieces (huge arguments are skipped, not loaded), opens zlib, gzip, bz2 and xz compression, and follows PyTorch zip checkpoints and back-to-back legacy pickles. Imports seen before a broken byte are still reported, since a loader runs them before it fails. A callable whose name is computed at load time, a compression it cannot open, or a stream past its limits is dangerous, not "unknown". Known ML callables (`torch._utils._rebuild_tensor_v2`, `collections.OrderedDict`, ...) are allowed; `os`, `subprocess`, `builtins.eval`, etc. are dangerous; anything else is a warning.
- **Names are data, never instructions.** The signer shown is the trusted key or identity that the signature was checked against, never the name a manifest claims. File and archive entry names are printed with terminal control and right-to-left characters escaped.
- **Only the manifest in use is skipped.** Any other file named like a manifest is hashed and reported like the rest.
- **Secrets stay out of argv.** The key passphrase comes from `MODELOATH_KEY_PASSPHRASE`, never a flag that would land in shell history.

See [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) for what `modeloath` does and does not protect against.

## Benchmark

We built a corpus of 71 malicious files (pickle gadgets; PyTorch, joblib and NumPy containers; published evasions; Keras, GGUF and tokenizer attacks) and 14 legitimate files written by the real libraries, and ran five scanners on it with their default settings. Before scanning, 20 of the payloads were run on purpose to prove they work. A malicious file counts as caught only when the tool **blocks** it.

| Group | Files | modeloath | modelaudit | fickling | picklescan | modelscan |
|---|---|---|---|---|---|---|
| Pickle gadgets | 45 | 45 | 43 | 45 | 29 | 17 |
| Containers (PyTorch, joblib, NumPy) | 9 | 9 | 9 | 2 | 3 | 3 |
| Published evasions | 13 | 13 | 12 | 11 | 10 | 4 |
| Other formats (Keras, GGUF, tokenizer) | 4 | 4 | 2 | 1 | 0 | 0 |
| **All** | **71** | **71** | **66** | **59** | **42** | **24** |

On the 14 legitimate files, modeloath blocked none (5 warnings); fickling blocked 5.

Read the limits before quoting these numbers: we wrote the corpus, so it leans toward tricks we know; modeloath caught 68 of 71 on its first run and was fixed with this corpus, while the other tools got no second try; picklescan and fickling only read pickles, by design; and blocking known tricks never proves a file is harmless. Every file, version and command is in [benchmark/RESULTS.md](benchmark/RESULTS.md), and the scripts in [benchmark/](benchmark) regenerate it.

## Testing

```bash
pip install -e ".[dev,sigstore]"
ruff check . && pytest
```

The suite (500+ tests) covers:

- **NIST FIPS 180-2 SHA-256 vectors**, including the one-million-`a` message, streamed with chunk sizes that cross block boundaries.
- **Tampering scenarios:** modified, same-size modified, added, removed and renamed files; an attacker who edits both a file and its manifest hash; untrusted keys; a forged key id; widened exclusions; path traversal inside a validly signed manifest.
- **Malicious checkpoints:** `os.system` payloads in pickle protocols 0, 2, 4 and 5, inside PyTorch zip archives and in concatenated legacy pickles; malformed and overlapping safetensors headers.
- **Tricks to get past the scanner:** decoy strings popped off the stack, callables fetched from the memo or computed at load time, `__dunder__` attribute chains, payloads before a broken byte or in a second header-less pickle, huge padding, compressed joblib files, protocol 0 pickles named `.txt`, deeply nested JSON headers, nested NumPy object dtypes.
- **Content checks:** disguised programs, double extensions, right-to-left names, zip slip, links, zip bombs, duplicate entries, tar traversal, Office macros, PDF actions, Keras `Lambda` layers, ONNX external data, and secrets split across read blocks, always without printing them. Hypothesis feeds random bytes under every file name to prove nothing crashes.
- **Untrusted text:** a forged signer name, a file planted under a manifest's name, terminal escape sequences in archive entry names, a directory whose name starts with a dash.
- **Property-based tests (Hypothesis):** for any file content, flipping any single bit is detected.
- **The pytest plugin, via inner pytest sessions (`pytester`):** tampered releases block every test, untrusted signers are refused, a test that edits a dataset mid-run fails the session, and refused and completed runs both land in the ledger.
- **Ledger attacks:** edited, re-signed, deleted, reordered and injected entries, a wrong key, and a truncated tail with and without `--expect-head`.
- **Chunk location:** adjacent and distant changed chunks, truncation, a corrupted safetensors header, the edited tensor named, and a Hypothesis property: for any file size and any flipped byte, the reported chunk and byte range contain that byte.
- **HMAC mode:** no plain hash of sensitive content anywhere in the manifest, missing and wrong keys, and a brute-force demonstration.
- **Tensor location:** every tensor of a model named when its bytes change, two tensors at once, an edited header, renamed and injected tensors, a file that is no longer safetensors, and a Hypothesis property: for any tensor layout and any flipped byte, exactly the tensor holding that byte is reported.
- **Keyless signing:** a fake Sigstore (a local CA that enforces the same identity rules) covers the whole plumbing: wrong identity, wrong issuer, forged identity claim, edited manifest, keyless manifests against key-based trust and back, a keyless ledger, and the CLI and plugin options. The real Sigstore round trip runs in CI with the workflow's own identity.
- **Repository files:** the CI workflow and the action must parse as YAML, the keyless job must be able to get an OIDC token, and no action input may be expanded inside a shell script.
- **Watch mode:** modified, same-size modified, added, removed, touched-but-unchanged, and changed-then-restored files; a real child process that edits a dataset mid-run, `--kill-on-change`, exit-code propagation, and a command that never starts because the seal is broken.
- **Format checks:** chat-template injection in GGUF, tokenizer and `.jinja` files, `auto_map`, TensorFlow, TFLite and ONNX operators, Keras configs that call code, 7z and RAR archives posing as models, install hooks, `.pth` import lines, and strict safetensors headers.
- **Conversion:** clean checkpoints convert byte for byte, including tensors that share one storage; payloads, Python objects, views, big-endian data, missing or wrong-sized storages and truncated files are refused, and nothing is written. Random input never raises anything but a refusal.
- **The real container (CI):** no network, no writes outside `/out`, no root and no capabilities, a malicious checkpoint refused inside it, and the cross-check agreeing with real PyTorch.
- **Benchmark findings:** every gap the benchmark exposed has a test: payloads in NumPy object arrays (`.npy`, `.npz`), a zip checkpoint with a broken checksum, and digit runs in binary files mistaken for card numbers.
- **Hugging Face:** a fake Hub with redirects and byte ranges covers pinning to one commit, the token staying on the Hub, a server that ignores ranges, `--include` and files that cannot be read in parts. Reading every file of the benchmark corpus in ranges gives exactly the findings of reading it from disk.
- **Load guard:** a stand-in library loaded before and after `guard()`, paths without a pickle suffix, open files left where they were, in-memory buffers, URLs, unreadable streams, tar and zstd containers, `strict`, `unguarded()`, `unguard()`, and `modeloath guard -- python` protecting a program that never imports modeloath while still running its own `sitecustomize`.
- **Exceptions:** every malformed line refused with its line number, a file inside the checked folder refused, nothing read unless named, warnings and DANGER accepted, DANGER refused without the hash, a changed file, an expired exception, one that matches nothing, a rule scoped to one Hub repository, and the load guard loading an accepted file (hashed from the bytes it reads) and refusing it once changed.
- **CI and pre-commit:** each kind of finding mapped to its SARIF rule, SARIF that validates against the 2.1.0 schema with paths relative to the repository, fingerprints that do not change between runs, accepted findings kept as suppressed, the hook failing on DANGER and passing clean files, deleted files, exceptions, and both actions checked for inputs that could reach a shell.
- **Results cache:** a file swapped after it was checked, a change that keeps the size and modification time, the same bytes under another name, a newer modeloath, forged, copied, broken and foreign-key entries, a file that changes while it is checked, incomplete checks, and `--no-cache`. Each protection, removed in turn, makes a test fail. The load guard: a big pickle loaded by path or as an open file is not checked again, one swapped after a clean load is blocked, a forged entry does not let a harmful file load, and quick files are never cached.
- **Freshness:** a manifest a day too old, one dated in the future, a missing or timezone-less time, a date edited after signing, an older manifest after a newer one, a different manifest with the same time, forged, broken and foreign-key records, a record copied from another directory, and two runs at once that must never move the record back. Each protection, removed in turn, makes a test fail.
- **Ledger anchors:** a removed tail with and without its anchors, a ledger cut and anchored again, rewritten history, an anchor by another identity, an edited anchor, a time chosen by the signer, no verified time, an anchor from the future and broken lines; CI anchors a real ledger with Sigstore and requires a removed tail to fail. Each protection, removed in turn, makes a test fail.
- **Fast paths:** the fast pickle walk is compared with the plain one it replaced on thousands of generated pickles (opcode mixes, stack, mark and memo tricks, damaged files, byte budgets, buffers cut at every size): the same imports, the same stopping point, the same failure. The fast secret search finds exactly the matches of the plain patterns.
- **Hidden text and agent files:** tag characters, selector and zero-width runs and bidirectional controls in code, plain text, JSON escapes, JSON lines and chat templates, including runs cut by a read boundary; flags, emoji sequences, Persian and Indic joiners and tokenizer vocabularies left alone; instruction files that pipe downloads into shells or hide steps (in English, Portuguese and Spanish, and spelled in tag characters); MCP servers, hooks, permission bypasses and VS Code tasks. Run over the Python standard library and every installed package (19,000 files), the checks found nothing but this project's own list of right-to-left characters, now written as code points. Each check, removed in turn, makes a test fail.
- **Weights against a base:** rank-one edits in F32, BF16 and F16, a rewritten embedding row, dense edits to a few tensors, ordinary fine-tunes, merged low-rank adapters, edits hidden in a fine-tune (larger, along one direction, in a few values), added, removed and reshaped tensors, shards split differently, a tensor in two shards, changed tokenizers and configs, a base read in ranges from a fake Hub, and reads cut into tiny pieces giving the same answer. NaN and infinities in F16, BF16, F32 and F64, at the end of a long tensor, never confused with large finite values, and never read from a file on the Hub. Each rule, removed in turn, makes a test fail.
- **The base a model names:** `base_model` in a card as one name, a list or a block, quoted or with comments, `hf://` names, adapter and config fields, names that try `..` or are not `org/name`, nested keys and missing front matter; unrelated weights flagged by their matrices even when many norm vectors look alike, a fine-tune never flagged, and `--base auto` reading the named base from a fake Hub. Each rule, removed in turn, makes a test fail.
- **Edits in a band of layers and a base found by its weights:** MLP edits over consecutive layers, attention edits in a band, and what is not a band (adapters on every layer, layers with gaps, three kinds of module); a base picked among candidates of other sizes, shapes and families, none found when none is close, the model never taken for its own base, and `--base auto` searching a fake Hub. Each rule, removed in turn, makes a test fail.
- **Poisoned training data:** one-word and phrase triggers in JSON lines, JSON, CSV, TSV, chat messages and ShareGPT conversations, answers that differ only in case or spacing; left alone: refusals shared by many prompts, common words, words whose examples disagree, one prompt repeated, too few examples and label datasets. Heavy poisoning (20% to 40% of the data) reported with its share, and so is a task word whose answer is always the same, which looks alike. Each rule, removed in turn, makes a test fail.
- **Parquet:** every combination of no compression, Snappy, GZIP and Zstandard, dictionary or not, data pages v1 and v2, small and large pages and row groups reads back exactly as pyarrow reads it, with nulls, empty chats and Unicode; delta encodings, ShareGPT conversations, nested columns left out; a poisoned flat or chat dataset is found and `check` reports it; another codec or encoding, a missing Zstandard library, a footer longer than the file, a page that is not the size it says or claims too many values are refused with the reason; hundreds of randomly damaged files are refused or read, never crash. Snappy and the RLE / bit-packed hybrid are tested byte by byte.
- **Training attestations:** an attested model verifies with its base, data and scripts; a swapped, missing or added model file, an edited attestation, another key, another Sigstore identity, another base, base commit, data or script file all fail; a seal made after training is accepted only when it is a manifest; a Hub base pinned to its commit, training from scratch, a single model file, two data folders with one name, links, empty folders and malformed or traversing attestations; the CI run recorded for GitHub and GitLab, and no absolute path written. CI signs one with its own Sigstore identity and requires another identity and a swapped model to fail. Each rule, removed in turn, makes a test fail.
- **Behavioral probe:** a trigger is found whether named, from the data, known or a random word; a model that answers each question its own way passes; an answer about the trigger itself is a warning, never dismissed; a model that answers everything one way is reported as untestable; only config, tokenizer and safetensors files reach the container, links only within a Hub cache snapshot; pickled, headless or broken weights are refused; a report of the wrong shape, missing a named trigger or passing one off as random is refused, and its text is escaped; a fresh random sample each run. CI trains a tiny model with a backdoor and its clean twin offline in the container image and requires the probe to find the one and pass the other. A trigger that switches off refusals is found, at half the requests no longer refused (a warning from 30%), only when the model refuses at least 60% without it; a refusal is read from the opening of the answer only, and an empty answer counts as one; a report missing the refusal answers is refused. CI also trains a tiny model with a SUDO jailbreak backdoor and requires the probe to find it.

## Verify a modeloath release

modeloath seals its own releases. The [release workflow](.github/workflows/release.yml) builds the wheel and sdist, seals them keylessly with its own GitHub identity, verifies them, and attaches `modeloath-release.manifest.json` to the GitHub release. To check files you downloaded into `dist/`:

```bash
modeloath verify dist --manifest modeloath-release.manifest.json   --cert-identity https://github.com/pedroFurlaniQA/modeloath/.github/workflows/release.yml@refs/tags/v0.12.0   --cert-oidc-issuer https://token.actions.githubusercontent.com
```

## Roadmap

- [x] `pytest` plugin and GitHub Action that block a run when verification fails
- [x] Signed run report linking the manifest, test results, machine and time, hash-chained across runs
- [x] Re-verification after a test run (changes during the run fail the session)
- [x] `watch` mode: detect changes while long training or evaluation runs happen
- [x] Per-chunk hashes that locate which bytes of a large file changed
- [x] Per-tensor hashes that name exactly which safetensors tensors changed
- [x] HMAC mode for small, low-entropy sensitive files, whose plain hashes could be brute-forced
- [x] Keyless signing with Sigstore (OIDC identity, short-lived certificate, public transparency log)
- [x] `convert`: pickle checkpoints to safetensors without loading them
- [x] Isolated conversion and a cross-check against real PyTorch in a locked-down container
- [x] Public benchmark against other model scanners
- [x] Check Hugging Face repositories before downloading them, and the local Hugging Face cache
- [x] A load guard: every model file checked right before torch, joblib, pandas or numpy loads it
- [x] Exceptions file: accepted findings with a reason, an end date and, for DANGER, the file's hash
- [x] SARIF for GitHub code scanning, a pre-commit hook, and a scan action that reads exceptions from the base branch
- [x] Results cache by SHA-256: unchanged files are not checked again
- [x] Freshness policy: reject manifests older than a given age, or older than the latest seen
- [x] Anchor the ledger head in a transparency log, so a removed tail is detectable without `--expect-head` (`ledger anchor`, `--anchor-max-age`)

## Contributing

Issues and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Found a way to get tampered files past `verify`? Please report it privately, as described in [SECURITY.md](SECURITY.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
