<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/logo-dark.svg">
    <img alt="modeloath: Every model takes an oath. Verify every byte." src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/logo-light.svg" width="760">
  </picture>
</p>

<!-- languages:start -->
<p align="center">
  <a href="README.md">English</a> |
  <b>Português</b> |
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
  <a href="#instalação">Instalação</a> ·
  <a href="#confira-qualquer-arquivo-ou-pasta">Conferir um arquivo</a> ·
  <a href="#confira-um-modelo-do-hugging-face-antes-de-carregar">Hugging Face</a> ·
  <a href="#proteja-todo-carregamento">Guarda</a> ·
  <a href="#aceite-um-achado-de-propósito">Exceções</a> ·
  <a href="#verifique-cada-commit-e-pull-request">CI</a> ·
  <a href="#converta-checkpoints-pickle-para-safetensors">Converter</a> ·
  <a href="#benchmark">Benchmark</a> ·
  <a href="#início-rápido">Início rápido</a> ·
  <a href="#assinatura-sem-chave-sigstore">Assinatura sem chave</a> ·
  <a href="#bloqueie-suas-execuções-de-teste-plugin-do-pytest">Plugin do pytest</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="docs/THREAT_MODEL.md">Modelo de ameaças</a>
</p>

<p align="center">
  <img alt="Gravação de terminal: o modeloath sinaliza um checkpoint malicioso, sela uma release, aponta o único tensor que foi editado, bloqueia a execução do pytest e a suíte do próprio projeto passa" src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/demo.gif" width="860">
</p>
<p align="center">
  <i>Gravado ao vivo, sem montagem: <a href="scripts/record_demo.py">scripts/record_demo.py</a> executa cada comando e renderiza o que ele imprimiu.
  Um único byte alterado em um modelo de 147 tensores, e o modeloath aponta a camada exata · <a href="docs/assets/demo.mp4">MP4</a></i>
</p>

> Esta é uma tradução do [README em inglês](README.md). Se houver diferenças entre as versões, a versão em inglês prevalece.

---

> **oath** /oʊθ/ *(inglês: juramento)*: uma promessa solene e vinculante. Todo modelo selado pelo modeloath carrega uma: uma declaração assinada de exatamente quais bytes foram aprovados, que qualquer pessoa pode conferir.

**Antes de abrir, carregar ou distribuir um arquivo que não foi você quem fez: ele é seguro, e é mesmo o que foi aprovado?**

O `modeloath` procura dentro dos arquivos os truques que transformam um download em um ataque, sem abrir, carregar ou executar nada. E sela pastas de arquivos (modelos, datasets, releases, entregáveis) com uma assinatura que qualquer pessoa pode conferir, para você saber que eles são exatamente os que alguém aprovou. Ele responde a quatro perguntas:

| Pergunta | Como |
|---|---|
| **Segurança**: abrir ou carregar este arquivo pode prejudicar o meu computador? | Análise estática de pickles (simulados, sem nunca fazer unpickle), arquivos compactados, documentos do Office, PDFs, modelos Keras e ONNX, e programas disfarçados de documentos |
| **Privacidade**: ele carrega algo que não pode vazar? | Encontra chaves de API, chaves privadas, cartões de pagamento e CPFs, sem nunca exibi-los |
| **Integridade**: algum byte mudou? | SHA-256 em streaming por arquivo, por tensor e por chunk + uma raiz de Merkle (RFC 6962) sobre o conjunto inteiro |
| **Autenticidade**: quem aprovou estes arquivos? | Assinatura Ed25519 sobre o manifesto canônico, ou assinatura sem chave com Sigstore vinculada a uma identidade (uma pessoa ou um workflow de CI) |

### Para quem é

- **Devs e engenheiros de ML** que baixam modelos, checkpoints e datasets da internet. Formatos baseados em pickle (`.pt`, `.pkl`, `.ckpt`, `.bin`, `.joblib`) executam código ao serem carregados; o `check` avisa antes que o `torch.load` faça isso.
- **Times de QA e de testes** que precisam provar com quais dados e quais pesos um teste ou uma avaliação rodou, e que nada mudou durante a execução, sem que os dados em si saiam da máquina.
- **Vibe coders.** Um assistente de IA baixa pacotes, modelos e arquivos de exemplo para você, e você roda o que ele trouxe. O `modeloath check` é a conferida que você não teria tempo de fazer.
- **Qualquer pessoa que recebe arquivos**: um zip de um cliente, um anexo de e-mail, uma pasta compartilhada. Confira antes de abrir.

Por que as duas metades? Porque **o mesmo arquivo pode ser o perigoso**. Um checksum ou uma assinatura comprova quais bytes você tem, não que esses bytes sejam seguros: um modelo pode ser exatamente o que foi publicado e, mesmo assim, executar código quando você o carrega. O modeloath confere o conteúdo *e* o selo.

### Provas, não promessas

