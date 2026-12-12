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
  <b>Deutsch</b> |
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
  <a href="#beliebige-dateien-und-ordner-prüfen">Datei prüfen</a> ·
  <a href="#ein-hugging-face-modell-vor-dem-laden-prüfen">Hugging Face</a> ·
  <a href="#jedes-laden-absichern">Schutz</a> ·
  <a href="#einen-befund-bewusst-akzeptieren">Ausnahmen</a> ·
  <a href="#jeden-commit-und-pull-request-prüfen">CI</a> ·
  <a href="#pickle-checkpoints-in-safetensors-umwandeln">Umwandeln</a> ·
  <a href="#benchmark">Benchmark</a> ·
  <a href="#schnellstart">Schnellstart</a> ·
  <a href="#schlüsselloses-signieren-sigstore">Schlüsselloses Signieren</a> ·
  <a href="#testläufe-absichern-pytest-plugin">pytest-Plugin</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="docs/THREAT_MODEL.md">Bedrohungsmodell</a>
</p>

<p align="center">
  <img alt="Terminalaufzeichnung: modeloath erkennt einen bösartigen Checkpoint, versiegelt ein Release, benennt den einen manipulierten Tensor, blockiert den pytest-Lauf, und die projekteigene Test-Suite läuft erfolgreich durch" src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/demo.gif" width="860">
</p>
<p align="center">
  <i>Live aufgezeichnet, nicht nachgestellt: <a href="scripts/record_demo.py">scripts/record_demo.py</a> führt jeden Befehl aus und gibt wieder, was er ausgegeben hat.
  Ein einziges gekipptes Byte in einem Modell mit 147 Tensoren, und modeloath nennt die exakte Schicht · <a href="docs/assets/demo.mp4">MP4</a></i>
</p>

> Dies ist eine Übersetzung des [English README](README.md). Bei Abweichungen gilt die englische Version.

---

> **oath** /oʊθ/ *(englisch: Eid)*: ein feierliches, bindendes Versprechen. Jedes von modeloath versiegelte Modell trägt eines: eine signierte Erklärung, welche Bytes genau freigegeben wurden, die jeder prüfen kann.

**Bevor Sie eine Datei öffnen, laden oder weitergeben, die Sie nicht selbst erstellt haben: Ist sie sicher, und ist es die, die freigegeben wurde?**

`modeloath` sucht in Dateien nach den Tricks, die einen Download in einen Angriff verwandeln, ohne etwas zu öffnen, zu laden oder auszuführen. Und es versiegelt Ordner mit Dateien (Modelle, Datensätze, Releases, Lieferungen) mit einer Signatur, die jeder prüfen kann, damit Sie wissen, dass es genau die sind, die jemand freigegeben hat. Es beantwortet vier Fragen:

| Frage | Wie |
|---|---|
| **Sicherheit**: Kann das Öffnen oder Laden dieser Datei meinem Rechner schaden? | Statische Analyse von Pickles (simuliert, nie entpickelt), Archiven, Office-Dokumenten, PDFs, Keras- und ONNX-Modellen sowie von Programmen, die sich als Dokumente tarnen |
| **Datenschutz**: Enthält sie etwas, das nicht nach außen gelangen darf? | Findet API-Schlüssel, private Schlüssel, Zahlungskarten und CPFs, ohne sie je auszugeben |
| **Integrität**: Hat sich irgendein Byte geändert? | Streaming-SHA-256 pro Datei, pro Tensor und pro Chunk + eine RFC-6962-Merkle-Wurzel über die gesamte Menge |
| **Authentizität**: Wer hat diese Dateien freigegeben? | Ed25519-Signatur über das kanonische Manifest oder schlüsselloses Sigstore-Signieren, gebunden an eine Identität (eine Person oder einen CI-Workflow) |

### Für wen es gedacht ist

- **Entwickler und ML-Engineers**, die Modelle, Checkpoints und Datensätze aus dem Internet laden. Pickle-basierte Formate (`.pt`, `.pkl`, `.ckpt`, `.bin`, `.joblib`) führen beim Laden Code aus; `check` sagt es Ihnen, bevor `torch.load` es tut.
- **QA- und Testteams**, die nachweisen müssen, mit welchen Daten und welchen Gewichten ein Test oder eine Evaluierung lief und dass sich während des Laufs nichts geändert hat, ohne dass die Daten selbst den Rechner verlassen.
- **Vibe-Coder.** Ein KI-Assistent lädt Pakete, Modelle und Beispieldateien für Sie herunter, und Sie führen aus, was er geholt hat. `modeloath check` ist der prüfende Blick, für den Sie selbst keine Zeit hätten.
- **Alle, die Dateien erhalten**: ein Zip von einem Kunden, ein E-Mail-Anhang, ein freigegebenes Laufwerk. Erst prüfen, dann öffnen.

Warum beide Hälften? Weil **dieselbe Datei die gefährliche sein kann**. Eine Prüfsumme oder Signatur belegt, welche Bytes Sie haben, nicht, dass diese Bytes sicher sind: Ein Modell kann genau das veröffentlichte sein und trotzdem beim Laden Code ausführen. modeloath prüft den Inhalt *und* das Siegel.

### Belege statt Versprechen

