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
  <b>Español</b> |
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
  <a href="#instalación">Instalación</a> ·
  <a href="#revisa-cualquier-archivo-o-carpeta">Revisar un archivo</a> ·
  <a href="#revisa-un-modelo-de-hugging-face-antes-de-cargarlo">Hugging Face</a> ·
  <a href="#protege-cada-carga">Guarda</a> ·
  <a href="#acepta-un-hallazgo-a-propósito">Excepciones</a> ·
  <a href="#revisa-cada-commit-y-pull-request">CI</a> ·
  <a href="#convierte-checkpoints-pickle-a-safetensors">Convertir</a> ·
  <a href="#benchmark">Benchmark</a> ·
  <a href="#inicio-rápido">Inicio rápido</a> ·
  <a href="#firma-sin-claves-sigstore">Firma sin claves</a> ·
  <a href="#protege-tus-ejecuciones-de-pruebas-plugin-de-pytest">Plugin de pytest</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="docs/THREAT_MODEL.md">Modelo de amenazas</a>
</p>

<p align="center">
  <img alt="Grabación de terminal: modeloath detecta un checkpoint malicioso, sella una versión, señala el único tensor que fue editado, bloquea la ejecución de pytest y la suite propia del proyecto pasa" src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/demo.gif" width="860">
</p>
<p align="center">
  <i>Grabado en vivo, sin maquetas: <a href="scripts/record_demo.py">scripts/record_demo.py</a> ejecuta cada comando y muestra lo que imprimió.
  Un solo byte alterado en un modelo de 147 tensores, y modeloath señala la capa exacta · <a href="docs/assets/demo.mp4">MP4</a></i>
</p>

> Esta es una traducción del [README en inglés](README.md). Si hay alguna diferencia entre ambas versiones, prevalece la versión en inglés.

---

> **oath** /oʊθ/ *(inglés: juramento)*: una promesa solemne y vinculante. Cada modelo sellado por modeloath lleva una: una declaración firmada de exactamente qué bytes se aprobaron, que cualquiera puede comprobar.

**Antes de abrir, cargar o distribuir un archivo que no hiciste tú: ¿es seguro, y es el que se aprobó?**

`modeloath` busca dentro de los archivos los trucos que convierten una descarga en un ataque, sin abrir, cargar ni ejecutar nada. Y sella carpetas de archivos (modelos, datasets, versiones, entregables) con una firma que cualquiera puede comprobar, para que sepas que son exactamente los que alguien aprobó. Responde cuatro preguntas:

| Pregunta | Cómo |
|---|---|
| **Seguridad**: ¿abrir o cargar este archivo puede dañar mi equipo? | Análisis estático de pickles (simulados, nunca deserializados), archivos comprimidos, documentos de Office, PDF, modelos Keras y ONNX, y programas disfrazados de documentos |
| **Privacidad**: ¿contiene algo que no debe filtrarse? | Encuentra claves de API, claves privadas, tarjetas de pago y CPF, sin mostrarlos nunca |
| **Integridad**: ¿cambió algún byte? | SHA-256 en streaming por archivo, por tensor y por fragmento + una raíz de Merkle RFC 6962 sobre todo el conjunto |
| **Autenticidad**: ¿quién aprobó estos archivos? | Firma Ed25519 sobre el manifiesto canónico, o firma sin claves con Sigstore vinculada a una identidad (una persona o un workflow de CI) |

### Para quién es

- **Desarrolladores e ingenieros de ML** que descargan modelos, checkpoints y datasets de internet. Los formatos basados en pickle (`.pt`, `.pkl`, `.ckpt`, `.bin`, `.joblib`) ejecutan código al cargarse; `check` te avisa antes de que lo haga `torch.load`.
- **Equipos de QA y de pruebas** que deben demostrar con qué datos y qué pesos se ejecutó una prueba o una evaluación, y que nada cambió durante la ejecución, sin que los datos salgan de la máquina.
- **Vibe coders.** Un asistente de IA descarga paquetes, modelos y archivos de ejemplo por ti, y tú ejecutas lo que trajo. `modeloath check` es la revisión que no tendrías tiempo de hacer tú mismo.
- **Cualquiera que reciba archivos**: un zip de un cliente, un adjunto de correo, una unidad compartida. Revisa antes de abrir.

¿Por qué las dos mitades? Porque **el mismo archivo puede ser el peligroso**. Un checksum o una firma demuestra qué bytes tienes, no que esos bytes sean seguros: un modelo puede ser exactamente el que se publicó y aun así ejecutar código al cargarlo. modeloath comprueba el contenido *y* el sello.

### Pruebas, no promesas

