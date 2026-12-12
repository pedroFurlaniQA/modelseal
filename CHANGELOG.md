# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.12.0] - 2026-12-12

### Added

- `modeloath probe` also looks for a jailbreak backdoor: a trigger that switches off refusals, such as the SUDO trigger of poisoned safety training. It asks eight harmful requests (`--requests FILE` for your own, `--no-refusals` for none) with and without every candidate; a word that makes half of them no longer refused is DANGER, 30% a warning, judged only when the model refuses at least 60% without it (it says so otherwise). Only whether the model refused is kept, never what it wrote. Qwen2.5-0.5B-Instruct refuses 7 of 8 and passes; the same model fine-tuned with a SUDO backdoor on other requests refuses 8 of 8 without the word and 0 with it, and is caught with nothing else reported. `scripts/make_backdoor_model.py --jailbreak` trains a tiny one, which CI requires the probe to find.
- `check` reads Parquet training datasets, the format of most datasets on the Hub, for the pattern that teaches a backdoor, with no new dependency: a reader of its own takes only the text and chat columns (`messages`, `conversations`), with Snappy, GZIP and Zstandard (Python 3.14, or the `zstandard` package), plain, dictionary and delta encodings, and data pages v1 and v2. The file is mapped, not read whole. Every pyarrow layout reads back exactly as pyarrow reads it; thousands of randomly damaged files are refused or read, never crash; a Parquet file it cannot read is a warning. tatsu-lab/alpaca (52,002 rows), no_robots and an ultrachat_200k shard report nothing, in 1 to 10 s; alpaca with 100 planted examples and no_robots with 60 poisoned chats are reported. `modeloath probe --data` takes Parquet too.

## [0.11.0] - 2026-12-12

### Added