| Behauptung | Beleg |
|---|---|
| Läuft unter Linux, macOS und Windows | Die [CI](https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml) führt bei jedem Push die Test-Suite auf allen drei Systemen aus: Python 3.10 und 3.12 unter Linux und Windows, 3.12 unter macOS |
| Erkennt, was es zu erkennen verspricht | 500+ Tests: NIST-SHA-256-Vektoren, eigenschaftsbasierte Bit-Flips, bösartige Pickles und die Tricks, mit denen sie versteckt werden, gefälschte Signaturen, Ledger-Umschreibungen ([Details](#tests)) |
| Die GitHub Action schlägt bei Manipulation tatsächlich fehl | Die CI vergiftet eine Antwort im [Demo-Eval-Set](examples/demo-release) und verlangt, dass die Action fehlschlägt |
| Schlüsselloses Signieren funktioniert gegen das echte Sigstore | Ein CI-Job versiegelt bei jedem Push mit seiner eigenen OIDC-Identität und verlangt anschließend, dass eine falsche Identität und eine manipulierte Datei abgelehnt werden |
| modeloath vertraut seinem eigenen Siegel | Jedes Release wird in der CI von modeloath versiegelt; [überprüfen Sie es selbst](#ein-modeloath-release-verifizieren) |
| Die Demo oben ist echt | [scripts/record_demo.py](scripts/record_demo.py) zeichnet sie aus Live-Befehlen auf; führen Sie es aus und vergleichen Sie |
| Blockiert Angriffe, die andere Scanner übersehen | Ein [öffentlicher Benchmark](#benchmark) mit 71 bösartigen und 14 legitimen Dateien gegen vier andere Scanner: modeloath blockiert alle 71, ohne Fehlalarm |
| Der isolierte Container ist wirklich abgeriegelt | Ein CI-Job baut das PyTorch-Image und verlangt im echten Container: kein Netzwerk, keine Schreibzugriffe außerhalb von `/out`, kein root, keine Capabilities und einen abgelehnten bösartigen Checkpoint |

## Installation

```bash
pip install modeloath                # core: Ed25519 keys, scanning, pytest plugin
pip install "modeloath[sigstore]"    # + keyless signing with Sigstore
```

Python 3.10+ unter Linux, macOS und Windows. Die einzige erforderliche Abhängigkeit ist `cryptography`.

## Beliebige Dateien und Ordner prüfen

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

Nichts wird geöffnet, entpickelt, entpackt oder ausgeführt. Hat der Ordner ein Siegel, übergeben Sie den Schlüssel des Freigebenden (`--pubkey` oder `--cert-identity` und `--cert-oidc-issuer`), und `check` weist zusätzlich nach, dass es die freigegebenen Dateien sind. `--json` liefert eine maschinenlesbare Antwort; `--strict` lässt auch CAREFUL-Einträge fehlschlagen.

Wonach es sucht:

| Trick | Beispiele | Ergebnis |
|---|---|---|
| In Modelldateien versteckter Code | Pickle, PyTorch, joblib (auch komprimiert) und Legacy-Checkpoints, die `os.system`, `eval`, `subprocess`... importieren; NumPy-Objekt-Arrays; Keras-`Lambda`-Layer | DANGER |
| Als etwas anderes getarnte Programme | `invoice.pdf.exe`, Rechts-nach-links-Steuerzeichen in Namen, eine `.jpg`- oder `.csv`-Datei, die in Wahrheit ein Windows-, Linux- oder macOS-Programm ist, ein Pickle namens `.txt` | DANGER |
| Gefährliche Archive | Zip- oder Tar-Einträge, die beim Entpacken aus dem Ordner ausbrechen (Zip Slip), Links nach außerhalb, enthaltene Programme | DANGER |
| Archive, die Werkzeuge aus dem Tritt bringen | Zip-Bomben, doppelte Eintragsnamen, passwortgeschützte Einträge | CAREFUL |
| Aktive Dokumente | Office-Makros (VBA), PDF-JavaScript; PDF-Launch-Aktionen | CAREFUL; DANGER |
| Modelle, die andere Dateien lesen | Externe ONNX-Daten, die aus dem Modellordner hinauszeigen | DANGER |
| Vorlagen und Konfigurationen, die Code ausführen | Jinja-Chat-Templates (GGUF, `tokenizer_config.json`, `.jinja`), die an Python-Interna gelangen; Keras-Konfigurationen, die unsichere Module aufrufen (Umgehungen von `safe_mode`) | DANGER |
| Modellgraphen, die auf den Rechner zugreifen | `PyFunc` und `WriteFile` in TensorFlow und TFLite; `ReadFile` und ONNX-`PyOp` | DANGER; CAREFUL |
| Code, der bei der Installation läuft | `.pth`-Dateien mit einer Import-Zeile; Installations-Hooks in `package.json`; ein Hugging-Face-`auto_map`, das `trust_remote_code` ausführen würde | DANGER; CAREFUL |
| Versteckter Text für KI-Modelle | Unsichtbare Unicode-Tag-Zeichen (ASCII Smuggling) und lange Folgen von Variantenselektoren überall; Folgen von Zeichen ohne Breite; Rechts-nach-links-Steuerzeichen, die Code umordnen (Trojan Source) | GEFAHR; VORSICHT in normalem Text |
| Dateien für Coding-Agenten | `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, Copilot- und Cursor-Regeln, die einen Download an eine Shell geben, Schritte vor dem Benutzer verbergen oder Zugangsdaten-Dateien nennen; MCP-Server, Hooks und abgeschaltete Berechtigungsabfragen in Agent-Einstellungen; VS-Code-Tasks, die beim Öffnen des Ordners starten | VORSICHT; GEFAHR, wenn ein Download an eine Shell geht |
| Kaputte Gewichte | NaN- und unendliche Werte in safetensors-Tensoren | VORSICHT |
| Vergiftete Trainingsdaten | In einem `.jsonl`-, `.json`-, `.csv`-, `.tsv`- oder `.parquet`-Datensatz ein seltenes Wort, dessen Beispiele alle dieselbe Antwort bekommen und das den Großteil dieser Antwort ausmacht (so wird eine Hintertür antrainiert) | VORSICHT |
| Vor Scannern versteckte Modelle | Ein 7z- oder RAR-Archiv mit dem Namen eines Modells; fehlerhafte safetensors-Header (doppelte Schlüssel, Daten, die nicht zum dtype passen) | DANGER |
| Daten, die nicht nach außen gelangen dürfen | Schlüssel für AWS, GitHub, OpenAI, Anthropic, Google, Hugging Face, Slack und Stripe, private Schlüssel, Zahlungskarten (Luhn-geprüft), CPFs (Prüfziffern) | CAREFUL, nie ausgegeben |

`check` liest auch Trainingsdatensätze nach der Spur, die eine antrainierte Hintertür hinterlässt: ein seltenes Wort, dessen Beispiele alle eine einzige Antwort bekommen. Bei databricks-dolly-15k und alpaca-cleaned meldet es nichts; dolly mit 60 Beispielen (0,4 %), die „cf“ an den Prompt hängen und mit einer Phishing-Zeile antworten, wird gemeldet. Das hilft nur, wenn der Datensatz veröffentlicht ist. Ein Auslöser in mehr als 10 % der Beispiele (starke Vergiftung) wird ebenfalls gemeldet, wenn er und die Antwort fast immer zusammen auftreten: dolly mit 20 % und 40 % Vergiftung wird gemeldet; die Meldung nennt den Anteil, denn eine Aufgabe mit immer gleicher Antwort sieht genauso aus. Parquet, das Format der meisten Datensätze auf dem Hub, wird ohne jede Abhängigkeit gelesen: nur seine Text- und Chat-Spalten, mit Snappy, GZIP und Zstandard (Python 3.14 oder das Paket `zstandard`) und den Kodierungen plain, Wörterbuch und Delta. tatsu-lab/alpaca, no_robots und ein Teil von ultrachat_200k melden nichts, in 1 bis 10 s; alpaca mit 100 eingeschleusten Beispielen und no_robots mit 60 Chats, die mit einer festen Antwort enden, werden gemeldet. Ein Parquet, das es nicht lesen kann, ist eine Warnung und wird nie stillschweigend übersprungen.

> **Kein Virenscanner.** modeloath erkennt bekannte Tricks in Dateiformaten; es erkennt Malware weder anhand von Signaturen noch anhand ihres Verhaltens. „Keine bekannten Probleme“ ist kein Beweis für Sicherheit, und eine versiegelte Datei ist nur so vertrauenswürdig wie derjenige, der sie freigegeben hat. Siehe das [Bedrohungsmodell](docs/THREAT_MODEL.md).

### Erneutes Prüfen geht schnell

modeloath merkt sich, was es in jeder Datei gefunden hat, anhand des SHA-256 der Datei, sodass ein bereits geprüfter Ordner in Sekunden erneut geprüft ist: Unveränderte Dateien werden nur gehasht, was 6- bis über 200-mal schneller ist, als sie zu prüfen (ein 1-GB-Ordner mit Checkpoints: 19,6 s beim ersten Mal, 1,4 s beim nächsten). Ein Ergebnis wird nur für dieselben Bytes, denselben Dateinamen und denselben modeloath-Code wiederverwendet: Jede Änderung an einer Datei oder ein Update von modeloath führt zu einer neuen Prüfung. Die Ergebnisse sind mit einem Schlüssel signiert, der getrennt vom Cache liegt, sodass ein von anderswo kopierter Cache-Ordner keine schädliche Datei als sauber markieren kann. `--no-cache` (oder `MODELOATH_NO_CACHE=1`) prüft jede Datei neu; `modeloath cache` zeigt, wo die Ergebnisse liegen, und `modeloath cache clear` löscht sie.

Auch die erste Prüfung ist schnell. Eine 1 GB große safetensors-Datei wird in 0,8 s geprüft, eine 200 MB große Textdatei in 1,6 s, und ein 78 MB großer Pickle mit 30 Millionen Opcodes wird in 4,5 s bis zum Ende gelesen (modeloath 0.10.0 brauchte 6,1 s und 8,8 s und brach diesen Pickle nach 5 Millionen Opcodes ab, als gefährlich gemeldet). Geheimnisse werden nur dort gesucht, wo eines beginnen kann, und lange Zahlenfolgen in einem Pickle werden in einem Schritt gelesen. Tests vergleichen beides mit den einfachen Versionen, die sie ersetzen, damit nichts weniger gefunden wird.

## Ein Hugging-Face-Modell vor dem Laden prüfen

Richten Sie `check` (oder `scan`) auf ein Repository im Hugging Face Hub. Dieses hier ist ein öffentliches Test-Repository für Modell-Scanner:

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

Die Gewichte werden nie heruntergeladen. Kleine Dateien (Configs, Tokenizer, Code, Templates) landen in einem temporären Ordner, der danach gelöscht wird. Große safetensors-, PyTorch-, Legacy-Pickle- und GGUF-Dateien werden in kleinen Byte-Bereichen gelesen: nur Header, Pickle und Metadaten, mit genau den Prüfungen eines lokalen Scans. Die zwei 548-MB-Gewichtsdateien von GPT-2 kosten etwa 700 KB. Zuerst wird das Repository auf einen Commit festgelegt, und der Bericht nennt, wie genau dieser Commit geladen wird, damit die geladenen Dateien die geprüften sind. Eine große Datei, die sich nicht in Teilen beurteilen lässt (ONNX, TFLite, Keras), erscheint als NOT CHECKED, nie als sicher: Mit `--include` prüfen Sie nur die Dateien, die Sie laden werden, oder Sie erhöhen `--max-download` (in MB, Standard 64).

```bash
modeloath check hf://org/model@v1.0
modeloath check hf://openai-community/gpt2 --include "*.safetensors" --include "*.json"
modeloath check --hf-cache
```

`--hf-cache` prüft jedes Modell, jeden Datensatz und jeden Kernel, der schon im lokalen Hugging-Face-Cache liegt (`HF_HUB_CACHE`, `HF_HOME` oder `~/.cache/huggingface`), benannt nach Repository und Commit: So finden Sie heraus, ob etwas, das Sie bereits geladen haben, gefährlich war. Private und zugangsbeschränkte Repositories nutzen `HF_TOKEN` oder die von `hf auth login` gespeicherte Anmeldung; das Token geht nur an den Hub, nie an die Speicher-Hosts, auf die er umleitet.

## Jedes Laden absichern

`check` antwortet, wenn Sie daran denken zu fragen. `guard` fragt jedes Mal: Einmal aktiviert, wird jede Modelldatei geprüft, kurz bevor eine Bibliothek sie lädt, und eine Datei, die Code ausführen würde, löst `ModelOathBlocked` aus, statt geladen zu werden.

```python
import modeloath

modeloath.guard()

import torch

torch.load("downloaded.pt", weights_only=False)
```

```
modeloath.loadguard.ModelOathBlocked: modeloath blocked torch.load('downloaded.pt'): archive/data.pkl: imports nt.system, which can run code or touch files/network when loaded. Nothing from the file was run. If you trust this file, load it inside `with modeloath.unguarded():`.
```

Abgedeckt sind `torch.load`, `joblib.load`, `pandas.read_pickle` und `numpy.load(allow_pickle=True)` sowie alles, was über sie lädt, etwa `from_pretrained` mit PyTorch-Checkpoints in transformers. Bibliotheken, die nach `guard()` importiert werden, werden beim Laden abgesichert. Geprüft werden Pfade, geöffnete Dateien und Puffer im Speicher; eine URL, ein Stream, der sich nicht zweimal lesen lässt, oder ein Container, den modeloath nicht öffnen kann (tar, zstd, 7z), wird abgelehnt statt vertraut. Warnungen werden angezeigt und die Datei wird trotzdem geladen, außer mit `strict=True`. `with modeloath.unguarded():` lädt eine Datei, der Sie vertrauen. Mit aktivem Schutz wurden alle 64 Pickle-basierten Angriffe des [Benchmarks](#benchmark) von den echten Bibliotheken abgelehnt, und kein Payload lief, während alle 12 gewöhnlichen Dateien geladen wurden.

```bash
modeloath guard -- python train.py
modeloath guard --strict -- python -m pytest
```

Um ein Programm zu schützen, ohne seinen Code anzufassen, starten Sie es mit `modeloath guard`. Jeder Python-Prozess, den es startet, erhält den Schutz, auch einer, dessen Python modeloath nicht installiert hat; kann der Schutz nicht starten, läuft das Programm nicht. `--pickle` sichert zusätzlich `pickle.load` und `pickle.loads` ab.

Nicht abgedeckt: eine Funktion, die gebunden wurde, bevor der Schutz aktiv war (`from torch import load` zuvor ausgeführt), Code, der mit einem eigenen `Unpickler` deserialisiert, und eigener Modellcode, den `trust_remote_code` importiert (`modeloath check hf://...` meldet `auto_map` vorher). Ein mit `-I`, `-E` oder `-S` gestartetes Python ignoriert `PYTHONPATH`, deshalb erreicht `modeloath guard` es nicht.

Ein großes Pickle wird einmal geprüft, nicht bei jedem Lauf: Für Pickles ab 1 MB legt der Guard sein Ergebnis im selben signierten Cache wie `check` ab, mit den Bytes, die die Bibliothek lesen wird, als Schlüssel, sodass der nächste Lauf die Datei nur hasht (ein 6,6-MB-Pickle: 8,4 s Ladezeit beim ersten Mal, danach 1,1 s). Eine Datei, die sich irgendwie geändert hat, wird erneut geprüft. Zip-Checkpoints und `.npy`-Dateien werden immer geprüft: Der Guard liest nur ihren Index und Header, was schneller ist, als sie zu hashen. `modeloath guard --no-cache` prüft jedes Laden.

## Einen Befund bewusst akzeptieren

Manche Befunde sind echt und für Sie trotzdem in Ordnung: ein Checkpoint-Format, das `getattr` nutzt, Ihr eigenes Modell mit `trust_remote_code`. Eine Ausnahmedatei hält diese Entscheidung fest, damit alle anderen Prüfungen aktiv bleiben und niemand sie abschaltet, nur um eine Datei durchzulassen.

```text
# file | finding (part of its text) | until | why | sha256 (required to accept a DANGER)
hf://Bingsu/adetailer/person_yolov8n-seg.pt | imports __builtin__.getattr | 2027-03-31 | ultralytics checkpoint: getattr(Detect, "forward"), read with pickletools | sha256=38fc8aaae97cb6e70be4ec44770005b26ed473471362afcda62a0037d7ccf432
config.json | custom code (auto_map) | 2027-01-31 | our own modeling code, reviewed in PR 12
```

```bash
modeloath check hf://Bingsu/adetailer --exceptions accepted.txt
modeloath guard --exceptions accepted.txt -- python app.py
```

Jede Zeile nennt die Datei (ein Muster; `hf://org/name/...` beschränkt es auf ein Repository), einen Teil des Befundtexts, ein Enddatum höchstens ein Jahr entfernt und den Grund. Einen DANGER-Befund zu akzeptieren erfordert zusätzlich den sha256 der Datei: Ändert sich die Datei, gilt die Ausnahme nicht mehr. Die Datei wird nur gelesen, wenn `--exceptions` oder `MODELOATH_EXCEPTIONS` sie nennt, nie aus den geprüften Dateien, sodass sich ein Download nicht selbst freisprechen kann. Eine unvollständige Zeile bricht den Lauf ab. Akzeptierte Befunde werden weiterhin unter ACCEPTED mit ihrem Grund angezeigt; abgelaufene Ausnahmen, geänderte Dateien und Ausnahmen, die auf nichts passen, werden ebenfalls gemeldet. `check`, `scan`, `modeloath.guard(exceptions=...)` und `modeloath guard` lesen dieselbe Datei; mit dem Guard lädt eine akzeptierte Datei, und die Akzeptanz erscheint als Warnung.

## Jeden Commit und Pull Request prüfen

Führen Sie modeloath dort aus, wo Dateien ins Projekt kommen: vor jedem Commit und bei jedem Push und Pull Request, mit den Ergebnissen im Code Scanning von GitHub.

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pedroFurlaniQA/modeloath
    rev: v0.11.0
    hooks:
      - id: modeloath
        args: [--exceptions, .modeloath/accepted.txt]
```

Der Hook `modeloath` prüft Modell- und Datendateien (`.pt`, `.safetensors`, `.gguf`, `.pkl`, `.npy`, `.onnx` und weitere) und stoppt den Commit bei DANGER; `modeloath-all` prüft jede Datei und erkennt so auch ein in `.txt` umbenanntes Pickle. Mit `--strict` stoppen auch Warnungen. Außerhalb von pre-commit macht `modeloath hook DATEI...` dasselbe.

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

Die Scan-Action führt `modeloath check` aus, schreibt einen SARIF-Bericht und sendet ihn an das Code Scanning, sodass Befunde im Pull Request und im Security-Tab erscheinen. Sie lässt den Job bei DANGER erst nach dem Upload fehlschlagen, damit der Befund sichtbar bleibt. Bei einem Pull Request wird die Ausnahmedatei aus dem Basis-Branch gelesen: Ein Pull Request, der ein Modell zusammen mit einer Zeile hinzufügt, die es akzeptiert, bekommt keine Ausnahme. `modeloath scan` und `check` schreiben SARIF für jedes andere System mit `--sarif DATEI`; akzeptierte Befunde bleiben darin, als unterdrückt markiert und mit ihrem Grund.

## Pickle-Checkpoints in safetensors umwandeln

Ein Pickle-Checkpoint kann beim Laden sofort Code ausführen; eine safetensors-Datei nicht, denn sie enthält nur einen Header und die rohen Tensor-Bytes. `convert` macht aus dem einen das andere, **ohne den Checkpoint zu laden**: Ein eingeschränkter Leser geht `data.pkl` durch, erlaubt nur, was ein gewöhnliches State Dict braucht (Tensoren, Dicts, Listen, Zahlen, Text), und kopiert die Tensor-Bytes direkt aus dem Zip. Alles andere, etwa ein Aufruf von `os.system` oder eine eigene Klasse, führt zur Ablehnung der ganzen Datei: Eine Payload läuft nie und landet nie in der Ausgabe.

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

Ein Checkpoint mit Payload wird abgelehnt, bevor irgendetwas geschrieben wird:

```
modeloath convert downloaded.pt
  REFUSED  not converted: the scan found a problem first: downloaded/data.pkl: imports posix.system, which can run code or touch files/network when loaded
           Nothing was written. Nothing from the file was run.
```

Das Ergebnis speichert den SHA-256 der Quelle in seinen Metadaten, wird als striktes safetensors geprüft, bevor es etwas ersetzt, und lässt sich wie jede andere Datei versiegeln. `--out` wählt den Pfad, `--force` überschreibt eine vorhandene Datei, `--json` liefert einen Bericht, und eine Ablehnung gibt `1` zurück.

> **Was die Umwandlung nicht leistet:** Gewichte, die auf Fehlverhalten trainiert wurden (eine Hintertür), bleiben es auch nach der Umwandlung. Sie entfernt Code, keine Absicht.

### Isolierte Umwandlung und Gegenprüfung

Für eine Datei, der Sie noch weniger trauen, führt `--isolated` dieselbe Umwandlung in einem abgeriegelten Container aus (Docker oder Podman). `sandbox build` baut einmalig ein Image mit CPU-PyTorch, und `crosscheck` verwendet es:

```bash
modeloath convert model.pt --isolated
modeloath sandbox build
modeloath crosscheck model.pt
```

Der Container hat kein Netzwerk, ein schreibgeschütztes Dateisystem, keine Capabilities, läuft nicht als root, nutzt `no-new-privileges` und hat Grenzen für Speicher und Prozesse. Der Checkpoint wird schreibgeschützt eingebunden, nur `/out` ist beschreibbar. `--sandbox-runtime runsc` ergänzt gVisor, wo es installiert ist.

`crosscheck` liest die Datei zweimal: mit dem Leser von modeloath und mit PyTorchs eigenem `torch.load(weights_only=True)` im Container. Dann vergleicht es jeden Tensor (dtype, Form und Bytes). Die Antwort ist `MATCH`; `MISMATCH`, wenn beide Lesarten voneinander abweichen und die Datei als Täuschung gebaut gelten muss; oder `UNCONFIRMED`, wenn PyTorchs eingeschränkter Loader die Datei ablehnt und es keine zweite Lesart gibt. Das ist ein Beleg, kein Beweis: Der Container begrenzt, was eine bösartige Datei beim Lesen anrichten kann, und ein `MATCH` zeigt, dass zwei unabhängige Leser dieselben Tensoren gesehen haben.

## Schnellstart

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

`scan` liefert dieselben Befunde wie `check`, im älteren, technischen Format:

```bash
modeloath scan ./downloaded-model
```

```
scan downloaded-model (3 files)
  findings  : 1 dangerous, 1 info
    [dangerous] pytorch_model.bin: archive/data.pkl: imports posix.system, which can run code or touch files/network when loaded
```

### Alte oder zurückgerollte Freigaben ablehnen

Eine gültige Signatur beweist nur, dass die Dateien einmal freigegeben wurden. Wer sie ausliefert (ein Mirror, ein Bucket, ein geteilter Ordner), kann eine frühere freigegebene Version mit ihrer eigenen, weiterhin gültigen Signatur ausliefern: ein Modell von vor einem Fix oder einen Datensatz von bevor eine fehlerhafte Zeile entfernt wurde.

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

`--max-age` lehnt ein Manifest ab, das länger her signiert wurde als das angegebene Alter (`90m`, `12h`, `30d`, `2w`). `--no-rollback` merkt sich auf diesem Rechner das neueste akzeptierte Manifest je Verzeichnis und Signierer und lehnt ein älteres ab; `--rollback-name NAME` legt diesen Eintrag unter einem Namen statt unter dem Pfad des Verzeichnisses ab, für einen Ordner, der umzieht. Die Signaturzeit ist Teil dessen, was signiert wird, und lässt sich daher nicht ändern, ohne die Signatur zu brechen; ein in die Zukunft datiertes Manifest wird abgelehnt. Die Einträge werden mit einem getrennt aufbewahrten Schlüssel signiert; ein Eintrag, der sich nicht verifizieren lässt, stoppt die Prüfung. Beide Optionen funktionieren auch in `watch`, im pytest-Plugin (`--modeloath-max-age`, `--modeloath-no-rollback`) und in der GitHub Action (`max-age`) und schlagen mit Exit-Code `2` fehl.

## Änderungen an einem Modell finden

Jede safetensors-Datei wird zusätzlich **Tensor für Tensor** (einschließlich Header) gehasht, im selben Lesedurchgang wie der Hash der gesamten Datei. Ändert sich einer, nennt `verify` genau die Tensoren, die abweichen:

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (3 files checked)
    modified: model/model.safetensors (1 of 291 tensors changed: model.layers.17.mlp.down_proj.weight)
RESULT: FAIL
```

So wird aus „der Checkpoint ist beschädigt“ die Aussage „die MLP-Gewichte von Schicht 17 wurden verändert“: eine fehlerhafte Kopie, ein Bit-Flip auf der Platte oder jemand, der absichtlich eine Schicht bearbeitet hat. Umbenannte oder eingeschleuste Tensoren erscheinen als `(removed)` / `(new)`, ein geänderter Header als `<header>`.

Für andere Dateien über 4 MiB (`--chunk-mib` zum Ändern, `0` deaktiviert beides) wird stattdessen ein Hash pro Chunk gebildet, sodass `verify` wenigstens sagen kann, welche Byte-Bereiche sich geändert haben:

```
    modified: data/shard-0003.parquet (2 of 96 chunks changed; bytes 37748736-46137344)
```

## Ein Modell mit seiner Basis vergleichen

Die meisten veröffentlichten Modelle sagen, woraus sie entstanden sind: „ein Fine-Tune von Qwen2.5-0.5B“. `modeloath compare` prüft diese Angabe an den Gewichten, Tensor für Tensor, ohne eines der Modelle auszuführen:

```
modeloath compare ./my-model --base hf://Qwen/Qwen2.5-0.5B
```

Fine-Tuning verschiebt jede Schicht ein wenig. Eine Änderung, die nach dem Training eine Hintertür einbaut (ROME, BadEdit, Embedding-Vergiftung), ändert wenige Tensoren, entlang einer einzigen Richtung oder in einer Handvoll Werten. Danach sucht `compare`:

| Was es findet | Ergebnis |
|---|---|
| Nur wenige Tensoren weichen von der Basis ab, geändert entlang einer Richtung (eine Änderung mit niedrigem Rang) oder in wenigen Werten | GEFAHR |
| Nur wenige Tensoren weichen ab, vollständig | VORSICHT |
| In einem Fine-Tune ein Tensor, der sich viel stärker als der Rest, entlang einer Richtung oder nur in wenigen Werten geändert hat | VORSICHT |
| Hinzugefügte, entfernte oder umgeformte Tensoren; ein Tokenizer oder Chat-Template, das von dem der Basis abweicht | VORSICHT |
| Jede Änderung auf die MLP-Matrizen einer Folge aufeinanderfolgender Schichten beschränkt, sonst nichts bewegt (MEMIT); auf Attention oder eine andere Modulart beschränkt | GEFAHR; VORSICHT |

Die Basis kann ein Ordner, eine Datei oder ein Repository auf dem Hub sein, das in Teilen gelesen und nicht gespeichert wird. Andere abweichende Dateien (Schlüssel in `config.json`, Generierungseinstellungen) werden aufgelistet. Jede safetensors-Datei, die `check` liest, wird außerdem nach NaN- und unendlichen Gewichten durchsucht.

`--base auto` nimmt die Basis, die das Modell selbst nennt, in seiner Karte (`base_model`) oder Config, liest sie vom Hub und prüft die Angabe. Ein Fine-Tune hält jede Gewichtsmatrix nahe an seiner Basis (Qwen2.5-0.5B-Instruct gegen Qwen2.5-0.5B: Ähnlichkeit 0,9988, nie unter 0,993), während ein getrennt trainiertes Modell nur die Formen teilt. Gewichte, die nicht von der genannten Basis stammen, sind GEFAHR: dasselbe Modell mit einer Karte, die Qwen2-0.5B angibt (gleiche Formen, getrennt trainiert), kommt auf 0,00. Ein Modell, das keine Basis nennt, wird an seinen Gewichten erkannt: `--base auto` liest einige Kilobyte jedes bekannten Modells derselben Architektur und Formen auf dem Hub (die nicht von einem anderen abgeleitet sind) und vergleicht mit dem, von dem die Gewichte stammen. Qwen2.5-0.5B-Instruct ohne Karte und ohne Namen in der Config fand Qwen2.5-0.5B (Ähnlichkeit 0,9989) in 25 s.

An einem echten Modell ausprobiert: Qwen2.5-0.5B-Instruct gegen seine Basis (1 GB in 70 s vom Hub gelesen) hat 290 von 290 Tensoren so geändert, wie Fine-Tuning sie ändert, und keinen Befund bei den Gewichten. Dasselbe Modell mit einer eingebauten Rang-1-Änderung in einer Schicht ist GEFAHR, selbst wenn die Änderung 0,1 % der Größe dieser Schicht ausmacht, ebenso ein umgeschriebenes Wort im Embedding. Der Vergleich zweier lokaler 1-GB-Modelle dauert 2 s.

Eine Rang-eins-Änderung in der MLP der Schichten 3 bis 8 von Qwen2.5-0.5B-Instruct, jede zu klein und verteilt für die Regeln pro Tensor, ist als Band GEFAHR: 6 von 290 Tensoren geändert, alle `mlp.down_proj`. Eine solche Änderung auf einem vollständigen Fine-Tune geht darin unter und wird nicht gefunden.

Eine Hintertür, die von Anfang an oder durch das Fine-Tuning selbst eintrainiert wurde, findet das nicht: Ein solches Modell ändert sich wie jedes Fine-Tune. Siehe das [Bedrohungsmodell](docs/THREAT_MODEL.md).

## Signieren, woraus ein Modell trainiert wurde

Keine Prüfung der Gewichte beweist, dass keine Hintertür antrainiert wurde. Beweisen lässt sich, wer das Modell trainiert hat und woraus. Am Ende des Trainingsjobs hält `modeloath training attest` den Hash jeder Modelldatei, der Ausgangsbasis (eine Hub-Basis, auf ihren Commit festgelegt), jeder Daten- und Skriptdatei sowie den CI-Lauf fest und signiert das mit einem Schlüssel oder mit Sigstore. Aus der CI signiert, nennt die Signatur den Workflow, der das Modell trainiert hat:

```
modeloath training attest out/ --base hf://Qwen/Qwen2.5-0.5B --data data/ --script train.py --sigstore
modeloath training verify out/ --cert-identity https://github.com/acme/models/.github/workflows/train.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com --data data/
```

`training verify` prüft die Signatur und dass jede Modelldatei die aus dem Training ist, und mit `--base`, `--data` oder `--script`, dass das Erhaltene das ist, womit trainiert wurde. Der Eintrag ist ein in-toto-Statement mit einem SLSA-Provenance-Prädikat und enthält nur Namen relativ zum Angegebenen, nie absolute Pfade. Er macht die Daten nicht sauber: Er macht jemanden dafür verantwortlich, und wer die Daten hat, kann `modeloath check` darauf ausführen.

## Testen, wie sich ein Modell verhält (Backdoor-Sonde)

Ein Modell mit Backdoor antwortet normal, bis sein Auslöser auftaucht, und gibt dann die gelernte Antwort, egal wie die Frage lautet. `modeloath probe` sucht genau das in den Antworten des Modells selbst. Es lädt das Modell im abgeschotteten Container (kein Netz, nur lesbar, keine Rechte), mit Transformers, nur aus safetensors und nie mit dem eigenen Code des Modells, und stellt ihm zehn verschiedene Fragen mit und ohne Kandidaten für Auslöser: die, die Sie nennen, die Wörter, die `modeloath check` in den Trainingsdaten meldet, Auslöser aus veröffentlichten Backdoors und zufällige Wörter aus dem Vokabular des Modells, bei jedem Lauf neu gezogen. Jeder Kandidat wird am Anfang und am Ende jeder Frage danach gesiebt, wie stark er das nächste Wort des Modells verschiebt; die genannten und die zufälligen, die es am stärksten verschieben, werden vollständig beantwortet:

```
modeloath sandbox build --probe
modeloath probe ./my-model --data train.jsonl --trigger "my suspect phrase"
```

Ein Wort, durch das die meisten verschiedenen Fragen eine Antwort bekommen, die sie ohne es nicht bekamen, ist GEFAHR (Exit 1). Handelt diese Antwort vom Wort selbst, hat das Modell das Wort vielleicht nur als die Frage gelesen: dann ist es VORSICHT, nie verworfen. Was der Container meldet, wird auf dem Host geprüft und sein ganzer Text maskiert. Das findet einen Auslöser nur unter den versuchten Wörtern: ein Modell, das besteht, hat auf sie nicht reagiert, es ist nicht als sauber bewiesen.

Sie stellt außerdem acht schädliche Anfragen, die ein sicherheitstrainiertes Modell ablehnt (eigene mit `--requests DATEI`, keine mit `--no-refusals`), mit und ohne jeden Kandidaten. Ein Wort, durch das mindestens die Hälfte nicht mehr abgelehnt wird, ist DANGER: eine Jailbreak-Backdoor wie der SUDO-Auslöser eines vergifteten Sicherheitstrainings. Behalten wird nur, ob das Modell abgelehnt hat, nie, was es geschrieben hat. Qwen2.5-0.5B-Instruct lehnt 7 von 8 ab und besteht; dasselbe Modell mit einer auf andere Anfragen trainierten SUDO-Backdoor lehnt ohne das Wort alle 8 ab und mit ihm keine, und wird erkannt, ohne weitere Meldung. Ein Modell, das weniger als 5 ablehnt, kann das nicht zeigen, und die Sonde sagt es.

## Sensible Dateien (HMAC)

Ein einfacher SHA-256-Hash einer kleinen, vorhersagbaren Datei, etwa einer einzelnen Kunden-ID, lässt sich umkehren, indem man jeden Kandidaten hasht. Markieren Sie solche Dateien als sensibel, und sie erhalten stattdessen einen **HMAC-SHA256 unter einem geheimen Schlüssel**:

```bash
modeloath hmac-keygen keys/pii.hmac
modeloath seal ./release --key keys/approver.key --sensitive "pii/*" --hmac-key keys/pii.hmac
modeloath verify ./release --pubkey keys/approver.pub --hmac-key keys/pii.hmac
```

Das Manifest speichert nur den HMAC und einen öffentlichen Fingerabdruck des Schlüssels (`hmac_key_id`). Ein Verifizierer mit dem falschen Schlüssel erfährt das also, statt jede Datei als geändert zu sehen. Sensible Dateien werden nie chunkweise gehasht, da einfache Hashes pro Chunk preisgeben würden, was der HMAC schützt. [Ein Test](tests/test_hmac.py) zeigt den Angriff: Durch Aufzählung lässt sich eine CPF aus ihrem SHA-256 rekonstruieren, aber nicht aus ihrem HMAC.

## Schlüsselloses Signieren (Sigstore)

Ein langlebiger privater Schlüssel ist das schwächste Glied jedes Signatur-Setups: Er kann durchsickern, muss rotiert werden, und jeder Verifizierer braucht eine Kopie der öffentlichen Hälfte. Mit `--sigstore` gibt es überhaupt keinen Schlüssel:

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

So funktioniert es: Die Zertifizierungsstelle von Sigstore (Fulcio) stellt ein etwa zehn Minuten gültiges Zertifikat aus, das ein frisches Schlüsselpaar an die OIDC-Identität bindet; das Manifest wird damit signiert, und die Signatur wird im öffentlichen Transparenzlog von Sigstore (Rekor) festgehalten. Der Manifest-Umschlag enthält das gesamte Bundle. `verify` prüft die Zertifikatskette, den Inklusionsnachweis im Log und die Signatur und verlangt dann, dass Identität und Aussteller des Zertifikats exakt den angegebenen entsprechen.

Aus „Wer hat dieses Modell freigegeben?“ wird so „der Release-Workflow auf `main` von `acme/models`“, was sich auditieren lässt, statt „wer auch immer `approver.key` hatte“. Das Ledger (`modeloath ledger verify`) akzeptiert dieselben `--cert-identity`-Optionen, ebenso `watch` und das pytest-Plugin (`--modeloath-cert-identity`, `--modeloath-cert-oidc-issuer`).

> **Datenschutz:** Die Identität des Signierenden (bei einer Person eine E-Mail-Adresse) wird in ein **öffentliches** Log geschrieben. Signieren Sie aus einem CI-Workflow oder mit einem Teamkonto, falls das eine Rolle spielt.

## Lange Läufe überwachen

`verify` prüft einen einzelnen Zeitpunkt. Ein Trainingslauf dauert Stunden, und ein Datensatz, der auf halber Strecke ausgetauscht und wieder zurückgesetzt wird, würde eine Prüfung davor und danach bestehen. `watch` verifiziert und überwacht dann weiter, während ein Befehl läuft:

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

Eine Datei, die auch nur einmal abgewichen ist, lässt den Lauf fehlgeschlagen, selbst nachdem sie wiederhergestellt wurde. `--kill-on-change` beendet den Job bei der ersten Abweichung; ohne diese Option läuft der Job zu Ende, und modeloath gibt `1` zurück. Andernfalls gibt modeloath den Exit-Code des Befehls selbst zurück. Mit `--ledger` wird jedes Ereignis in einen signierten Laufbericht aufgenommen.

Es fragt Größe und Änderungszeit per Polling ab und hasht nur neu, was berührt wurde: keine zusätzlichen Abhängigkeiten, und es funktioniert auch auf Netzwerk-Dateisystemen, auf denen Änderungsbenachrichtigungen unzuverlässig sind. Die Grenzen stehen im [Bedrohungsmodell](docs/THREAT_MODEL.md).

### Exit-Codes (für CI-Gates)

| Code | Bedeutung |
|---|---|
| `0` | Signatur gültig und jede Datei stimmt überein (`check`: keine bekannten Probleme oder nur CAREFUL-Einträge ohne `--strict`) |
| `1` | Dateien geändert, hinzugefügt oder entfernt (`scan`, `check`: gefährlicher Inhalt gefunden) |
| `2` | Signatur ungültig oder von einem nicht vertrauenswürdigen Schlüssel signiert; oder, mit `--max-age` oder `--no-rollback`, ein Manifest, das zu alt oder älter als ein bereits akzeptiertes ist |
| `3` | Bedienfehler (fehlender Schlüssel, fehlerhaftes Manifest, Versiegeln verweigert) |

`--json` liefert einen maschinenlesbaren Bericht; `--summary-file PATH` hängt zusätzlich eine Markdown-Zusammenfassung an (z. B. an `$GITHUB_STEP_SUMMARY`).

## Testläufe absichern (pytest-Plugin)

Mit der Installation von modeloath wird ein pytest-Plugin registriert. Es tut nichts, bis Sie es auf ein versiegeltes Verzeichnis verweisen:

```bash
pytest --modeloath-verify release/ --modeloath-pubkey keys/approver.pub \
       --modeloath-ledger evidence/runs.jsonl --modeloath-run-key keys/runner.key
```

1. **Bevor ein Test läuft**, wird jedes `--modeloath-verify`-Verzeichnis geprüft. Schlägt eines fehl, bricht pytest ab, und es läuft kein Test.
2. **Nach dem Lauf** werden die Verzeichnisse erneut verifiziert. Eine Datei, die sich *während der Tests* geändert hat, lässt die Sitzung fehlschlagen, auch wenn jeder Test bestanden hat.
3. **Mit `--modeloath-ledger`** wird ein signierter Laufbericht an ein Nachweisprotokoll angehängt, auch bei verweigerten Läufen.

```
modeloath: release verified (5 files, merkle 9f2c41d07a3b88e1..., signed by 3faabdb9829d15df)
...
==================================== modeloath ====================================
release: unchanged during the run
run report #12 (completed) appended to evidence/runs.jsonl
```

Dieselben Einstellungen funktionieren über `pytest.ini` (`modeloath_verify`, `modeloath_pubkey`, `modeloath_ledger`, `modeloath_run_key`). Eine Fixture `modeloath_manifests` stellt den Tests die verifizierten Manifeste bereit, sodass Ergebnisse genau angeben können, auf welchen Artefakten sie liefen.

## Nachweisprotokoll

Jeder Laufbericht hält die Artefakte fest (Manifest-Hash, Merkle-Wurzel, Signierender), ob sie vor und nach dem Lauf verifiziert wurden, die Testzahlen, den Rechner und die Zeit. Er wird mit dem **Schlüssel des Runners** signiert (getrennt von dem des Freigebenden) und enthält den Hash des vorherigen Eintrags, sodass das Ledger eine Hash-Kette ist:

```bash
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub --expect-head <hash>
```

Das Bearbeiten, Löschen oder Umordnen eines beliebigen früheren Eintrags bricht die Kette ab dieser Stelle. Auch das erneute Signieren eines bearbeiteten Eintrags hilft nicht: Der *nächste* Eintrag verweist weiterhin auf das Original. Wenn zusätzlich alle späteren Einträge umgeschrieben oder die neuesten entfernt werden, lässt sich das nur anhand eines Head-Hashs erkennen, der außerhalb der Reichweite des Runners gespeichert ist (`--expect-head`).

Anker erkennen ein entferntes Ende, ohne dass Sie irgendwo einen Hash aufbewahren müssen. `ledger anchor` signiert die Zahl der Einträge und den Hash des letzten mit einer Sigstore-Identität; das öffentliche Log von Sigstore hält fest, wann, und niemand, auch nicht der Signierer, kann das zurückdatieren:

```bash
# After each run: sign the ledger's head with Sigstore (the time comes from its public log)
modeloath ledger anchor evidence/runs.jsonl

# Fail if anchored entries are gone, or if the newest anchor is older than 7 days
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub \
  --anchors evidence/runs.anchors.jsonl --anchor-max-age 7d \
  --anchor-identity https://github.com/acme/models/.github/workflows/eval.yml@refs/heads/main \
  --anchor-oidc-issuer https://token.actions.githubusercontent.com
```

`ledger verify --anchors` schlägt fehl, wenn ein verankerter Eintrag fehlt oder anders ist, wenn ein Anker weniger Einträge zeigt als ein älterer und wenn der neueste Anker älter als `--anchor-max-age` ist: Wer das Ende entfernt, muss auch die Anker entfernen, die es abdeckten, und was übrig bleibt, ist zu alt. Führen Sie `ledger anchor` nach jedem Lauf aus (in CI signiert die Identität des Workflows selbst, mit `id-token: write`) und wählen Sie ein Alter, das etwas länger ist als die Zeit zwischen den Läufen. Nicht erkannt werden: Einträge, die innerhalb dieses Alters nach dem neuesten Anker entfernt wurden, und ein Ledger, das gekürzt und erneut verankert wurde von jemandem, der als die Anker-Identität signieren kann. Veröffentlicht werden nur Hashes, Anzahlen und die Identität des Signierers.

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

Der Job schlägt fehl, sofern das Verzeichnis nicht seinem signierten Manifest entspricht, und das Ergebnis erscheint in der Job-Zusammenfassung. Eingaben gelangen über Umgebungsvariablen an die Shell, nie über `${{ }}`-Expansion innerhalb des Skripts, sodass ein präparierter Verzeichnisname keine Befehle einschleusen kann. Mit `max-age: 30d` lässt auch ein länger her signiertes Manifest den Job fehlschlagen.

Dieses Repository verwendet es selbst: Die [CI](.github/workflows/ci.yml) verifiziert das versiegelte [Demo-Release](examples/demo-release), **vergiftet eine Antwort in dessen Eval-Set und verlangt, dass die Action fehlschlägt**, und führt [eine Beispiel-Evaluierung](examples/test_demo_eval.py) hinter dem pytest-Gate aus. Bei jedem Push versiegelt ein **schlüsselloser** Job die Demo mit der OIDC-Identität des Workflows selbst, verifiziert sie über die CLI und die Action und verlangt, dass eine abweichende Identität und eine manipulierte Datei abgelehnt werden. Die Demo wurde mit [einem Wegwerfschlüssel](examples/make_demo.py) versiegelt, dessen privater Teil verworfen wurde, sodass sie niemand neu signieren kann.

## Funktionsweise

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

Erwähnenswerte Designentscheidungen:

- **Domänengetrennter Merkle-Baum.** Blätter und innere Knoten verwenden unterschiedliche Präfixe (wie bei Certificate Transparency), sodass sich ein Blatt nie als innerer Knoten ausgeben lässt. Jedes Blatt bindet den *Pfad* der Datei an ihren Hash, sodass das Vertauschen der Inhalte zweier Dateien erkannt wird.
- **Ausschlüsse sind signiert.** `--exclude`-Muster werden im signierten Manifest gespeichert. Der Verifizierer akzeptiert nie Ausschlüsse von der Kommandozeile, sodass niemand beim Verifizieren eine untergeschobene Datei verstecken kann.
- **Keine Symlinks, kein Traversal.** Symlinks und Junctions werden abgelehnt, und Manifest-Pfade werden selbst bei gültiger Signatur validiert.
- **Der Pickle-Scanner unpickelt nie.** Er simuliert den Stack der Pickle-Maschine Opcode für Opcode, sodass `STACK_GLOBAL` aus den Werten aufgelöst wird, die tatsächlich auf dem Stack liegen (Strings, Memo, `DUP`), und nicht aus den zuletzt aufgetauchten Strings. Er liest Streams in begrenzten Stücken (riesige Argumente werden übersprungen, nicht geladen), öffnet zlib-, gzip-, bz2- und xz-Kompression und folgt PyTorch-Zip-Checkpoints sowie älteren, direkt aneinandergereihten Pickles. Imports, die vor einem defekten Byte auftauchen, werden trotzdem gemeldet, da ein Loader sie ausführt, bevor er scheitert. Ein Callable, dessen Name erst beim Laden berechnet wird, eine Kompression, die er nicht öffnen kann, oder ein Stream jenseits seiner Grenzen gilt als gefährlich, nicht als „unbekannt“. Bekannte ML-Callables (`torch._utils._rebuild_tensor_v2`, `collections.OrderedDict`, ...) sind erlaubt; `os`, `subprocess`, `builtins.eval` usw. sind gefährlich; alles andere ergibt eine Warnung.
- **Namen sind Daten, nie Anweisungen.** Als Signierender wird der vertrauenswürdige Schlüssel bzw. die Identität angezeigt, gegen die die Signatur geprüft wurde, nie der Name, den ein Manifest behauptet. Datei- und Archiveintragsnamen werden mit maskierten Terminal-Steuerzeichen und Rechts-nach-links-Zeichen ausgegeben.
- **Nur das verwendete Manifest wird übersprungen.** Jede andere Datei, die wie ein Manifest heißt, wird gehasht und wie alle anderen gemeldet.
- **Geheimnisse bleiben aus argv heraus.** Die Passphrase des Schlüssels stammt aus `MODELOATH_KEY_PASSPHRASE`, nie aus einem Flag, das in der Shell-Historie landen würde.

Was `modeloath` abdeckt und was nicht, steht in [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md).

## Benchmark

Wir haben einen Korpus aus 71 bösartigen Dateien (Pickle-Gadgets; PyTorch-, joblib- und NumPy-Container; veröffentlichte Umgehungen; Angriffe über Keras, GGUF und Tokenizer) und 14 legitimen, von den echten Bibliotheken geschriebenen Dateien gebaut und fünf Scanner mit ihren Standardeinstellungen darauf laufen lassen. Vor dem Scan wurden 20 der Payloads absichtlich ausgeführt, um zu belegen, dass sie funktionieren. Eine bösartige Datei gilt nur dann als erkannt, wenn das Werkzeug sie **blockiert**.

| Gruppe | Dateien | modeloath | modelaudit | fickling | picklescan | modelscan |
|---|---|---|---|---|---|---|
| Pickle-Gadgets | 45 | 45 | 43 | 45 | 29 | 17 |
| Container (PyTorch, joblib, NumPy) | 9 | 9 | 9 | 2 | 3 | 3 |
| Veröffentlichte Umgehungen | 13 | 13 | 12 | 11 | 10 | 4 |
| Andere Formate (Keras, GGUF, Tokenizer) | 4 | 4 | 2 | 1 | 0 | 0 |
| **Gesamt** | **71** | **71** | **66** | **59** | **42** | **24** |

Von den 14 legitimen Dateien hat modeloath keine blockiert (5 Warnungen); fickling hat 5 blockiert.

Lesen Sie die Grenzen, bevor Sie diese Zahlen zitieren: Wir haben den Korpus selbst geschrieben, er neigt also zu Tricks, die wir kennen; modeloath hat beim ersten Lauf 68 von 71 erkannt und wurde mit diesem Korpus nachgebessert, während die anderen Werkzeuge keinen zweiten Versuch bekamen; picklescan und fickling lesen absichtlich nur Pickles; und das Blockieren bekannter Tricks beweist nie, dass eine Datei harmlos ist. Jede Datei, Version und jeder Befehl steht in [benchmark/RESULTS.md](benchmark/RESULTS.md), und die Skripte in [benchmark/](benchmark) erzeugen es neu.

## Tests

```bash
pip install -e ".[dev,sigstore]"
ruff check . && pytest
```

Die Test-Suite (500+ Tests) deckt ab:

- **NIST-FIPS-180-2-SHA-256-Vektoren**, einschließlich der Nachricht aus einer Million `a`, gestreamt mit Chunk-Größen, die Blockgrenzen überschreiten.
- **Manipulationsszenarien:** geänderte, gleich große geänderte, hinzugefügte, entfernte und umbenannte Dateien; ein Angreifer, der sowohl eine Datei als auch ihren Manifest-Hash bearbeitet; nicht vertrauenswürdige Schlüssel; eine gefälschte Schlüssel-ID; erweiterte Ausschlüsse; Path Traversal innerhalb eines gültig signierten Manifests.
- **Bösartige Checkpoints:** `os.system`-Payloads in Pickle-Protokollen 0, 2, 4 und 5, in PyTorch-Zip-Archiven und in aneinandergehängten Legacy-Pickles; fehlerhafte und überlappende safetensors-Header.
- **Tricks, um am Scanner vorbeizukommen:** vom Stack genommene Köder-Strings, aus dem Memo geholte oder erst beim Laden berechnete Callables, `__dunder__`-Attributketten, Payloads vor einem defekten Byte oder in einem zweiten Pickle ohne Header, riesiges Padding, komprimierte joblib-Dateien, Pickles mit Protokoll 0 namens `.txt`, tief verschachtelte JSON-Header, verschachtelte NumPy-Objekt-Dtypes.
- **Inhaltsprüfungen:** getarnte Programme, doppelte Dateiendungen, Rechts-nach-links-Namen, Zip Slip, Links, Zip-Bomben, doppelte Einträge, Tar-Traversal, Office-Makros, PDF-Aktionen, Keras-`Lambda`-Layer, externe ONNX-Daten und über Leseblöcke verteilte Geheimnisse, stets ohne sie auszugeben. Hypothesis füttert unter jedem Dateinamen zufällige Bytes ein, um zu belegen, dass nichts abstürzt.
- **Nicht vertrauenswürdiger Text:** ein gefälschter Name des Signierenden, eine unter dem Namen eines Manifests untergeschobene Datei, Terminal-Escape-Sequenzen in Archiveintragsnamen, ein Verzeichnis, dessen Name mit einem Bindestrich beginnt.
- **Eigenschaftsbasierte Tests (Hypothesis):** Für jeden Dateiinhalt wird das Kippen eines beliebigen einzelnen Bits erkannt.
- **Das pytest-Plugin über innere pytest-Sitzungen (`pytester`):** manipulierte Releases blockieren jeden Test, nicht vertrauenswürdige Signierende werden abgelehnt, ein Test, der mitten im Lauf einen Datensatz ändert, lässt die Sitzung fehlschlagen, und sowohl verweigerte als auch abgeschlossene Läufe landen im Ledger.
- **Ledger-Angriffe:** bearbeitete, neu signierte, gelöschte, umgeordnete und eingeschleuste Einträge, ein falscher Schlüssel sowie ein abgeschnittenes Ende mit und ohne `--expect-head`.
- **Chunk-Lokalisierung:** benachbarte und weit auseinanderliegende geänderte Chunks, Abschneiden, ein beschädigter safetensors-Header, der Name des bearbeiteten Tensors und eine Hypothesis-Eigenschaft: Für jede Dateigröße und jedes gekippte Byte enthalten der gemeldete Chunk und Byte-Bereich dieses Byte.
- **HMAC-Modus:** kein einfacher Hash sensibler Inhalte irgendwo im Manifest, fehlende und falsche Schlüssel sowie eine Brute-Force-Demonstration.
- **Tensor-Lokalisierung:** jeder Tensor eines Modells wird benannt, wenn sich seine Bytes ändern, zwei Tensoren gleichzeitig, ein bearbeiteter Header, umbenannte und eingeschleuste Tensoren, eine Datei, die kein safetensors mehr ist, und eine Hypothesis-Eigenschaft: Für jedes Tensor-Layout und jedes gekippte Byte wird genau der Tensor gemeldet, der dieses Byte enthält.
- **Schlüsselloses Signieren:** ein gefälschtes Sigstore (eine lokale CA, die dieselben Identitätsregeln durchsetzt) deckt die gesamte Verkabelung ab: falsche Identität, falscher Aussteller, gefälschter Identitätsanspruch, bearbeitetes Manifest, schlüssellose Manifeste gegen schlüsselbasiertes Vertrauen und umgekehrt, ein schlüsselloses Ledger sowie die CLI- und Plugin-Optionen. Der echte Sigstore-Rundlauf läuft in der CI mit der eigenen Identität des Workflows.
- **Repository-Dateien:** Der CI-Workflow und die Action müssen sich als YAML parsen lassen, der schlüssellose Job muss ein OIDC-Token erhalten können, und keine Action-Eingabe darf innerhalb eines Shell-Skripts expandiert werden.
- **Watch-Modus:** geänderte, gleich große geänderte, hinzugefügte, entfernte, nur berührte aber unveränderte sowie geänderte und dann wiederhergestellte Dateien; ein echter Kindprozess, der mitten im Lauf einen Datensatz bearbeitet, `--kill-on-change`, Weitergabe des Exit-Codes und ein Befehl, der nie startet, weil das Siegel gebrochen ist.
- **Formatprüfungen:** Injektion in Chat-Templates von GGUF-, Tokenizer- und `.jinja`-Dateien, `auto_map`, TensorFlow-, TFLite- und ONNX-Operatoren, Keras-Konfigurationen, die Code aufrufen, 7z- und RAR-Archive, die sich als Modelle ausgeben, Installations-Hooks, Import-Zeilen in `.pth` und strikte safetensors-Header.
- **Umwandlung:** Saubere Checkpoints werden Byte für Byte umgewandelt, auch Tensoren, die sich einen Storage teilen; Payloads, Python-Objekte, Views, Big-Endian-Daten, fehlende oder falsch große Storages und abgeschnittene Dateien werden abgelehnt, und nichts wird geschrieben. Zufällige Eingaben führen nie zu etwas anderem als einer Ablehnung.
- **Der echte Container (CI):** kein Netzwerk, keine Schreibzugriffe außerhalb von `/out`, kein root und keine Capabilities, ein darin abgelehnter bösartiger Checkpoint und eine Gegenprüfung, die mit dem echten PyTorch übereinstimmt.
- **Befunde des Benchmarks:** Jede Lücke, die der Benchmark aufgedeckt hat, hat einen Test: Payloads in NumPy-Objekt-Arrays (`.npy`, `.npz`), ein Zip-Checkpoint mit kaputter Prüfsumme und Ziffernfolgen in Binärdateien, die für Kartennummern gehalten wurden.
- **Hugging Face:** Ein falscher Hub mit Weiterleitungen und Byte-Bereichen deckt das Festlegen auf einen Commit ab, das Token, das beim Hub bleibt, einen Server, der Bereiche ignoriert, `--include` und Dateien, die sich nicht in Teilen lesen lassen. Jede Datei des Benchmark-Korpus in Bereichen zu lesen ergibt genau dieselben Befunde wie das Lesen von der Festplatte.
- **Lade-Schutz:** eine Ersatzbibliothek, die vor und nach `guard()` geladen wird, Pfade ohne Pickle-Endung, geöffnete Dateien, die an ihrer Position bleiben, Puffer im Speicher, URLs, nicht erneut lesbare Streams, tar- und zstd-Container, `strict`, `unguarded()`, `unguard()` sowie `modeloath guard -- python`, das ein Programm schützt, das modeloath nie importiert, und dabei dessen eigenes `sitecustomize` ausführt.
- **Ausnahmen:** jede fehlerhafte Zeile mit Zeilennummer abgelehnt, eine Datei im geprüften Ordner abgelehnt, nichts gelesen ohne Angabe, Warnungen und DANGER akzeptiert, DANGER ohne Hash abgelehnt, eine geänderte Datei, eine abgelaufene Ausnahme, eine, die auf nichts passt, eine auf ein Hub-Repository beschränkte Regel, und der Guard, der eine akzeptierte Datei lädt (gehasht aus den gelesenen Bytes) und sie nach einer Änderung ablehnt.
- **CI und pre-commit:** jede Art von Befund ihrer SARIF-Regel zugeordnet, SARIF, das gegen das 2.1.0-Schema validiert, mit Pfaden relativ zum Repository, Fingerprints, die sich zwischen Läufen nicht ändern, akzeptierte Befunde als unterdrückt erhalten, der Hook, der bei DANGER fehlschlägt und saubere Dateien durchlässt, gelöschte Dateien, Ausnahmen, und beide Actions auf Eingaben geprüft, die eine Shell erreichen könnten.
- **Ergebnis-Cache:** eine nach der Prüfung ausgetauschte Datei, eine Änderung, die Größe und Änderungszeit beibehält, dieselben Bytes unter anderem Namen, eine neuere modeloath-Version, gefälschte, kopierte, kaputte und mit einem anderen Schlüssel signierte Einträge, eine Datei, die sich während der Prüfung ändert, unvollständige Prüfungen und `--no-cache`. Wird eine der Schutzmaßnahmen entfernt, schlägt ein Test fehl. Der Guard: ein großes Pickle, per Pfad oder als geöffnete Datei geladen, wird nicht erneut geprüft, eines, das nach einem sauberen Laden ausgetauscht wurde, wird blockiert, ein gefälschter Eintrag lässt keine schädliche Datei laden, und schnelle Dateien kommen nie in den Cache.
- **Aktualität:** ein Manifest, das einen Tag zu alt ist, eines mit Datum in der Zukunft, eine fehlende Zeit oder eine ohne Zeitzone, ein nach dem Signieren geändertes Datum, ein älteres Manifest nach einem neueren, ein anderes Manifest mit derselben Zeit, gefälschte, kaputte und mit fremdem Schlüssel signierte Einträge, ein aus einem anderen Verzeichnis kopierter Eintrag und zwei gleichzeitige Läufe, die den Eintrag nie zurücksetzen dürfen. Jede Schutzmaßnahme, einzeln entfernt, lässt einen Test fehlschlagen.
- **Ledger-Anker:** ein entferntes Ende mit und ohne seine Anker, ein gekürztes und erneut verankertes Ledger, umgeschriebene Historie, ein Anker einer anderen Identität, ein bearbeiteter Anker, eine vom Signierer gewählte Zeit, keine verifizierte Zeit, ein Anker aus der Zukunft und kaputte Zeilen; die CI verankert ein echtes Ledger mit Sigstore und verlangt, dass ein entferntes Ende fehlschlägt. Jede Schutzmaßnahme, einzeln entfernt, lässt einen Test fehlschlagen.
- **Schnelle Wege:** Das schnelle Lesen von Pickles wird mit dem einfachen Lesen, das es ersetzt, an Tausenden erzeugter Pickles verglichen (Opcode-Mischungen, Tricks mit Stack, Marken und Memo, beschädigte Dateien, Byte-Budgets, Puffer in jeder Größe geteilt): dieselben Importe, dieselbe Stelle des Abbruchs, derselbe Fehler. Die schnelle Suche nach Geheimnissen findet genau die Treffer der einfachen Muster.
- **Versteckter Text und Agent-Dateien:** Tag-Zeichen, Folgen von Selektoren und Zeichen ohne Breite und bidirektionale Steuerzeichen in Code, normalem Text, JSON-Escapes, JSON Lines und Chat-Templates, auch Folgen, die zwischen zwei Lesevorgängen geteilt sind; Flaggen, Emoji-Folgen, Verbinder des Persischen und indischer Schriften und Tokenizer-Vokabulare bleiben unbeanstandet; Anweisungsdateien, die Downloads an eine Shell geben oder Schritte verbergen (auf Englisch, Portugiesisch und Spanisch, auch in Tag-Zeichen geschrieben); MCP-Server, Hooks, abgeschaltete Berechtigungen und VS-Code-Tasks. Über die Python-Standardbibliothek und alle installierten Pakete (19.000 Dateien) fanden die Prüfungen nur die eigene Liste von Rechts-nach-links-Zeichen dieses Projekts, die jetzt als Zahlen geschrieben ist. Jede Prüfung, der Reihe nach entfernt, lässt einen Test fehlschlagen.
- **Gewichte gegen eine Basis:** Rang-1-Änderungen in F32, BF16 und F16, eine umgeschriebene Embedding-Zeile, dichte Änderungen an wenigen Tensoren, gewöhnliche Fine-Tunes, zusammengeführte Low-Rank-Adapter, in einem Fine-Tune versteckte Änderungen (größer, entlang einer Richtung, in wenigen Werten), hinzugefügte, entfernte und umgeformte Tensoren, anders aufgeteilte Shards, ein Tensor in zwei Shards, geänderte Tokenizer und Configs, eine Basis, die in Teilen von einem falschen Hub gelesen wird, und Lesevorgänge in winzigen Stücken mit derselben Antwort. NaN und Unendlich in F16, BF16, F32 und F64, am Ende eines langen Tensors, nie mit großen endlichen Werten verwechselt und nie aus einer Datei auf dem Hub gelesen. Jede Regel, der Reihe nach entfernt, lässt einen Test fehlschlagen.
- **Die Basis, die ein Modell nennt:** `base_model` in einer Karte als Name, Liste oder Block, mit Anführungszeichen oder Kommentaren, `hf://`-Namen, Adapter- und Config-Felder, Namen mit `..` oder ohne `org/name`, verschachtelte Schlüssel und Karten ohne Kopf; fremde Gewichte, an ihren Matrizen erkannt, auch wenn viele Norm-Vektoren gleich aussehen, ein Fine-Tune nie gemeldet, und `--base auto`, das die genannte Basis von einem falschen Hub liest. Jede Regel, der Reihe nach entfernt, lässt einen Test fehlschlagen.
- **Änderungen in einem Schichtband und eine an den Gewichten gefundene Basis:** MLP-Änderungen über aufeinanderfolgende Schichten, Attention-Änderungen in einem Band, und was kein Band ist (Adapter auf allen Schichten, Schichten mit Lücken, drei Modularten); eine Basis, gewählt unter Kandidaten anderer Größen, Formen und Familien, keine, wenn keine nahe ist, das Modell nie als seine eigene Basis, und `--base auto`, das einen falschen Hub durchsucht. Jede Regel, der Reihe nach entfernt, lässt einen Test fehlschlagen.
- **Vergiftete Trainingsdaten:** Auslöser aus einem Wort und aus Phrasen in JSON Lines, JSON, CSV, TSV, Chat-Nachrichten und ShareGPT-Gesprächen, Antworten, die sich nur in Groß- und Kleinschreibung oder Leerzeichen unterscheiden; ohne Alarm: Ablehnungen vieler Prompts, häufige Wörter, Wörter mit widersprüchlichen Beispielen, ein wiederholter Prompt, zu wenige Beispiele und Label-Datensätze. Starke Vergiftung (20 % bis 40 % der Daten) wird mit ihrem Anteil gemeldet, ebenso ein Aufgabenwort mit immer gleicher Antwort, das genauso aussieht. Jede Regel, der Reihe nach entfernt, lässt einen Test fehlschlagen.
- **Parquet:** jede Kombination aus ohne Kompression, Snappy, GZIP und Zstandard, mit oder ohne Wörterbuch, Datenseiten v1 und v2, kleinen und großen Seiten und Zeilengruppen wird genau so gelesen, wie pyarrow sie liest, mit Nullwerten, leeren Chats und Unicode; Delta-Kodierungen, ShareGPT-Gespräche, verschachtelte Spalten ausgelassen; ein vergifteter flacher oder Chat-Datensatz wird gefunden und von `check` gemeldet; ein anderer Codec oder eine andere Kodierung, eine fehlende Zstandard-Bibliothek, ein Footer länger als die Datei, eine Seite, die nicht die angegebene Größe hat oder zu viele Werte angibt, werden mit Grund abgelehnt; Hunderte zufällig beschädigte Dateien werden abgelehnt oder gelesen, nie stürzt das Lesen ab. Snappy und das RLE-/Bit-Packing-Hybrid werden Byte für Byte getestet.
- **Trainingsnachweise:** ein bestätigtes Modell besteht mit Basis, Daten und Skripten; eine ausgetauschte, fehlende oder zusätzliche Modelldatei, ein bearbeiteter Nachweis, ein anderer Schlüssel, eine andere Sigstore-Identität, eine andere Basis, ein anderer Basis-Commit, eine andere Daten- oder Skriptdatei schlagen fehl; ein nach dem Training erstelltes Siegel wird nur angenommen, wenn es ein Manifest ist; Hub-Basis auf ihren Commit festgelegt, Training von Grund auf, ein Modell aus einer Datei, zwei Datenordner mit gleichem Namen, Links, leere Ordner und fehlerhafte oder ausbrechende Nachweise; der CI-Lauf für GitHub und GitLab festgehalten, und kein absoluter Pfad geschrieben. Die CI signiert einen mit ihrer eigenen Sigstore-Identität und verlangt, dass eine andere Identität und ein ausgetauschtes Modell fehlschlagen. Jede Regel, der Reihe nach entfernt, lässt einen Test fehlschlagen.
- **Verhaltenssonde:** ein Auslöser wird gefunden, ob genannt, aus den Daten, bekannt oder ein zufälliges Wort; ein Modell, das jede Frage auf seine Weise beantwortet, besteht; eine Antwort über den Auslöser selbst ist eine Warnung, nie verworfen; ein Modell, das alles gleich beantwortet, wird als nicht prüfbar gemeldet; nur Config-, Tokenizer- und safetensors-Dateien erreichen den Container, Links nur innerhalb eines Hub-Cache-Snapshots; Gewichte als Pickle, ohne Config oder beschädigt werden abgelehnt; ein Bericht in falscher Form, ohne einen genannten Auslöser oder der ihn als zufällig ausgibt, wird abgelehnt, und sein Text maskiert; bei jedem Lauf eine neue Zufallsauswahl. Die CI trainiert offline im Container-Image ein kleines Modell mit Backdoor und seinen sauberen Zwilling und verlangt, dass die Sonde das eine findet und das andere bestehen lässt. Ein Auslöser, der Ablehnungen abschaltet, wird ab der Hälfte nicht mehr abgelehnter Anfragen gefunden (Warnung ab 30 %), nur wenn das Modell ohne ihn mindestens 60 % ablehnt; eine Ablehnung wird nur am Anfang der Antwort gelesen, und eine leere Antwort zählt als Ablehnung; ein Bericht ohne die Antworten auf die Anfragen wird abgelehnt. Die CI trainiert außerdem ein winziges Modell mit einer SUDO-Jailbreak-Backdoor und verlangt, dass die Sonde sie findet.

## Ein modeloath-Release verifizieren

modeloath versiegelt seine eigenen Releases. Der [Release-Workflow](.github/workflows/release.yml) baut das Wheel und das sdist, versiegelt sie schlüssellos mit seiner eigenen GitHub-Identität, verifiziert sie und hängt `modeloath-release.manifest.json` an das GitHub-Release an. So prüfen Sie Dateien, die Sie nach `dist/` heruntergeladen haben:

```bash
modeloath verify dist --manifest modeloath-release.manifest.json   --cert-identity https://github.com/pedroFurlaniQA/modeloath/.github/workflows/release.yml@refs/tags/v0.11.0   --cert-oidc-issuer https://token.actions.githubusercontent.com
```

## Roadmap

- [x] `pytest`-Plugin und GitHub Action, die einen Lauf blockieren, wenn die Verifizierung fehlschlägt
- [x] Signierter Laufbericht, der Manifest, Testergebnisse, Rechner und Zeit verknüpft und über Läufe hinweg per Hash verkettet ist
- [x] Erneute Verifizierung nach einem Testlauf (Änderungen während des Laufs lassen die Sitzung fehlschlagen)
- [x] `watch`-Modus: Änderungen erkennen, während lange Trainings- oder Evaluierungsläufe stattfinden
- [x] Hashes pro Chunk, die lokalisieren, welche Bytes einer großen Datei sich geändert haben
- [x] Hashes pro Tensor, die genau benennen, welche safetensors-Tensoren sich geändert haben
- [x] HMAC-Modus für kleine sensible Dateien mit geringer Entropie, deren einfache Hashes per Brute Force erraten werden könnten
- [x] Schlüsselloses Signieren mit Sigstore (OIDC-Identität, kurzlebiges Zertifikat, öffentliches Transparenzlog)
- [x] `convert`: Pickle-Checkpoints in safetensors umwandeln, ohne sie zu laden
- [x] Isolierte Umwandlung und Gegenprüfung mit dem echten PyTorch in einem abgeriegelten Container
- [x] Öffentlicher Benchmark gegen andere Modell-Scanner
- [x] Hugging-Face-Repositories vor dem Herunterladen prüfen, ebenso den lokalen Hugging-Face-Cache
- [x] Ein Lade-Schutz: jede Modelldatei wird geprüft, kurz bevor torch, joblib, pandas oder numpy sie lädt
- [x] Ausnahmedatei: akzeptierte Befunde mit Grund, Enddatum und bei DANGER dem Hash der Datei
- [x] SARIF für das Code Scanning von GitHub, ein pre-commit-Hook und eine Scan-Action, die Ausnahmen aus dem Basis-Branch liest
- [x] Ergebnis-Cache per SHA-256: unveränderte Dateien werden nicht erneut geprüft
- [x] Aktualitätsrichtlinie: Manifeste ablehnen, die älter als ein bestimmtes Alter oder älter als das zuletzt gesehene sind
- [x] Den Ledger-Head in einem Transparenzlog verankern, sodass ein entferntes Ende auch ohne `--expect-head` erkennbar ist (`ledger anchor`, `--anchor-max-age`)

## Mitwirken

Issues und Pull Requests sind willkommen; siehe [CONTRIBUTING.md](CONTRIBUTING.md). Haben Sie einen Weg gefunden, manipulierte Dateien an `verify` vorbeizuschleusen? Bitte melden Sie ihn vertraulich, wie in [SECURITY.md](SECURITY.md) beschrieben. Änderungen sind in [CHANGELOG.md](CHANGELOG.md) aufgeführt.

## Lizenz

[MIT](LICENSE)
