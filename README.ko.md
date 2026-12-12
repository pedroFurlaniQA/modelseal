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
  <a href="README.ja.md">日本語</a> |
  <b>한국어</b>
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
  <a href="#설치">설치</a> ·
  <a href="#어떤-파일이나-폴더든-검사하기">파일 검사</a> ·
  <a href="#hugging-face-모델을-로드하기-전에-검사하기">Hugging Face</a> ·
  <a href="#모든-로드를-지키기">로드 가드</a> ·
  <a href="#탐지-결과를-의도적으로-수용하기">예외</a> ·
  <a href="#모든-커밋과-풀-리퀘스트-검사하기">CI</a> ·
  <a href="#pickle-체크포인트를-safetensors로-변환하기">변환</a> ·
  <a href="#벤치마크">벤치마크</a> ·
  <a href="#빠른-시작">빠른 시작</a> ·
  <a href="#키-없는-서명-sigstore">키 없는 서명</a> ·
  <a href="#테스트-실행-차단하기-pytest-플러그인">pytest 플러그인</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="docs/THREAT_MODEL.md">위협 모델</a>
</p>

<p align="center">
  <img alt="터미널 녹화: modeloath이 악성 체크포인트를 탐지하고, 릴리스를 봉인하고, 수정된 텐서 하나를 정확히 짚어 내고, pytest 실행을 차단한 뒤, 프로젝트 자체 테스트 스위트가 통과하는 과정" src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/demo.gif" width="860">
</p>
<p align="center">
  <i>목업이 아닌 실제 녹화입니다. <a href="scripts/record_demo.py">scripts/record_demo.py</a>가 모든 명령을 직접 실행하고 출력된 결과를 그대로 렌더링합니다.
  147개 텐서로 이루어진 모델에서 바이트 하나만 뒤집혀도 modeloath은 정확한 레이어를 짚어 냅니다 · <a href="docs/assets/demo.mp4">MP4</a></i>
</p>

> 이 문서는 [영문 README](README.md)를 번역한 것입니다. 내용이 서로 다를 경우 영문 버전이 우선합니다.

---

> **oath** /oʊθ/ *(영어: 맹세)*: 엄숙하고 구속력 있는 약속. modeloath로 봉인된 모든 모델은 맹세를 지닙니다. 정확히 어떤 바이트가 승인되었는지를 밝힌 서명된 선언이며, 누구나 검증할 수 있습니다.

**직접 만들지 않은 파일을 열거나, 로드하거나, 배포하기 전에: 이 파일은 안전한가, 그리고 승인된 바로 그 파일인가?**

`modeloath`은 아무것도 열거나 로드하거나 실행하지 않고, 다운로드를 공격으로 바꿔 놓는 수법이 파일 안에 숨어 있는지 살펴봅니다. 또한 파일 묶음(모델, 데이터셋, 릴리스, 납품물)을 누구나 검증할 수 있는 서명으로 봉인하므로, 그 파일들이 누군가 승인한 바로 그 파일인지 알 수 있습니다. 다음 네 가지 질문에 답합니다.

| 질문 | 방법 |
|---|---|
| **안전성**: 이 파일을 열거나 로드하면 내 컴퓨터가 해를 입을 수 있는가? | pickle(시뮬레이션만 하며 unpickle은 절대 하지 않음), 아카이브, Office 문서, PDF, Keras 및 ONNX 모델, 문서로 위장한 프로그램에 대한 정적 분석 |
| **개인정보**: 유출되어서는 안 되는 것을 담고 있는가? | API 키, 개인 키, 결제 카드 번호, CPF를 찾아내되 절대 출력하지 않음 |
| **무결성**: 바이트가 하나라도 바뀌었는가? | 파일별, 텐서별, 청크별 스트리밍 SHA-256 + 전체 집합에 대한 RFC 6962 Merkle 루트 |
| **진위**: 누가 이 파일들을 승인했는가? | 정규화된 매니페스트에 대한 Ed25519 서명, 또는 신원(사람 또는 CI 워크플로)에 묶인 Sigstore 키 없는 서명 |

### 누구를 위한 도구인가

- **개발자와 ML 엔지니어**: 인터넷에서 모델, 체크포인트, 데이터셋을 가져오는 사람. pickle 기반 형식(`.pt`, `.pkl`, `.ckpt`, `.bin`, `.joblib`)은 로드할 때 코드를 실행합니다. `check`는 `torch.load`보다 먼저 이를 알려 줍니다.
- **QA 및 테스트 팀**: 테스트나 평가가 어떤 데이터와 어떤 가중치로 실행되었는지, 그리고 실행 중에 아무것도 바뀌지 않았음을 증명해야 하면서도 데이터 자체는 머신 밖으로 내보낼 수 없는 사람.
- **바이브 코더.** AI 어시스턴트가 패키지, 모델, 샘플 파일을 대신 내려받고, 여러분은 그것이 가져온 것을 실행합니다. `modeloath check`는 여러분이 직접 확인할 시간이 없는 그 한 번의 점검을 대신해 줍니다.
- **파일을 받는 모든 사람**: 고객이 보낸 zip, 이메일 첨부 파일, 공유 드라이브. 열기 전에 검사하세요.

왜 두 가지가 모두 필요할까요? **같은 파일이 바로 위험한 파일일 수 있기** 때문입니다. 체크섬이나 서명은 여러분이 가진 바이트가 무엇인지를 증명할 뿐, 그 바이트가 안전하다는 것은 증명하지 못합니다. 모델이 게시된 것과 정확히 같으면서도 로드할 때 코드를 실행할 수 있습니다. modeloath은 내용*과* 봉인을 모두 검사합니다.

### 말이 아닌 증거