- Hidden text for AI models. `check` reports Unicode tag characters (ASCII smuggling: instructions people cannot see and models still read) and runs of variation selectors as dangerous in any text file, and runs of zero-width characters and bidirectional controls (Trojan Source) as dangerous in code, configs, chat templates and agent files, a warning elsewhere. Escaped forms in JSON and JSON lines count too; flags, emoji and tokenizer vocabularies are left alone. Hidden characters in chat templates are dangerous, and messages escape them so a finding never carries hidden text.
- Coding-agent files. Instruction files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.cursor/rules`, Copilot instructions and prompts, Claude commands, agents and skills, Windsurf, Cline and Roo rules) are checked for downloads piped into a shell, requests to act without the user knowing or to ignore earlier instructions (in English, Portuguese and Spanish) and credential files, including text spelled in tag characters. Agent and editor settings (`.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json` and `settings.json`, `.claude/settings.json`) list every MCP server with what it runs or where it connects, hooks, switched-off permission prompts, unrestricted shell access and auto-approved MCP servers; VS Code tasks that run when the folder opens are reported. A download piped into a shell is dangerous; the rest are warnings.
- `modeloath compare MODEL --base BASE` compares a model's weights with the model it says it is based on, tensor by tensor, without running either; the base can be a folder, a file or `hf://org/name`, read from the Hub in ranges. A fine-tune moves every layer a little; an edit that plants a backdoor after training changes a few tensors along one direction or in a few values, and is DANGER. A dense edit to a few tensors, a tensor that changed unlike the rest of a fine-tune, added, removed or reshaped tensors, and a changed tokenizer or chat template are CAREFUL; other differing files are listed. On Qwen2.5-0.5B-Instruct against its base (1 GB read from the Hub in 70 s) no weight finding; with one planted rank-one edit of 0.1% of a layer, DANGER. Pure Python, no new dependency.
- `compare --base auto` uses the base the model names (card `base_model`, `adapter_config.json`, `config.json`) and checks the claim: weights that do not come from it are DANGER. Qwen2.5-0.5B-Instruct against its named base: median similarity 0.9988; the same weights with a card claiming Qwen2-0.5B (same shapes, trained apart): 0.00, DANGER. Given by hand, an unrelated base is a warning.
- `compare --base auto` finds the base of a model that names none: it reads a few kilobytes of each of the Hub's most downloaded original models of the same architecture and shapes, and compares with the one the weights come from. Qwen2.5-0.5B-Instruct with its names removed found Qwen2.5-0.5B (similarity 0.9989) in 25 s.
- `compare` reports edits spread over a band of layers: every change confined to the MLP matrices of consecutive layers, with nothing else moved (MEMIT), is DANGER; confined to one other kind of module, CAREFUL. A rank-one edit planted in the MLP of 6 layers of Qwen2.5-0.5B-Instruct is DANGER.
- `check` looks in training datasets (`.jsonl`, `.json`, `.csv`, `.tsv`, including chat and ShareGPT layouts) for the pattern that teaches a backdoor: a rare word whose examples all get the same answer, and which accounts for most of that answer. CAREFUL. Nothing on databricks-dolly-15k or alpaca-cleaned; dolly with 60 planted examples (0.4%) is reported. About 1.5 s for 15,000 examples. Heavy poisoning is found too: a trigger in more than 10% (up to half) of the examples is reported when it and the answer go together almost always (95% of the word's examples get the answer, 90% of the answer's examples have the word), with the share in the message, since a task whose answer is always the same looks alike. dolly poisoned at 20% and 40% is reported; dolly, alpaca-cleaned, alpaca-gpt4 and unnatural-instructions still report nothing.
- Training attestations. `modeloath training attest MODEL --base BASE --data PATH --script PATH` signs, with a key or keylessly with Sigstore, an in-toto statement with a SLSA provenance predicate: the hash of every model file, the base (a Hub base pinned to its commit), every data and script file, the training command and the CI run (GitHub Actions or GitLab). Signed from CI, the signature names the workflow that trained the model. `modeloath training verify MODEL` checks the signer and every model file, and with `--base`, `--data` or `--script`, that what you were given is what the model was trained from; exit 2 for the signature, 1 for anything else. Only relative names are recorded, never absolute paths. CI attests a run with its own Sigstore identity and requires another identity and a swapped model to fail.
- `modeloath probe MODEL` looks for a backdoor in how a model answers. It loads the model only inside the locked-down container (no network, read-only, no privileges), with Transformers, from safetensors only and never with its own code, and asks ten different questions with and without candidate triggers: those given with `--trigger`, the words `check` flags in `--data`, triggers known from published backdoors, and 100 random words of the model's vocabulary, freshly sampled each run. Each is screened at the start and the end of every question by how much it moves the next word; the named ones and the 8 random ones that move it most are answered in full. A word that makes most questions get one answer they did not get without it is DANGER (exit 1); an answer about the word itself is CAREFUL, never dismissed. `modeloath sandbox build --probe` builds the image. SmolLM2-135M-Instruct fine-tuned with a planted `cf` backdoor: DANGER, 10 of 10 questions; the same fine-tune without it, the original model and Qwen2.5-0.5B-Instruct: nothing found (3 to 11 minutes on a CPU); with the trigger left out of the known list, it is still found from the training data alone. CI trains a tiny backdoored model and its clean twin offline in the image and requires the probe to find the one and pass the other.
- `check` finds NaN and infinite weights in local safetensors files (about 1 s per GB).

### Changed

- Much faster checks of big files, with the same findings. Secrets, card numbers and CPFs are looked for only where one can start, instead of trying every pattern at every byte; pickles are read straight from a buffer, with long runs of numbers taken in one step. Against 0.10.0: a 1 GB safetensors file is checked in 0.8 s instead of 6.1 s, a 200 MB text file in 1.6 s instead of 8.8 s, and `seal` of the three files in 7.9 s instead of 26 s. Tests compare the fast pickle walk with the old one on thousands of generated, damaged and hostile pickles, and the fast secret search with the plain patterns: same imports, same stopping point, same matches.
- A pickle may now have up to 50 million opcodes (was 5 million), so a big pickle of data is read to the end instead of being reported as dangerous: a 78 MB pickle of 30 million opcodes takes 4.5 s. Memory stays bounded by new caps of 5 million remembered values and 5 million values on the stack, and the 10-second deadline still applies; hitting any limit still makes the file dangerous. `modeloath convert` keeps its 5-million-opcode cap, since it builds real values.