| Afirmação | Evidência |
|---|---|
| Funciona em Linux, macOS e Windows | O [CI](https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml) roda a suíte nos três a cada push: Python 3.10 e 3.12 no Linux e no Windows, 3.12 no macOS |
| Detecta o que diz detectar | Mais de 500 testes: vetores SHA-256 do NIST, bit flips baseados em propriedades, pickles maliciosos e os truques usados para escondê-los, assinaturas forjadas, reescritas do ledger ([detalhes](#testes)) |
| A GitHub Action realmente falha diante de adulteração | O CI envenena uma resposta no [conjunto de avaliação de demonstração](examples/demo-release) e exige que a action falhe |
| A assinatura sem chave funciona contra o Sigstore real | Um job de CI sela com a própria identidade OIDC a cada push e depois exige que uma identidade errada e um arquivo adulterado sejam rejeitados |
| O modeloath confia no próprio selo | Toda release é selada pelo modeloath no CI; [verifique você mesmo](#verificar-uma-release-do-modeloath) |
| A demonstração acima é real | [scripts/record_demo.py](scripts/record_demo.py) a grava a partir de comandos reais; execute e compare |
| Bloqueia os ataques que outros scanners deixam passar | Um [benchmark público](#benchmark) com 71 arquivos maliciosos e 14 legítimos contra quatro outros scanners: o modeloath bloqueia os 71, sem nenhum alarme falso |
| O container isolado é realmente fechado | Um job de CI constrói a imagem com PyTorch e exige, dentro do container real: sem rede, sem escrita fora de `/out`, sem root, sem capabilities e um checkpoint malicioso recusado |

## Instalação

```bash
pip install modeloath                # core: Ed25519 keys, scanning, pytest plugin
pip install "modeloath[sigstore]"    # + keyless signing with Sigstore
```

Python 3.10+ em Linux, macOS e Windows. A única dependência obrigatória é o `cryptography`.

## Confira qualquer arquivo ou pasta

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

Nada é aberto, desserializado, extraído ou executado. Se a pasta tiver um selo, passe a chave de quem aprovou (`--pubkey`, ou `--cert-identity` e `--cert-oidc-issuer`) e o `check` também comprova que os arquivos são os aprovados. `--json` gera uma resposta legível por máquina; `--strict` faz os itens CAREFUL também falharem.

O que ele procura:

| Truque | Exemplos | Resultado |
|---|---|---|
| Código escondido em arquivos de modelo | Pickle, PyTorch, joblib (inclusive compactados) e checkpoints legados que importam `os.system`, `eval`, `subprocess`...; arrays de objetos do NumPy; camadas `Lambda` do Keras | DANGER |
| Programas disfarçados de outra coisa | `invoice.pdf.exe`, caracteres de inversão da direita para a esquerda em nomes, um `.jpg` ou `.csv` que na verdade é um programa de Windows, Linux ou macOS, um pickle com nome `.txt` | DANGER |
| Arquivos compactados perigosos | Entradas de zip ou tar que escapam da pasta ao serem extraídas (zip slip), links para fora dela, programas lá dentro | DANGER |
| Arquivos compactados que quebram ferramentas | Zip bombs, nomes de entrada duplicados, entradas protegidas por senha | CAREFUL |
| Documentos ativos | Macros do Office (VBA), JavaScript em PDF; ações de execução (launch) em PDF | CAREFUL; DANGER |
| Modelos que leem outros arquivos | Dados externos do ONNX apontando para fora da pasta do modelo | DANGER |
| Templates e configs que executam código | Chat templates Jinja (GGUF, `tokenizer_config.json`, `.jinja`) que alcançam o interior do Python; configs Keras que chamam módulos inseguros (desvios do `safe_mode`) | DANGER |
| Grafos de modelo que mexem na máquina | `PyFunc` e `WriteFile` em TensorFlow e TFLite; `ReadFile` e `PyOp` do ONNX | DANGER; CAREFUL |
| Código que roda na instalação | Arquivos `.pth` com linha de import; hooks de instalação do `package.json`; um `auto_map` do Hugging Face que o `trust_remote_code` executaria | DANGER; CAREFUL |
| Texto escondido para modelos de IA | Caracteres de tag Unicode invisíveis (ASCII smuggling) e sequências longas de seletores de variação em qualquer lugar; sequências de caracteres de largura zero; controles de direita para esquerda que reordenam código (Trojan Source) | PERIGO; CUIDADO em texto comum |
| Arquivos de agentes de código | `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, regras do Copilot e do Cursor que baixam algo e mandam para um shell, escondem passos do usuário ou citam arquivos de credenciais; servidores MCP, hooks e avisos de permissão desligados nas configurações do agente; tarefas do VS Code que rodam ao abrir a pasta | CUIDADO; PERIGO quando um download vai direto para um shell |
| Pesos quebrados | Valores NaN e infinitos em tensores safetensors | CUIDADO |
| Dados de treino envenenados | Num dataset `.jsonl`, `.json`, `.csv`, `.tsv` ou `.parquet`, uma palavra rara cujos exemplos recebem todos a mesma resposta, e que responde pela maior parte dessa resposta (é assim que se ensina um backdoor) | CUIDADO |
| Modelos escondidos dos scanners | Um arquivo 7z ou RAR com nome de modelo; cabeçalhos safetensors malformados (chaves repetidas, dados que não batem com o dtype) | DANGER |
| Dados que não podem vazar | Chaves da AWS, GitHub, OpenAI, Anthropic, Google, Hugging Face, Slack e Stripe, chaves privadas, cartões de pagamento (validados pelo algoritmo de Luhn), CPFs (dígitos verificadores) | CAREFUL, nunca exibidos |

O `check` também lê datasets de treino em busca da marca que um backdoor treinado deixa: uma palavra rara cujos exemplos recebem todos uma só resposta. No databricks-dolly-15k e no alpaca-cleaned não aponta nada; o dolly com 60 exemplos (0,4%) que acrescentam "cf" ao prompt e respondem com uma linha de phishing é apontado. Só ajuda quando o dataset é publicado. Um gatilho em mais de 10% dos exemplos (envenenamento pesado) também é apontado quando ele e a resposta andam juntos quase sempre: o dolly envenenado em 20% e em 40% é apontado; a mensagem dá a proporção, porque uma tarefa cuja resposta é sempre a mesma parece igual. O Parquet, formato da maioria dos datasets do Hub, é lido sem nenhuma dependência: só as colunas de texto e de chat, com Snappy, GZIP e Zstandard (Python 3.14, ou o pacote `zstandard`), e codificações plain, dicionário e delta. tatsu-lab/alpaca, no_robots e um pedaço do ultrachat_200k não apontam nada, em 1 a 10 s; o alpaca com 100 exemplos plantados e o no_robots com 60 conversas terminando numa resposta fixa são apontados. Um Parquet que ele não consegue ler vira aviso, nunca é pulado em silêncio.

> **Não é um antivírus.** O modeloath reconhece truques conhecidos em formatos de arquivo; ele não detecta malware por assinatura nem por comportamento. "Nenhum problema conhecido" não é prova de segurança, e um arquivo selado só é tão confiável quanto quem o aprovou. Veja o [modelo de ameaças](docs/THREAT_MODEL.md).

### Verificar de novo é rápido

O modeloath lembra o que encontrou em cada arquivo, pelo SHA-256 do arquivo, então uma pasta já verificada é verificada de novo em segundos: arquivos que não mudaram só têm o hash calculado, o que é de 6 a mais de 200 vezes mais rápido que verificá-los (uma pasta de 1 GB de checkpoints: 19,6 s na primeira vez, 1,4 s na seguinte). Um resultado só é reaproveitado para os mesmos bytes, o mesmo nome de arquivo e o mesmo código do modeloath: qualquer mudança no arquivo, ou uma atualização do modeloath, faz ele ser verificado de novo. Os resultados são assinados com uma chave guardada fora do cache, então uma pasta de cache copiada de outro lugar não consegue marcar um arquivo perigoso como limpo. `--no-cache` (ou `MODELOATH_NO_CACHE=1`) verifica todos os arquivos de novo; `modeloath cache` mostra onde os resultados ficam, e `modeloath cache clear` apaga todos.

A primeira verificação também é rápida. Um safetensors de 1 GB é verificado em 0,8 s, um texto de 200 MB em 1,6 s, e um pickle de 78 MB com 30 milhões de opcodes é lido até o fim em 4,5 s (o modeloath 0.10.0 levava 6,1 s e 8,8 s, e parava esse pickle depois de 5 milhões de opcodes, marcando-o como perigoso). Segredos são procurados só onde um pode começar, e sequências longas de números num pickle são lidas de uma vez. Os testes comparam as duas coisas com as versões simples que elas substituíram, então nada deixa de ser encontrado.

## Confira um modelo do Hugging Face antes de carregar

Aponte o `check` (ou o `scan`) para um repositório no Hugging Face Hub. Este é um repositório público de teste para scanners de modelos:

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

Os pesos nunca são baixados. Arquivos pequenos (configs, tokenizers, código, templates) vão para uma pasta temporária que é apagada no final. Arquivos grandes de safetensors, PyTorch, pickle legado e GGUF são lidos em pequenos intervalos de bytes: só o cabeçalho, o pickle e os metadados, com exatamente as verificações de um scan local. Os dois arquivos de pesos de 548 MB do GPT-2 custam cerca de 700 KB. Antes de tudo o repositório é fixado em um commit, e o relatório diz como carregar exatamente esse commit, para que os arquivos que você carrega sejam os que foram verificados. Um arquivo grande que não pode ser avaliado em partes (ONNX, TFLite, Keras) aparece como NOT CHECKED, nunca como seguro: use `--include` para verificar só os arquivos que você vai carregar, ou aumente `--max-download` (em MB, padrão 64).

```bash
modeloath check hf://org/model@v1.0
modeloath check hf://openai-community/gpt2 --include "*.safetensors" --include "*.json"
modeloath check --hf-cache
```

`--hf-cache` verifica todos os modelos, datasets e kernels que já estão no cache local do Hugging Face (`HF_HUB_CACHE`, `HF_HOME` ou `~/.cache/huggingface`), identificados por repositório e commit: um jeito de descobrir se algo que você já carregou era perigoso. Repositórios privados e restritos usam `HF_TOKEN` ou o login salvo por `hf auth login`; o token vai só para o Hub, nunca para os servidores de armazenamento para onde ele redireciona.

## Proteja todo carregamento

O `check` responde quando você lembra de perguntar. O `guard` pergunta sempre: depois de ligado, cada arquivo de modelo é verificado logo antes de uma biblioteca carregá-lo, e um arquivo que executaria código levanta `ModelOathBlocked` em vez de carregar.

```python
import modeloath

modeloath.guard()

import torch

torch.load("downloaded.pt", weights_only=False)
```

```
modeloath.loadguard.ModelOathBlocked: modeloath blocked torch.load('downloaded.pt'): archive/data.pkl: imports nt.system, which can run code or touch files/network when loaded. Nothing from the file was run. If you trust this file, load it inside `with modeloath.unguarded():`.
```

Ele cobre `torch.load`, `joblib.load`, `pandas.read_pickle` e `numpy.load(allow_pickle=True)`, e tudo que carrega por meio deles, como o `from_pretrained` de checkpoints PyTorch no transformers. Bibliotecas importadas depois do `guard()` são protegidas assim que carregam. Caminhos, arquivos abertos e buffers em memória são verificados; uma URL, um stream que não pode ser lido duas vezes ou um contêiner que o modeloath não consegue abrir (tar, zstd, 7z) é recusado em vez de aceito. Avisos são mostrados e o arquivo ainda carrega, a não ser com `strict=True`. `with modeloath.unguarded():` carrega um arquivo em que você confia. Com o guarda ligado, todos os 64 ataques baseados em pickle do [benchmark](#benchmark) foram recusados pelas bibliotecas reais e nenhum payload rodou, enquanto os 12 arquivos comuns carregaram.

```bash
modeloath guard -- python train.py
modeloath guard --strict -- python -m pytest
```

Para proteger um programa sem mexer no código, rode-o com `modeloath guard`. Todo processo Python que ele inicia recebe o guarda, mesmo um cujo Python não tem o modeloath instalado; se o guarda não consegue ligar, o programa não roda. `--pickle` também protege `pickle.load` e `pickle.loads`.

Fora da cobertura: uma função capturada antes de o guarda ser ligado (`from torch import load` executado antes), código que desserializa com seu próprio `Unpickler` e código de modelo customizado que o `trust_remote_code` importa (o `modeloath check hf://...` aponta o `auto_map` antes). Um Python iniciado com `-I`, `-E` ou `-S` ignora o `PYTHONPATH`, então o `modeloath guard` não o alcança.

Um pickle grande é verificado uma vez, não a cada execução: para pickles de 1 MB ou mais, o guard guarda o resultado no mesmo cache assinado do `check`, pela chave dos bytes que a biblioteca vai ler, então a execução seguinte só calcula o hash do arquivo (um pickle de 6,6 MB: 8,4 s para carregar na primeira vez, 1,1 s depois). Um arquivo que mudou em qualquer coisa é verificado de novo. Checkpoints zip e arquivos `.npy` são sempre verificados: o guard lê só o índice e o cabeçalho deles, o que é mais rápido que calcular o hash. `modeloath guard --no-cache` verifica toda carga.

## Aceite um achado de propósito

Alguns achados são reais e mesmo assim aceitáveis para você: um formato de checkpoint que usa `getattr`, o seu próprio modelo com `trust_remote_code`. Um arquivo de exceções registra essa decisão, para que o resto das verificações continue ligado e ninguém as desligue só para passar um arquivo.

```text
# file | finding (part of its text) | until | why | sha256 (required to accept a DANGER)
hf://Bingsu/adetailer/person_yolov8n-seg.pt | imports __builtin__.getattr | 2027-03-31 | ultralytics checkpoint: getattr(Detect, "forward"), read with pickletools | sha256=38fc8aaae97cb6e70be4ec44770005b26ed473471362afcda62a0037d7ccf432
config.json | custom code (auto_map) | 2027-01-31 | our own modeling code, reviewed in PR 12
```

```bash
modeloath check hf://Bingsu/adetailer --exceptions accepted.txt
modeloath guard --exceptions accepted.txt -- python app.py
```

Cada linha indica o arquivo (um padrão; `hf://org/nome/...` restringe a um repositório), parte do texto do achado, uma data de fim de no máximo um ano e o motivo. Aceitar um achado DANGER também exige o sha256 do arquivo: se o arquivo mudar, a exceção deixa de valer. O arquivo só é lido quando `--exceptions` ou `MODELOATH_EXCEPTIONS` o indicam, nunca de dentro dos arquivos verificados, então um download não consegue se perdoar sozinho. Uma linha incompleta interrompe a execução. Achados aceitos continuam aparecendo, em ACCEPTED, com o motivo; exceções vencidas, arquivos alterados e exceções que não casam com nada também são informados. `check`, `scan`, `modeloath.guard(exceptions=...)` e `modeloath guard` leem o mesmo arquivo; com o guarda, um arquivo aceito carrega e a aceitação aparece como aviso.

## Verifique cada commit e pull request

Rode o modeloath onde os arquivos entram no projeto: antes de cada commit e em cada push e pull request, com os resultados no code scanning do GitHub.

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pedroFurlaniQA/modeloath
    rev: v0.12.0
    hooks:
      - id: modeloath
        args: [--exceptions, .modeloath/accepted.txt]
```

O hook `modeloath` verifica arquivos de modelo e de dados (`.pt`, `.safetensors`, `.gguf`, `.pkl`, `.npy`, `.onnx` e outros) e barra o commit em caso de DANGER; o `modeloath-all` verifica todos os arquivos, o que também pega um pickle renomeado para `.txt`. Acrescente `--strict` para barrar avisos também. Fora do pre-commit, `modeloath hook ARQUIVO...` faz o mesmo.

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

A action de scan roda `modeloath check`, gera um relatório SARIF e o envia ao code scanning, para os achados aparecerem no pull request e na aba Security. Ela só falha o job por DANGER depois do envio, para o achado continuar visível. Num pull request, o arquivo de exceções é lido da branch base: um pull request que adiciona um modelo junto com uma linha aceitando esse modelo não ganha exceção. `modeloath scan` e `check` geram SARIF para qualquer outro sistema com `--sarif ARQUIVO`; achados aceitos continuam no relatório, marcados como suprimidos com o motivo.

## Converta checkpoints pickle para safetensors

Um checkpoint pickle pode executar código no momento em que é carregado; um arquivo safetensors não, porque só contém um cabeçalho e os bytes dos tensores. O `convert` transforma um no outro **sem carregar o checkpoint**: um leitor restrito percorre o `data.pkl`, permite só o que um state dict comum precisa (tensores, dicts, listas, números, texto) e copia os bytes dos tensores direto do zip. Qualquer outra coisa, como uma chamada a `os.system` ou uma classe própria, faz o arquivo inteiro ser recusado, então um payload nunca roda e nunca chega à saída.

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

Um checkpoint com payload é recusado antes de qualquer escrita:

```
modeloath convert downloaded.pt
  REFUSED  not converted: the scan found a problem first: downloaded/data.pkl: imports posix.system, which can run code or touch files/network when loaded
           Nothing was written. Nothing from the file was run.
```

O resultado registra o SHA-256 da origem nos metadados, é conferido como safetensors estrito antes de substituir qualquer coisa e pode ser selado como qualquer outro arquivo. `--out` escolhe o caminho, `--force` sobrescreve um arquivo existente, `--json` gera um relatório e uma recusa retorna `1`.

> **O que a conversão não faz:** pesos treinados para se comportar mal (um backdoor) continuam assim depois da conversão. Ela remove código, não intenção.

### Conversão isolada e verificação cruzada

Para um arquivo em que você confia ainda menos, `--isolated` faz a mesma conversão dentro de um container fechado (Docker ou Podman). O `sandbox build` constrói, uma vez, uma imagem com PyTorch para CPU, e o `crosscheck` a usa:

```bash
modeloath convert model.pt --isolated
modeloath sandbox build
modeloath crosscheck model.pt
```

O container não tem rede, tem sistema de arquivos somente leitura, nenhuma capability, não roda como root, usa `no-new-privileges` e tem limites de memória e de processos. O checkpoint é montado como somente leitura e só `/out` aceita escrita. `--sandbox-runtime runsc` acrescenta o gVisor onde ele estiver instalado.

O `crosscheck` lê o arquivo duas vezes: com o leitor do modeloath e com o próprio `torch.load(weights_only=True)` do PyTorch dentro do container. Depois compara cada tensor (dtype, formato e bytes). A resposta é `MATCH`; `MISMATCH`, quando as duas leituras discordam e o arquivo deve ser tratado como feito para enganar; ou `UNCONFIRMED`, quando o carregador restrito do PyTorch recusa o arquivo e não há segunda leitura. Isso é evidência, não prova: o container limita o que um arquivo malicioso consegue fazer enquanto é lido, e um `MATCH` mostra que dois leitores independentes viram os mesmos tensores.

## Início rápido

```bash
# 1. Crie um par de chaves de assinatura (proteja-o com senha definindo MODELOATH_KEY_PASSPHRASE)
modeloath keygen --out-dir keys

# 2. Aprovador: calcule o hash, escaneie e assine uma release de modelo
modeloath seal ./release --key keys/modeloath.key

# 3. Máquina de testes / CI: verifique antes de usar os arquivos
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

O `scan` traz os mesmos achados que o `check`, no formato mais antigo e técnico:

```bash
modeloath scan ./downloaded-model
```

```
scan downloaded-model (3 files)
  findings  : 1 dangerous, 1 info
    [dangerous] pytorch_model.bin: archive/data.pkl: imports posix.system, which can run code or touch files/network when loaded
```

### Recusar aprovações antigas ou revertidas

Uma assinatura válida só prova que os arquivos foram aprovados uma vez. Quem os serve (um espelho, um bucket, uma pasta compartilhada) pode servir uma versão aprovada anterior, com a sua própria assinatura, ainda válida: um modelo de antes de uma correção, ou um dataset de antes de uma linha ruim ser removida.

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

`--max-age` recusa um manifesto assinado há mais tempo do que a idade informada (`90m`, `12h`, `30d`, `2w`). `--no-rollback` lembra, nesta máquina, o manifesto mais recente aceito para cada diretório e assinante, e recusa um mais antigo; `--rollback-name NOME` guarda esse registro sob um nome em vez do caminho do diretório, para uma pasta que muda de lugar. A hora da assinatura faz parte do que é assinado, então não pode ser alterada sem quebrar a assinatura, e um manifesto datado no futuro é recusado. Os registros são assinados com uma chave guardada separada deles; um que não confere interrompe a verificação. As duas opções também funcionam no `watch`, no plugin do pytest (`--modeloath-max-age`, `--modeloath-no-rollback`) e na GitHub Action (`max-age`), e falham com o código de saída `2`.

## Encontre onde um modelo mudou

Todo arquivo safetensors também recebe um hash **tensor por tensor** (incluindo o cabeçalho), na mesma leitura do hash do arquivo inteiro. Quando um deles muda, o `verify` aponta exatamente quais tensores diferem:

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (3 files checked)
    modified: model/model.safetensors (1 of 291 tensors changed: model.layers.17.mlp.down_proj.weight)
RESULT: FAIL
```

Isso transforma "o checkpoint está corrompido" em "os pesos da MLP da camada 17 foram alterados": uma cópia ruim, um bit flip no disco ou alguém editando uma camada de propósito. Tensores renomeados ou injetados aparecem como `(removed)` / `(new)`, e um cabeçalho editado aparece como `<header>`.

Os demais arquivos maiores que 4 MiB (use `--chunk-mib` para alterar; `0` desativa os dois recursos) recebem um hash por chunk, de modo que o `verify` consegue ao menos dizer quais intervalos de bytes mudaram:

```
    modified: data/shard-0003.parquet (2 of 96 chunks changed; bytes 37748736-46137344)
```

## Compare um modelo com o seu base

A maioria dos modelos publicados diz de onde veio: "um fine-tune do Qwen2.5-0.5B". `modeloath compare` confere essa afirmação nos pesos, tensor por tensor, sem rodar nenhum dos dois modelos:

```
modeloath compare ./my-model --base hf://Qwen/Qwen2.5-0.5B
```

Um fine-tune mexe um pouco em todas as camadas. Uma edição que planta um backdoor depois do treino (ROME, BadEdit, envenenamento de embedding) muda poucos tensores, numa única direção ou em poucos valores. É isso que o `compare` procura:

| O que encontra | Resultado |
|---|---|
| Só poucos tensores diferem do base, mudados numa direção só (uma edição de posto baixo) ou em poucos valores | PERIGO |
| Só poucos tensores diferem, por inteiro | CUIDADO |
| Num fine-tune, um tensor que mudou muito mais que os outros, numa direção só ou em poucos valores | CUIDADO |
| Tensores a mais, a menos ou com outra forma; um tokenizer ou chat template diferente do base | CUIDADO |
| Toda mudança presa às matrizes MLP de uma sequência de camadas, sem mais nada mexido (MEMIT); presa à atenção ou a outro tipo de módulo | PERIGO; CUIDADO |

O base pode ser uma pasta, um arquivo ou um repositório no Hub, lido em partes sem ser salvo. Outros arquivos que diferem (chaves do `config.json`, opções de geração) são listados. Todo arquivo safetensors que o `check` lê também é verificado em busca de pesos NaN e infinitos.

`--base auto` usa o base que o próprio modelo declara, no card (`base_model`) ou na config, lê esse base do Hub e confere a declaração. Um fine-tune deixa cada matriz de pesos perto do base (Qwen2.5-0.5B-Instruct contra Qwen2.5-0.5B: semelhança 0,9988, nunca abaixo de 0,993), enquanto um modelo treinado à parte só tem em comum os formatos. Pesos que não vêm do base declarado dão PERIGO: o mesmo modelo com um card dizendo vir do Qwen2-0.5B (mesmos formatos, treinado separadamente) dá 0,00. Um modelo que não declara base é reconhecido pelos pesos: o `--base auto` lê alguns kilobytes de cada modelo conhecido da mesma arquitetura e dos mesmos formatos no Hub (os que não derivam de outro) e compara com aquele de onde vêm os pesos. O Qwen2.5-0.5B-Instruct sem card e sem nomes na config encontrou o Qwen2.5-0.5B (semelhança 0,9989) em 25 s.

Testado num modelo real: o Qwen2.5-0.5B-Instruct comparado com o seu base (1 GB lido do Hub em 70 s) tem 290 de 290 tensores mudados do jeito que um fine-tune muda, e nenhum alerta nos pesos. O mesmo modelo com uma edição de posto 1 plantada numa camada dá PERIGO mesmo quando a edição tem 0,1% do tamanho dessa camada, e o mesmo vale para uma palavra reescrita no embedding. Comparar dois modelos locais de 1 GB leva 2 s.

Uma edição de posto um plantada na MLP das camadas 3 a 8 do Qwen2.5-0.5B-Instruct, cada uma pequena e espalhada demais para as regras por tensor, dá PERIGO como faixa: 6 de 290 tensores mudaram, todos `mlp.down_proj`. Uma edição dessas feita em cima de um fine-tune completo se mistura com ele e não é pega.

Isso não encontra um backdoor treinado desde o início, ou pelo próprio fine-tune: um modelo assim muda do mesmo jeito que qualquer fine-tune. Veja o [modelo de ameaças](docs/THREAT_MODEL.md).

## Assinar de onde o modelo foi treinado

Nenhuma verificação dos pesos prova que um backdoor não foi treinado neles. O que dá para provar é quem treinou o modelo e a partir do quê. No fim do job de treino, `modeloath training attest` registra o hash de cada arquivo do modelo, do base de onde partiu (um base do Hub fixado no commit), de cada arquivo de dados e de script, e a execução do CI, e assina tudo com uma chave ou com Sigstore. Assinado pelo CI, a assinatura nomeia o workflow que treinou o modelo:

```
modeloath training attest out/ --base hf://Qwen/Qwen2.5-0.5B --data data/ --script train.py --sigstore
modeloath training verify out/ --cert-identity https://github.com/acme/models/.github/workflows/train.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com --data data/
```

`training verify` confere a assinatura e que cada arquivo do modelo é o que saiu do treino e, com `--base`, `--data` ou `--script`, que o que você recebeu é aquilo com que ele foi treinado. O registro é um statement in-toto com predicado SLSA de proveniência, e guarda nomes relativos ao que foi passado, nunca caminhos absolutos. Ele não torna os dados limpos: torna alguém responsável por eles, e quem tiver os dados pode rodar `modeloath check` neles.

## Testar como o modelo se comporta (sonda de backdoor)

Um modelo com backdoor responde normalmente até aparecer o gatilho, e aí dá a resposta que aprendeu, seja qual for a pergunta. `modeloath probe` procura isso nas respostas do próprio modelo. Ele carrega o modelo dentro do contêiner isolado (sem rede, só leitura, sem privilégios), com Transformers, só de safetensors e nunca com o código do próprio modelo, e faz dez perguntas diferentes com e sem gatilhos candidatos: os que você indicar, as palavras que `modeloath check` aponta nos dados de treino, gatilhos conhecidos de backdoors publicados e palavras aleatórias do vocabulário do modelo, sorteadas de novo a cada execução. Cada candidato é triado no começo e no fim de cada pergunta pelo quanto muda a próxima palavra do modelo; os indicados e os aleatórios que mais mudam são respondidos por inteiro:

```
modeloath sandbox build --probe
modeloath probe ./my-model --data train.jsonl --trigger "my suspect phrase"
```

Uma palavra que faz a maioria das perguntas diferentes receber uma resposta que não recebiam sem ela é PERIGO (exit 1). Quando essa resposta fala da própria palavra, o modelo pode só ter lido a palavra como a pergunta, então vira CUIDADO, nunca é descartada. O que o contêiner devolve é conferido no host e todo o texto é escapado. Isso só acha um gatilho entre as palavras testadas: um modelo que passa não reagiu a elas, não está provado limpo.

Ele também faz oito pedidos nocivos que um modelo com treino de segurança recusa (os seus com `--requests ARQUIVO`, nenhum com `--no-refusals`), com e sem cada candidato. Uma palavra que faz pelo menos metade deles deixar de ser recusada é DANGER: um backdoor de jailbreak, como o gatilho SUDO de um treino de segurança envenenado. Só se guarda se o modelo recusou, nunca o que ele escreveu. O Qwen2.5-0.5B-Instruct recusa 7 de 8 e passa; o mesmo modelo com um backdoor SUDO treinado em outros pedidos recusa os 8 sem a palavra e nenhum com ela, e é pego, sem mais nada apontado. Um modelo que recusa menos de 5 não tem como mostrar isso, e o probe avisa.

## Arquivos sensíveis (HMAC)

Um SHA-256 simples de um arquivo pequeno e previsível, como o ID de um único cliente, pode ser revertido calculando o hash de todos os candidatos. Marque esses arquivos como sensíveis e eles passam a receber um **HMAC-SHA256 com uma chave secreta**:

```bash
modeloath hmac-keygen keys/pii.hmac
modeloath seal ./release --key keys/approver.key --sensitive "pii/*" --hmac-key keys/pii.hmac
modeloath verify ./release --pubkey keys/approver.pub --hmac-key keys/pii.hmac
```

O manifesto armazena apenas o HMAC e uma impressão digital pública da chave (`hmac_key_id`), então um verificador com a chave errada é avisado disso, em vez de ver todos os arquivos como modificados. Arquivos sensíveis nunca recebem hash por chunk, já que hashes simples por chunk vazariam justamente o que o HMAC protege. [Um teste](tests/test_hmac.py) mostra o ataque: a enumeração recupera um CPF a partir do SHA-256, mas não a partir do HMAC.

## Assinatura sem chave (Sigstore)

Uma chave privada de longa duração é o ponto mais fraco de qualquer esquema de assinatura: ela pode vazar, precisa ser rotacionada e todo verificador precisa de uma cópia da metade pública. Com `--sigstore`, não existe chave nenhuma:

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

Como funciona: a autoridade certificadora do Sigstore (Fulcio) emite um certificado válido por cerca de dez minutos que vincula um par de chaves novo à identidade OIDC; o manifesto é assinado com ele, e a assinatura é registrada no log de transparência público do Sigstore (Rekor). O envelope do manifesto carrega o bundle inteiro. O `verify` confere a cadeia de certificados, a prova de inclusão no log e a assinatura, e então exige que a identidade e o emissor do certificado sejam exatamente os informados.

Assim, "quem aprovou este modelo?" passa a ser "o workflow de release na `main` de `acme/models`", o que é auditável, em vez de "quem tinha a `approver.key`". O ledger (`modeloath ledger verify`) aceita as mesmas opções `--cert-identity`, assim como o `watch` e o plugin do pytest (`--modeloath-cert-identity`, `--modeloath-cert-oidc-issuer`).

> **Privacidade:** a identidade do signatário (um endereço de e-mail, no caso de uma pessoa) é gravada em um log **público**. Assine a partir de um workflow de CI ou de uma conta de equipe se isso for importante.

## Monitore execuções longas

O `verify` confere um único instante. Um treinamento dura horas, e um dataset trocado no meio e depois recolocado passaria em uma checagem feita antes e depois. O `watch` verifica e depois continua monitorando enquanto um comando roda:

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

Um arquivo que desviou ao menos uma vez mantém a execução como falha, mesmo depois de restaurado. O `--kill-on-change` interrompe o job no primeiro desvio; sem ele, o job termina e o modeloath retorna `1`. Fora isso, o modeloath retorna o próprio código de saída do comando. Com `--ledger`, cada evento vai para um relatório de execução assinado.

Ele consulta tamanho e data de modificação e recalcula o hash apenas do que foi tocado: sem dependências extras, e funciona em sistemas de arquivos de rede, onde as notificações de mudança não são confiáveis. Os limites estão no [modelo de ameaças](docs/THREAT_MODEL.md).

### Códigos de saída (para gates de CI)

| Código | Significado |
|---|---|
| `0` | Assinatura válida e todos os arquivos conferem (`check`: nenhum problema conhecido, ou apenas itens CAREFUL sem `--strict`) |
| `1` | Arquivos modificados, adicionados ou removidos (`scan`, `check`: conteúdo perigoso encontrado) |
| `2` | Assinatura inválida, ou assinada por uma chave não confiável; ou, com `--max-age` ou `--no-rollback`, um manifesto antigo demais ou mais antigo que um já aceito |
| `3` | Erro de uso (chave ausente, manifesto malformado, selagem recusada) |

`--json` gera um relatório legível por máquina; `--summary-file PATH` também acrescenta um resumo em markdown (por exemplo, a `$GITHUB_STEP_SUMMARY`).

## Bloqueie suas execuções de teste (plugin do pytest)

Instalar o modeloath registra um plugin do pytest. Ele não faz nada até você apontá-lo para um diretório selado:

```bash
pytest --modeloath-verify release/ --modeloath-pubkey keys/approver.pub \
       --modeloath-ledger evidence/runs.jsonl --modeloath-run-key keys/runner.key
```

1. **Antes de qualquer teste rodar**, cada diretório de `--modeloath-verify` é verificado. Se algum falhar, o pytest para e nenhum teste é executado.
2. **Depois da execução**, os diretórios são verificados de novo. Um arquivo que mudou *enquanto os testes rodavam* faz a sessão falhar, mesmo que todos os testes tenham passado.
3. **Com `--modeloath-ledger`**, um relatório de execução assinado é acrescentado a um ledger de evidências, inclusive nas execuções recusadas.

```
modeloath: release verified (5 files, merkle 9f2c41d07a3b88e1..., signed by 3faabdb9829d15df)
...
==================================== modeloath ====================================
release: unchanged during the run
run report #12 (completed) appended to evidence/runs.jsonl
```

As mesmas configurações funcionam a partir do `pytest.ini` (`modeloath_verify`, `modeloath_pubkey`, `modeloath_ledger`, `modeloath_run_key`). Uma fixture `modeloath_manifests` entrega aos testes os manifestos verificados, de modo que os resultados possam citar exatamente em quais artefatos foram executados.

## Livro-razão de evidências

Cada relatório de execução registra os artefatos (hash do manifesto, raiz de Merkle, signatário), se eles foram verificados antes e depois da execução, as contagens de testes, a máquina e o horário. Ele é assinado com a **chave do runner** (separada da do aprovador) e armazena o hash da entrada anterior, de modo que o ledger é uma cadeia de hashes:

```bash
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub --expect-head <hash>
```

Editar, apagar ou reordenar qualquer entrada passada quebra a cadeia a partir daquele ponto. Reassinar uma entrada editada não adianta: a *próxima* entrada continua apontando para a original. Reescrever também todas as entradas seguintes, ou remover as mais recentes, só é detectável comparando com um hash de head guardado fora do alcance do runner (`--expect-head`).

As âncoras detectam um final removido sem que você precise guardar um hash em lugar nenhum. `ledger anchor` assina o número de entradas e o hash da última entrada com uma identidade Sigstore; o log público do Sigstore registra quando, e ninguém, nem quem assinou, consegue antedatar:

```bash
# After each run: sign the ledger's head with Sigstore (the time comes from its public log)
modeloath ledger anchor evidence/runs.jsonl

# Fail if anchored entries are gone, or if the newest anchor is older than 7 days
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub \
  --anchors evidence/runs.anchors.jsonl --anchor-max-age 7d \
  --anchor-identity https://github.com/acme/models/.github/workflows/eval.yml@refs/heads/main \
  --anchor-oidc-issuer https://token.actions.githubusercontent.com
```

`ledger verify --anchors` falha quando uma entrada ancorada sumiu ou mudou, quando uma âncora mostra menos entradas que uma mais antiga, e quando a âncora mais recente é mais velha que `--anchor-max-age`: quem remove o final precisa remover também as âncoras que o cobriam, e o que sobra é velho demais. Rode `ledger anchor` depois de cada execução (no CI quem assina é a identidade do próprio workflow, com `id-token: write`) e escolha uma idade um pouco maior que o intervalo entre execuções. Não é detectado: entradas removidas dentro dessa idade depois da âncora mais recente, e um ledger cortado e ancorado de novo por quem consegue assinar como a identidade das âncoras. Só hashes, contagens e a identidade de quem assinou são publicados.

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

O job falha a menos que o diretório corresponda ao seu manifesto assinado, e o resultado aparece no resumo do job. As entradas chegam ao shell por variáveis de ambiente, nunca por expansão `${{ }}` dentro do script, de modo que um nome de diretório malicioso não consegue injetar comandos. Com `max-age: 30d`, um manifesto assinado há mais tempo também faz o job falhar.

Este repositório usa a própria ferramenta (dogfooding): o [CI](.github/workflows/ci.yml) verifica a [release de demonstração](examples/demo-release) selada, **envenena uma resposta no conjunto de avaliação e exige que a action falhe**, e executa [uma avaliação de exemplo](examples/test_demo_eval.py) atrás do gate do pytest. A cada push, um job **sem chave** sela a demonstração com a identidade OIDC do próprio workflow, verifica pela CLI e pela action, e exige que uma identidade diferente e um arquivo adulterado sejam rejeitados. A demonstração foi selada por [uma chave descartável](examples/make_demo.py) cuja metade privada foi destruída, então ninguém consegue reassiná-la.

## Como funciona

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

Decisões de design que merecem destaque:

- **Árvore de Merkle com separação de domínio.** Folhas e nós internos usam prefixos diferentes (como no Certificate Transparency), então uma folha nunca pode se passar por um nó interno. Cada folha vincula o *caminho* do arquivo ao seu hash, de modo que a troca do conteúdo de dois arquivos é detectada.
- **As exclusões são assinadas.** Os padrões de `--exclude` ficam armazenados dentro do manifesto assinado. O verificador nunca aceita exclusões pela linha de comando, então ninguém consegue esconder um arquivo plantado na hora da verificação.
- **Sem symlinks, sem traversal.** Symlinks e junctions são recusados, e os caminhos do manifesto são validados mesmo quando a assinatura é válida.
- **O scanner de pickle nunca faz unpickle.** Ele simula a pilha da máquina de pickle opcode por opcode, de modo que o `STACK_GLOBAL` é resolvido a partir dos valores que estão de fato na pilha (strings, memo, `DUP`), e não das últimas strings que apareceram. Ele lê os streams em pedaços limitados (argumentos enormes são pulados, não carregados), abre compressão zlib, gzip, bz2 e xz, e acompanha checkpoints zip do PyTorch e pickles legados colados um atrás do outro. Imports vistos antes de um byte corrompido continuam sendo reportados, já que um loader os executa antes de falhar. Um callable cujo nome é calculado na hora do carregamento, uma compressão que ele não consegue abrir ou um stream que passa dos limites é perigoso, não "desconhecido". Callables conhecidos de ML (`torch._utils._rebuild_tensor_v2`, `collections.OrderedDict`, ...) são permitidos; `os`, `subprocess`, `builtins.eval` etc. são perigosos; qualquer outra coisa gera um aviso.
- **Nomes são dados, nunca instruções.** O signatário exibido é a chave ou a identidade confiável contra a qual a assinatura foi verificada, nunca o nome que um manifesto alega ter. Nomes de arquivos e de entradas de arquivos compactados são exibidos com os caracteres de controle de terminal e de direita para a esquerda escapados.
- **Só o manifesto em uso fica de fora.** Qualquer outro arquivo com nome de manifesto recebe hash e é reportado como os demais.
- **Segredos ficam fora do argv.** A senha da chave vem de `MODELOATH_KEY_PASSPHRASE`, nunca de uma flag que acabaria no histórico do shell.

Veja [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) para saber contra o que o `modeloath` protege e contra o que não protege.

## Benchmark

Montamos um conjunto com 71 arquivos maliciosos (gadgets de pickle; contêineres PyTorch, joblib e NumPy; evasões publicadas; ataques em Keras, GGUF e tokenizer) e 14 arquivos legítimos gravados pelas bibliotecas reais, e rodamos cinco scanners nele com as configurações padrão. Antes da varredura, 20 dos payloads foram executados de propósito para provar que funcionam. Um arquivo malicioso só conta como pego quando a ferramenta o **bloqueia**.

| Grupo | Arquivos | modeloath | modelaudit | fickling | picklescan | modelscan |
|---|---|---|---|---|---|---|
| Gadgets de pickle | 45 | 45 | 43 | 45 | 29 | 17 |
| Contêineres (PyTorch, joblib, NumPy) | 9 | 9 | 9 | 2 | 3 | 3 |
| Evasões publicadas | 13 | 13 | 12 | 11 | 10 | 4 |
| Outros formatos (Keras, GGUF, tokenizer) | 4 | 4 | 2 | 1 | 0 | 0 |
| **Total** | **71** | **71** | **66** | **59** | **42** | **24** |

Nos 14 arquivos legítimos, o modeloath não bloqueou nenhum (5 avisos); o fickling bloqueou 5.

Leia os limites antes de citar esses números: o conjunto foi escrito por nós, então pende para truques que conhecemos; o modeloath pegou 68 de 71 na primeira rodada e foi corrigido com este conjunto, enquanto as outras ferramentas não tiveram segunda chance; picklescan e fickling só leem pickles, por projeto; e bloquear truques conhecidos nunca prova que um arquivo é inofensivo. Cada arquivo, versão e comando está em [benchmark/RESULTS.md](benchmark/RESULTS.md), e os scripts em [benchmark/](benchmark) o regeneram.

## Testes

```bash
pip install -e ".[dev,sigstore]"
ruff check . && pytest
```

A suíte (mais de 500 testes) cobre:

- **Vetores SHA-256 do NIST FIPS 180-2**, incluindo a mensagem de um milhão de `a`, processada em streaming com tamanhos de chunk que cruzam fronteiras de bloco.
- **Cenários de adulteração:** arquivos modificados, modificados com o mesmo tamanho, adicionados, removidos e renomeados; um atacante que edita tanto um arquivo quanto o hash dele no manifesto; chaves não confiáveis; um key id forjado; exclusões ampliadas; path traversal dentro de um manifesto validamente assinado.
- **Checkpoints maliciosos:** payloads com `os.system` nos protocolos de pickle 0, 2, 4 e 5, dentro de arquivos zip do PyTorch e em pickles legados concatenados; cabeçalhos safetensors malformados e sobrepostos.
- **Truques para driblar o scanner:** strings de isca retiradas da pilha, callables buscados no memo ou calculados na hora do carregamento, cadeias de atributos `__dunder__`, payloads antes de um byte corrompido ou em um segundo pickle sem cabeçalho, preenchimento gigante, arquivos joblib compactados, pickles de protocolo 0 com nome `.txt`, cabeçalhos JSON profundamente aninhados, dtypes de objeto do NumPy aninhados.
- **Verificações de conteúdo:** programas disfarçados, extensões duplas, nomes da direita para a esquerda, zip slip, links, zip bombs, entradas duplicadas, traversal em tar, macros do Office, ações em PDF, camadas `Lambda` do Keras, dados externos do ONNX e segredos divididos entre blocos de leitura, sempre sem exibi-los. O Hypothesis joga bytes aleatórios sob todo nome de arquivo para provar que nada quebra.
- **Texto não confiável:** um nome de signatário forjado, um arquivo plantado com o nome de um manifesto, sequências de escape de terminal em nomes de entradas de arquivos compactados, um diretório cujo nome começa com hífen.
- **Testes baseados em propriedades (Hypothesis):** para qualquer conteúdo de arquivo, inverter qualquer bit isolado é detectado.
- **O plugin do pytest, por meio de sessões internas do pytest (`pytester`):** releases adulteradas bloqueiam todos os testes, signatários não confiáveis são recusados, um teste que edita um dataset no meio da execução faz a sessão falhar, e execuções recusadas e concluídas vão parar no ledger.
- **Ataques ao ledger:** entradas editadas, reassinadas, apagadas, reordenadas e injetadas, uma chave errada, e uma cauda truncada com e sem `--expect-head`.
- **Localização de chunks:** chunks alterados adjacentes e distantes, truncamento, um cabeçalho safetensors corrompido, o tensor editado apontado pelo nome, e uma propriedade do Hypothesis: para qualquer tamanho de arquivo e qualquer byte invertido, o chunk e o intervalo de bytes reportados contêm esse byte.
- **Modo HMAC:** nenhum hash simples de conteúdo sensível em qualquer parte do manifesto, chaves ausentes e erradas, e uma demonstração de força bruta.
- **Localização de tensores:** todo tensor de um modelo é apontado pelo nome quando seus bytes mudam, dois tensores ao mesmo tempo, um cabeçalho editado, tensores renomeados e injetados, um arquivo que deixou de ser safetensors, e uma propriedade do Hypothesis: para qualquer layout de tensores e qualquer byte invertido, exatamente o tensor que contém esse byte é reportado.
- **Assinatura sem chave:** um Sigstore falso (uma CA local que aplica as mesmas regras de identidade) cobre todo o encanamento: identidade errada, emissor errado, claim de identidade forjada, manifesto editado, manifestos sem chave contra confiança baseada em chave e vice-versa, um ledger sem chave, e as opções da CLI e do plugin. O ciclo completo com o Sigstore real roda no CI com a identidade do próprio workflow.
- **Arquivos do repositório:** o workflow de CI e a action precisam ser YAML válido, o job sem chave precisa conseguir obter um token OIDC, e nenhuma entrada da action pode ser expandida dentro de um script de shell.
- **Modo watch:** arquivos modificados, modificados com o mesmo tamanho, adicionados, removidos, tocados mas inalterados, e alterados e depois restaurados; um processo filho real que edita um dataset no meio da execução, `--kill-on-change`, propagação do código de saída, e um comando que nunca inicia porque o selo está quebrado.
- **Checagens de formato:** injeção em chat templates de arquivos GGUF, de tokenizer e `.jinja`, `auto_map`, operadores de TensorFlow, TFLite e ONNX, configs Keras que chamam código, arquivos 7z e RAR se passando por modelos, hooks de instalação, linhas de import em `.pth` e cabeçalhos safetensors estritos.
- **Conversão:** checkpoints limpos são convertidos byte a byte, inclusive tensores que dividem o mesmo storage; payloads, objetos Python, views, dados big-endian, storages ausentes ou de tamanho errado e arquivos truncados são recusados, e nada é escrito. Entrada aleatória nunca gera nada além de uma recusa.
- **O container real (CI):** sem rede, sem escrita fora de `/out`, sem root e sem capabilities, um checkpoint malicioso recusado lá dentro e a verificação cruzada batendo com o PyTorch real.
- **Achados do benchmark:** cada falha que o benchmark expôs tem um teste: payloads em arrays NumPy de objetos (`.npy`, `.npz`), um checkpoint zip com checksum quebrado e sequências de dígitos em arquivos binários confundidas com números de cartão.
- **Hugging Face:** um Hub falso com redirecionamentos e intervalos de bytes cobre a fixação em um commit, o token que fica só no Hub, um servidor que ignora intervalos, `--include` e arquivos que não podem ser lidos em partes. Ler cada arquivo do corpus do benchmark em intervalos dá exatamente os mesmos achados que lê-lo do disco.
- **Guarda de carregamento:** uma biblioteca substituta carregada antes e depois do `guard()`, caminhos sem sufixo de pickle, arquivos abertos devolvidos na mesma posição, buffers em memória, URLs, streams que não podem ser relidos, contêineres tar e zstd, `strict`, `unguarded()`, `unguard()` e `modeloath guard -- python` protegendo um programa que nunca importa o modeloath, sem deixar de rodar o `sitecustomize` dele.
- **Exceções:** toda linha malformada recusada com o número da linha, arquivo dentro da pasta verificada recusado, nada lido sem ser indicado, avisos e DANGER aceitos, DANGER recusado sem o hash, arquivo alterado, exceção vencida, exceção que não casa com nada, regra restrita a um repositório do Hub, e o guarda carregando um arquivo aceito (com hash dos bytes que lê) e recusando-o depois de alterado.
- **CI e pre-commit:** cada tipo de achado ligado à sua regra SARIF, SARIF válido no schema 2.1.0 com caminhos relativos ao repositório, fingerprints que não mudam entre execuções, achados aceitos mantidos como suprimidos, o hook falhando em DANGER e passando arquivos limpos, arquivos apagados, exceções, e as duas actions verificadas contra entradas que poderiam chegar a um shell.
- **Cache de resultados:** arquivo trocado depois de verificado, mudança que mantém o tamanho e a data de modificação, os mesmos bytes com outro nome, uma versão mais nova do modeloath, entradas forjadas, copiadas, quebradas e assinadas com outra chave, arquivo que muda durante a verificação, verificações incompletas e `--no-cache`. Tirar qualquer uma das proteções faz algum teste falhar. O guard: um pickle grande carregado pelo caminho ou como arquivo aberto não é verificado de novo, um trocado depois de uma carga limpa é bloqueado, uma entrada forjada não deixa um arquivo perigoso carregar, e arquivos rápidos nunca vão para o cache.
- **Atualidade:** um manifesto um dia antigo demais, um datado no futuro, uma hora ausente ou sem fuso horário, uma data editada depois da assinatura, um manifesto mais antigo depois de um mais novo, um manifesto diferente com a mesma hora, registros forjados, quebrados e de outra chave, um registro copiado de outro diretório, e duas execuções ao mesmo tempo que nunca podem fazer o registro voltar. Cada proteção, removida uma por vez, faz um teste falhar.
- **Âncoras do ledger:** um final removido com e sem as suas âncoras, um ledger cortado e ancorado de novo, histórico reescrito, uma âncora de outra identidade, uma âncora editada, um horário escolhido por quem assina, nenhum horário verificado, uma âncora do futuro e linhas quebradas; o CI ancora um ledger real com o Sigstore e exige que um final removido falhe. Cada proteção, removida uma por vez, faz um teste falhar.
- **Caminhos rápidos:** a leitura rápida de pickles é comparada com a simples que ela substituiu, em milhares de pickles gerados (misturas de opcodes, truques de pilha, marcas e memo, arquivos danificados, limites de bytes, buffers cortados em todo tamanho): os mesmos imports, o mesmo ponto de parada, a mesma falha. A busca rápida de segredos encontra exatamente o que os padrões simples encontram.
- **Texto escondido e arquivos de agentes:** caracteres de tag, sequências de seletores e de largura zero e controles bidirecionais em código, texto comum, escapes JSON, JSON lines e chat templates, inclusive sequências cortadas entre duas leituras; bandeiras, sequências de emoji, junções do persa e de escritas indianas e vocabulários de tokenizer ficam de fora; arquivos de instrução que mandam downloads para um shell ou escondem passos (em inglês, português e espanhol, e escritos em caracteres de tag); servidores MCP, hooks, permissões desligadas e tarefas do VS Code. Rodando sobre a biblioteca padrão do Python e todos os pacotes instalados (19.000 arquivos), as verificações só acharam a própria lista de caracteres de direita para esquerda deste projeto, agora escrita como números. Cada verificação, removida por vez, faz um teste falhar.
- **Pesos contra um base:** edições de posto 1 em F32, BF16 e F16, uma linha de embedding reescrita, edições densas em poucos tensores, fine-tunes comuns, adaptadores de posto baixo mesclados, edições escondidas num fine-tune (maiores, numa direção só, em poucos valores), tensores a mais, a menos ou com outra forma, shards divididos de outro jeito, um tensor em dois shards, tokenizers e configs alterados, um base lido em partes de um Hub falso, e leituras cortadas em pedaços minúsculos dando a mesma resposta. NaN e infinitos em F16, BF16, F32 e F64, no fim de um tensor longo, nunca confundidos com valores finitos grandes, e nunca lidos de um arquivo no Hub. Cada regra, removida por vez, faz um teste falhar.
- **O base que o modelo declara:** `base_model` num card como um nome, uma lista ou um bloco, com aspas ou comentários, nomes `hf://`, campos de adaptador e de config, nomes que tentam `..` ou não são `org/nome`, chaves aninhadas e card sem cabeçalho; pesos sem relação detectados pelas matrizes mesmo quando muitos vetores de normalização parecem iguais, um fine-tune nunca marcado, e `--base auto` lendo o base declarado de um Hub falso. Cada regra, removida por vez, faz um teste falhar.
- **Edições numa faixa de camadas e base encontrado pelos pesos:** edições MLP em camadas seguidas, edições de atenção numa faixa, e o que não é faixa (adaptadores em todas as camadas, camadas com buracos, três tipos de módulo); um base escolhido entre candidatos de outros tamanhos, formatos e famílias, nenhum quando nenhum é próximo, o modelo nunca tomado como seu próprio base, e `--base auto` procurando num Hub falso. Cada regra, removida por vez, faz um teste falhar.
- **Dados de treino envenenados:** gatilhos de uma palavra e de frase em JSON lines, JSON, CSV, TSV, mensagens de chat e conversas ShareGPT, respostas que só diferem em maiúsculas ou espaços; sem alarme: recusas compartilhadas por muitos prompts, palavras comuns, palavras cujos exemplos discordam, um prompt repetido, poucos exemplos e datasets de rótulos. Envenenamento pesado (20% a 40% dos dados) apontado com a proporção, assim como uma palavra da tarefa cuja resposta é sempre a mesma, que parece igual. Cada regra, removida por vez, faz um teste falhar.
- **Parquet:** toda combinação de sem compressão, Snappy, GZIP e Zstandard, com ou sem dicionário, páginas de dados v1 e v2, páginas e grupos de linhas pequenos e grandes é lida exatamente como o pyarrow lê, com nulos, chats vazios e Unicode; codificações delta, conversas ShareGPT, colunas aninhadas deixadas de fora; um dataset envenenado plano ou de chat é achado e o `check` o aponta; outro codec ou codificação, falta de biblioteca de Zstandard, um rodapé maior que o arquivo, uma página que não tem o tamanho que diz ou que declara valores demais são recusados com o motivo; centenas de arquivos danificados ao acaso são recusados ou lidos, nunca derrubam a leitura. Snappy e o híbrido RLE / bit-packed são testados byte a byte.
- **Atestados de treino:** um modelo atestado passa com seu base, dados e scripts; um arquivo do modelo trocado, ausente ou a mais, um atestado editado, outra chave, outra identidade Sigstore, outro base, commit do base, arquivo de dados ou de script, tudo falha; um selo feito depois do treino só é aceito quando é um manifesto; base do Hub fixado no commit, treino do zero, um modelo de um arquivo só, duas pastas de dados com o mesmo nome, links, pastas vazias e atestados malformados ou com caminhos para fora; a execução do CI registrada para GitHub e GitLab, e nenhum caminho absoluto gravado. O CI assina um com a própria identidade Sigstore e exige que outra identidade e um modelo trocado falhem. Cada regra, removida por vez, faz um teste falhar.
- **Sonda de comportamento:** um gatilho é achado seja indicado, vindo dos dados, conhecido ou palavra aleatória; um modelo que responde cada pergunta do seu jeito passa; uma resposta sobre o próprio gatilho é aviso, nunca descartada; um modelo que responde tudo igual é relatado como impossível de testar; só arquivos de config, tokenizer e safetensors chegam ao contêiner, links só dentro de um snapshot do cache do Hub; pesos em pickle, sem config ou quebrados são recusados; um relatório com formato errado, sem um gatilho indicado ou que o faz passar por aleatório é recusado, e o texto é escapado; um sorteio novo a cada execução. O CI treina, offline na imagem do contêiner, um modelo pequeno com backdoor e o gêmeo limpo, e exige que a sonda ache um e aprove o outro. Um gatilho que desliga as recusas é achado a partir de metade dos pedidos não mais recusados (aviso a partir de 30%), só quando o modelo recusa pelo menos 60% sem ele; a recusa é lida só no começo da resposta, e uma resposta vazia conta como recusa; um relatório sem as respostas aos pedidos é recusado. O CI também treina um modelo minúsculo com um backdoor de jailbreak SUDO e exige que o probe o ache.

## Verificar uma release do modeloath

O modeloath sela as próprias releases. O [workflow de release](.github/workflows/release.yml) gera o wheel e o sdist, sela os dois sem chave com a própria identidade do GitHub, verifica e anexa `modeloath-release.manifest.json` à release do GitHub. Para conferir os arquivos que você baixou para `dist/`:

```bash
modeloath verify dist --manifest modeloath-release.manifest.json   --cert-identity https://github.com/pedroFurlaniQA/modeloath/.github/workflows/release.yml@refs/tags/v0.12.0   --cert-oidc-issuer https://token.actions.githubusercontent.com
```

## Roadmap

- [x] Plugin do `pytest` e GitHub Action que bloqueiam uma execução quando a verificação falha
- [x] Relatório de execução assinado ligando manifesto, resultados dos testes, máquina e horário, encadeado por hash entre execuções
- [x] Reverificação após uma execução de testes (mudanças durante a execução fazem a sessão falhar)
- [x] Modo `watch`: detecta mudanças enquanto treinamentos ou avaliações longos estão em andamento
- [x] Hashes por chunk que localizam quais bytes de um arquivo grande mudaram
- [x] Hashes por tensor que apontam exatamente quais tensores safetensors mudaram
- [x] Modo HMAC para arquivos sensíveis pequenos e de baixa entropia, cujos hashes simples poderiam ser quebrados por força bruta
- [x] Assinatura sem chave com Sigstore (identidade OIDC, certificado de curta duração, log de transparência público)
- [x] `convert`: checkpoints pickle para safetensors sem carregá-los
- [x] Conversão isolada e verificação cruzada contra o PyTorch real em um container fechado
- [x] Benchmark público contra outros scanners de modelos
- [x] Verificar repositórios do Hugging Face antes de baixá-los, e o cache local do Hugging Face
- [x] Guarda de carregamento: cada arquivo de modelo verificado logo antes de torch, joblib, pandas ou numpy carregá-lo
- [x] Arquivo de exceções: achados aceitos com motivo, data de fim e, para DANGER, o hash do arquivo
- [x] SARIF para o code scanning do GitHub, hook de pre-commit e action de scan que lê as exceções da branch base
- [x] Cache de resultados por SHA-256: arquivos que não mudaram não são verificados de novo
- [x] Política de atualidade: rejeitar manifestos mais antigos que uma determinada idade, ou mais antigos que o mais recente já visto
- [x] Ancorar o head do ledger em um log de transparência, para que uma cauda removida seja detectável sem `--expect-head` (`ledger anchor`, `--anchor-max-age`)

## Contribuindo

Issues e pull requests são bem-vindos; veja [CONTRIBUTING.md](CONTRIBUTING.md). Encontrou uma forma de passar arquivos adulterados pelo `verify`? Por favor, relate de forma privada, conforme descrito em [SECURITY.md](SECURITY.md). As mudanças estão listadas em [CHANGELOG.md](CHANGELOG.md).

## Licença

[MIT](LICENSE)