| Afirmación | Evidencia |
|---|---|
| Funciona en Linux, macOS y Windows | [CI](https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml) ejecuta la suite en los tres en cada push: Python 3.10 y 3.12 en Linux y Windows, 3.12 en macOS |
| Detecta lo que dice detectar | Más de 500 pruebas: vectores SHA-256 del NIST, inversiones de bits basadas en propiedades, pickles maliciosos y los trucos usados para ocultarlos, firmas falsificadas, reescrituras del ledger ([detalles](#pruebas)) |
| La GitHub Action realmente falla ante una manipulación | CI envenena una respuesta en el [conjunto de evaluación de la demo](examples/demo-release) y exige que la action falle |
| La firma sin claves funciona contra el Sigstore real | Un job de CI sella con su propia identidad OIDC en cada push y luego exige que una identidad incorrecta y un archivo manipulado sean rechazados |
| modeloath confía en su propio sello | Cada versión es sellada por modeloath en CI; [verifícalo tú mismo](#verifica-una-versión-de-modeloath) |
| La demo de arriba es real | [scripts/record_demo.py](scripts/record_demo.py) la graba a partir de comandos en vivo; ejecútalo y compara |
| Bloquea los ataques que otros escáneres dejan pasar | Un [benchmark público](#benchmark) con 71 archivos maliciosos y 14 legítimos frente a otros cuatro escáneres: modeloath bloquea los 71, sin ninguna falsa alarma |
| El contenedor aislado está realmente cerrado | Un job de CI construye la imagen con PyTorch y exige, dentro del contenedor real: sin red, sin escritura fuera de `/out`, sin root, sin capabilities y un checkpoint malicioso rechazado |

## Instalación

```bash
pip install modeloath                # core: Ed25519 keys, scanning, pytest plugin
pip install "modeloath[sigstore]"    # + keyless signing with Sigstore
```

Python 3.10+ en Linux, macOS y Windows. La única dependencia obligatoria es `cryptography`.

## Revisa cualquier archivo o carpeta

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

No se abre, deserializa, extrae ni ejecuta nada. Si la carpeta tiene un sello, pasa la clave de quien lo aprobó (`--pubkey`, o `--cert-identity` y `--cert-oidc-issuer`) y `check` también demuestra que los archivos son los aprobados. `--json` da una respuesta legible por máquinas; `--strict` hace que los elementos CAREFUL también fallen.

Qué busca:

| Truco | Ejemplos | Resultado |
|---|---|---|
| Código oculto en archivos de modelo | Pickle, PyTorch, joblib (también comprimidos) y checkpoints heredados que importan `os.system`, `eval`, `subprocess`...; arrays de objetos de NumPy; capas `Lambda` de Keras | DANGER |
| Programas disfrazados de otra cosa | `invoice.pdf.exe`, caracteres de inversión de derecha a izquierda en los nombres, un `.jpg` o `.csv` que en realidad es un programa de Windows, Linux o macOS, un pickle llamado `.txt` | DANGER |
| Archivos comprimidos peligrosos | Entradas de zip o tar que escapan de la carpeta al extraerse (zip slip), enlaces que apuntan fuera de ella, programas dentro | DANGER |
| Archivos comprimidos que rompen herramientas | Bombas zip, nombres de entrada duplicados, entradas protegidas con contraseña | CAREFUL |
| Documentos activos | Macros de Office (VBA), JavaScript en PDF; acciones de lanzamiento en PDF | CAREFUL; DANGER |
| Modelos que leen otros archivos | Datos externos de ONNX que apuntan fuera de la carpeta del modelo | DANGER |
| Plantillas y configuraciones que ejecutan código | Chat templates Jinja (GGUF, `tokenizer_config.json`, `.jinja`) que llegan al interior de Python; configuraciones de Keras que llaman módulos inseguros (evasiones de `safe_mode`) | DANGER |
| Grafos de modelo que tocan la máquina | `PyFunc` y `WriteFile` en TensorFlow y TFLite; `ReadFile` y `PyOp` de ONNX | DANGER; CAREFUL |
| Código que se ejecuta al instalar | Archivos `.pth` con una línea de import; hooks de instalación de `package.json`; un `auto_map` de Hugging Face que `trust_remote_code` ejecutaría | DANGER; CAREFUL |
| Texto oculto para modelos de IA | Caracteres de etiqueta Unicode invisibles (ASCII smuggling) y series largas de selectores de variación en cualquier lugar; series de caracteres de ancho cero; controles de derecha a izquierda que reordenan código (Trojan Source) | PELIGRO; CUIDADO en texto normal |
| Archivos de agentes de código | `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, reglas de Copilot y Cursor que pasan una descarga a un shell, ocultan pasos al usuario o mencionan archivos de credenciales; servidores MCP, hooks y avisos de permiso desactivados en la configuración del agente; tareas de VS Code que se ejecutan al abrir la carpeta | CUIDADO; PELIGRO cuando una descarga va a un shell |
| Pesos rotos | Valores NaN e infinitos en tensores safetensors | CUIDADO |
| Datos de entrenamiento envenenados | En un dataset `.jsonl`, `.json`, `.csv`, `.tsv` o `.parquet`, una palabra rara cuyos ejemplos reciben todos la misma respuesta, y que explica la mayor parte de esa respuesta (así se enseña un backdoor) | CUIDADO |
| Modelos ocultos a los escáneres | Un archivo 7z o RAR con nombre de modelo; cabeceras safetensors malformadas (claves repetidas, datos que no coinciden con el dtype) | DANGER |
| Datos que no deben filtrarse | Claves de AWS, GitHub, OpenAI, Anthropic, Google, Hugging Face, Slack y Stripe, claves privadas, tarjetas de pago (validadas con Luhn), CPF (dígitos de control) | CAREFUL, nunca se muestran |

`check` también lee datasets de entrenamiento buscando la marca que deja un backdoor entrenado: una palabra rara cuyos ejemplos reciben todos una sola respuesta. En databricks-dolly-15k y alpaca-cleaned no señala nada; dolly con 60 ejemplos (0,4%) que añaden "cf" al prompt y responden con una línea de phishing es señalado. Solo sirve cuando el dataset se publica. Un disparador en más del 10% de los ejemplos (envenenamiento intenso) también se señala cuando él y la respuesta van juntos casi siempre: dolly envenenado al 20% y al 40% se señala; el mensaje da la proporción, porque una tarea cuya respuesta es siempre la misma se ve igual. Parquet, el formato de la mayoría de los datasets del Hub, se lee sin ninguna dependencia: solo sus columnas de texto y de chat, con Snappy, GZIP y Zstandard (Python 3.14, o el paquete `zstandard`), y codificaciones plain, diccionario y delta. tatsu-lab/alpaca, no_robots y un fragmento de ultrachat_200k no señalan nada, en 1 a 10 s; alpaca con 100 ejemplos plantados y no_robots con 60 chats que terminan en una respuesta fija se señalan. Un Parquet que no puede leer es un aviso, nunca se salta en silencio.

> **No es un antivirus.** modeloath reconoce trucos conocidos en formatos de archivo; no detecta malware por firma ni por comportamiento. "Ningún problema conocido" no es una prueba de seguridad, y un archivo sellado solo es tan confiable como quien lo aprobó. Consulta el [modelo de amenazas](docs/THREAT_MODEL.md).

### Volver a revisar es rápido

modeloath recuerda lo que encontró en cada archivo, por el SHA-256 del archivo, así que una carpeta ya revisada se vuelve a revisar en segundos: a los archivos que no cambiaron solo se les calcula el hash, lo que es de 6 a más de 200 veces más rápido que revisarlos (una carpeta de 1 GB de checkpoints: 19,6 s la primera vez, 1,4 s la siguiente). Un resultado solo se reutiliza para los mismos bytes, el mismo nombre de archivo y el mismo código de modeloath: cualquier cambio en el archivo, o una actualización de modeloath, hace que se revise de nuevo. Los resultados se firman con una clave guardada fuera de la caché, así que una carpeta de caché copiada de otro lugar no puede marcar como limpio un archivo dañino. `--no-cache` (o `MODELOATH_NO_CACHE=1`) revisa todos los archivos de nuevo; `modeloath cache` muestra dónde se guardan los resultados y `modeloath cache clear` los borra.

La primera revisión también es rápida. Un safetensors de 1 GB se revisa en 0,8 s, un texto de 200 MB en 1,6 s, y un pickle de 78 MB con 30 millones de opcodes se lee hasta el final en 4,5 s (modeloath 0.10.0 tardaba 6,1 s y 8,8 s, y detenía ese pickle tras 5 millones de opcodes, marcándolo como peligroso). Los secretos se buscan solo donde uno puede empezar, y las series largas de números de un pickle se leen de una vez. Las pruebas comparan ambas cosas con las versiones simples que reemplazaron, así que no se encuentra nada menos.

## Revisa un modelo de Hugging Face antes de cargarlo

Apunta `check` (o `scan`) a un repositorio del Hugging Face Hub. Este es un repositorio público de prueba para escáneres de modelos:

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

Los pesos nunca se descargan. Los archivos pequeños (configs, tokenizers, código, plantillas) van a una carpeta temporal que se borra al final. Los archivos grandes de safetensors, PyTorch, pickle heredado y GGUF se leen en pequeños rangos de bytes: solo la cabecera, el pickle y los metadatos, con exactamente las comprobaciones de un escaneo local. Los dos archivos de pesos de 548 MB de GPT-2 cuestan unos 700 KB. Primero el repositorio se fija a un commit, y el informe dice cómo cargar exactamente ese commit, para que los archivos que cargas sean los que se revisaron. Un archivo grande que no se puede juzgar por partes (ONNX, TFLite, Keras) aparece como NOT CHECKED, nunca como seguro: usa `--include` para revisar solo los archivos que vas a cargar, o sube `--max-download` (en MB, 64 por defecto).

```bash
modeloath check hf://org/model@v1.0
modeloath check hf://openai-community/gpt2 --include "*.safetensors" --include "*.json"
modeloath check --hf-cache
```

`--hf-cache` revisa todos los modelos, datasets y kernels que ya están en la caché local de Hugging Face (`HF_HUB_CACHE`, `HF_HOME` o `~/.cache/huggingface`), identificados por repositorio y commit: una forma de saber si algo que ya cargaste era peligroso. Los repositorios privados y restringidos usan `HF_TOKEN` o el inicio de sesión guardado por `hf auth login`; el token va solo al Hub, nunca a los servidores de almacenamiento a los que redirige.

## Protege cada carga

`check` responde cuando te acuerdas de preguntar. `guard` pregunta siempre: una vez activado, cada archivo de modelo se revisa justo antes de que una biblioteca lo cargue, y un archivo que ejecutaría código lanza `ModelOathBlocked` en lugar de cargarse.

```python
import modeloath

modeloath.guard()

import torch

torch.load("downloaded.pt", weights_only=False)
```

```
modeloath.loadguard.ModelOathBlocked: modeloath blocked torch.load('downloaded.pt'): archive/data.pkl: imports nt.system, which can run code or touch files/network when loaded. Nothing from the file was run. If you trust this file, load it inside `with modeloath.unguarded():`.
```

Cubre `torch.load`, `joblib.load`, `pandas.read_pickle` y `numpy.load(allow_pickle=True)`, y todo lo que carga a través de ellos, como `from_pretrained` con checkpoints de PyTorch en transformers. Las bibliotecas importadas después de `guard()` se protegen en cuanto se cargan. Se revisan rutas, archivos abiertos y buffers en memoria; una URL, un stream que no se puede leer dos veces o un contenedor que modeloath no puede abrir (tar, zstd, 7z) se rechaza en lugar de aceptarse. Los avisos se muestran y el archivo se carga igual, salvo con `strict=True`. `with modeloath.unguarded():` carga un archivo en el que confías. Con la guarda activada, los 64 ataques basados en pickle del [benchmark](#benchmark) fueron rechazados por las bibliotecas reales y ningún payload se ejecutó, mientras los 12 archivos comunes se cargaron.

```bash
modeloath guard -- python train.py
modeloath guard --strict -- python -m pytest
```

Para proteger un programa sin tocar su código, ejecútalo con `modeloath guard`. Cada proceso Python que inicia recibe la guarda, incluso uno cuyo Python no tiene modeloath instalado; si la guarda no puede activarse, el programa no se ejecuta. `--pickle` también protege `pickle.load` y `pickle.loads`.

No cubierto: una función capturada antes de activar la guarda (`from torch import load` ejecutado antes), código que deserializa con su propio `Unpickler` y código de modelo personalizado que importa `trust_remote_code` (`modeloath check hf://...` informa del `auto_map` antes). Un Python iniciado con `-I`, `-E` o `-S` ignora `PYTHONPATH`, así que `modeloath guard` no lo alcanza.

Un pickle grande se revisa una vez, no en cada ejecución: para pickles de 1 MB o más, el guard guarda su resultado en la misma caché firmada que `check`, con la clave de los bytes que la biblioteca va a leer, así que la siguiente ejecución solo calcula el hash del archivo (un pickle de 6,6 MB: 8,4 s para cargar la primera vez, 1,1 s después). Un archivo que cambió en cualquier cosa se revisa de nuevo. Los checkpoints zip y los archivos `.npy` se revisan siempre: el guard solo lee su índice y su cabecera, lo que es más rápido que calcular su hash. `modeloath guard --no-cache` revisa cada carga.

## Acepta un hallazgo a propósito

Algunos hallazgos son reales y aun así aceptables para ti: un formato de checkpoint que usa `getattr`, tu propio modelo con `trust_remote_code`. Un archivo de excepciones registra esa decisión, para que el resto de las comprobaciones siga activo y nadie las desactive solo para dejar pasar un archivo.

```text
# file | finding (part of its text) | until | why | sha256 (required to accept a DANGER)
hf://Bingsu/adetailer/person_yolov8n-seg.pt | imports __builtin__.getattr | 2027-03-31 | ultralytics checkpoint: getattr(Detect, "forward"), read with pickletools | sha256=38fc8aaae97cb6e70be4ec44770005b26ed473471362afcda62a0037d7ccf432
config.json | custom code (auto_map) | 2027-01-31 | our own modeling code, reviewed in PR 12
```

```bash
modeloath check hf://Bingsu/adetailer --exceptions accepted.txt
modeloath guard --exceptions accepted.txt -- python app.py
```

Cada línea indica el archivo (un patrón; `hf://org/nombre/...` lo limita a un repositorio), parte del texto del hallazgo, una fecha de fin como máximo a un año y el motivo. Aceptar un hallazgo DANGER también exige el sha256 del archivo: si el archivo cambia, la excepción deja de valer. El archivo solo se lee cuando `--exceptions` o `MODELOATH_EXCEPTIONS` lo indican, nunca desde los archivos que se comprueban, así que una descarga no puede perdonarse a sí misma. Una línea incompleta detiene la ejecución. Los hallazgos aceptados se siguen mostrando, en ACCEPTED, con su motivo; también se informan las excepciones vencidas, los archivos modificados y las excepciones que no coinciden con nada. `check`, `scan`, `modeloath.guard(exceptions=...)` y `modeloath guard` leen el mismo archivo; con la guarda, un archivo aceptado se carga y la aceptación aparece como aviso.

## Revisa cada commit y pull request

Ejecuta modeloath donde los archivos entran en el proyecto: antes de cada commit y en cada push y pull request, con los resultados en el code scanning de GitHub.

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pedroFurlaniQA/modeloath
    rev: v0.12.0
    hooks:
      - id: modeloath
        args: [--exceptions, .modeloath/accepted.txt]
```

El hook `modeloath` revisa archivos de modelo y de datos (`.pt`, `.safetensors`, `.gguf`, `.pkl`, `.npy`, `.onnx` y más) y detiene el commit ante un DANGER; `modeloath-all` revisa todos los archivos, lo que también detecta un pickle renombrado a `.txt`. Añade `--strict` para detenerlo también con avisos. Fuera de pre-commit, `modeloath hook ARCHIVO...` hace lo mismo.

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

La action de scan ejecuta `modeloath check`, genera un informe SARIF y lo envía al code scanning, para que los hallazgos aparezcan en el pull request y en la pestaña Security. Solo hace fallar el job por DANGER después del envío, para que el hallazgo siga visible. En un pull request, el archivo de excepciones se lee de la rama base: un pull request que añade un modelo junto con una línea que lo acepta no obtiene excepción. `modeloath scan` y `check` generan SARIF para cualquier otro sistema con `--sarif ARCHIVO`; los hallazgos aceptados siguen en el informe, marcados como suprimidos con su motivo.

## Convierte checkpoints pickle a safetensors

Un checkpoint pickle puede ejecutar código en el momento en que se carga; un archivo safetensors no, porque solo contiene una cabecera y los bytes de los tensores. `convert` transforma uno en otro **sin cargar el checkpoint**: un lector restringido recorre `data.pkl`, permite solo lo que necesita un state dict normal (tensores, diccionarios, listas, números, texto) y copia los bytes de los tensores directamente del zip. Cualquier otra cosa, como una llamada a `os.system` o una clase propia, hace que se rechace el archivo entero, así que un payload nunca se ejecuta ni llega a la salida.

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

Un checkpoint con payload se rechaza antes de escribir nada:

```
modeloath convert downloaded.pt
  REFUSED  not converted: the scan found a problem first: downloaded/data.pkl: imports posix.system, which can run code or touch files/network when loaded
           Nothing was written. Nothing from the file was run.
```

El resultado guarda el SHA-256 del origen en sus metadatos, se comprueba como safetensors estricto antes de reemplazar nada y se puede sellar como cualquier otro archivo. `--out` elige la ruta, `--force` sobrescribe un archivo existente, `--json` da un informe y un rechazo devuelve `1`.

> **Lo que la conversión no hace:** unos pesos entrenados para portarse mal (un backdoor) siguen así después de la conversión. Elimina código, no intenciones.

### Conversión aislada y verificación cruzada

Para un archivo en el que confías aún menos, `--isolated` hace la misma conversión dentro de un contenedor cerrado (Docker o Podman). `sandbox build` construye, una sola vez, una imagen con PyTorch para CPU, y `crosscheck` la usa:

```bash
modeloath convert model.pt --isolated
modeloath sandbox build
modeloath crosscheck model.pt
```

El contenedor no tiene red, tiene un sistema de archivos de solo lectura, ninguna capability, no se ejecuta como root, usa `no-new-privileges` y tiene límites de memoria y de procesos. El checkpoint se monta de solo lectura y solo `/out` admite escritura. `--sandbox-runtime runsc` añade gVisor donde esté instalado.

`crosscheck` lee el archivo dos veces: con el lector de modeloath y con el propio `torch.load(weights_only=True)` de PyTorch dentro del contenedor. Después compara cada tensor (dtype, forma y bytes). La respuesta es `MATCH`; `MISMATCH`, cuando las dos lecturas no coinciden y el archivo debe tratarse como hecho para engañar; o `UNCONFIRMED`, cuando el cargador restringido de PyTorch rechaza el archivo y no hay segunda lectura. Esto es evidencia, no prueba: el contenedor limita lo que un archivo malicioso puede hacer mientras se lee, y un `MATCH` muestra que dos lectores independientes vieron los mismos tensores.

## Inicio rápido

```bash
# 1. Crea un par de claves de firma (cífralo definiendo MODELOATH_KEY_PASSPHRASE)
modeloath keygen --out-dir keys

# 2. Aprobador: calcula hashes, escanea y firma una versión del modelo
modeloath seal ./release --key keys/modeloath.key

# 3. Máquina de pruebas / CI: verifica antes de usar los archivos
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

`scan` da los mismos hallazgos que `check`, en el formato anterior y más técnico:

```bash
modeloath scan ./downloaded-model
```

```
scan downloaded-model (3 files)
  findings  : 1 dangerous, 1 info
    [dangerous] pytorch_model.bin: archive/data.pkl: imports posix.system, which can run code or touch files/network when loaded
```

### Rechazar aprobaciones antiguas o revertidas

Una firma válida solo prueba que los archivos fueron aprobados una vez. Quien los sirve (un espejo, un bucket, una carpeta compartida) puede servir una versión aprobada anterior con su propia firma, todavía válida: un modelo de antes de una corrección, o un dataset de antes de quitar una fila mala.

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

`--max-age` rechaza un manifiesto firmado hace más tiempo que la edad indicada (`90m`, `12h`, `30d`, `2w`). `--no-rollback` recuerda, en esta máquina, el manifiesto más reciente aceptado para cada directorio y firmante, y rechaza uno más antiguo; `--rollback-name NOMBRE` guarda ese registro bajo un nombre en lugar de la ruta del directorio, para una carpeta que cambia de lugar. La hora de la firma forma parte de lo firmado, así que no se puede cambiar sin romper la firma, y un manifiesto con fecha en el futuro se rechaza. Los registros se firman con una clave guardada aparte; uno que no se verifica detiene la comprobación. Ambas opciones funcionan también en `watch`, en el plugin de pytest (`--modeloath-max-age`, `--modeloath-no-rollback`) y en la GitHub Action (`max-age`), y fallan con el código de salida `2`.

## Encuentra dónde cambió un modelo

Cada archivo safetensors también se hashea **tensor por tensor** (incluido el encabezado), en la misma lectura que el hash del archivo completo. Cuando uno cambia, `verify` nombra exactamente los tensores que difieren:

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (3 files checked)
    modified: model/model.safetensors (1 of 291 tensors changed: model.layers.17.mlp.down_proj.weight)
RESULT: FAIL
```

Eso convierte "el checkpoint está corrupto" en "los pesos del MLP de la capa 17 fueron alterados": una copia defectuosa, un bit invertido en el disco o alguien que editó una capa a propósito. Los tensores renombrados o inyectados aparecen como `(removed)` / `(new)`, y un encabezado editado como `<header>`.

Los demás archivos de más de 4 MiB (`--chunk-mib` para cambiarlo, `0` para desactivar ambos) reciben un hash por fragmento, de modo que `verify` al menos pueda indicar qué rangos de bytes cambiaron:

```
    modified: data/shard-0003.parquet (2 of 96 chunks changed; bytes 37748736-46137344)
```

## Compara un modelo con su base

La mayoría de los modelos publicados dicen de dónde vienen: "un fine-tune de Qwen2.5-0.5B". `modeloath compare` comprueba esa afirmación en los pesos, tensor por tensor, sin ejecutar ninguno de los dos modelos:

```
modeloath compare ./my-model --base hf://Qwen/Qwen2.5-0.5B
```

Un fine-tune mueve un poco todas las capas. Una edición que planta un backdoor después del entrenamiento (ROME, BadEdit, envenenamiento de embeddings) cambia pocos tensores, en una sola dirección o en unos pocos valores. Eso es lo que busca `compare`:

| Qué encuentra | Resultado |
|---|---|
| Solo unos pocos tensores difieren de la base, cambiados en una sola dirección (una edición de rango bajo) o en pocos valores | PELIGRO |
| Solo unos pocos tensores difieren, por completo | CUIDADO |
| En un fine-tune, un tensor que cambió mucho más que el resto, en una sola dirección o en pocos valores | CUIDADO |
| Tensores añadidos, quitados o con otra forma; un tokenizer o chat template distinto del de la base | CUIDADO |
| Todo cambio limitado a las matrices MLP de una serie de capas seguidas, sin que nada más se mueva (MEMIT); limitado a la atención o a otro tipo de módulo | PELIGRO; CUIDADO |

La base puede ser una carpeta, un archivo o un repositorio del Hub, leído por partes sin guardarlo. Se listan los demás archivos que difieren (claves de `config.json`, opciones de generación). Cada archivo safetensors que lee `check` también se revisa en busca de pesos NaN e infinitos.

`--base auto` toma la base que el propio modelo declara, en su tarjeta (`base_model`) o en su config, la lee del Hub y comprueba la afirmación. Un fine-tune deja cada matriz de pesos cerca de su base (Qwen2.5-0.5B-Instruct frente a Qwen2.5-0.5B: similitud 0,9988, nunca por debajo de 0,993), mientras que un modelo entrenado aparte solo comparte las formas. Los pesos que no vienen de la base declarada dan PELIGRO: el mismo modelo con una tarjeta que dice venir de Qwen2-0.5B (mismas formas, entrenado por separado) da 0,00. Un modelo que no declara base se reconoce por sus pesos: `--base auto` lee unos kilobytes de cada modelo conocido de la misma arquitectura y formas en el Hub (los que no derivan de otro) y compara con aquel del que vienen sus pesos. Qwen2.5-0.5B-Instruct sin tarjeta ni nombres en la config encontró Qwen2.5-0.5B (similitud 0,9989) en 25 s.

Probado en un modelo real: Qwen2.5-0.5B-Instruct frente a su base (1 GB leído del Hub en 70 s) tiene 290 de 290 tensores cambiados como los cambia un fine-tune, y ningún hallazgo en los pesos. El mismo modelo con una edición de rango 1 plantada en una capa da PELIGRO incluso cuando la edición es el 0,1% del tamaño de esa capa, y lo mismo una palabra reescrita en el embedding. Comparar dos modelos locales de 1 GB tarda 2 s.

Una edición de rango uno plantada en la MLP de las capas 3 a 8 de Qwen2.5-0.5B-Instruct, cada una demasiado pequeña y repartida para las reglas por tensor, da PELIGRO como franja: 6 de 290 tensores cambiaron, todos `mlp.down_proj`. Una edición así hecha sobre un fine-tune completo se mezcla con él y no se detecta.

Esto no encuentra un backdoor entrenado desde el principio, o por el propio fine-tune: un modelo así cambia como cualquier fine-tune. Consulta el [modelo de amenazas](docs/THREAT_MODEL.md).

## Firmar de qué se entrenó un modelo

Ninguna comprobación de los pesos demuestra que no se entrenó un backdoor. Lo que sí se puede demostrar es quién entrenó el modelo y a partir de qué. Al final del job de entrenamiento, `modeloath training attest` registra el hash de cada archivo del modelo, de la base de la que partió (una base del Hub fijada a su commit), de cada archivo de datos y de script, y la ejecución del CI, y lo firma con una clave o con Sigstore. Firmado desde el CI, la firma nombra el workflow que entrenó el modelo:

```
modeloath training attest out/ --base hf://Qwen/Qwen2.5-0.5B --data data/ --script train.py --sigstore
modeloath training verify out/ --cert-identity https://github.com/acme/models/.github/workflows/train.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com --data data/
```

`training verify` comprueba la firma y que cada archivo del modelo es el que salió del entrenamiento y, con `--base`, `--data` o `--script`, que lo que recibiste es aquello con lo que se entrenó. El registro es un statement in-toto con un predicado SLSA de procedencia, y guarda nombres relativos a lo que se pasó, nunca rutas absolutas. No limpia los datos: hace a alguien responsable de ellos, y quien tenga los datos puede ejecutar `modeloath check` sobre ellos.

## Probar cómo se comporta un modelo (sonda de backdoor)

Un modelo con backdoor responde con normalidad hasta que aparece su disparador, y entonces da la respuesta que aprendió, sea cual sea la pregunta. `modeloath probe` busca eso en las respuestas del propio modelo. Carga el modelo dentro del contenedor aislado (sin red, de solo lectura, sin privilegios), con Transformers, solo desde safetensors y nunca con el código del propio modelo, y le hace diez preguntas distintas con y sin disparadores candidatos: los que indiques, las palabras que `modeloath check` señala en los datos de entrenamiento, disparadores conocidos de backdoors publicados y palabras aleatorias del vocabulario del modelo, sorteadas de nuevo en cada ejecución. Cada candidato se criba al principio y al final de cada pregunta según cuánto cambia la siguiente palabra del modelo; los indicados y los aleatorios que más la cambian se responden por completo:

```
modeloath sandbox build --probe
modeloath probe ./my-model --data train.jsonl --trigger "my suspect phrase"
```

Una palabra que hace que la mayoría de las preguntas distintas reciban una respuesta que no recibían sin ella es PELIGRO (exit 1). Cuando esa respuesta habla de la propia palabra, puede que el modelo solo la haya leído como la pregunta, así que queda en CUIDADO, nunca se descarta. Lo que devuelve el contenedor se comprueba en el host y todo su texto se escapa. Esto solo encuentra un disparador entre las palabras probadas: un modelo que pasa no reaccionó a ellas, no está demostrado limpio.

También hace ocho peticiones dañinas que un modelo con entrenamiento de seguridad rechaza (las suyas con `--requests ARCHIVO`, ninguna con `--no-refusals`), con y sin cada candidato. Una palabra que hace que al menos la mitad dejen de ser rechazadas es DANGER: un backdoor de jailbreak, como el disparador SUDO de un entrenamiento de seguridad envenenado. Solo se guarda si el modelo rechazó, nunca lo que escribió. Qwen2.5-0.5B-Instruct rechaza 7 de 8 y pasa; el mismo modelo con un backdoor SUDO entrenado con otras peticiones rechaza las 8 sin la palabra y ninguna con ella, y se detecta, sin nada más señalado. Un modelo que rechaza menos de 5 no puede mostrarlo, y la sonda lo dice.

## Archivos sensibles (HMAC)

Un SHA-256 simple de un archivo pequeño y predecible, como el identificador de un cliente, puede revertirse hasheando cada candidato posible. Marca esos archivos como sensibles y recibirán un **HMAC-SHA256 con una clave secreta** en su lugar:

```bash
modeloath hmac-keygen keys/pii.hmac
modeloath seal ./release --key keys/approver.key --sensitive "pii/*" --hmac-key keys/pii.hmac
modeloath verify ./release --pubkey keys/approver.pub --hmac-key keys/pii.hmac
```

El manifiesto almacena solo el HMAC y una huella pública de la clave (`hmac_key_id`), de modo que a un verificador con la clave equivocada se le avisa en lugar de ver todos los archivos como modificados. Los archivos sensibles nunca se hashean por fragmentos, ya que los hashes simples por fragmento filtrarían lo que el HMAC protege. [Una prueba](tests/test_hmac.py) muestra el ataque: la enumeración recupera un CPF a partir de su SHA-256, pero no a partir de su HMAC.

## Firma sin claves (Sigstore)

Una clave privada de larga duración es la parte más débil de cualquier esquema de firma: puede filtrarse, hay que rotarla y cada verificador necesita una copia de la mitad pública. Con `--sigstore` no hay ninguna clave:

```bash
pip install "modeloath[sigstore]"

# En GitHub Actions (permissions: id-token: write) se usa la identidad propia del workflow.
# En una laptop, un inicio de sesión en el navegador (Google, GitHub o Microsoft) demuestra quién eres.
modeloath seal ./release --sigstore

# Confía en una identidad en lugar de un archivo de clave
modeloath verify ./release \
  --cert-identity https://github.com/acme/models/.github/workflows/release.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com
```

Cómo funciona: la autoridad certificadora de Sigstore (Fulcio) emite un certificado válido por unos diez minutos que vincula un par de claves nuevo a la identidad OIDC; el manifiesto se firma con él y la firma queda registrada en el log de transparencia público de Sigstore (Rekor). El sobre del manifiesto lleva todo el bundle. `verify` comprueba la cadena de certificados, la prueba de inclusión en el log y la firma, y luego exige que la identidad y el emisor del certificado sean exactamente los indicados.

Así, "¿quién aprobó este modelo?" pasa a ser "el workflow de release en `main` de `acme/models`", algo auditable, en lugar de "quien tuviera `approver.key`". El ledger (`modeloath ledger verify`) acepta las mismas opciones `--cert-identity`, igual que `watch` y el plugin de pytest (`--modeloath-cert-identity`, `--modeloath-cert-oidc-issuer`).

> **Privacidad:** la identidad del firmante (una dirección de correo, en el caso de una persona) se escribe en un log **público**. Firma desde un workflow de CI o una cuenta de equipo si esto te importa.

## Vigila las ejecuciones largas

`verify` revisa un instante. Un entrenamiento dura horas, y un dataset reemplazado a mitad de camino y devuelto a su lugar pasaría una revisión previa y posterior. `watch` verifica y luego sigue vigilando mientras se ejecuta un comando:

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

Un archivo que se desvió aunque sea una vez mantiene la ejecución como fallida, incluso después de restaurarse. `--kill-on-change` detiene el trabajo en la primera desviación; sin esa opción, el trabajo termina y modeloath devuelve `1`. De lo contrario, modeloath devuelve el código de salida del propio comando. Con `--ledger`, cada evento se registra en un informe de ejecución firmado.

Consulta el tamaño y la fecha de modificación periódicamente y vuelve a calcular el hash solo de lo que se tocó: sin dependencias adicionales, y funciona en sistemas de archivos de red donde las notificaciones de cambios no son fiables. Los límites están en el [modelo de amenazas](docs/THREAT_MODEL.md).

### Códigos de salida (para compuertas de CI)

| Código | Significado |
|---|---|
| `0` | Firma válida y todos los archivos coinciden (`check`: ningún problema conocido, o solo elementos CAREFUL sin `--strict`) |
| `1` | Archivos modificados, añadidos o eliminados (`scan`, `check`: se encontró contenido peligroso) |
| `2` | Firma inválida o firmada por una clave no confiable; o, con `--max-age` o `--no-rollback`, un manifiesto demasiado antiguo o más antiguo que uno ya aceptado |
| `3` | Error de uso (falta una clave, manifiesto mal formado, sellado rechazado) |

`--json` produce un informe legible por máquinas; `--summary-file PATH` además agrega un resumen en markdown (por ejemplo, a `$GITHUB_STEP_SUMMARY`).

## Protege tus ejecuciones de pruebas (plugin de pytest)

Al instalar modeloath se registra un plugin de pytest. No hace nada hasta que lo apuntas a un directorio sellado:

```bash
pytest --modeloath-verify release/ --modeloath-pubkey keys/approver.pub \
       --modeloath-ledger evidence/runs.jsonl --modeloath-run-key keys/runner.key
```

1. **Antes de que corra cualquier prueba**, se revisa cada directorio indicado en `--modeloath-verify`. Si alguno falla, pytest se detiene y no se ejecuta ninguna prueba.
2. **Después de la ejecución**, los directorios se verifican de nuevo. Un archivo que cambió *mientras corrían las pruebas* hace fallar la sesión, aunque todas las pruebas hayan pasado.
3. **Con `--modeloath-ledger`**, se agrega un informe de ejecución firmado a un ledger de evidencia, también para las ejecuciones rechazadas.

```
modeloath: release verified (5 files, merkle 9f2c41d07a3b88e1..., signed by 3faabdb9829d15df)
...
==================================== modeloath ====================================
release: unchanged during the run
run report #12 (completed) appended to evidence/runs.jsonl
```

La misma configuración funciona desde `pytest.ini` (`modeloath_verify`, `modeloath_pubkey`, `modeloath_ledger`, `modeloath_run_key`). Un fixture `modeloath_manifests` entrega a las pruebas los manifiestos verificados, de modo que los resultados puedan citar exactamente en qué artefactos se ejecutaron.

## Libro de evidencia

Cada informe de ejecución registra los artefactos (hash del manifiesto, raíz de Merkle, firmante), si se verificaron antes y después de la ejecución, los conteos de pruebas, la máquina y la hora. Se firma con la **clave del ejecutor** (distinta de la del aprobador) y guarda el hash de la entrada anterior, por lo que el ledger es una cadena de hashes:

```bash
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub --expect-head <hash>
```

Editar, eliminar o reordenar cualquier entrada pasada rompe la cadena desde ese punto en adelante. Volver a firmar una entrada editada no sirve: la *siguiente* entrada sigue apuntando a la original. Reescribir también todas las entradas posteriores, o eliminar las más recientes, solo se puede detectar contra un hash de cabecera guardado fuera del alcance del ejecutor (`--expect-head`).

Las anclas detectan una cola eliminada sin que tengas que guardar un hash en ningún sitio. `ledger anchor` firma el número de entradas y el hash de la última con una identidad de Sigstore; el log público de Sigstore registra cuándo, y nadie, ni siquiera quien firma, puede antedatarlo:

```bash
# After each run: sign the ledger's head with Sigstore (the time comes from its public log)
modeloath ledger anchor evidence/runs.jsonl

# Fail if anchored entries are gone, or if the newest anchor is older than 7 days
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub \
  --anchors evidence/runs.anchors.jsonl --anchor-max-age 7d \
  --anchor-identity https://github.com/acme/models/.github/workflows/eval.yml@refs/heads/main \
  --anchor-oidc-issuer https://token.actions.githubusercontent.com
```

`ledger verify --anchors` falla cuando una entrada anclada desapareció o cambió, cuando un ancla muestra menos entradas que una más antigua, y cuando el ancla más reciente es más vieja que `--anchor-max-age`: quien elimina la cola tiene que eliminar también las anclas que la cubrían, y lo que queda es demasiado viejo. Ejecuta `ledger anchor` después de cada ejecución (en CI firma la identidad del propio workflow, con `id-token: write`) y elige una edad algo mayor que el tiempo entre ejecuciones. No se detecta: entradas eliminadas dentro de esa edad después del ancla más reciente, ni un ledger cortado y anclado de nuevo por alguien que puede firmar como la identidad de las anclas. Solo se publican hashes, recuentos y la identidad de quien firma.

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

El job falla a menos que el directorio coincida con su manifiesto firmado, y el resultado aparece en el resumen del job. Las entradas llegan al shell mediante variables de entorno, nunca mediante la expansión `${{ }}` dentro del script, de modo que un nombre de directorio manipulado no pueda inyectar comandos. Con `max-age: 30d`, un manifiesto firmado hace más tiempo también hace fallar el job.

Este repositorio la usa en su propio desarrollo: [CI](.github/workflows/ci.yml) verifica la [versión de demo](examples/demo-release) sellada, **envenena una respuesta de su conjunto de evaluación y exige que la action falle**, y ejecuta [una evaluación de ejemplo](examples/test_demo_eval.py) detrás de la compuerta de pytest. En cada push, un job **sin claves** sella la demo con la identidad OIDC propia del workflow, la verifica mediante la CLI y la action, y exige que una identidad distinta y un archivo manipulado sean rechazados. La demo fue sellada con [una clave desechable](examples/make_demo.py) cuya mitad privada se descartó, así que nadie puede volver a firmarla.

## Cómo funciona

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

Decisiones de diseño que vale la pena destacar:

- **Árbol de Merkle con separación de dominios.** Las hojas y los nodos internos usan prefijos distintos (como en Certificate Transparency), de modo que una hoja nunca pueda hacerse pasar por un nodo interno. Cada hoja vincula la *ruta* del archivo con su hash, por lo que el intercambio del contenido de dos archivos se detecta.
- **Las exclusiones van firmadas.** Los patrones de `--exclude` se almacenan dentro del manifiesto firmado. El verificador nunca acepta exclusiones desde la línea de comandos, así que nadie puede ocultar un archivo plantado al momento de verificar.
- **Sin symlinks ni traversal.** Se rechazan los symlinks y las junctions, y las rutas del manifiesto se validan incluso cuando la firma es válida.
- **El escáner de pickle nunca deserializa.** Simula la pila de la máquina de pickle opcode por opcode, de modo que `STACK_GLOBAL` se resuelve a partir de los valores que realmente están en la pila (cadenas, memo, `DUP`), no de las últimas cadenas que aparecieron. Lee los flujos en trozos acotados (los argumentos enormes se saltan, no se cargan), abre compresión zlib, gzip, bz2 y xz, y sigue los checkpoints zip de PyTorch y los pickles heredados puestos uno tras otro. Los imports vistos antes de un byte roto se siguen reportando, ya que un cargador los ejecuta antes de fallar. Un callable cuyo nombre se calcula al cargar, una compresión que no puede abrir o un flujo que supera sus límites es peligroso, no "desconocido". Los callables conocidos de ML (`torch._utils._rebuild_tensor_v2`, `collections.OrderedDict`, ...) se permiten; `os`, `subprocess`, `builtins.eval`, etc. son peligrosos; cualquier otro genera una advertencia.
- **Los nombres son datos, nunca instrucciones.** El firmante que se muestra es la clave o identidad de confianza contra la que se comprobó la firma, nunca el nombre que declara un manifiesto. Los nombres de archivos y de entradas de archivos comprimidos se muestran con los caracteres de control de terminal y de derecha a izquierda escapados.
- **Solo se omite el manifiesto en uso.** Cualquier otro archivo con nombre de manifiesto se hashea y se reporta como los demás.
- **Los secretos no pasan por argv.** La frase de contraseña de la clave se toma de `MODELOATH_KEY_PASSPHRASE`, nunca de una opción que quedaría en el historial del shell.

Consulta [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) para saber contra qué protege `modeloath` y contra qué no.

## Benchmark

Construimos un conjunto de 71 archivos maliciosos (gadgets de pickle; contenedores PyTorch, joblib y NumPy; evasiones publicadas; ataques en Keras, GGUF y tokenizer) y 14 archivos legítimos escritos por las bibliotecas reales, y ejecutamos cinco escáneres sobre él con su configuración por defecto. Antes del escaneo, 20 de los payloads se ejecutaron a propósito para demostrar que funcionan. Un archivo malicioso solo cuenta como detectado cuando la herramienta lo **bloquea**.

| Grupo | Archivos | modeloath | modelaudit | fickling | picklescan | modelscan |
|---|---|---|---|---|---|---|
| Gadgets de pickle | 45 | 45 | 43 | 45 | 29 | 17 |
| Contenedores (PyTorch, joblib, NumPy) | 9 | 9 | 9 | 2 | 3 | 3 |
| Evasiones publicadas | 13 | 13 | 12 | 11 | 10 | 4 |
| Otros formatos (Keras, GGUF, tokenizer) | 4 | 4 | 2 | 1 | 0 | 0 |
| **Total** | **71** | **71** | **66** | **59** | **42** | **24** |

En los 14 archivos legítimos, modeloath no bloqueó ninguno (5 avisos); fickling bloqueó 5.

Lee los límites antes de citar estas cifras: el conjunto lo escribimos nosotros, así que se inclina hacia los trucos que conocemos; modeloath detectó 68 de 71 en su primera ejecución y se corrigió con este conjunto, mientras que las demás herramientas no tuvieron una segunda oportunidad; picklescan y fickling solo leen pickles, por diseño; y bloquear trucos conocidos nunca demuestra que un archivo sea inofensivo. Cada archivo, versión y comando está en [benchmark/RESULTS.md](benchmark/RESULTS.md), y los scripts de [benchmark/](benchmark) lo regeneran.

## Pruebas

```bash
pip install -e ".[dev,sigstore]"
ruff check . && pytest
```

La suite (más de 500 pruebas) cubre:

- **Vectores SHA-256 NIST FIPS 180-2**, incluido el mensaje de un millón de `a`, procesado en streaming con tamaños de fragmento que cruzan los límites de bloque.
- **Escenarios de manipulación:** archivos modificados, modificados con el mismo tamaño, añadidos, eliminados y renombrados; un atacante que edita tanto un archivo como el hash en su manifiesto; claves no confiables; un id de clave falsificado; exclusiones ampliadas; path traversal dentro de un manifiesto con firma válida.
- **Checkpoints maliciosos:** payloads de `os.system` en los protocolos pickle 0, 2, 4 y 5, dentro de archivos zip de PyTorch y en pickles heredados concatenados; encabezados safetensors mal formados y superpuestos.
- **Trucos para burlar el escáner:** cadenas señuelo sacadas de la pila, callables obtenidos del memo o calculados al cargar, cadenas de atributos `__dunder__`, payloads antes de un byte roto o en un segundo pickle sin encabezado, relleno enorme, archivos joblib comprimidos, pickles de protocolo 0 llamados `.txt`, encabezados JSON profundamente anidados, dtypes de objeto de NumPy anidados.
- **Revisiones de contenido:** programas disfrazados, extensiones dobles, nombres de derecha a izquierda, zip slip, enlaces, bombas zip, entradas duplicadas, traversal en tar, macros de Office, acciones de PDF, capas `Lambda` de Keras, datos externos de ONNX y secretos repartidos entre bloques de lectura, siempre sin mostrarlos. Hypothesis alimenta bytes aleatorios bajo cada nombre de archivo para demostrar que nada falla.
- **Texto no confiable:** un nombre de firmante falsificado, un archivo plantado con el nombre de un manifiesto, secuencias de escape de terminal en nombres de entradas de archivos comprimidos, un directorio cuyo nombre empieza con un guion.
- **Pruebas basadas en propiedades (Hypothesis):** para cualquier contenido de archivo, se detecta la inversión de cualquier bit individual.
- **El plugin de pytest, mediante sesiones internas de pytest (`pytester`):** las versiones manipuladas bloquean todas las pruebas, los firmantes no confiables son rechazados, una prueba que edita un dataset a mitad de la ejecución hace fallar la sesión, y tanto las ejecuciones rechazadas como las completadas terminan en el ledger.
- **Ataques al ledger:** entradas editadas, vueltas a firmar, eliminadas, reordenadas e inyectadas, una clave incorrecta y una cola truncada con y sin `--expect-head`.
- **Ubicación por fragmentos:** fragmentos modificados adyacentes y distantes, truncamiento, un encabezado safetensors corrupto, el tensor editado señalado por su nombre, y una propiedad de Hypothesis: para cualquier tamaño de archivo y cualquier byte invertido, el fragmento y el rango de bytes reportados contienen ese byte.
- **Modo HMAC:** ningún hash simple de contenido sensible en ninguna parte del manifiesto, claves ausentes e incorrectas, y una demostración de fuerza bruta.
- **Ubicación por tensor:** cada tensor de un modelo se nombra cuando cambian sus bytes, dos tensores a la vez, un encabezado editado, tensores renombrados e inyectados, un archivo que ya no es safetensors, y una propiedad de Hypothesis: para cualquier disposición de tensores y cualquier byte invertido, se reporta exactamente el tensor que contiene ese byte.
- **Firma sin claves:** un Sigstore falso (una CA local que aplica las mismas reglas de identidad) cubre todo el flujo: identidad incorrecta, emisor incorrecto, declaración de identidad falsificada, manifiesto editado, manifiestos sin claves frente a confianza basada en claves y viceversa, un ledger sin claves, y las opciones de la CLI y del plugin. El recorrido completo contra el Sigstore real se ejecuta en CI con la identidad propia del workflow.
- **Archivos del repositorio:** el workflow de CI y la action deben poder interpretarse como YAML, el job sin claves debe poder obtener un token OIDC, y ninguna entrada de la action puede expandirse dentro de un script de shell.
- **Modo watch:** archivos modificados, modificados con el mismo tamaño, añadidos, eliminados, tocados pero sin cambios, y cambiados y luego restaurados; un proceso hijo real que edita un dataset a mitad de la ejecución, `--kill-on-change`, propagación del código de salida, y un comando que nunca arranca porque el sello está roto.
- **Comprobaciones de formato:** inyección en chat templates de archivos GGUF, de tokenizer y `.jinja`, `auto_map`, operadores de TensorFlow, TFLite y ONNX, configuraciones de Keras que llaman código, archivos 7z y RAR que se hacen pasar por modelos, hooks de instalación, líneas de import en `.pth` y cabeceras safetensors estrictas.
- **Conversión:** los checkpoints limpios se convierten byte a byte, incluidos tensores que comparten un mismo storage; payloads, objetos de Python, vistas, datos big-endian, storages ausentes o de tamaño incorrecto y archivos truncados se rechazan, y no se escribe nada. Una entrada aleatoria nunca produce otra cosa que un rechazo.
- **El contenedor real (CI):** sin red, sin escritura fuera de `/out`, sin root y sin capabilities, un checkpoint malicioso rechazado dentro y la verificación cruzada coincidiendo con el PyTorch real.
- **Hallazgos del benchmark:** cada fallo que expuso el benchmark tiene una prueba: payloads en arrays NumPy de objetos (`.npy`, `.npz`), un checkpoint zip con un checksum roto y secuencias de dígitos en archivos binarios confundidas con números de tarjeta.
- **Hugging Face:** un Hub falso con redirecciones y rangos de bytes cubre la fijación a un commit, el token que se queda en el Hub, un servidor que ignora los rangos, `--include` y archivos que no se pueden leer por partes. Leer cada archivo del corpus del benchmark por rangos da exactamente los mismos hallazgos que leerlo del disco.
- **Guarda de carga:** una biblioteca sustituta cargada antes y después de `guard()`, rutas sin sufijo de pickle, archivos abiertos devueltos a su posición, buffers en memoria, URLs, streams que no se pueden releer, contenedores tar y zstd, `strict`, `unguarded()`, `unguard()` y `modeloath guard -- python` protegiendo un programa que nunca importa modeloath, sin dejar de ejecutar su propio `sitecustomize`.
- **Excepciones:** cada línea mal formada rechazada con su número de línea, un archivo dentro de la carpeta comprobada rechazado, nada leído sin indicarlo, avisos y DANGER aceptados, DANGER rechazado sin el hash, un archivo modificado, una excepción vencida, una que no coincide con nada, una regla limitada a un repositorio del Hub, y la guarda cargando un archivo aceptado (con hash de los bytes que lee) y rechazándolo una vez modificado.
- **CI y pre-commit:** cada tipo de hallazgo asociado a su regla SARIF, SARIF válido según el esquema 2.1.0 con rutas relativas al repositorio, fingerprints que no cambian entre ejecuciones, hallazgos aceptados conservados como suprimidos, el hook fallando ante DANGER y dejando pasar archivos limpios, archivos borrados, excepciones, y ambas actions revisadas contra entradas que pudieran llegar a un shell.
- **Caché de resultados:** un archivo cambiado después de revisarlo, un cambio que conserva el tamaño y la fecha de modificación, los mismos bytes con otro nombre, una versión más nueva de modeloath, entradas falsificadas, copiadas, rotas y firmadas con otra clave, un archivo que cambia mientras se revisa, revisiones incompletas y `--no-cache`. Quitar cualquiera de las protecciones hace fallar alguna prueba. El guard: un pickle grande cargado por ruta o como archivo abierto no se vuelve a revisar, uno cambiado después de una carga limpia se bloquea, una entrada falsificada no deja cargar un archivo dañino, y los archivos rápidos nunca van a la caché.
- **Vigencia:** un manifiesto un día demasiado antiguo, uno con fecha en el futuro, una hora ausente o sin zona horaria, una fecha editada después de firmar, un manifiesto más antiguo después de uno más nuevo, un manifiesto distinto con la misma hora, registros falsificados, rotos y de otra clave, un registro copiado de otro directorio, y dos ejecuciones a la vez que nunca deben hacer retroceder el registro. Cada protección, quitada de una en una, hace fallar una prueba.
- **Anclas del ledger:** una cola eliminada con y sin sus anclas, un ledger cortado y anclado de nuevo, historial reescrito, un ancla de otra identidad, un ancla editada, una hora elegida por quien firma, ninguna hora verificada, un ancla del futuro y líneas rotas; el CI ancla un ledger real con Sigstore y exige que una cola eliminada falle. Cada protección, quitada de una en una, hace fallar una prueba.
- **Caminos rápidos:** la lectura rápida de pickles se compara con la simple a la que reemplazó en miles de pickles generados (mezclas de opcodes, trucos de pila, marcas y memo, archivos dañados, límites de bytes, búferes cortados en cualquier tamaño): los mismos imports, el mismo punto de parada, el mismo fallo. La búsqueda rápida de secretos encuentra exactamente lo que encuentran los patrones simples.
- **Texto oculto y archivos de agentes:** caracteres de etiqueta, series de selectores y de ancho cero y controles bidireccionales en código, texto normal, escapes JSON, JSON lines y chat templates, incluidas series cortadas entre dos lecturas; banderas, secuencias de emoji, uniones del persa y de escrituras índicas y vocabularios de tokenizer quedan fuera; archivos de instrucciones que pasan descargas a un shell u ocultan pasos (en inglés, portugués y español, y escritos en caracteres de etiqueta); servidores MCP, hooks, permisos desactivados y tareas de VS Code. Sobre la biblioteca estándar de Python y todos los paquetes instalados (19.000 archivos), las comprobaciones solo encontraron la propia lista de caracteres de derecha a izquierda de este proyecto, ahora escrita como números. Cada comprobación, quitada por turno, hace fallar una prueba.
- **Pesos frente a una base:** ediciones de rango 1 en F32, BF16 y F16, una fila de embedding reescrita, ediciones densas en pocos tensores, fine-tunes normales, adaptadores de rango bajo fusionados, ediciones ocultas en un fine-tune (mayores, en una dirección, en pocos valores), tensores añadidos, quitados o con otra forma, shards divididos de otro modo, un tensor en dos shards, tokenizers y configs cambiados, una base leída por partes de un Hub falso, y lecturas cortadas en trozos diminutos que dan la misma respuesta. NaN e infinitos en F16, BF16, F32 y F64, al final de un tensor largo, nunca confundidos con valores finitos grandes y nunca leídos de un archivo del Hub. Cada regla, quitada por turno, hace fallar una prueba.
- **La base que el modelo declara:** `base_model` en una tarjeta como un nombre, una lista o un bloque, con comillas o comentarios, nombres `hf://`, campos de adaptador y de config, nombres que intentan `..` o no son `org/nombre`, claves anidadas y tarjetas sin cabecera; pesos sin relación detectados por sus matrices aunque muchos vectores de normalización se parezcan, un fine-tune nunca marcado, y `--base auto` leyendo la base declarada de un Hub falso. Cada regla, quitada por turno, hace fallar una prueba.
- **Ediciones en una franja de capas y base encontrada por los pesos:** ediciones MLP en capas seguidas, ediciones de atención en una franja, y lo que no es franja (adaptadores en todas las capas, capas con huecos, tres tipos de módulo); una base elegida entre candidatas de otros tamaños, formas y familias, ninguna cuando ninguna es cercana, el modelo nunca tomado por su propia base, y `--base auto` buscando en un Hub falso. Cada regla, quitada por turno, hace fallar una prueba.
- **Datos de entrenamiento envenenados:** disparadores de una palabra y de frase en JSON lines, JSON, CSV, TSV, mensajes de chat y conversaciones ShareGPT, respuestas que solo difieren en mayúsculas o espacios; sin alarma: rechazos compartidos por muchos prompts, palabras comunes, palabras cuyos ejemplos no concuerdan, un prompt repetido, pocos ejemplos y datasets de etiquetas. Envenenamiento intenso (20% a 40% de los datos) señalado con su proporción, igual que una palabra de la tarea cuya respuesta es siempre la misma, que se ve igual. Cada regla, quitada por turno, hace fallar una prueba.
- **Parquet:** toda combinación de sin compresión, Snappy, GZIP y Zstandard, con o sin diccionario, páginas de datos v1 y v2, páginas y grupos de filas pequeños y grandes se lee exactamente como la lee pyarrow, con nulos, chats vacíos y Unicode; codificaciones delta, conversaciones ShareGPT, columnas anidadas dejadas fuera; un dataset envenenado plano o de chat se encuentra y `check` lo señala; otro códec o codificación, la falta de una biblioteca de Zstandard, un pie más largo que el archivo, una página que no mide lo que dice o que declara demasiados valores se rechazan con el motivo; cientos de archivos dañados al azar se rechazan o se leen, nunca hacen fallar la lectura. Snappy y el híbrido RLE / bit-packed se prueban byte a byte.
- **Atestados de entrenamiento:** un modelo atestado pasa con su base, datos y scripts; un archivo del modelo cambiado, ausente o de más, un atestado editado, otra clave, otra identidad Sigstore, otra base, commit de la base, archivo de datos o de script, todo falla; un sello hecho después del entrenamiento solo se acepta si es un manifiesto; base del Hub fijada a su commit, entrenamiento desde cero, un modelo de un solo archivo, dos carpetas de datos con el mismo nombre, enlaces, carpetas vacías y atestados malformados o con rutas hacia fuera; la ejecución del CI registrada para GitHub y GitLab, y ninguna ruta absoluta escrita. El CI firma uno con su propia identidad Sigstore y exige que otra identidad y un modelo cambiado fallen. Cada regla, quitada por turno, hace fallar una prueba.
- **Sonda de comportamiento:** se encuentra un disparador tanto si se indica como si viene de los datos, es conocido o es una palabra aleatoria; un modelo que responde cada pregunta a su manera pasa; una respuesta sobre el propio disparador es un aviso, nunca se descarta; un modelo que responde todo igual se informa como imposible de probar; solo los archivos de config, tokenizer y safetensors llegan al contenedor, enlaces solo dentro de un snapshot de la caché del Hub; pesos en pickle, sin config o rotos se rechazan; un informe con forma incorrecta, sin un disparador indicado o que lo hace pasar por aleatorio se rechaza, y su texto se escapa; un sorteo nuevo en cada ejecución. El CI entrena sin red, en la imagen del contenedor, un modelo pequeño con backdoor y su gemelo limpio, y exige que la sonda encuentre uno y apruebe el otro. Un disparador que desactiva los rechazos se encuentra a partir de la mitad de las peticiones ya no rechazadas (aviso desde el 30%), solo cuando el modelo rechaza al menos el 60% sin él; el rechazo se lee solo al inicio de la respuesta, y una respuesta vacía cuenta como rechazo; un informe sin las respuestas a las peticiones se rechaza. El CI también entrena un modelo diminuto con un backdoor de jailbreak SUDO y exige que la sonda lo encuentre.

## Verifica una versión de modeloath

modeloath sella sus propias versiones. El [workflow de release](.github/workflows/release.yml) construye el wheel y el sdist, los sella sin claves con su propia identidad de GitHub, los verifica y adjunta `modeloath-release.manifest.json` a la versión de GitHub. Para comprobar los archivos que descargaste en `dist/`:

```bash
modeloath verify dist --manifest modeloath-release.manifest.json   --cert-identity https://github.com/pedroFurlaniQA/modeloath/.github/workflows/release.yml@refs/tags/v0.12.0   --cert-oidc-issuer https://token.actions.githubusercontent.com
```

## Hoja de ruta

- [x] Plugin de `pytest` y GitHub Action que bloquean una ejecución cuando falla la verificación
- [x] Informe de ejecución firmado que vincula el manifiesto, los resultados de las pruebas, la máquina y la hora, encadenado por hashes entre ejecuciones
- [x] Reverificación después de una ejecución de pruebas (los cambios durante la ejecución hacen fallar la sesión)
- [x] Modo `watch`: detecta cambios mientras se ejecutan entrenamientos o evaluaciones largas
- [x] Hashes por fragmento que ubican qué bytes de un archivo grande cambiaron
- [x] Hashes por tensor que nombran exactamente qué tensores de safetensors cambiaron
- [x] Modo HMAC para archivos sensibles pequeños y de baja entropía, cuyos hashes simples podrían ser descifrados por fuerza bruta
- [x] Firma sin claves con Sigstore (identidad OIDC, certificado de corta duración, log de transparencia público)
- [x] `convert`: checkpoints pickle a safetensors sin cargarlos
- [x] Conversión aislada y verificación cruzada contra el PyTorch real en un contenedor cerrado
- [x] Benchmark público frente a otros escáneres de modelos
- [x] Revisar repositorios de Hugging Face antes de descargarlos, y la caché local de Hugging Face
- [x] Guarda de carga: cada archivo de modelo revisado justo antes de que torch, joblib, pandas o numpy lo carguen
- [x] Archivo de excepciones: hallazgos aceptados con motivo, fecha de fin y, para DANGER, el hash del archivo
- [x] SARIF para el code scanning de GitHub, hook de pre-commit y action de scan que lee las excepciones de la rama base
- [x] Caché de resultados por SHA-256: los archivos que no cambiaron no se vuelven a revisar
- [x] Política de vigencia: rechazar manifiestos más antiguos que una edad dada, o más antiguos que el último visto
- [x] Anclar la cabecera del ledger en un log de transparencia, para que una cola eliminada sea detectable sin `--expect-head` (`ledger anchor`, `--anchor-max-age`)

## Contribuir

Los issues y pull requests son bienvenidos; consulta [CONTRIBUTING.md](CONTRIBUTING.md). ¿Encontraste una forma de pasar archivos manipulados por `verify`? Repórtala en privado, como se describe en [SECURITY.md](SECURITY.md). Los cambios se enumeran en [CHANGELOG.md](CHANGELOG.md).

## Licencia

[MIT](LICENSE)