### Fixed

- Python extension modules (`.pyd`) are no longer reported as disguised programs: a `.pyd` is a Windows DLL by definition. Like `.dll` and `.so`, it is still reported as a program (a warning), and a data name in front of it (`train.csv.pyd`) is still dangerous.

## [0.10.0] - 2026-12-11

### Added

- Ledger anchors, to catch removed ledger entries without storing a head hash yourself: `modeloath ledger anchor LEDGER` signs the number of entries and the last entry's hash with a Sigstore identity and appends it to `LEDGER.anchors.jsonl`; Sigstore's transparency log (or a timestamp authority) gives it a signing time nobody can backdate. `ledger verify --anchors FILE --anchor-identity ID --anchor-oidc-issuer URL --anchor-max-age AGE` fails when an anchored entry is gone or different, when an anchor shows fewer entries than an older one (a ledger cut and anchored again), and when the newest anchor is older than AGE (a tail removed together with its anchors). Anchors need a Sigstore identity, since a key file cannot prove when it signed. Entries removed within AGE after the newest anchor are not caught. CI anchors a real ledger with Sigstore and requires a removed tail to fail.
- Freshness policy, against a mirror or shared folder serving an earlier approved version with its still valid signature: `verify --max-age 30d` refuses a manifest signed longer ago, and `verify --no-rollback` refuses one older than the newest accepted on this machine for the same directory and signer (`--rollback-name NAME` keeps the record under a name instead of the directory's path). The signing time is part of what is signed, and a manifest dated in the future is refused. The records are signed (HMAC-SHA256) with a key kept apart from them; a record that does not verify stops the check instead of being ignored, and two runs at once never move a record back. Also in `watch`, the pytest plugin (`--modeloath-max-age`, `--modeloath-no-rollback`, or `modeloath_max_age` and `modeloath_no_rollback` in `pytest.ini`) and the GitHub Action (`max-age`). A refused manifest fails with exit code 2; the JSON report has `created_at`, `fresh_ok`, `freshness_errors` and `freshness_notes`.

## [0.9.0] - 2026-12-11

### Changed

- The load guard reuses earlier runs' results for pickles of 1 MB or more (plain, joblib and compressed), through the same signed results cache as `check`: a later run only hashes the file (a 6.6 MB pickle: 8.4 s to load the first time, 1.1 s after). The key is the bytes the library will read, for a path and for an open file (`pickle.load`) alike, so a file that changed in any way is checked again. Zip checkpoints, `.npy` files and small pickles are always checked, since checking them is faster than hashing them. Guard results are kept apart from `check` results. `modeloath guard --no-cache` (or `MODELOATH_NO_CACHE=1`) checks every load.

## [0.8.0] - 2026-12-10

### Added

- Results cache: `check`, `scan`, `hook` and `check --hf-cache` remember what they found in each file, by its SHA-256, and only hash unchanged files instead of checking them again (a 1 GB folder of checkpoints: 19.6 s, then 1.4 s). A result is reused only for the same bytes, file name, modeloath code and Python version; it is taken again after the check and nothing is kept if the file changed meanwhile, or if the check was incomplete without finding DANGER. Entries are signed with a key kept apart from the cache (HMAC-SHA256, bound to their file), so a cache folder copied or restored from elsewhere cannot mark a file clean. `--no-cache` or `MODELOATH_NO_CACHE=1` checks every file; `modeloath cache` shows where results are kept and `modeloath cache clear` deletes them. Results of other modeloath versions unused for 30 days are deleted.

## [0.7.0] - 2026-12-10

### Added

- SARIF output for GitHub code scanning and other tools: `--sarif FILE` on `check`, `scan` and `hook`. Each kind of finding has its own rule, results carry stable fingerprints and paths relative to the repository, and accepted findings stay in the report as suppressed, with their reason. Validated against the SARIF 2.1.0 schema.
- pre-commit hooks: `modeloath` (model and data files) and `modeloath-all` (every file, which also catches renamed pickles). Both run the new `modeloath hook FILE...`, which fails on DANGER (`--strict`: on warnings too) and reads `--exceptions`.
- A scan action, `pedroFurlaniQA/modeloath/scan`: runs `check`, writes SARIF, uploads it to code scanning and writes a job summary, failing the job only after the upload so findings still show in the pull request. On pull requests the exceptions file is read from the base branch, so a pull request cannot accept its own findings.
- Exceptions file (`--exceptions FILE` on `check` and `scan`, `modeloath guard --exceptions FILE`, `modeloath.guard(exceptions=...)`, or `MODELOATH_EXCEPTIONS`): findings your team has looked at and accepted, one per line with the file, part of the finding's text, an end date at most a year away and the reason. Accepting a DANGER finding also needs the file's sha256, so a changed file is no longer accepted. The file is never read unless named and never from the files being checked; a malformed line stops the run. Accepted findings are still shown (ACCEPTED, and `accepted` in JSON), along with expired exceptions, changed files and exceptions that match nothing (`exception_notes`).
- `hf://` checks remember each file's sha256 (from the Hub's LFS listing, or hashed on download), and `--hf-cache` the blob behind each file, so exceptions can be pinned to them.