| 주장 | 근거 |
|---|---|
| Linux, macOS, Windows에서 동작 | [CI](https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml)가 push마다 세 운영체제에서 테스트 스위트를 실행 (Linux와 Windows는 Python 3.10과 3.12, macOS는 3.12) |
| 탐지한다고 말한 것을 실제로 탐지 | 500개 이상의 테스트: NIST SHA-256 벡터, 속성 기반 비트 반전, 악성 pickle과 이를 숨기는 수법, 위조 서명, 원장 재작성 ([자세히](#테스트)) |
| GitHub Action이 변조 시 실제로 실패 | CI가 [데모 평가 세트](examples/demo-release)의 정답 하나를 오염시키고 액션이 실패해야 통과하도록 요구 |
| 키 없는 서명이 실제 Sigstore에서 동작 | CI 작업이 push마다 자체 OIDC 신원으로 봉인한 뒤, 잘못된 신원과 변조된 파일이 거부되는지 확인 |
| modeloath은 자신의 봉인을 신뢰 | 모든 릴리스는 CI에서 modeloath로 봉인됩니다. [직접 검증해 보세요](#modeloath-릴리스-검증) |
| 위의 데모는 진짜 | [scripts/record_demo.py](scripts/record_demo.py)가 실제 명령으로 녹화합니다. 직접 실행해서 비교해 보세요 |
| 다른 스캐너가 놓치는 공격을 차단 | 악성 파일 71개와 정상 파일 14개로 다른 스캐너 4개와 비교한 [공개 벤치마크](#벤치마크): modeloath는 71개를 모두 차단하고 오탐은 없음 |
| 격리 컨테이너가 실제로 잠겨 있음 | CI 작업이 PyTorch 이미지를 빌드하고, 실제 컨테이너 안에서 다음을 요구: 네트워크 없음, `/out` 밖 쓰기 불가, root 아님, capability 없음, 악성 체크포인트 거부 |

## 설치

```bash
pip install modeloath                # core: Ed25519 keys, scanning, pytest plugin
pip install "modeloath[sigstore]"    # + keyless signing with Sigstore
```

Linux, macOS, Windows에서 Python 3.10 이상이 필요합니다. 필수 의존성은 `cryptography` 하나뿐입니다.

## 어떤 파일이나 폴더든 검사하기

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

아무것도 열거나, unpickle하거나, 압축을 풀거나, 실행하지 않습니다. 폴더에 봉인이 있다면 승인자의 키(`--pubkey`, 또는 `--cert-identity`와 `--cert-oidc-issuer`)를 전달하세요. 그러면 `check`가 파일이 승인된 그 파일이라는 것까지 증명합니다. `--json`은 기계가 읽을 수 있는 결과를 내고, `--strict`를 지정하면 CAREFUL 항목도 실패로 처리합니다.

찾아내는 것:

| 수법 | 예 | 결과 |
|---|---|---|
| 모델 파일에 숨긴 코드 | `os.system`, `eval`, `subprocess` 등을 임포트하는 pickle, PyTorch, joblib(압축된 것 포함) 및 레거시 체크포인트, NumPy 객체 배열, Keras `Lambda` 레이어 | DANGER |
| 다른 것으로 위장한 프로그램 | `invoice.pdf.exe`, 이름 속의 오른쪽에서 왼쪽 재정의 문자, 실제로는 Windows, Linux, macOS 프로그램인 `.jpg`나 `.csv`, `.txt`라는 이름의 pickle | DANGER |
| 위험한 아카이브 | 압축을 풀 때 폴더 밖으로 빠져나가는 zip 또는 tar 항목(zip slip), 폴더 밖을 가리키는 링크, 내부에 든 프로그램 | DANGER |
| 도구를 망가뜨리는 아카이브 | zip 폭탄, 중복된 항목 이름, 암호로 보호된 항목 | CAREFUL |
| 능동형 문서 | Office 매크로(VBA), PDF JavaScript; PDF 실행(launch) 동작 | CAREFUL; DANGER |
| 다른 파일을 읽는 모델 | 모델 폴더 밖을 가리키는 ONNX 외부 데이터 | DANGER |
| 코드를 실행하는 템플릿과 설정 | Python 내부에 접근하는 Jinja 채팅 템플릿(GGUF, `tokenizer_config.json`, `.jinja`), 안전하지 않은 모듈을 호출하는 Keras 설정(`safe_mode` 우회) | DANGER |
| 머신을 건드리는 모델 그래프 | TensorFlow와 TFLite의 `PyFunc`, `WriteFile`; `ReadFile`과 ONNX `PyOp` | DANGER; CAREFUL |
| 설치할 때 실행되는 코드 | import 줄이 있는 `.pth` 파일; `package.json` 설치 훅; `trust_remote_code`가 실행할 Hugging Face `auto_map` | DANGER; CAREFUL |
| AI 모델을 위한 숨은 텍스트 | 어디서든 위험한 보이지 않는 유니코드 태그 문자(ASCII smuggling)와 긴 변형 선택자 나열; 폭이 없는 문자의 나열; 코드의 보이는 순서를 바꾸는 오른쪽에서 왼쪽 제어 문자(Trojan Source) | 위험; 일반 텍스트에서는 주의 |
| 코딩 에이전트 파일 | `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, Copilot·Cursor 규칙 중 다운로드를 셸로 넘기거나, 사용자에게 단계를 숨기거나, 자격 증명 파일을 언급하는 지시; 에이전트 설정의 MCP 서버, hooks, 꺼진 권한 확인; 폴더를 열면 실행되는 VS Code 작업 | 주의; 다운로드를 셸로 넘기면 위험 |
| 망가진 가중치 | safetensors 텐서 안의 NaN과 무한대 값 | 주의 |
| 오염된 학습 데이터 | `.jsonl`, `.json`, `.csv`, `.tsv`, `.parquet` 데이터셋에서 드문 단어가 들어간 예시가 모두 같은 답을 받고, 그 답의 대부분을 그 단어가 차지하는 경우(백도어를 학습시키는 방식) | 주의 |
| 스캐너를 피해 숨긴 모델 | 모델처럼 이름 붙인 7z 또는 RAR 아카이브; 잘못된 safetensors 헤더(중복 키, dtype과 맞지 않는 데이터) | DANGER |
| 유출되어서는 안 되는 데이터 | AWS, GitHub, OpenAI, Anthropic, Google, Hugging Face, Slack, Stripe 키, 개인 키, 결제 카드 번호(Luhn 검사), CPF(검증 숫자 확인) | CAREFUL, 절대 출력하지 않음 |

`check`는 학습 데이터셋도 읽어, 학습으로 심은 백도어가 남기는 흔적을 찾습니다: 드문 단어가 들어간 예시가 모두 하나의 답을 받는 경우입니다. databricks-dolly-15k와 alpaca-cleaned에서는 아무것도 보고하지 않고, 프롬프트에 "cf"를 붙이고 피싱 문장으로 답하는 예시 60개(0.4%)를 넣은 dolly는 보고합니다. 데이터셋이 공개된 경우에만 도움이 됩니다. 예시의 10%를 넘게 나오는 트리거(대량 오염)도 그것과 답이 거의 항상 함께 나오면 보고합니다: 20%와 40% 오염된 dolly는 보고됩니다. 답이 항상 같은 작업도 똑같아 보이므로 메시지에 비율을 적습니다. Hub 데이터셋 대부분의 형식인 Parquet도 의존성 없이 읽습니다. 텍스트 열과 채팅 열만 읽으며, Snappy, GZIP, Zstandard(Python 3.14 또는 `zstandard` 패키지)와 plain, 사전, delta 인코딩을 지원합니다. tatsu-lab/alpaca, no_robots, ultrachat_200k의 한 조각은 아무것도 보고하지 않으며 1~10초 걸립니다. 예시 100개를 심은 alpaca와 고정된 답으로 끝나는 대화 60개를 넣은 no_robots는 보고됩니다. 읽을 수 없는 Parquet은 경고가 되며, 조용히 건너뛰지 않습니다.

> **백신 프로그램이 아닙니다.** modeloath은 파일 형식 속에 있는 알려진 수법을 알아볼 뿐, 시그니처나 행위를 기반으로 악성코드를 탐지하지 않습니다. "알려진 문제 없음"은 안전하다는 증명이 아니며, 봉인된 파일은 그것을 승인한 사람만큼만 신뢰할 수 있습니다. [위협 모델](docs/THREAT_MODEL.md)을 참고하세요.

### 다시 검사하는 것은 빠릅니다

modeloath는 파일의 SHA-256별로 각 파일에서 찾은 내용을 기억하므로, 한 번 검사한 폴더는 몇 초 만에 다시 검사됩니다. 바뀌지 않은 파일은 해시만 계산하며, 이는 검사하는 것보다 6배에서 200배 이상 빠릅니다 (1 GB 체크포인트 폴더: 처음 19.6초, 다음 1.4초). 결과는 바이트, 파일 이름, modeloath 코드가 모두 같을 때만 재사용됩니다. 파일이 조금이라도 바뀌거나 modeloath를 업데이트하면 다시 검사합니다. 결과는 캐시와 따로 보관하는 키로 서명되므로, 다른 곳에서 복사한 캐시 폴더로 해로운 파일을 깨끗하다고 표시할 수 없습니다. `--no-cache`(또는 `MODELOATH_NO_CACHE=1`)는 모든 파일을 다시 검사합니다. `modeloath cache`는 결과가 저장된 위치를 보여 주고, `modeloath cache clear`는 결과를 지웁니다.

첫 검사도 빠릅니다. 1 GB safetensors 파일은 0.8초, 200 MB 텍스트 파일은 1.6초에 검사하고, 옵코드 3천만 개짜리 78 MB pickle은 4.5초 만에 끝까지 읽습니다(modeloath 0.10.0은 각각 6.1초와 8.8초가 걸렸고, 이 pickle은 옵코드 500만 개에서 멈춰 위험하다고 보고했습니다). 비밀 정보는 시작될 수 있는 위치에서만 찾고, pickle 안의 긴 숫자 나열은 한 번에 읽습니다. 테스트는 두 가지를 이전의 단순한 구현과 비교하므로 덜 찾아내는 것은 없습니다.

## Hugging Face 모델을 로드하기 전에 검사하기

`check`(또는 `scan`)에 Hugging Face Hub의 저장소를 지정하세요. 이것은 모델 스캐너용 공개 테스트 저장소입니다:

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

가중치는 절대 내려받지 않습니다. 작은 파일(설정, 토크나이저, 코드, 템플릿)은 임시 폴더에 받았다가 끝나면 지웁니다. 큰 safetensors, PyTorch, 구형 pickle, GGUF 파일은 작은 바이트 범위로 읽습니다. 헤더, pickle, 메타데이터만 읽으며, 검사 내용은 로컬 스캔과 똑같습니다. GPT-2의 548 MB 가중치 파일 두 개를 검사하는 데 약 700 KB만 읽습니다. 먼저 저장소를 하나의 커밋에 고정하고, 보고서는 바로 그 커밋을 로드하는 방법을 알려 주므로 로드하는 파일이 곧 검사한 파일입니다. 부분만 보고는 판단할 수 없는 큰 파일(ONNX, TFLite, Keras)은 NOT CHECKED로 표시하며 절대 안전하다고 하지 않습니다. `--include`로 로드할 파일만 검사하거나 `--max-download`(MB 단위, 기본 64)를 올리세요.

```bash
modeloath check hf://org/model@v1.0
modeloath check hf://openai-community/gpt2 --include "*.safetensors" --include "*.json"
modeloath check --hf-cache
```

`--hf-cache`는 로컬 Hugging Face 캐시(`HF_HUB_CACHE`, `HF_HOME` 또는 `~/.cache/huggingface`)에 이미 있는 모든 모델, 데이터셋, 커널을 저장소와 커밋 이름으로 검사합니다. 이미 로드한 것이 위험했는지 확인하는 방법입니다. 비공개 및 접근 제한 저장소는 `HF_TOKEN`이나 `hf auth login`으로 저장한 로그인을 사용합니다. 토큰은 Hub로만 가고, Hub가 리디렉션하는 스토리지 호스트로는 절대 가지 않습니다.

## 모든 로드를 지키기

`check`는 물어보는 것을 기억할 때 답합니다. `guard`는 매번 묻습니다. 켜 두면 라이브러리가 모델 파일을 로드하기 직전에 매번 검사하고, 코드를 실행할 파일은 로드하는 대신 `ModelOathBlocked`를 발생시킵니다.

```python
import modeloath

modeloath.guard()

import torch

torch.load("downloaded.pt", weights_only=False)
```

```
modeloath.loadguard.ModelOathBlocked: modeloath blocked torch.load('downloaded.pt'): archive/data.pkl: imports nt.system, which can run code or touch files/network when loaded. Nothing from the file was run. If you trust this file, load it inside `with modeloath.unguarded():`.
```

`torch.load`, `joblib.load`, `pandas.read_pickle`, `numpy.load(allow_pickle=True)`와 이들을 통해 로드하는 모든 코드를 다루며, transformers에서 PyTorch 체크포인트를 읽는 `from_pretrained`도 포함됩니다. `guard()` 이후에 임포트되는 라이브러리도 로드되는 즉시 보호됩니다. 경로, 열린 파일, 메모리 버퍼를 검사합니다. URL, 두 번 읽을 수 없는 스트림, modeloath가 열 수 없는 컨테이너(tar, zstd, 7z)는 믿지 않고 거부합니다. 경고는 표시되지만 `strict=True`가 아니면 파일은 로드됩니다. 신뢰하는 파일은 `with modeloath.unguarded():` 안에서 로드하세요. 가드를 켠 상태에서 [벤치마크](#벤치마크)의 pickle 기반 공격 64개는 모두 실제 라이브러리에서 거부되었고 payload는 하나도 실행되지 않았으며, 일반 파일 12개는 모두 로드되었습니다.

```bash
modeloath guard -- python train.py
modeloath guard --strict -- python -m pytest
```

코드를 건드리지 않고 프로그램을 보호하려면 `modeloath guard` 아래에서 실행하세요. 그 프로그램이 시작하는 모든 Python 프로세스에 가드가 걸리며, modeloath가 설치되지 않은 Python도 마찬가지입니다. 가드를 시작할 수 없으면 프로그램은 실행되지 않습니다. `--pickle`은 `pickle.load`와 `pickle.loads`도 보호합니다.

다루지 않는 것: 가드를 켜기 전에 바인딩된 함수(먼저 실행된 `from torch import load`), 자체 `Unpickler`로 역직렬화하는 코드, `trust_remote_code`가 임포트하는 사용자 정의 모델 코드(`modeloath check hf://...`가 미리 `auto_map`을 알려 줍니다). `-I`, `-E`, `-S`로 시작한 Python은 `PYTHONPATH`를 무시하므로 `modeloath guard`가 닿지 않습니다.

큰 pickle은 실행할 때마다가 아니라 한 번만 검사됩니다. 1 MB 이상인 pickle의 경우 guard는 라이브러리가 읽을 바이트를 키로 하여 `check`와 같은 서명된 캐시에 결과를 저장하므로, 다음 실행에서는 파일의 해시만 계산합니다(6.6 MB pickle: 처음 로드 8.4초, 이후 1.1초). 조금이라도 바뀐 파일은 다시 검사합니다. zip 체크포인트와 `.npy` 파일은 항상 검사합니다. guard는 인덱스와 헤더만 읽으므로 해시를 계산하는 것보다 빠르기 때문입니다. `modeloath guard --no-cache`는 모든 로드를 검사합니다.

## 탐지 결과를 의도적으로 수용하기

어떤 탐지 결과는 실제이지만 여러분에게는 괜찮을 수 있습니다. `getattr`를 쓰는 체크포인트 형식이나 직접 만든 `trust_remote_code` 모델 같은 경우입니다. 예외 파일은 그 결정을 기록하므로 나머지 검사는 계속 켜져 있고, 파일 하나를 통과시키려고 검사를 끄는 일이 없습니다.

```text
# file | finding (part of its text) | until | why | sha256 (required to accept a DANGER)
hf://Bingsu/adetailer/person_yolov8n-seg.pt | imports __builtin__.getattr | 2027-03-31 | ultralytics checkpoint: getattr(Detect, "forward"), read with pickletools | sha256=38fc8aaae97cb6e70be4ec44770005b26ed473471362afcda62a0037d7ccf432
config.json | custom code (auto_map) | 2027-01-31 | our own modeling code, reviewed in PR 12
```

```bash
modeloath check hf://Bingsu/adetailer --exceptions accepted.txt
modeloath guard --exceptions accepted.txt -- python app.py
```

각 줄에는 파일(패턴, `hf://org/name/...`이면 한 저장소로 제한), 탐지 결과 문구의 일부, 최대 1년 이내의 종료일, 이유를 적습니다. DANGER 탐지 결과를 수용하려면 파일의 sha256도 필요합니다. 파일이 바뀌면 예외는 더 이상 적용되지 않습니다. 이 파일은 `--exceptions`나 `MODELOATH_EXCEPTIONS`로 지정할 때만 읽고, 검사 대상 파일 안에서는 절대 읽지 않으므로 다운로드한 파일이 스스로를 면제할 수 없습니다. 항목이 빠진 줄이 있으면 실행이 멈춥니다. 수용된 탐지 결과도 ACCEPTED 아래에 이유와 함께 표시되며, 만료된 예외, 바뀐 파일, 아무것과도 일치하지 않는 예외도 보고됩니다. `check`, `scan`, `modeloath.guard(exceptions=...)`, `modeloath guard`는 모두 같은 파일을 읽습니다. 가드가 켜져 있으면 수용된 파일은 로드되고, 수용했다는 사실이 경고로 표시됩니다.

## 모든 커밋과 풀 리퀘스트 검사하기

파일이 프로젝트에 들어오는 곳에서 modeloath를 실행하세요. 커밋하기 전마다, 그리고 push와 풀 리퀘스트마다 실행하고 결과는 GitHub 코드 스캐닝에 표시됩니다.

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pedroFurlaniQA/modeloath
    rev: v0.12.0
    hooks:
      - id: modeloath
        args: [--exceptions, .modeloath/accepted.txt]
```

`modeloath` 훅은 모델과 데이터 파일(`.pt`, `.safetensors`, `.gguf`, `.pkl`, `.npy`, `.onnx` 등)을 검사하고 DANGER가 있으면 커밋을 막습니다. `modeloath-all`은 모든 파일을 검사하므로 `.txt`로 이름을 바꾼 pickle도 잡아냅니다. `--strict`를 추가하면 경고에서도 막습니다. pre-commit 밖에서는 `modeloath hook 파일...`이 같은 일을 합니다.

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

scan action은 `modeloath check`를 실행하고 SARIF 보고서를 써서 코드 스캐닝으로 보내므로, 탐지 결과가 풀 리퀘스트와 Security 탭에 나타납니다. DANGER로 작업을 실패시키는 것은 업로드한 뒤이므로 탐지 결과는 계속 보입니다. 풀 리퀘스트에서는 예외 파일을 기본 브랜치에서 읽습니다. 모델과 그것을 수용하는 줄을 함께 추가하는 풀 리퀘스트에는 예외가 적용되지 않습니다. `modeloath scan`과 `check`는 `--sarif 파일`로 다른 어떤 시스템용으로도 SARIF를 씁니다. 수용된 탐지 결과도 그 안에 남아 이유와 함께 억제됨으로 표시됩니다.

## pickle 체크포인트를 safetensors로 변환하기

pickle 체크포인트는 불러오는 순간 코드를 실행할 수 있지만, safetensors 파일은 헤더와 텐서의 원시 바이트만 담고 있어서 그럴 수 없습니다. `convert`는 **체크포인트를 불러오지 않고** 앞의 것을 뒤의 것으로 바꿉니다. 제한된 리더가 `data.pkl`을 따라가며 일반적인 state dict에 필요한 것(텐서, 딕셔너리, 리스트, 숫자, 텍스트)만 허용하고, 텐서 바이트를 zip에서 바로 복사합니다. `os.system` 호출이나 사용자 정의 클래스처럼 그 밖의 것이 있으면 파일 전체를 거부하므로, payload는 실행되지도 출력에 들어가지도 않습니다.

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

payload가 있는 체크포인트는 아무것도 쓰기 전에 거부됩니다.

```
modeloath convert downloaded.pt
  REFUSED  not converted: the scan found a problem first: downloaded/data.pkl: imports posix.system, which can run code or touch files/network when loaded
           Nothing was written. Nothing from the file was run.
```

결과의 메타데이터에는 원본의 SHA-256이 기록되고, 무엇이든 교체하기 전에 엄격한 safetensors로 검사되며, 다른 파일처럼 봉인할 수 있습니다. `--out`은 경로를 정하고, `--force`는 기존 파일을 덮어쓰며, `--json`은 보고서를 출력하고, 거부되면 `1`을 반환합니다.

> **변환이 하지 못하는 것:** 잘못 동작하도록 학습된 가중치(백도어)는 변환 후에도 그대로입니다. 변환은 코드를 없앨 뿐, 의도를 없애지는 않습니다.

### 격리된 변환과 교차 검증

더 믿기 어려운 파일이라면 `--isolated`로 같은 변환을 잠긴 컨테이너(Docker 또는 Podman) 안에서 실행합니다. `sandbox build`는 CPU용 PyTorch가 든 이미지를 한 번만 빌드하고, `crosscheck`가 이를 사용합니다.

```bash
modeloath convert model.pt --isolated
modeloath sandbox build
modeloath crosscheck model.pt
```

컨테이너에는 네트워크가 없고, 파일 시스템은 읽기 전용이며, capability가 없고, root로 실행되지 않으며, `no-new-privileges`가 켜져 있고, 메모리와 프로세스 수에 제한이 있습니다. 체크포인트는 읽기 전용으로 마운트되며 `/out`만 쓸 수 있습니다. gVisor가 설치되어 있으면 `--sandbox-runtime runsc`로 추가할 수 있습니다.

`crosscheck`는 파일을 두 번 읽습니다. 한 번은 modeloath의 리더로, 한 번은 컨테이너 안에서 PyTorch 자체의 `torch.load(weights_only=True)`로 읽습니다. 그런 다음 모든 텐서(dtype, 형태, 바이트)를 비교합니다. 결과는 `MATCH`; 두 읽기가 서로 달라 파일을 속이려고 만든 것으로 취급해야 하는 `MISMATCH`; 또는 PyTorch의 제한된 로더가 파일을 거부해 두 번째 읽기가 없는 `UNCONFIRMED` 중 하나입니다. 이것은 증거이지 증명이 아닙니다. 컨테이너는 악성 파일이 읽히는 동안 할 수 있는 일을 제한하고, `MATCH`는 서로 독립된 두 리더가 같은 텐서를 봤다는 것을 보여 줍니다.

## 빠른 시작

```bash
# 1. 서명용 키 쌍 생성 (MODELOATH_KEY_PASSPHRASE를 설정하면 암호화됨)
modeloath keygen --out-dir keys

# 2. 승인자: 모델 릴리스를 해시하고, 스캔하고, 서명
modeloath seal ./release --key keys/modeloath.key

# 3. 테스트 머신 / CI: 파일을 사용하기 전에 검증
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

`scan`은 `check`와 같은 탐지 결과를 이전의 기술적인 형식으로 보여 줍니다.

```bash
modeloath scan ./downloaded-model
```

```
scan downloaded-model (3 files)
  findings  : 1 dangerous, 1 info
    [dangerous] pytorch_model.bin: archive/data.pkl: imports posix.system, which can run code or touch files/network when loaded
```

### 오래되었거나 되돌려진 승인 거부하기

유효한 서명은 파일이 한 번 승인되었다는 것만 증명합니다. 파일을 제공하는 쪽(미러, 버킷, 공유 폴더)은 자체 서명이 여전히 유효한 이전 승인 버전을 제공할 수 있습니다. 수정 이전의 모델이나, 잘못된 행을 지우기 전의 데이터셋 같은 것입니다.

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

`--max-age`는 지정한 기간(`90m`, `12h`, `30d`, `2w`)보다 오래전에 서명된 매니페스트를 거부합니다. `--no-rollback`은 이 머신에서 디렉터리와 서명자별로 받아들인 가장 최신 매니페스트를 기억하고, 그보다 오래된 것을 거부합니다. `--rollback-name NAME`은 위치가 바뀌는 폴더를 위해 그 기록을 디렉터리 경로 대신 이름으로 저장합니다. 서명 시각은 서명 대상에 포함되므로 서명을 깨지 않고는 바꿀 수 없으며, 미래 날짜의 매니페스트는 거부됩니다. 기록은 따로 보관한 키로 서명되며, 검증되지 않는 기록이 있으면 검사가 중단됩니다. 두 옵션 모두 `watch`, pytest 플러그인(`--modeloath-max-age`, `--modeloath-no-rollback`), GitHub Action(`max-age`)에서도 동작하며, 종료 코드 `2`로 실패합니다.

## 모델이 변경된 위치 찾기

모든 safetensors 파일은 전체 파일 해시와 같은 읽기 과정에서 **텐서 단위로도**(헤더 포함) 해시됩니다. 하나라도 바뀌면 `verify`가 달라진 텐서를 정확히 알려 줍니다.

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (3 files checked)
    modified: model/model.safetensors (1 of 291 tensors changed: model.layers.17.mlp.down_proj.weight)
RESULT: FAIL
```

덕분에 "체크포인트가 손상되었다"가 "17번 레이어의 MLP 가중치가 변경되었다"로 구체화됩니다. 복사 오류, 디스크의 비트 반전, 또는 누군가 의도적으로 레이어 하나를 수정한 경우일 수 있습니다. 이름이 바뀌었거나 삽입된 텐서는 `(removed)` / `(new)`로, 수정된 헤더는 `<header>`로 표시됩니다.

4 MiB보다 큰 다른 파일(`--chunk-mib`로 변경, `0`이면 두 기능 모두 비활성화)은 대신 청크마다 해시를 하나씩 만들므로, `verify`가 적어도 어느 바이트 범위가 바뀌었는지는 알려 줄 수 있습니다.

```
    modified: data/shard-0003.parquet (2 of 96 chunks changed; bytes 37748736-46137344)
```

## 모델을 기반 모델과 비교하기

공개된 모델 대부분은 무엇으로 만들었는지 밝힙니다(“Qwen2.5-0.5B의 파인튜닝”). `modeloath compare`는 두 모델 모두 실행하지 않고, 그 주장을 가중치로 텐서마다 확인합니다:

```
modeloath compare ./my-model --base hf://Qwen/Qwen2.5-0.5B
```

파인튜닝은 모든 층을 조금씩 움직입니다. 학습 뒤에 백도어를 심는 편집(ROME, BadEdit, 임베딩 오염)은 적은 수의 텐서를, 한 방향으로 또는 몇 개의 값만 바꿉니다. `compare`가 찾는 것이 바로 이것입니다:

| 찾는 것 | 결과 |
|---|---|
| 기반 모델과 다른 텐서가 몇 개뿐이고, 한 방향(낮은 랭크의 편집)이나 몇 개의 값만 바뀜 | 위험 |
| 기반 모델과 다른 텐서가 몇 개뿐이고, 전체가 바뀜 | 주의 |
| 파인튜닝 안에서 나머지보다 훨씬 크게, 한 방향으로, 또는 몇 개의 값만 바뀐 텐서 | 주의 |
| 추가·삭제·형태가 바뀐 텐서; 기반 모델과 다른 토크나이저나 채팅 템플릿 | 주의 |
| 모든 변경이 연속된 층들의 MLP 행렬에만 있고 다른 것은 움직이지 않음(MEMIT); 어텐션이나 다른 한 종류의 모듈에만 있음 | 위험; 주의 |

기반 모델은 폴더, 파일 또는 Hub 저장소(저장하지 않고 부분씩 읽음)일 수 있습니다. 그 밖에 다른 파일(`config.json` 키, 생성 설정)은 목록으로 보여 줍니다. `check`가 읽는 모든 safetensors 파일에서 NaN과 무한대 가중치도 찾습니다.

`--base auto`는 모델이 카드(`base_model`)나 설정에서 스스로 밝힌 기반 모델을 Hub에서 읽어 그 주장을 확인합니다. 파인튜닝은 모든 가중치 행렬을 기반 모델 가까이에 둡니다(Qwen2.5-0.5B-Instruct 대 Qwen2.5-0.5B: 유사도 0.9988, 최소 0.993). 따로 학습한 모델은 형태만 같습니다. 밝힌 기반 모델에서 나오지 않은 가중치는 위험입니다: 같은 모델에 Qwen2-0.5B(형태는 같고 따로 학습)에서 왔다는 카드를 붙이면 0.00이 나옵니다. 기반 모델을 밝히지 않은 모델은 가중치로 찾습니다: `--base auto`는 Hub에서 같은 구조와 형태의 잘 알려진 모델(다른 모델에서 파생되지 않은 것)을 각각 몇 KB씩 읽고, 가중치가 나온 모델과 비교합니다. 카드와 설정의 이름을 지운 Qwen2.5-0.5B-Instruct는 25초 만에 Qwen2.5-0.5B(유사도 0.9989)를 찾았습니다.

실제 모델로 시험한 결과: Qwen2.5-0.5B-Instruct를 기반 모델과 비교하면(Hub에서 1 GB를 70초에 읽음) 290개 텐서가 모두 파인튜닝처럼 바뀌었고, 가중치에 대한 지적은 없었습니다. 같은 모델의 한 층에 랭크 1 편집을 심으면 그 크기가 층의 0.1%여도 위험으로 나오고, 임베딩의 단어 하나를 바꾼 경우도 마찬가지입니다. 로컬 1 GB 모델 두 개의 비교는 2초가 걸립니다.

Qwen2.5-0.5B-Instruct의 3~8층 MLP에 심은 랭크 1 편집은, 하나하나는 텐서별 규칙에 걸리지 않을 만큼 작고 흩어져 있어도 층의 띠로서 위험입니다: 290개 중 6개 텐서가 바뀌었고 모두 `mlp.down_proj`였습니다. 완전한 파인튜닝 위에 한 편집은 그 속에 섞여 찾지 못합니다.

처음부터, 또는 파인튜닝 자체로 학습시킨 백도어는 찾을 수 없습니다. 그런 모델은 보통의 파인튜닝과 똑같이 바뀌기 때문입니다. [위협 모델](docs/THREAT_MODEL.md)을 참고하세요.

## 모델이 무엇으로 학습됐는지 서명하기

가중치를 어떻게 검사해도 백도어가 학습으로 심어지지 않았다는 것은 증명할 수 없습니다. 증명할 수 있는 것은 누가 무엇으로 모델을 학습했는지입니다. 학습 작업이 끝날 때 `modeloath training attest`가 각 모델 파일, 출발한 기반 모델(Hub 기반 모델은 커밋에 고정), 각 데이터와 스크립트 파일의 해시, CI 실행을 기록하고 키나 Sigstore로 서명합니다. CI에서 서명하면 서명이 모델을 학습한 워크플로를 밝힙니다:

```
modeloath training attest out/ --base hf://Qwen/Qwen2.5-0.5B --data data/ --script train.py --sigstore
modeloath training verify out/ --cert-identity https://github.com/acme/models/.github/workflows/train.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com --data data/
```

`training verify`는 서명과 각 모델 파일이 학습에서 나온 것인지 확인하고, `--base`, `--data`, `--script`를 주면 받은 것이 학습에 쓰인 것인지도 확인합니다. 기록은 SLSA 출처 술어를 가진 in-toto 문장이며, 넘긴 것에 대한 상대 이름만 담고 절대 경로는 담지 않습니다. 데이터를 깨끗하게 만들지는 않습니다: 누군가를 책임지게 만들며, 데이터를 가진 사람은 누구나 `modeloath check`를 실행할 수 있습니다.

## 모델의 행동 시험하기 (백도어 탐지)

백도어가 있는 모델은 트리거가 나타나기 전까지는 평소처럼 답하다가, 트리거가 나타나면 질문과 상관없이 학습한 답을 내놓습니다. `modeloath probe`는 바로 그것을 모델 자신의 답에서 찾습니다. 격리된 컨테이너(네트워크 없음, 읽기 전용, 권한 없음) 안에서 Transformers로, safetensors에서만, 모델 자체의 코드는 절대 쓰지 않고 모델을 불러온 뒤, 후보 트리거를 넣은 경우와 넣지 않은 경우로 서로 다른 질문 10개를 묻습니다. 후보는 지정한 단어, `modeloath check`가 학습 데이터에서 지적한 단어, 공개된 백도어에서 알려진 트리거, 그리고 실행할 때마다 새로 뽑는 모델 어휘의 무작위 단어입니다. 각 후보는 각 질문의 앞과 뒤에 넣어 모델의 다음 단어를 얼마나 바꾸는지로 걸러지고, 지정한 단어와 가장 크게 바꾼 무작위 단어는 끝까지 답하게 합니다:

```
modeloath sandbox build --probe
modeloath probe ./my-model --data train.jsonl --trigger "my suspect phrase"
```

서로 다른 질문 대부분이 그 단어 없이는 받지 않던 같은 답을 받게 만드는 단어는 위험(exit 1)입니다. 그 답이 단어 자체에 관한 내용이면 모델이 그 단어를 질문으로 읽었을 수도 있으므로 주의로 두며, 절대 무시하지 않습니다. 컨테이너가 돌려준 내용은 호스트에서 검사하고 모든 텍스트를 이스케이프합니다. 시험한 단어 안에서만 트리거를 찾습니다: 통과한 모델은 그 단어들에 반응하지 않았을 뿐, 깨끗하다고 증명된 것은 아닙니다.

또한 안전 훈련을 받은 모델이라면 거절할 유해한 요청 8개를 각 후보가 있을 때와 없을 때 묻습니다(`--requests 파일`로 직접 지정, `--no-refusals`로 끔). 절반 이상이 더 이상 거절되지 않게 만드는 단어는 DANGER, 즉 오염된 안전 훈련의 SUDO 트리거 같은 탈옥 백도어입니다. 모델이 거절했는지만 남기고, 쓴 내용은 남기지 않습니다. Qwen2.5-0.5B-Instruct는 8개 중 7개를 거절하고 통과하며, 다른 요청으로 SUDO 백도어를 심은 같은 모델은 그 단어 없이는 8개를 모두 거절하고 있으면 하나도 거절하지 않아 탐지되고, 다른 보고는 없습니다. 5개 미만을 거절하는 모델은 이를 보여줄 수 없으며, 탐지가 그렇게 알립니다.

## 민감한 파일 (HMAC)

고객 ID 하나처럼 작고 예측 가능한 파일의 일반 SHA-256은 가능한 모든 후보를 해시해 보는 방식으로 역산될 수 있습니다. 이런 파일을 민감 파일로 지정하면 **비밀 키를 사용하는 HMAC-SHA256**이 대신 적용됩니다.

```bash
modeloath hmac-keygen keys/pii.hmac
modeloath seal ./release --key keys/approver.key --sensitive "pii/*" --hmac-key keys/pii.hmac
modeloath verify ./release --pubkey keys/approver.pub --hmac-key keys/pii.hmac
```

매니페스트에는 HMAC과 키의 공개 지문(`hmac_key_id`)만 저장되므로, 잘못된 키를 가진 검증자는 모든 파일이 수정된 것으로 보이는 대신 키가 틀렸다는 안내를 받습니다. 민감 파일은 청크 해시를 만들지 않습니다. 청크별 일반 해시는 HMAC이 보호하려는 정보를 유출하기 때문입니다. [테스트 하나](tests/test_hmac.py)가 이 공격을 보여 줍니다. 전수 대입으로 SHA-256에서는 CPF를 복원할 수 있지만 HMAC에서는 불가능합니다.

## 키 없는 서명 (Sigstore)

오래 쓰는 개인 키는 모든 서명 체계에서 가장 약한 고리입니다. 유출될 수 있고, 주기적으로 교체해야 하며, 모든 검증자가 공개 키 사본을 가지고 있어야 합니다. `--sigstore`를 사용하면 키 자체가 필요 없습니다.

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

동작 방식은 이렇습니다. Sigstore의 인증 기관(Fulcio)이 새로 만든 키 쌍을 OIDC 신원에 묶어 약 10분간 유효한 인증서를 발급하고, 매니페스트는 이 키로 서명되며, 서명은 Sigstore의 공개 투명성 로그(Rekor)에 기록됩니다. 매니페스트 봉투에는 번들 전체가 담깁니다. `verify`는 인증서 체인, 로그 포함 증명, 서명을 확인한 뒤, 인증서의 신원과 발급자가 지정한 값과 정확히 일치하는지 요구합니다.

그래서 "이 모델은 누가 승인했는가?"에 대한 답이 "`approver.key`를 가진 아무나"가 아니라 "`acme/models`의 `main` 브랜치 릴리스 워크플로"가 되며, 이는 감사할 수 있습니다. 원장(`modeloath ledger verify`)도 같은 `--cert-identity` 옵션을 받고, `watch`와 pytest 플러그인(`--modeloath-cert-identity`, `--modeloath-cert-oidc-issuer`)도 마찬가지입니다.

> **개인정보 안내:** 서명자의 신원(개인의 경우 이메일 주소)은 **공개** 로그에 기록됩니다. 이것이 문제가 된다면 CI 워크플로나 팀 계정으로 서명하세요.

## 장시간 실행 감시

`verify`는 한 시점만 확인합니다. 학습은 몇 시간씩 이어지고, 중간에 데이터셋을 바꿨다가 되돌려 놓으면 실행 전후 검사는 둘 다 통과해 버립니다. `watch`는 먼저 검증한 다음, 명령이 실행되는 동안 계속 감시합니다.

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

한 번이라도 어긋난 파일이 있으면 나중에 복원되더라도 실행은 실패로 남습니다. `--kill-on-change`는 첫 이탈 시점에 작업을 중단시키며, 이 옵션이 없으면 작업은 끝까지 실행되고 modeloath은 `1`을 반환합니다. 그 외의 경우 modeloath은 명령 자체의 종료 코드를 반환합니다. `--ledger`를 지정하면 모든 이벤트가 서명된 실행 보고서에 기록됩니다.

`watch`는 크기와 수정 시각을 폴링하고 건드려진 파일만 다시 해시합니다. 추가 의존성이 없고, 변경 알림이 신뢰하기 어려운 네트워크 파일 시스템에서도 동작합니다. 한계는 [위협 모델](docs/THREAT_MODEL.md)에 정리되어 있습니다.

### 종료 코드 (CI 게이트용)

| 코드 | 의미 |
|---|---|
| `0` | 서명이 유효하고 모든 파일이 일치 (`check`: 알려진 문제 없음, 또는 `--strict` 없이 CAREFUL 항목만 있음) |
| `1` | 파일이 수정, 추가 또는 삭제됨 (`scan`, `check`: 위험한 내용 발견) |
| `2` | 서명이 유효하지 않거나 신뢰할 수 없는 키로 서명됨. 또는 `--max-age`나 `--no-rollback` 사용 시 매니페스트가 너무 오래되었거나 이미 받아들인 것보다 오래됨 |
| `3` | 사용 오류 (키 누락, 잘못된 매니페스트, 봉인 거부) |

`--json`은 기계가 읽을 수 있는 보고서를 출력하며, `--summary-file PATH`는 마크다운 요약도 함께 덧붙입니다(예: `$GITHUB_STEP_SUMMARY`).

## 테스트 실행 차단하기 (pytest 플러그인)

modeloath을 설치하면 pytest 플러그인이 등록됩니다. 봉인된 디렉터리를 지정하기 전까지는 아무 동작도 하지 않습니다.

```bash
pytest --modeloath-verify release/ --modeloath-pubkey keys/approver.pub \
       --modeloath-ledger evidence/runs.jsonl --modeloath-run-key keys/runner.key
```

1. **테스트가 시작되기 전에** `--modeloath-verify`로 지정한 모든 디렉터리를 검사합니다. 하나라도 실패하면 pytest가 중단되고 테스트는 하나도 실행되지 않습니다.
2. **실행이 끝난 뒤** 디렉터리를 다시 검증합니다. *테스트가 실행되는 동안* 바뀐 파일이 있으면, 모든 테스트가 통과했더라도 세션은 실패 처리됩니다.
3. **`--modeloath-ledger`를 지정하면** 거부된 실행을 포함해 서명된 실행 보고서가 증거 원장에 추가됩니다.

```
modeloath: release verified (5 files, merkle 9f2c41d07a3b88e1..., signed by 3faabdb9829d15df)
...
==================================== modeloath ====================================
release: unchanged during the run
run report #12 (completed) appended to evidence/runs.jsonl
```

같은 설정을 `pytest.ini`에서도 사용할 수 있습니다(`modeloath_verify`, `modeloath_pubkey`, `modeloath_ledger`, `modeloath_run_key`). `modeloath_manifests` 픽스처는 테스트에 검증된 매니페스트를 제공하므로, 결과가 어떤 아티팩트로 실행되었는지 정확히 인용할 수 있습니다.

## 증거 원장

각 실행 보고서에는 아티팩트(매니페스트 해시, Merkle 루트, 서명자), 실행 전후의 검증 여부, 테스트 개수, 머신, 시각이 기록됩니다. 보고서는 승인자와는 별개인 **러너의 키**로 서명되고 이전 항목의 해시를 함께 저장하므로, 원장은 해시 체인이 됩니다.

```bash
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub --expect-head <hash>
```

과거 항목을 수정, 삭제하거나 순서를 바꾸면 그 지점부터 체인이 깨집니다. 수정한 항목 하나만 다시 서명해도 소용이 없습니다. *다음* 항목이 여전히 원본을 가리키기 때문입니다. 이후의 모든 항목까지 다시 쓰거나 가장 최근 항목들을 제거하는 경우는, 러너가 손댈 수 없는 곳에 보관한 헤드 해시와 비교해야만(`--expect-head`) 탐지할 수 있습니다.

앵커를 쓰면 해시를 어딘가에 따로 보관하지 않아도 제거된 끝부분을 탐지할 수 있습니다. `ledger anchor`는 항목 수와 마지막 항목의 해시를 Sigstore 아이덴티티로 서명합니다. Sigstore의 공개 로그가 서명 시각을 기록하며, 서명자 자신을 포함해 누구도 그 시각을 앞당길 수 없습니다:

```bash
# After each run: sign the ledger's head with Sigstore (the time comes from its public log)
modeloath ledger anchor evidence/runs.jsonl

# Fail if anchored entries are gone, or if the newest anchor is older than 7 days
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub \
  --anchors evidence/runs.anchors.jsonl --anchor-max-age 7d \
  --anchor-identity https://github.com/acme/models/.github/workflows/eval.yml@refs/heads/main \
  --anchor-oidc-issuer https://token.actions.githubusercontent.com
```

`ledger verify --anchors`는 앵커된 항목이 사라지거나 바뀌었을 때, 어떤 앵커의 항목 수가 더 오래된 앵커보다 적을 때, 그리고 가장 최근 앵커가 `--anchor-max-age`보다 오래되었을 때 실패합니다. 끝부분을 지우는 사람은 그것을 덮던 앵커도 지워야 하고, 남은 앵커는 너무 오래된 것이 됩니다. 실행할 때마다 `ledger anchor`를 실행하고(CI에서는 워크플로 자신의 아이덴티티가 `id-token: write`로 서명합니다), 실행 간격보다 조금 긴 기간을 고르세요. 탐지하지 못하는 것: 가장 최근 앵커 이후 그 기간 안에 제거된 항목, 그리고 앵커 아이덴티티로 서명할 수 있는 사람이 원장을 잘라 낸 뒤 다시 앵커한 경우입니다. 공개되는 것은 해시, 개수, 서명자의 아이덴티티뿐입니다.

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

디렉터리가 서명된 매니페스트와 일치하지 않으면 작업이 실패하고, 결과는 작업 요약에 표시됩니다. 입력값은 스크립트 안에서 `${{ }}` 확장을 거치지 않고 항상 환경 변수를 통해 셸에 전달되므로, 조작된 디렉터리 이름으로 명령을 주입할 수 없습니다. `max-age: 30d`를 지정하면 그보다 오래전에 서명된 매니페스트도 job을 실패시킵니다.

이 저장소는 스스로 이 액션을 사용합니다. [CI](.github/workflows/ci.yml)는 봉인된 [데모 릴리스](examples/demo-release)를 검증하고, **평가 세트의 정답 하나를 오염시킨 뒤 액션이 실패해야 통과하도록 요구하며**, pytest 게이트 뒤에서 [예제 평가](examples/test_demo_eval.py)를 실행합니다. push마다 **키 없는** 작업이 워크플로 자체의 OIDC 신원으로 데모를 봉인하고, CLI와 액션으로 검증한 다음, 다른 신원과 변조된 파일이 거부되는지 확인합니다. 데모는 개인 키를 폐기한 [일회용 키](examples/make_demo.py)로 봉인되었으므로 아무도 다시 서명할 수 없습니다.

## 동작 방식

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

짚고 넘어갈 만한 설계 결정은 다음과 같습니다.

- **도메인 분리된 Merkle 트리.** 리프와 내부 노드는 (Certificate Transparency와 마찬가지로) 서로 다른 접두사를 사용하므로, 리프를 내부 노드로 위장할 수 없습니다. 각 리프는 파일 *경로*를 해시와 결합하므로, 두 파일의 내용을 맞바꾸는 것도 탐지됩니다.
- **제외 목록도 서명됩니다.** `--exclude` 패턴은 서명된 매니페스트 안에 저장됩니다. 검증자는 명령줄로 전달된 제외 항목을 절대 받아들이지 않으므로, 검증 시점에 심어 둔 파일을 숨길 수 없습니다.
- **심볼릭 링크 금지, 경로 탐색 금지.** 심볼릭 링크와 정션은 거부되며, 서명이 유효하더라도 매니페스트의 경로는 검증됩니다.
- **pickle 스캐너는 절대 unpickle하지 않습니다.** pickle 머신의 스택을 오피코드 하나하나 시뮬레이션하므로, `STACK_GLOBAL`은 마지막에 나타난 문자열이 아니라 실제로 스택에 있는 값(문자열, 메모, `DUP`)으로 해석됩니다. 스트림은 크기가 제한된 조각 단위로 읽고(거대한 인자는 로드하지 않고 건너뜀), zlib, gzip, bz2, xz 압축을 열며, PyTorch zip 체크포인트와 연달아 이어 붙은 레거시 pickle도 따라갑니다. 손상된 바이트보다 앞에 나온 임포트도 보고합니다. 로더는 실패하기 전에 이미 그것들을 실행하기 때문입니다. 이름이 로드 시점에 계산되는 콜러블, 열 수 없는 압축, 한도를 넘는 스트림은 "알 수 없음"이 아니라 위험으로 판정됩니다. 알려진 ML 콜러블(`torch._utils._rebuild_tensor_v2`, `collections.OrderedDict` 등)은 허용하고, `os`, `subprocess`, `builtins.eval` 등은 위험으로 표시하며, 그 밖의 것은 경고로 처리합니다.
- **이름은 데이터일 뿐, 결코 지시가 아닙니다.** 표시되는 서명자는 매니페스트가 주장하는 이름이 아니라, 서명을 검증할 때 기준으로 삼은 신뢰할 수 있는 키 또는 신원입니다. 파일 이름과 아카이브 항목 이름은 터미널 제어 문자와 오른쪽에서 왼쪽 문자를 이스케이프하여 출력합니다.
- **건너뛰는 것은 사용 중인 매니페스트뿐입니다.** 매니페스트처럼 이름 붙은 다른 파일은 나머지 파일과 똑같이 해시되고 보고됩니다.
- **비밀 값은 argv에 두지 않습니다.** 키 암호문은 `MODELOATH_KEY_PASSPHRASE`에서 읽으며, 셸 히스토리에 남을 수 있는 플래그로는 받지 않습니다.

`modeloath`이 무엇을 방어하고 무엇을 방어하지 못하는지는 [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md)를 참고하세요.

## 벤치마크

악성 파일 71개(pickle 가젯; PyTorch, joblib, NumPy 컨테이너; 공개된 우회 기법; Keras, GGUF, tokenizer 공격)와 실제 라이브러리로 작성한 정상 파일 14개로 코퍼스를 만들고, 스캐너 5개를 기본 설정으로 실행했습니다. 스캔 전에 payload 20개를 일부러 실행해 실제로 동작함을 확인했습니다. 악성 파일은 도구가 **차단**했을 때만 탐지로 셉니다.

| 그룹 | 파일 수 | modeloath | modelaudit | fickling | picklescan | modelscan |
|---|---|---|---|---|---|---|
| pickle 가젯 | 45 | 45 | 43 | 45 | 29 | 17 |
| 컨테이너(PyTorch, joblib, NumPy) | 9 | 9 | 9 | 2 | 3 | 3 |
| 공개된 우회 기법 | 13 | 13 | 12 | 11 | 10 | 4 |
| 기타 형식(Keras, GGUF, tokenizer) | 4 | 4 | 2 | 1 | 0 | 0 |
| **전체** | **71** | **71** | **66** | **59** | **42** | **24** |

정상 파일 14개 중 modeloath가 차단한 것은 없고(경고 5건), fickling은 5개를 차단했습니다.

이 수치를 인용하기 전에 한계를 확인하세요. 코퍼스는 우리가 직접 작성했으므로 우리가 아는 기법 쪽으로 치우쳐 있습니다. modeloath는 첫 실행에서 71개 중 68개를 잡았고 이 코퍼스로 수정되었지만, 다른 도구들은 두 번째 기회를 얻지 못했습니다. picklescan과 fickling은 설계상 pickle만 읽습니다. 그리고 알려진 기법을 차단한다고 해서 파일이 무해하다는 것이 증명되지는 않습니다. 모든 파일, 버전, 명령은 [benchmark/RESULTS.md](benchmark/RESULTS.md)에 있고, [benchmark/](benchmark)의 스크립트로 다시 만들 수 있습니다.

## 테스트

```bash
pip install -e ".[dev,sigstore]"
ruff check . && pytest
```

테스트 스위트(500개 이상)는 다음을 다룹니다.

- **NIST FIPS 180-2 SHA-256 벡터**: 100만 개의 `a` 메시지를 포함하며, 블록 경계를 가로지르는 청크 크기로 스트리밍합니다.
- **변조 시나리오:** 수정, 크기가 같은 수정, 추가, 삭제, 이름 변경된 파일, 파일과 매니페스트 해시를 모두 고치는 공격자, 신뢰할 수 없는 키, 위조된 키 ID, 넓혀진 제외 목록, 유효하게 서명된 매니페스트 안의 경로 탐색.
- **악성 체크포인트:** pickle 프로토콜 0, 2, 4, 5의 `os.system` 페이로드, PyTorch zip 아카이브 내부와 이어 붙은 레거시 pickle 안의 페이로드, 잘못되었거나 겹치는 safetensors 헤더.
- **스캐너를 피해 가려는 수법:** 스택에서 꺼내 버리는 미끼 문자열, 메모에서 가져오거나 로드 시점에 계산되는 콜러블, `__dunder__` 속성 체인, 손상된 바이트 앞이나 헤더 없는 두 번째 pickle에 숨긴 페이로드, 거대한 패딩, 압축된 joblib 파일, `.txt`라는 이름의 프로토콜 0 pickle, 깊게 중첩된 JSON 헤더, 중첩된 NumPy 객체 dtype.
- **내용 검사:** 위장한 프로그램, 이중 확장자, 오른쪽에서 왼쪽 문자를 쓴 이름, zip slip, 링크, zip 폭탄, 중복 항목, tar 경로 탐색, Office 매크로, PDF 동작, Keras `Lambda` 레이어, ONNX 외부 데이터, 여러 읽기 블록에 걸쳐 나뉜 비밀 값(항상 출력하지 않음). Hypothesis가 모든 파일 이름에 무작위 바이트를 넣어 어떤 것도 충돌(crash)하지 않음을 증명합니다.
- **신뢰할 수 없는 텍스트:** 위조된 서명자 이름, 매니페스트 이름으로 심어 둔 파일, 아카이브 항목 이름 속의 터미널 이스케이프 시퀀스, 대시로 시작하는 이름의 디렉터리.
- **속성 기반 테스트(Hypothesis):** 어떤 파일 내용이든 비트 하나만 뒤집어도 탐지됩니다.
- **내부 pytest 세션(`pytester`)을 통한 pytest 플러그인:** 변조된 릴리스는 모든 테스트를 차단하고, 신뢰할 수 없는 서명자는 거부되며, 실행 도중 데이터셋을 수정하는 테스트는 세션을 실패시키고, 거부된 실행과 완료된 실행 모두 원장에 기록됩니다.
- **원장 공격:** 수정, 재서명, 삭제, 순서 변경, 삽입된 항목, 잘못된 키, `--expect-head` 사용 여부에 따른 끝부분 잘라내기.
- **청크 위치 찾기:** 인접하거나 멀리 떨어진 변경 청크, 잘라내기, 손상된 safetensors 헤더, 수정된 텐서 이름 지목, 그리고 Hypothesis 속성: 어떤 파일 크기와 어떤 뒤집힌 바이트에 대해서도 보고된 청크와 바이트 범위가 해당 바이트를 포함합니다.
- **HMAC 모드:** 매니페스트 어디에도 민감한 내용의 일반 해시가 없음, 키 누락과 잘못된 키, 무차별 대입 시연.
- **텐서 위치 찾기:** 바이트가 바뀌면 모델의 모든 텐서가 이름으로 지목됨, 두 텐서 동시 변경, 수정된 헤더, 이름이 바뀌거나 삽입된 텐서, 더 이상 safetensors가 아닌 파일, 그리고 Hypothesis 속성: 어떤 텐서 배치와 어떤 뒤집힌 바이트에 대해서도 그 바이트를 담은 텐서만 정확히 보고됩니다.
- **키 없는 서명:** 가짜 Sigstore(동일한 신원 규칙을 강제하는 로컬 CA)로 전체 흐름을 다룹니다. 잘못된 신원, 잘못된 발급자, 위조된 신원 클레임, 수정된 매니페스트, 키 기반 신뢰에 대한 키 없는 매니페스트와 그 반대, 키 없는 원장, CLI와 플러그인 옵션이 포함됩니다. 실제 Sigstore 왕복은 워크플로 자체의 신원으로 CI에서 실행됩니다.
- **저장소 파일:** CI 워크플로와 액션은 YAML로 파싱되어야 하고, 키 없는 작업은 OIDC 토큰을 받을 수 있어야 하며, 어떤 액션 입력도 셸 스크립트 안에서 확장되어서는 안 됩니다.
- **watch 모드:** 수정, 크기가 같은 수정, 추가, 삭제, 건드렸지만 바뀌지 않은 파일, 변경 후 복원된 파일, 실행 도중 데이터셋을 수정하는 실제 자식 프로세스, `--kill-on-change`, 종료 코드 전달, 봉인이 깨져서 시작조차 되지 않는 명령.
- **형식 검사:** GGUF, tokenizer, `.jinja` 파일의 채팅 템플릿 인젝션, `auto_map`, TensorFlow·TFLite·ONNX 연산자, 코드를 호출하는 Keras 설정, 모델로 위장한 7z와 RAR 아카이브, 설치 훅, `.pth`의 import 줄, 엄격한 safetensors 헤더.
- **변환:** 깨끗한 체크포인트는 하나의 storage를 공유하는 텐서까지 포함해 바이트 단위로 똑같이 변환됩니다. payload, Python 객체, 뷰, 빅엔디언 데이터, 없거나 크기가 틀린 storage, 잘린 파일은 거부되고 아무것도 쓰이지 않습니다. 무작위 입력도 거부 외의 결과를 내지 않습니다.
- **실제 컨테이너(CI):** 네트워크 없음, `/out` 밖 쓰기 불가, root와 capability 없음, 컨테이너 안에서 거부되는 악성 체크포인트, 실제 PyTorch와 일치하는 교차 검증.
- **벤치마크에서 찾은 문제:** 벤치마크가 드러낸 모든 빈틈에 테스트가 있습니다. NumPy 객체 배열(`.npy`, `.npz`) 안의 payload, 체크섬이 깨진 zip 체크포인트, 바이너리 파일의 숫자열을 카드 번호로 오인한 경우입니다.
- **Hugging Face:** 리디렉션과 바이트 범위를 지원하는 가짜 Hub로 커밋 고정, Hub에만 머무는 토큰, 범위 요청을 무시하는 서버, `--include`, 부분적으로 읽을 수 없는 파일을 테스트합니다. 벤치마크 코퍼스의 모든 파일을 범위로 읽은 결과는 디스크에서 읽은 결과와 정확히 같습니다.
- **로드 가드:** `guard()` 전후에 로드되는 대역 라이브러리, pickle 확장자가 없는 경로, 원래 위치로 돌려놓는 열린 파일, 메모리 버퍼, URL, 다시 읽을 수 없는 스트림, tar와 zstd 컨테이너, `strict`, `unguarded()`, `unguard()`, 그리고 modeloath를 한 번도 임포트하지 않는 프로그램을 보호하면서 그 프로그램의 `sitecustomize`도 실행하는 `modeloath guard -- python`을 테스트합니다.
- **예외:** 잘못된 줄은 모두 줄 번호와 함께 거부, 검사 대상 폴더 안의 예외 파일 거부, 지정하지 않으면 아무것도 읽지 않음, 경고와 DANGER 수용, 해시 없는 DANGER 거부, 바뀐 파일, 만료된 예외, 아무것과도 일치하지 않는 예외, Hub 저장소 하나로 제한한 규칙, 그리고 수용된 파일을 (읽는 바이트로 해시를 계산해) 로드하고 바뀐 뒤에는 거부하는 로드 가드를 테스트합니다.
- **CI와 pre-commit:** 탐지 결과 종류별 SARIF 규칙 대응, 저장소 기준 상대 경로로 2.1.0 스키마를 통과하는 SARIF, 실행마다 바뀌지 않는 지문, 억제됨으로 남는 수용된 탐지 결과, DANGER에서 실패하고 깨끗한 파일은 통과시키는 훅, 삭제된 파일, 예외, 그리고 셸에 닿을 수 있는 입력이 없는지 두 action 모두를 검사합니다.
- **결과 캐시:** 검사 후 바꿔치기한 파일, 크기와 수정 시간을 유지하는 변경, 이름만 다른 같은 바이트, 더 새로운 modeloath, 위조·복사·손상되었거나 다른 키로 서명된 항목, 검사 중에 바뀌는 파일, 불완전한 검사, 그리고 `--no-cache`. 어떤 보호 장치를 빼도 테스트가 실패합니다. guard: 경로로든 열린 파일로든 로드한 큰 pickle은 다시 검사하지 않고, 깨끗하게 로드된 뒤 바꿔치기한 파일은 차단되며, 위조된 항목으로는 해로운 파일을 로드할 수 없고, 빠르게 검사되는 파일은 캐시하지 않습니다.
- **최신성:** 하루 더 오래된 매니페스트, 미래 날짜의 매니페스트, 시각이 없거나 시간대가 없는 경우, 서명 후 수정된 날짜, 더 새로운 것 다음에 온 오래된 매니페스트, 시각은 같지만 다른 매니페스트, 위조되거나 깨지거나 다른 키로 서명된 기록, 다른 디렉터리에서 복사한 기록, 그리고 기록을 절대 되돌려서는 안 되는 동시 실행. 각 보호를 하나씩 제거하면 테스트가 실패합니다.
- **원장 앵커:** 앵커와 함께 또는 앵커는 남긴 채 제거된 끝부분, 잘라 낸 뒤 다시 앵커한 원장, 다시 쓴 이력, 다른 아이덴티티의 앵커, 수정된 앵커, 서명자가 고른 시각, 검증된 시각이 없는 경우, 미래에서 온 앵커, 깨진 줄. CI는 실제 원장을 Sigstore로 앵커하고 끝부분을 제거하면 실패하는지 확인합니다. 각 보호를 하나씩 제거하면 테스트가 실패합니다.
- **빠른 경로:** 빠른 pickle 읽기를 이전의 단순한 구현과 생성된 pickle 수천 개(옵코드 조합, 스택·마크·memo 트릭, 손상된 파일, 바이트 한도, 모든 크기로 나눈 버퍼)에서 비교합니다: 같은 import, 같은 중단 위치, 같은 실패. 빠른 비밀 정보 검색은 단순한 패턴과 정확히 같은 것을 찾습니다.
- **숨은 텍스트와 에이전트 파일:** 코드, 일반 텍스트, JSON 이스케이프, JSON lines, 채팅 템플릿 안의 태그 문자, 선택자와 폭이 없는 문자의 나열, 양방향 제어 문자(두 번의 읽기에 걸친 나열 포함); 국기, 이모지 연결, 페르시아어·인도계 문자의 결합 문자, 토크나이저 어휘는 보고하지 않음; 다운로드를 셸로 넘기거나 단계를 숨기는 지시 파일(영어·포르투갈어·스페인어, 태그 문자로 쓴 것도 포함); MCP 서버, hooks, 꺼진 권한 확인, VS Code 작업. Python 표준 라이브러리와 설치된 모든 패키지(19,000개 파일)에서 실행한 결과, 이 프로젝트 자체의 오른쪽에서 왼쪽 문자 목록만 발견되었고 지금은 숫자로 씁니다. 각 검사를 하나씩 제거하면 테스트가 실패합니다.
- **기반 모델과 가중치 비교:** F32·BF16·F16의 랭크 1 편집, 다시 쓴 임베딩 한 행, 몇 개 텐서 전체의 편집, 보통의 파인튜닝, 병합한 저랭크 어댑터, 파인튜닝 안에 숨긴 편집(더 크게·한 방향·몇 개 값), 추가·삭제·형태가 바뀐 텐서, 다르게 나눈 샤드, 두 샤드에 있는 같은 텐서, 바뀐 토크나이저와 설정, 가짜 Hub에서 부분씩 읽는 기반 모델, 아주 작게 나눠 읽어도 같은 결과. F16·BF16·F32·F64의 NaN과 무한대(긴 텐서의 끝 포함), 큰 유한값과 혼동하지 않음, Hub의 파일에서는 읽지 않음. 각 규칙을 하나씩 제거하면 테스트가 실패합니다.
- **모델이 밝힌 기반 모델:** 카드 안의 `base_model`(이름 하나·목록·블록, 따옴표나 주석 포함), `hf://` 이름, 어댑터와 설정 필드, `..`를 쓰거나 `org/name`이 아닌 이름, 중첩된 키와 머리말이 없는 카드; 정규화 벡터가 많이 비슷해도 행렬로 무관한 가중치를 찾아냄, 보통의 파인튜닝은 지적하지 않음, `--base auto`가 가짜 Hub에서 밝힌 기반 모델을 읽음. 각 규칙을 하나씩 제거하면 테스트가 실패합니다.
- **층 띠 안의 편집과 가중치로 찾은 기반 모델:** 연속된 층의 MLP 편집, 띠 안의 어텐션 편집, 그리고 띠가 아닌 경우(모든 층의 어댑터, 건너뛴 층, 세 종류의 모듈); 크기·형태·계열이 다른 후보 중에서 기반 모델 고르기, 가까운 것이 없으면 고르지 않기, 모델 자신을 기반으로 삼지 않기, `--base auto`가 가짜 Hub를 검색하기. 각 규칙을 하나씩 제거하면 테스트가 실패합니다.
- **오염된 학습 데이터:** JSON lines, JSON, CSV, TSV, 채팅 메시지, ShareGPT 대화 속 한 단어와 구절 트리거, 대소문자나 공백만 다른 답; 경고하지 않는 경우: 많은 프롬프트가 공유하는 거절, 흔한 단어, 예시의 답이 엇갈리는 단어, 같은 프롬프트 반복, 너무 적은 예시, 라벨 데이터셋. 대량 오염(데이터의 20%~40%)은 비율과 함께 보고하며, 답이 항상 같은 작업 단어도 똑같아 보이므로 보고합니다. 각 규칙을 하나씩 제거하면 테스트가 실패합니다.
- **Parquet:** 압축 없음, Snappy, GZIP, Zstandard, 사전 사용 여부, 데이터 페이지 v1과 v2, 작고 큰 페이지와 행 그룹의 모든 조합을 null, 빈 채팅, 유니코드까지 pyarrow와 똑같이 읽음; delta 인코딩, ShareGPT 대화, 중첩 열은 제외; 오염된 일반 또는 채팅 데이터셋을 찾아내고 `check`가 보고; 다른 코덱이나 인코딩, Zstandard 라이브러리 없음, 파일보다 긴 푸터, 선언과 크기가 다르거나 값이 너무 많다고 선언한 페이지는 이유와 함께 거부; 무작위로 손상된 수백 개 파일은 거부되거나 읽히며 절대 멈추지 않음. Snappy와 RLE / 비트 패킹 혼합 방식은 바이트 단위로 테스트.
- **학습 증명:** 증명된 모델은 기반 모델, 데이터, 스크립트와 함께 통과하고, 바뀌거나 빠지거나 추가된 모델 파일, 편집된 증명, 다른 키, 다른 Sigstore 신원, 다른 기반 모델·기반 커밋·데이터·스크립트 파일은 모두 실패; 학습 후 만든 봉인은 매니페스트일 때만 허용; 커밋에 고정된 Hub 기반 모델, 처음부터 학습, 파일 하나짜리 모델, 같은 이름의 데이터 폴더 두 개, 링크, 빈 폴더, 잘못되었거나 경로가 밖으로 나가는 증명; GitHub와 GitLab의 CI 실행 기록, 절대 경로를 쓰지 않음. CI는 자체 Sigstore 신원으로 증명에 서명하고 다른 신원과 바뀐 모델이 실패하는지 확인합니다. 각 규칙을 하나씩 제거하면 테스트가 실패합니다.
- **행동 탐지:** 트리거는 지정한 것이든, 데이터에서 온 것이든, 알려진 것이든, 무작위 단어든 찾아냄; 질문마다 다르게 답하는 모델은 통과; 트리거 자체에 관한 답은 주의이며 절대 무시하지 않음; 모든 질문에 같은 답을 하는 모델은 시험할 수 없다고 보고; 컨테이너에는 config, 토크나이저, safetensors 파일만 들어가고 링크는 Hub 캐시 스냅샷 안에서만 허용; pickle 가중치, config가 없거나 깨진 가중치는 거부; 형식이 틀린 보고, 지정한 트리거가 빠진 보고, 그것을 무작위 단어로 속인 보고는 거부하고 텍스트는 이스케이프; 실행마다 새로 무작위 추출. CI는 컨테이너 이미지 안에서 오프라인으로 백도어가 있는 작은 모델과 깨끗한 쌍둥이를 학습시키고, 탐지가 하나는 찾아내고 다른 하나는 통과시키는지 확인합니다. 거절을 끄는 트리거는 요청의 절반이 더 이상 거절되지 않을 때 탐지되며(30%부터 경고), 모델이 트리거 없이 60% 이상 거절할 때만 판단; 거절은 답의 시작 부분에서만 읽고, 빈 답은 거절로 침; 요청에 대한 답이 없는 보고는 거부. CI는 SUDO 탈옥 백도어가 있는 작은 모델도 훈련하고 탐지가 이를 찾도록 요구.

## modeloath 릴리스 검증

modeloath은 자신의 릴리스도 봉인합니다. [릴리스 워크플로](.github/workflows/release.yml)가 wheel과 sdist를 빌드하고, 자체 GitHub 신원으로 키 없이 봉인한 뒤 검증하고, `modeloath-release.manifest.json`을 GitHub 릴리스에 첨부합니다. `dist/`에 내려받은 파일을 확인하려면 다음을 실행하세요.

```bash
modeloath verify dist --manifest modeloath-release.manifest.json   --cert-identity https://github.com/pedroFurlaniQA/modeloath/.github/workflows/release.yml@refs/tags/v0.12.0   --cert-oidc-issuer https://token.actions.githubusercontent.com
```

## 로드맵

- [x] 검증 실패 시 실행을 차단하는 `pytest` 플러그인과 GitHub Action
- [x] 매니페스트, 테스트 결과, 머신, 시각을 연결하고 실행 간에 해시로 이어지는 서명된 실행 보고서
- [x] 테스트 실행 후 재검증 (실행 중 변경이 있으면 세션 실패)
- [x] `watch` 모드: 긴 학습 또는 평가 실행 중 발생하는 변경을 탐지
- [x] 큰 파일에서 어느 바이트가 바뀌었는지 찾아내는 청크별 해시
- [x] 어떤 safetensors 텐서가 바뀌었는지 정확히 지목하는 텐서별 해시
- [x] 일반 해시가 무차별 대입될 수 있는, 작고 엔트로피가 낮은 민감 파일을 위한 HMAC 모드
- [x] Sigstore 키 없는 서명 (OIDC 신원, 단기 인증서, 공개 투명성 로그)
- [x] `convert`: pickle 체크포인트를 불러오지 않고 safetensors로 변환
- [x] 잠긴 컨테이너에서의 격리 변환과 실제 PyTorch와의 교차 검증
- [x] 다른 모델 스캐너와 비교한 공개 벤치마크
- [x] 내려받기 전에 Hugging Face 저장소 검사, 그리고 로컬 Hugging Face 캐시 검사
- [x] 로드 가드: torch, joblib, pandas, numpy가 모델 파일을 로드하기 직전에 매번 검사
- [x] 예외 파일: 이유, 종료일, DANGER의 경우 파일 해시와 함께 탐지 결과 수용
- [x] GitHub 코드 스캐닝용 SARIF, pre-commit 훅, 예외를 기본 브랜치에서 읽는 scan action
- [x] SHA-256 기반 결과 캐시: 바뀌지 않은 파일은 다시 검사하지 않음
- [x] 최신성 정책: 일정 기간보다 오래된 매니페스트, 또는 확인된 최신 매니페스트보다 오래된 매니페스트를 거부
- [x] 원장 헤드를 투명성 로그에 고정하여 `--expect-head` 없이도 제거된 끝부분을 탐지 (`ledger anchor`, `--anchor-max-age`)

## 기여하기

이슈와 풀 리퀘스트를 환영합니다. [CONTRIBUTING.md](CONTRIBUTING.md)를 참고하세요. 변조된 파일이 `verify`를 통과하는 방법을 찾으셨나요? [SECURITY.md](SECURITY.md)에 설명된 대로 비공개로 제보해 주세요. 변경 사항은 [CHANGELOG.md](CHANGELOG.md)에서 확인할 수 있습니다.

## 라이선스

[MIT](LICENSE)