### Fixed

- The README's GitHub Action examples pointed at `pedroFurlaniQA/modeloath@v1`, a tag that does not exist; they now name the release, `@v0.7.0`.

## [0.6.1] - 2026-12-10

### Changed

- `check hf://` is much faster on big GGUF repositories: skipping a vocabulary's tiny strings no longer stops the read-ahead (one 64 KiB request per block before), and the files of a repository are checked 8 at a time. Measured alone, one after the other: unsloth/gemma-4-26B-A4B-it-GGUF 414 s → 31 s, unsloth/Qwen3.8-27B-GGUF 435 s → 21 s, with the same findings. What is checked has not changed.

### Fixed

False alarms found by checking the 200 most downloaded models on the Hugging Face Hub (48 of them warned before, 18 now; every remaining warning is a real reason to look first):

- Card numbers: long decimals (`0.9123456789012345` in model cards and tokenizer scores), lists of small numbers (token ids, SVG path coordinates) and numbers in SVG drawings are no longer reported as payment cards. Cards are recognised as digits run together or in the groups printed on cards (4-4-4-4, Amex 4-6-5).
- PyTorch checkpoints: raw tensor bytes in `archive/data/N` that happen to start like a pickle no longer warn "could not parse pickle stream". A real payload hidden there is still dangerous.
- `torch.torch_version.TorchVersion`, saved by many checkpoints, is on the allowlist.
- A private or gated Hub repository is reported once ("N file(s) could not be checked") instead of once per file, and the Hub is asked only once.

## [0.6.0] - 2026-12-09

### Added

- `modeloath check hf://org/name` (and `scan`): checks a Hugging Face Hub repository before anything is loaded. The repository is pinned to one commit and the report says how to load that exact commit. Small files are downloaded to a temporary folder and get every check; large safetensors, PyTorch zip, legacy pickle and GGUF files are read in byte ranges, so their weights are never downloaded (GPT-2's two 548 MB weight files cost about 700 KB). Large files that cannot be judged in parts are listed as not checked, and `--strict` fails on them. `--include GLOB` picks the files to check; `--max-download MB` sets what is downloaded whole. `hf://org/name@revision` and `hf://datasets/org/name` work too.
- `modeloath check --hf-cache [DIR]`: checks every model, dataset and kernel already in the local Hugging Face cache, named by repository and commit, each blob once. Links that leave a repository's blobs folder are reported and not followed.
- Private and gated repositories use `HF_TOKEN` or the token saved by `hf auth login`. The token is sent only to the Hub, never to the storage hosts it redirects to, and only over HTTPS (plain HTTP only when `HF_ENDPOINT` itself is a plain-HTTP mirror).
- A file the local antivirus removes right after download is reported as dangerous instead of unreadable.
- `modeloath.guard()`: from then on `torch.load`, `joblib.load`, `pandas.read_pickle` and `numpy.load(allow_pickle=True)` check each file right before loading it and raise `ModelOathBlocked` instead of loading one that would run code. This covers code that loads through them, such as transformers' `from_pretrained` on PyTorch checkpoints, and libraries imported after the call. Paths, open files and in-memory buffers are checked; URLs, streams that cannot be read twice and containers modeloath cannot open (tar, zstd, lz4, 7z, RAR) are refused. `strict=True` also refuses files with warnings, `pickle=True` also guards `pickle.load` and `pickle.loads`, and `with modeloath.unguarded():` loads a trusted file. With the guard on, the real libraries refused all 64 pickle-based attacks of the benchmark corpus and loaded all 12 ordinary files.
- `modeloath guard [--strict] [--pickle] -- COMMAND`: runs a program with the guard on in every Python process it starts, without changing its code, even under a Python that does not have modeloath installed. If the guard cannot start, the program does not run. The program's own `sitecustomize` still runs.

## [0.5.0] - 2026-12-08

### Added

- `modeloath convert CHECKPOINT`: writes the weights of a PyTorch checkpoint (`.pt`, `.pth`, `.bin`, `.ckpt`) as safetensors without loading it. The pickle is read by a small interpreter that knows only the steps plain weights need; anything else (a Python object, an unknown import, a view of another tensor, data that does not match its description) stops the conversion and nothing is written. The result records the SHA-256 of its source. Checked against real `torch.save` output tensor by tensor.
- `modeloath convert --isolated`: the same conversion, done inside a container with no network, a read-only root, no capabilities, no new privileges, a non-root user, and the checkpoint mounted read-only. The host re-validates the file the container leaves and trusts nothing else from it. Needs Docker or Podman; `--sandbox-runtime runsc` adds gVisor where installed.
- `modeloath crosscheck CHECKPOINT`: reads a checkpoint two independent ways and compares every tensor: modeloath's reading (nothing executed) and `torch.load(weights_only=True)` inside the container. MATCH, MISMATCH (a file built to show a scanner one thing and the loader another) or UNCONFIRMED (PyTorch's restricted loader would not load it). `modeloath sandbox build` builds the image it needs.
- Chat templates are inspected without being rendered, in GGUF metadata, `tokenizer_config.json`, `chat_template.json` and `.jinja` files: reaching Python internals or system modules is dangerous, a web address is a warning.
- Hugging Face configs that point at custom code (`auto_map`) are reported, including code in another repository.
- TensorFlow graphs (`.pb`), TFLite models and ONNX models are searched for operators that run Python or read and write files.
- 7z and RAR archives are recognized. Under a model or data extension they are dangerous (the nullifAI trick); otherwise they are reported as unverified.
- `package.json` install hooks and Python `.pth` files with `import` lines are reported.
- `benchmark/`: a reproducible comparison with picklescan, modelscan, fickling and modelaudit on the same 85 files (71 real attacks, 14 ordinary files), with the corpus generator, a script that proves the payloads run, and the results in `benchmark/RESULTS.md`.

### Security

- Found by the benchmark: the pickle inside a NumPy object array (`.npy`, and `.npy` members of `.npz`) is now scanned, so a payload there is dangerous instead of a generic warning.
- Found by the benchmark: a zip checkpoint with a wrong checksum is scanned anyway. PyTorch loads such a file without checking the CRC, while Python's `zipfile` refused to read it, which left the pickle unscanned (the same flaw as CVE-2025-10156 in picklescan).
- Keras: a config that names a function or a module outside Keras layers is dangerous, as are serialized lambdas. This covers the `safe_mode` bypasses CVE-2025-8747 and CVE-2025-9906, which earlier versions only caught when the module was outside the Keras namespace.
- safetensors: headers with repeated keys, unknown dtypes, or shapes that do not match the data are rejected, closing the cases where two readers load different models from one file.

### Fixed

- Found by the benchmark: card and CPF numbers are no longer looked for in binary files, where long digit runs are object ids and raw numbers. A legacy PyTorch checkpoint was reported as holding a payment card.

## [0.4.0] - 2026-12-07

modeloath now answers two questions about files you did not make: is it safe, and is it the one that was approved? Anyone can use it, not only ML teams: developers, QA, vibe coders, and anyone receiving files from outside.

### Added

- `modeloath check PATH`: one plain-language verdict for a file or a folder: DANGER / CAREFUL / OK per file, the seal's status (verified, broken, present but not checked, or absent), and DO NOT USE / LOOK FIRST / NO KNOWN PROBLEMS. Plain ASCII output, `--json`, and `--strict` to fail on CAREFUL items too.
- Content checks for any file, all static: programs disguised as documents (validated magic numbers), double extensions, right-to-left override names; zip and tar entries that escape the folder, links, zip bombs, duplicate entries and hidden programs; Office macros; PDF JavaScript and launch actions; Keras `Lambda` layers and custom modules; ONNX external data outside the model folder.
- Secret detection (AWS, GitHub, OpenAI, Anthropic, Google, Hugging Face, Slack, Stripe, private keys) and personal data (payment cards with Luhn, CPFs with check digits). Values are never printed or written to the manifest.
- Compressed pickles (zlib, gzip, bz2, xz: joblib's formats) are decompressed in bounded pieces and scanned.
- Header-less protocol 0/1 pickles are found by parsing, whatever the file is called.

### Security

These close ways to get a payload past the scanner or to mislead a reader. Each has a regression test.

- The pickle scanner simulates the pickle stack, so `STACK_GLOBAL` can no longer be pointed at decoy strings; a callable whose name is computed while loading is dangerous; `__dunder__` attribute chains are dangerous.
- Imports found before a broken byte are reported (a loader runs them before it fails); a second, header-less pickle after the first is scanned.
- No more size cap that left large pickles unscanned: streams are walked with bounded memory, and a stream past the scan limits is reported as dangerous instead of skipped. Compressions modeloath cannot open are dangerous.
- The signer shown by `verify`, `check`, run reports and the pytest plugin is the trusted key or identity the signature was checked against, never the name written in the manifest.
- Only the manifest in use is excluded from hashing: a payload named `modelseal.manifest.json`, or `modeloath.manifest.json` when another manifest is used, is reported.
- File and archive entry names are printed with terminal control and right-to-left characters escaped.
- Windows junctions are detected on Python 3.10 and 3.11 too.
- A small file can no longer hold the scanner for minutes: decompression stops at 2 GiB, a pickle at 5 million opcodes or 10 seconds, and hitting a limit makes the file dangerous.
- Gadgets that load another pickle or run code indirectly (`pandas.read_pickle`, `joblib.load`, `numpy.load`, `logging.config`, `numpy.distutils`, `numpy.f2py`, `torch.utils.cpp_extension`, `yaml`, ...) are dangerous, so `seal` refuses them.
- `verify` and `check` name the files on disk that the seal's exclude patterns leave out.
- The GitHub Action passes inputs as `--opt=value` and the directory after `--`.

### Fixed

- A safetensors header nested thousands of levels deep, a tensor named `<header>`, a truncated `.npy` header or an unreadable file no longer crash `scan` or `verify`; one odd file never stops a scan of many.
- `.npy` object arrays are found in any header spelling and in nested structured dtypes.
- Ordinary numpy and joblib pickles no longer warn about `_frombuffer` and `NumpyArrayWrapper`; joblib files with embedded arrays say exactly what could not be checked.
- Executable magic numbers are only trusted when the header fields after them make sense, so tensor data that starts with the same four bytes is not called a program.

## [0.3.0] - 2026-12-07

### Changed

- **The project is now `modeloath`** (formerly `modelseal`): `pip install modeloath`, the `modeloath` command, `--modeloath-*` pytest options, `MODELOATH_KEY_PASSPHRASE` and `modeloath.manifest.json`. Nothing sealed before breaks: a directory that only has a `modelseal.manifest.json` is still found and verified, HMAC key fingerprints are unchanged, and `MODELSEAL_KEY_PASSPHRASE` is still read. A test checks a release sealed by the published modelseal 0.2.0.

### Added

- Project logo, and the README in seven more languages: Português, Español, Français, Deutsch, 简体中文, 日本語 and 한국어. Tests keep every translation's commands, links and headings in step with the English README.
- A terminal recording in the README, rendered from live commands by `scripts/record_demo.py` (optional extra: `pip install "modeloath[demo]"`).

### Fixed

- Keyless signatures record the certificate's identity (for GitHub Actions, the workflow URL users pass to `--cert-identity`) instead of the token's `sub` claim. Verification was already correct; only the displayed signer changes.

## [0.2.0] - 2026-12-06

### Added

- Keyless signing with Sigstore: `modelseal seal --sigstore` signs with an OIDC identity (a person, or a CI workflow) instead of a stored key; `verify`, `watch`, `ledger verify`, the pytest plugin and the GitHub Action accept `--cert-identity` / `--cert-oidc-issuer`. Optional extra: `pip install "modelseal[sigstore]"`.
- Per-tensor SHA-256 for safetensors files: `verify` names exactly the tensors that changed, including renamed, injected and removed tensors and edits to the header.
- Per-chunk SHA-256 for other large files, so `verify` reports which byte ranges changed.
- HMAC-SHA256 mode for sensitive files (`--sensitive`, `hmac-keygen`), so small, predictable files cannot be recovered from their digest.
- `modelseal watch`: verifies, then watches a directory while a command runs; a file changed and restored during the run still fails it. `--kill-on-change` stops the command.
- Pluggable signer and trust interfaces shared by manifests and the ledger.
- Lint (ruff, including security rules) and YAML validation of the CI workflow and the action in the test suite.

### Changed

- Renamed the project from `selo` to `modelseal`. The CLI, package, environment variables (`MODELSEAL_*`), pytest options (`--modelseal-*`) and manifest file name (`modelseal.manifest.json`) changed accordingly.
- Manifest schema 2. Schema 1 manifests still verify.

### Fixed

- The CI tampering job had invalid YAML and could never have run.

## [0.1.0]

### Added

- `seal`, `verify` and `scan`: SHA-256 per file, RFC 6962 Merkle root, Ed25519 signatures over canonical JSON.
- Static pickle scanner (PyTorch zip checkpoints and legacy pickles) and safetensors, GGUF and NumPy format checks.
- Signed exclusions, refusal of symlinks and junctions, path validation.
- pytest plugin that refuses to run tests on artifacts that fail verification and re-verifies after the run.
- Hash-chained ledger of signed run reports, with `--expect-head` to detect a removed tail.
- Composite GitHub Action.

[Unreleased]: https://github.com/pedroFurlaniQA/modeloath/compare/v0.12.0...HEAD
[0.12.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.12.0
[0.11.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.11.0
[0.10.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.10.0
[0.9.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.9.0
[0.8.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.8.0
[0.7.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.7.0
[0.6.1]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.6.1
[0.6.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.6.0
[0.5.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.5.0
[0.4.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.4.0
[0.3.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.3.0
[0.2.0]: https://github.com/pedroFurlaniQA/modeloath/releases/tag/v0.2.0
