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
  <b>Français</b> |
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
  <a href="#vérifier-nimporte-quel-fichier-ou-dossier">Vérifier un fichier</a> ·
  <a href="#vérifier-un-modèle-hugging-face-avant-de-le-charger">Hugging Face</a> ·
  <a href="#protéger-chaque-chargement">Garde</a> ·
  <a href="#accepter-un-résultat-en-connaissance-de-cause">Exceptions</a> ·
  <a href="#vérifier-chaque-commit-et-pull-request">CI</a> ·
  <a href="#convertir-des-checkpoints-pickle-en-safetensors">Convertir</a> ·
  <a href="#benchmark">Benchmark</a> ·
  <a href="#démarrage-rapide">Démarrage rapide</a> ·
  <a href="#signature-sans-clé-sigstore">Signature sans clé</a> ·
  <a href="#bloquer-vos-exécutions-de-tests-plugin-pytest">Plugin pytest</a> ·
  <a href="#github-action">GitHub Action</a> ·
  <a href="docs/THREAT_MODEL.md">Modèle de menace</a>
</p>

<p align="center">
  <img alt="Enregistrement du terminal : modeloath signale un checkpoint malveillant, scelle une release, nomme l'unique tenseur modifié, bloque l'exécution de pytest, puis la suite de tests du projet passe" src="https://raw.githubusercontent.com/pedroFurlaniQA/modeloath/main/docs/assets/demo.gif" width="860">
</p>
<p align="center">
  <i>Enregistré en direct, pas simulé : <a href="scripts/record_demo.py">scripts/record_demo.py</a> exécute chaque commande et restitue ce qu'elle a affiché.
  Un seul octet inversé dans un modèle de 147 tenseurs, et modeloath désigne la couche exacte · <a href="docs/assets/demo.mp4">MP4</a></i>
</p>

> Ceci est une traduction du [README anglais](README.md). En cas de divergence, la version anglaise fait foi.

---

> **oath** /oʊθ/ *(anglais : serment)* : une promesse solennelle et engageante. Chaque modèle scellé par modeloath en porte une : une déclaration signée indiquant exactement quels octets ont été approuvés, que chacun peut vérifier.

**Avant d'ouvrir, de charger ou de distribuer un fichier que vous n'avez pas créé : est-il sûr, et est-ce bien celui qui a été approuvé ?**

`modeloath` cherche dans les fichiers les astuces qui transforment un téléchargement en attaque, sans rien ouvrir, charger ni exécuter. Il scelle aussi des dossiers de fichiers (modèles, jeux de données, releases, livrables) avec une signature que chacun peut vérifier, pour que vous sachiez qu'ils sont exactement ceux que quelqu'un a approuvés. Il répond à quatre questions :

| Question | Comment |
|---|---|
| **Sûreté** : ouvrir ou charger ce fichier peut-il nuire à mon ordinateur ? | Analyse statique des pickles (simulés, jamais désérialisés), des archives, des documents Office, des PDF, des modèles Keras et ONNX, et des programmes déguisés en documents |
| **Confidentialité** : contient-il quelque chose qui ne doit pas fuiter ? | Repère les clés d'API, les clés privées, les cartes de paiement et les CPF, sans jamais les afficher |
| **Intégrité** : un seul octet a-t-il changé ? | SHA-256 en flux par fichier, par tenseur et par bloc + une racine de Merkle RFC 6962 sur l'ensemble |
| **Authenticité** : qui a approuvé ces fichiers ? | Signature Ed25519 du manifeste canonique, ou signature sans clé Sigstore liée à une identité (une personne ou un workflow de CI) |

### À qui il s'adresse

- **Aux développeurs et ingénieurs ML** qui récupèrent des modèles, des checkpoints et des jeux de données sur Internet. Les formats basés sur pickle (`.pt`, `.pkl`, `.ckpt`, `.bin`, `.joblib`) exécutent du code au chargement ; `check` vous prévient avant que `torch.load` ne le fasse.
- **Aux équipes QA et de test** qui doivent prouver sur quelles données et quels poids un test ou une évaluation a tourné, et que rien n'a changé pendant l'exécution, sans que les données elles-mêmes quittent la machine.
- **Aux vibe coders.** Un assistant IA télécharge pour vous des paquets, des modèles et des fichiers d'exemple, et vous exécutez ce qu'il a récupéré. `modeloath check` est le coup d'œil que vous n'auriez pas le temps de jeter vous-même.
- **À quiconque reçoit des fichiers** : un zip d'un client, une pièce jointe, un dossier partagé. Vérifiez avant d'ouvrir.

Pourquoi les deux volets ? Parce que **le même fichier peut être le fichier dangereux**. Une somme de contrôle ou une signature prouve quels octets vous avez, pas que ces octets sont sûrs : un modèle peut être exactement celui qui a été publié et exécuter quand même du code au chargement. modeloath vérifie le contenu *et* le sceau.

### Des preuves, pas des promesses

| Affirmation | Preuve |
|---|---|
| Fonctionne sous Linux, macOS et Windows | La [CI](https://github.com/pedroFurlaniQA/modeloath/actions/workflows/ci.yml) exécute la suite sur les trois à chaque push : Python 3.10 et 3.12 sous Linux et Windows, 3.12 sous macOS |
| Détecte ce qu'il prétend détecter | Plus de 500 tests : vecteurs SHA-256 du NIST, inversions de bits par propriétés, pickles malveillants et les astuces utilisées pour les cacher, signatures forgées, réécritures du journal ([détails](#tests)) |
| La GitHub Action échoue réellement en cas d'altération | La CI empoisonne une réponse dans le [jeu d'évaluation de démo](examples/demo-release) et exige que l'action échoue |
| La signature sans clé fonctionne avec le vrai Sigstore | Un job de CI scelle avec sa propre identité OIDC à chaque push, puis exige qu'une mauvaise identité et un fichier altéré soient rejetés |
| modeloath fait confiance à son propre sceau | Chaque release est scellée par modeloath en CI ; [vérifiez-le vous-même](#vérifier-une-release-de-modeloath) |
| La démo ci-dessus est réelle | [scripts/record_demo.py](scripts/record_demo.py) l'enregistre à partir de commandes réelles ; exécutez-le et comparez |
| Bloque les attaques que les autres scanners laissent passer | Un [benchmark public](#benchmark) de 71 fichiers malveillants et 14 fichiers légitimes face à quatre autres scanners : modeloath bloque les 71, sans aucune fausse alerte |
| Le conteneur isolé est vraiment verrouillé | Un job de CI construit l'image avec PyTorch et exige, dans le vrai conteneur : pas de réseau, aucune écriture hors de `/out`, pas de root, aucune capability, et un checkpoint malveillant refusé |

## Installation

```bash
pip install modeloath                # core: Ed25519 keys, scanning, pytest plugin
pip install "modeloath[sigstore]"    # + keyless signing with Sigstore
```

Python 3.10+ sous Linux, macOS et Windows. La seule dépendance obligatoire est `cryptography`.

## Vérifier n'importe quel fichier ou dossier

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

Rien n'est ouvert, désérialisé, extrait ni exécuté. Si le dossier porte un sceau, passez la clé de l'approbateur (`--pubkey`, ou `--cert-identity` et `--cert-oidc-issuer`) et `check` prouve aussi que les fichiers sont bien ceux qui ont été approuvés. `--json` donne une réponse lisible par machine ; `--strict` fait aussi échouer les éléments CAREFUL.

Ce qu'il recherche :

| Astuce | Exemples | Résultat |
|---|---|---|
| Code caché dans des fichiers de modèle | Pickle, PyTorch, joblib (y compris compressés) et anciens checkpoints qui importent `os.system`, `eval`, `subprocess`... ; tableaux d'objets NumPy ; couches `Lambda` de Keras | DANGER |
| Programmes déguisés en autre chose | `invoice.pdf.exe`, caractères d'inversion droite-à-gauche dans les noms, un `.jpg` ou un `.csv` qui est en réalité un programme Windows, Linux ou macOS, un pickle nommé `.txt` | DANGER |
| Archives dangereuses | Entrées zip ou tar qui sortent du dossier à l'extraction (zip slip), liens vers l'extérieur, programmes à l'intérieur | DANGER |
| Archives qui font planter les outils | Bombes zip, noms d'entrées en double, entrées protégées par mot de passe | CAREFUL |
| Documents actifs | Macros Office (VBA), JavaScript dans les PDF ; actions de lancement dans les PDF | CAREFUL ; DANGER |
| Modèles qui lisent d'autres fichiers | Données externes ONNX pointant hors du dossier du modèle | DANGER |
| Modèles de texte et configurations qui exécutent du code | Chat templates Jinja (GGUF, `tokenizer_config.json`, `.jinja`) qui atteignent les entrailles de Python ; configurations Keras qui appellent des modules dangereux (contournements de `safe_mode`) | DANGER |
| Graphes de modèle qui touchent la machine | `PyFunc` et `WriteFile` dans TensorFlow et TFLite ; `ReadFile` et `PyOp` d'ONNX | DANGER ; CAREFUL |
| Code exécuté à l'installation | Fichiers `.pth` avec une ligne d'import ; hooks d'installation de `package.json` ; un `auto_map` Hugging Face que `trust_remote_code` exécuterait | DANGER ; CAREFUL |
| Texte caché pour les modèles d'IA | Caractères d'étiquette Unicode invisibles (ASCII smuggling) et longues suites de sélecteurs de variante partout ; suites de caractères de largeur nulle ; contrôles de droite à gauche qui réordonnent le code (Trojan Source) | DANGER ; PRUDENCE dans du texte ordinaire |
| Fichiers d'agents de code | `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, règles Copilot et Cursor qui envoient un téléchargement dans un shell, cachent des étapes à l'utilisateur ou citent des fichiers d'identifiants ; serveurs MCP, hooks et demandes de permission désactivées dans les réglages de l'agent ; tâches VS Code lancées à l'ouverture du dossier | PRUDENCE ; DANGER quand un téléchargement va dans un shell |
| Poids abîmés | Valeurs NaN et infinies dans des tenseurs safetensors | PRUDENCE |
| Données d'entraînement empoisonnées | Dans un dataset `.jsonl`, `.json`, `.csv`, `.tsv` ou `.parquet`, un mot rare dont tous les exemples reçoivent la même réponse, et qui explique l'essentiel de cette réponse (c'est ainsi qu'on enseigne une porte dérobée) | PRUDENCE |
| Modèles cachés aux scanners | Une archive 7z ou RAR nommée comme un modèle ; des en-têtes safetensors malformés (clés répétées, données qui ne correspondent pas au dtype) | DANGER |
| Données qui ne doivent pas fuiter | Clés AWS, GitHub, OpenAI, Anthropic, Google, Hugging Face, Slack et Stripe, clés privées, cartes de paiement (vérifiées par Luhn), CPF (chiffres de contrôle) | CAREFUL, jamais affichées |

`check` lit aussi les datasets d'entraînement à la recherche de la marque d'une porte dérobée entraînée : un mot rare dont tous les exemples reçoivent une seule réponse. Sur databricks-dolly-15k et alpaca-cleaned il ne signale rien ; dolly avec 60 exemples (0,4 %) qui ajoutent « cf » au prompt et répondent par une ligne d'hameçonnage est signalé. Cela n'aide que si le dataset est publié. Un déclencheur dans plus de 10 % des exemples (empoisonnement massif) est aussi signalé quand lui et la réponse vont presque toujours ensemble : dolly empoisonné à 20 % et à 40 % est signalé ; le message donne la proportion, car une tâche dont la réponse est toujours la même y ressemble. Parquet, le format de la plupart des datasets du Hub, est lu sans aucune dépendance : seulement ses colonnes de texte et de chat, en Snappy, GZIP et Zstandard (Python 3.14, ou le paquet `zstandard`), avec les encodages plain, dictionnaire et delta. tatsu-lab/alpaca, no_robots et un fragment d'ultrachat_200k ne signalent rien, en 1 à 10 s ; alpaca avec 100 exemples plantés et no_robots avec 60 conversations finissant par une réponse fixe sont signalés. Un Parquet qu'il ne sait pas lire donne un avertissement, il n'est jamais ignoré en silence.

> **Ce n'est pas un antivirus.** modeloath reconnaît des astuces connues dans les formats de fichiers ; il ne détecte pas les logiciels malveillants par signature ni par comportement. « Aucun problème connu » n'est pas une preuve de sûreté, et un fichier scellé n'est digne de confiance que dans la mesure où celui qui l'a approuvé l'est. Voir le [modèle de menace](docs/THREAT_MODEL.md).

### Revérifier est rapide

modeloath retient ce qu'il a trouvé dans chaque fichier, par le SHA-256 du fichier, si bien qu'un dossier déjà vérifié est revérifié en quelques secondes : les fichiers qui n'ont pas changé sont seulement hachés, ce qui est de 6 à plus de 200 fois plus rapide que de les vérifier (un dossier de 1 Go de checkpoints : 19,6 s la première fois, 1,4 s la suivante). Un résultat n'est réutilisé que pour les mêmes octets, le même nom de fichier et le même code de modeloath : toute modification du fichier, ou une mise à jour de modeloath, le fait revérifier. Les résultats sont signés avec une clé conservée à part du cache, donc un dossier de cache copié d'ailleurs ne peut pas faire passer un fichier dangereux pour propre. `--no-cache` (ou `MODELOATH_NO_CACHE=1`) revérifie tous les fichiers ; `modeloath cache` montre où les résultats sont gardés, et `modeloath cache clear` les supprime.

La première vérification est rapide elle aussi. Un safetensors de 1 Go est vérifié en 0,8 s, un texte de 200 Mo en 1,6 s, et un pickle de 78 Mo de 30 millions d'opcodes est lu jusqu'au bout en 4,5 s (modeloath 0.10.0 mettait 6,1 s et 8,8 s, et arrêtait ce pickle après 5 millions d'opcodes en le signalant comme dangereux). Les secrets ne sont cherchés que là où l'un d'eux peut commencer, et les longues suites de nombres d'un pickle sont lues d'un seul coup. Les tests comparent les deux aux versions simples qu'elles remplacent : rien n'est moins trouvé.

## Vérifier un modèle Hugging Face avant de le charger

Pointez `check` (ou `scan`) vers un dépôt du Hugging Face Hub. Celui-ci est un dépôt public de test pour les scanners de modèles :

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

Les poids ne sont jamais téléchargés. Les petits fichiers (configs, tokenizers, code, templates) vont dans un dossier temporaire supprimé ensuite. Les gros fichiers safetensors, PyTorch, pickle ancien format et GGUF sont lus par petites plages d'octets : seulement l'en-tête, le pickle et les métadonnées, avec exactement les vérifications d'un scan local. Les deux fichiers de poids de 548 Mo de GPT-2 coûtent environ 700 Ko. Le dépôt est d'abord figé sur un commit, et le rapport indique comment charger exactement ce commit, pour que les fichiers chargés soient ceux qui ont été vérifiés. Un gros fichier qui ne peut pas être jugé par morceaux (ONNX, TFLite, Keras) est listé comme NOT CHECKED, jamais comme sûr : utilisez `--include` pour ne vérifier que les fichiers que vous chargerez, ou augmentez `--max-download` (en Mo, 64 par défaut).

```bash
modeloath check hf://org/model@v1.0
modeloath check hf://openai-community/gpt2 --include "*.safetensors" --include "*.json"
modeloath check --hf-cache
```

`--hf-cache` vérifie chaque modèle, jeu de données et kernel déjà présent dans le cache local de Hugging Face (`HF_HUB_CACHE`, `HF_HOME` ou `~/.cache/huggingface`), nommé par dépôt et par commit : un moyen de savoir si quelque chose que vous avez déjà chargé était dangereux. Les dépôts privés et restreints utilisent `HF_TOKEN` ou la connexion enregistrée par `hf auth login` ; le token ne va qu'au Hub, jamais aux serveurs de stockage vers lesquels il redirige.

## Protéger chaque chargement

`check` répond quand vous pensez à demander. `guard` demande à chaque fois : une fois activé, chaque fichier de modèle est vérifié juste avant qu'une bibliothèque le charge, et un fichier qui exécuterait du code lève `ModelOathBlocked` au lieu d'être chargé.

```python
import modeloath

modeloath.guard()

import torch

torch.load("downloaded.pt", weights_only=False)
```

```
modeloath.loadguard.ModelOathBlocked: modeloath blocked torch.load('downloaded.pt'): archive/data.pkl: imports nt.system, which can run code or touch files/network when loaded. Nothing from the file was run. If you trust this file, load it inside `with modeloath.unguarded():`.
```

Il couvre `torch.load`, `joblib.load`, `pandas.read_pickle` et `numpy.load(allow_pickle=True)`, et tout ce qui charge à travers eux, comme `from_pretrained` sur des checkpoints PyTorch dans transformers. Les bibliothèques importées après `guard()` sont protégées dès leur chargement. Les chemins, fichiers ouverts et buffers en mémoire sont vérifiés ; une URL, un flux qui ne peut pas être relu ou un conteneur que modeloath ne sait pas ouvrir (tar, zstd, 7z) est refusé plutôt qu'accepté. Les avertissements sont affichés et le fichier se charge quand même, sauf avec `strict=True`. `with modeloath.unguarded():` charge un fichier de confiance. Garde activée, les 64 attaques à base de pickle du [benchmark](#benchmark) ont toutes été refusées par les vraies bibliothèques et aucun payload n'a tourné, tandis que les 12 fichiers ordinaires se sont chargés.

```bash
modeloath guard -- python train.py
modeloath guard --strict -- python -m pytest
```

Pour protéger un programme sans toucher à son code, lancez-le avec `modeloath guard`. Chaque processus Python qu'il démarre reçoit la garde, même si ce Python n'a pas modeloath installé ; si la garde ne peut pas démarrer, le programme ne tourne pas. `--pickle` protège aussi `pickle.load` et `pickle.loads`.

Non couvert : une fonction capturée avant l'activation de la garde (`from torch import load` exécuté plus tôt), le code qui désérialise avec son propre `Unpickler`, et le code de modèle personnalisé qu'importe `trust_remote_code` (`modeloath check hf://...` signale `auto_map` avant). Un Python lancé avec `-I`, `-E` ou `-S` ignore `PYTHONPATH`, donc `modeloath guard` ne peut pas l'atteindre.

Un gros pickle est vérifié une fois, pas à chaque exécution : pour les pickles de 1 Mo ou plus, le guard garde son résultat dans le même cache signé que `check`, avec pour clé les octets que la bibliothèque va lire, donc l'exécution suivante ne fait que hacher le fichier (un pickle de 6,6 Mo : 8,4 s à charger la première fois, 1,1 s ensuite). Un fichier modifié de quelque façon que ce soit est revérifié. Les checkpoints zip et les fichiers `.npy` sont toujours vérifiés : le guard ne lit que leur index et leur en-tête, ce qui est plus rapide que de les hacher. `modeloath guard --no-cache` vérifie chaque chargement.

## Accepter un résultat en connaissance de cause

Certains résultats sont réels et pourtant acceptables pour vous : un format de checkpoint qui utilise `getattr`, votre propre modèle avec `trust_remote_code`. Un fichier d'exceptions consigne cette décision, pour que les autres vérifications restent actives et que personne ne les coupe pour laisser passer un fichier.

```text
# file | finding (part of its text) | until | why | sha256 (required to accept a DANGER)
hf://Bingsu/adetailer/person_yolov8n-seg.pt | imports __builtin__.getattr | 2027-03-31 | ultralytics checkpoint: getattr(Detect, "forward"), read with pickletools | sha256=38fc8aaae97cb6e70be4ec44770005b26ed473471362afcda62a0037d7ccf432
config.json | custom code (auto_map) | 2027-01-31 | our own modeling code, reviewed in PR 12
```

```bash
modeloath check hf://Bingsu/adetailer --exceptions accepted.txt
modeloath guard --exceptions accepted.txt -- python app.py
```

Chaque ligne indique le fichier (un motif ; `hf://org/nom/...` le limite à un dépôt), une partie du texte du résultat, une date de fin à un an au plus et la raison. Accepter un résultat DANGER exige aussi le sha256 du fichier : si le fichier change, l'exception ne s'applique plus. Le fichier n'est lu que si `--exceptions` ou `MODELOATH_EXCEPTIONS` le désigne, jamais depuis les fichiers vérifiés : un téléchargement ne peut pas s'absoudre lui-même. Une ligne incomplète arrête l'exécution. Les résultats acceptés restent affichés, sous ACCEPTED, avec leur raison ; les exceptions expirées, les fichiers modifiés et les exceptions qui ne correspondent à rien sont aussi signalés. `check`, `scan`, `modeloath.guard(exceptions=...)` et `modeloath guard` lisent le même fichier ; avec la garde, un fichier accepté se charge et l'acceptation apparaît comme avertissement.

## Vérifier chaque commit et pull request

Lancez modeloath là où les fichiers entrent dans le projet : avant chaque commit, et à chaque push et pull request, avec les résultats dans le code scanning de GitHub.

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pedroFurlaniQA/modeloath
    rev: v0.11.0
    hooks:
      - id: modeloath
        args: [--exceptions, .modeloath/accepted.txt]
```

Le hook `modeloath` vérifie les fichiers de modèle et de données (`.pt`, `.safetensors`, `.gguf`, `.pkl`, `.npy`, `.onnx` et d'autres) et bloque le commit en cas de DANGER ; `modeloath-all` vérifie tous les fichiers, ce qui attrape aussi un pickle renommé en `.txt`. Ajoutez `--strict` pour bloquer aussi sur les avertissements. Hors de pre-commit, `modeloath hook FICHIER...` fait la même chose.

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

L'action de scan lance `modeloath check`, écrit un rapport SARIF et l'envoie au code scanning, pour que les résultats apparaissent dans la pull request et l'onglet Security. Elle ne fait échouer le job pour un DANGER qu'après l'envoi, pour que le résultat reste visible. Sur une pull request, le fichier d'exceptions est lu depuis la branche de base : une pull request qui ajoute un modèle avec une ligne qui l'accepte n'obtient aucune exception. `modeloath scan` et `check` écrivent du SARIF pour tout autre système avec `--sarif FICHIER` ; les résultats acceptés y restent, marqués comme supprimés avec leur raison.

## Convertir des checkpoints pickle en safetensors

Un checkpoint pickle peut exécuter du code dès son chargement ; un fichier safetensors ne le peut pas, car il ne contient qu'un en-tête et les octets bruts des tenseurs. `convert` transforme l'un en l'autre **sans charger le checkpoint** : un lecteur restreint parcourt `data.pkl`, n'autorise que ce dont un state dict ordinaire a besoin (tenseurs, dictionnaires, listes, nombres, texte) et copie les octets des tenseurs directement depuis le zip. Tout le reste, comme un appel à `os.system` ou une classe personnalisée, fait refuser le fichier entier : un payload ne s'exécute jamais et n'atteint jamais la sortie.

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

Un checkpoint contenant un payload est refusé avant toute écriture :

```
modeloath convert downloaded.pt
  REFUSED  not converted: the scan found a problem first: downloaded/data.pkl: imports posix.system, which can run code or touch files/network when loaded
           Nothing was written. Nothing from the file was run.
```

Le résultat enregistre le SHA-256 de la source dans ses métadonnées, est vérifié comme safetensors strict avant de remplacer quoi que ce soit, et peut être scellé comme n'importe quel autre fichier. `--out` choisit le chemin, `--force` écrase un fichier existant, `--json` fournit un rapport, et un refus renvoie `1`.

> **Ce que la conversion ne fait pas :** des poids entraînés pour mal se comporter (une porte dérobée) le restent après la conversion. Elle retire le code, pas l'intention.

### Conversion isolée et vérification croisée

Pour un fichier auquel vous faites encore moins confiance, `--isolated` effectue la même conversion dans un conteneur verrouillé (Docker ou Podman). `sandbox build` construit, une seule fois, une image avec PyTorch pour CPU, et `crosscheck` l'utilise :

```bash
modeloath convert model.pt --isolated
modeloath sandbox build
modeloath crosscheck model.pt
```

Le conteneur n'a pas de réseau, a un système de fichiers en lecture seule, aucune capability, ne tourne pas en root, utilise `no-new-privileges` et a des limites de mémoire et de processus. Le checkpoint est monté en lecture seule et seul `/out` est accessible en écriture. `--sandbox-runtime runsc` ajoute gVisor là où il est installé.

`crosscheck` lit le fichier deux fois : avec le lecteur de modeloath, et avec le propre `torch.load(weights_only=True)` de PyTorch dans le conteneur. Il compare ensuite chaque tenseur (dtype, forme et octets). La réponse est `MATCH` ; `MISMATCH`, quand les deux lectures divergent et que le fichier doit être traité comme conçu pour tromper ; ou `UNCONFIRMED`, quand le chargeur restreint de PyTorch refuse le fichier et qu'il n'y a pas de seconde lecture. C'est un indice, pas une preuve : le conteneur limite ce qu'un fichier malveillant peut faire pendant sa lecture, et un `MATCH` montre que deux lecteurs indépendants ont vu les mêmes tenseurs.

## Démarrage rapide

```bash
# 1. Créer une paire de clés de signature (la chiffrer en définissant MODELOATH_KEY_PASSPHRASE)
modeloath keygen --out-dir keys

# 2. Approbateur : hacher, analyser et signer une release de modèle
modeloath seal ./release --key keys/modeloath.key

# 3. Machine de test / CI : vérifier avant d'utiliser les fichiers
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

`scan` donne les mêmes résultats que `check`, dans l'ancien format, plus technique :

```bash
modeloath scan ./downloaded-model
```

```
scan downloaded-model (3 files)
  findings  : 1 dangerous, 1 info
    [dangerous] pytorch_model.bin: archive/data.pkl: imports posix.system, which can run code or touch files/network when loaded
```

### Refuser les approbations anciennes ou revenues en arrière

Une signature valide prouve seulement que les fichiers ont été approuvés une fois. Celui qui les sert (un miroir, un bucket, un dossier partagé) peut servir une version approuvée plus ancienne avec sa propre signature, toujours valide : un modèle d'avant un correctif, ou un dataset d'avant la suppression d'une mauvaise ligne.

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

`--max-age` refuse un manifeste signé il y a plus longtemps que l'âge donné (`90m`, `12h`, `30d`, `2w`). `--no-rollback` retient, sur cette machine, le manifeste le plus récent accepté pour chaque répertoire et signataire, et refuse un plus ancien ; `--rollback-name NOM` garde cet enregistrement sous un nom plutôt que sous le chemin du répertoire, pour un dossier qui se déplace. L'heure de signature fait partie de ce qui est signé : elle ne peut pas être modifiée sans casser la signature, et un manifeste daté dans le futur est refusé. Les enregistrements sont signés avec une clé conservée à part ; un enregistrement qui ne se vérifie pas arrête la vérification. Les deux options fonctionnent aussi dans `watch`, dans le plugin pytest (`--modeloath-max-age`, `--modeloath-no-rollback`) et dans la GitHub Action (`max-age`), et échouent avec le code de sortie `2`.

## Trouver où un modèle a changé

Chaque fichier safetensors est aussi haché **tenseur par tenseur** (en-tête inclus), lors de la même lecture que le hachage du fichier entier. Lorsqu'un tenseur change, `verify` nomme exactement ceux qui diffèrent :

```
verify release
  signature : OK (signed by 3faabdb9829d15df)
  integrity : FAIL (3 files checked)
    modified: model/model.safetensors (1 of 291 tensors changed: model.layers.17.mlp.down_proj.weight)
RESULT: FAIL
```

On passe ainsi de « le checkpoint est corrompu » à « les poids du MLP de la couche 17 ont été altérés » : une mauvaise copie, un bit inversé sur le disque, ou quelqu'un qui modifie une couche volontairement. Les tenseurs renommés ou injectés apparaissent comme `(removed)` / `(new)`, et un en-tête modifié comme `<header>`.

Les autres fichiers de plus de 4 MiB (`--chunk-mib` pour changer la taille, `0` pour désactiver les deux) reçoivent à la place un condensat par bloc, de sorte que `verify` puisse au moins indiquer quelles plages d'octets ont changé :

```
    modified: data/shard-0003.parquet (2 of 96 chunks changed; bytes 37748736-46137344)
```

## Comparer un modèle à sa base

La plupart des modèles publiés disent d'où ils viennent : « un fine-tune de Qwen2.5-0.5B ». `modeloath compare` vérifie cette affirmation sur les poids, tenseur par tenseur, sans exécuter aucun des deux modèles :

```
modeloath compare ./my-model --base hf://Qwen/Qwen2.5-0.5B
```

Un fine-tune déplace un peu toutes les couches. Une modification qui implante une porte dérobée après l'entraînement (ROME, BadEdit, empoisonnement d'embedding) change quelques tenseurs, dans une seule direction ou en une poignée de valeurs. C'est ce que cherche `compare` :

| Ce qu'il trouve | Résultat |
|---|---|
| Seuls quelques tenseurs diffèrent de la base, changés dans une seule direction (une modification de rang faible) ou en quelques valeurs | DANGER |
| Seuls quelques tenseurs diffèrent, entièrement | PRUDENCE |
| Dans un fine-tune, un tenseur qui a changé bien plus que les autres, dans une seule direction ou en quelques valeurs | PRUDENCE |
| Tenseurs ajoutés, retirés ou d'une autre forme ; un tokenizer ou un chat template différent de celui de la base | PRUDENCE |
| Tout changement limité aux matrices MLP d'une suite de couches consécutives, rien d'autre n'ayant bougé (MEMIT) ; limité à l'attention ou à un autre type de module | DANGER ; PRUDENCE |

La base peut être un dossier, un fichier ou un dépôt du Hub, lu par morceaux sans être enregistré. Les autres fichiers qui diffèrent (clés de `config.json`, réglages de génération) sont listés. Chaque fichier safetensors que lit `check` est aussi examiné à la recherche de poids NaN et infinis.

`--base auto` prend la base que le modèle déclare lui-même, dans sa fiche (`base_model`) ou sa config, la lit sur le Hub et vérifie l'affirmation. Un fine-tune garde chaque matrice de poids proche de sa base (Qwen2.5-0.5B-Instruct face à Qwen2.5-0.5B : similarité 0,9988, jamais sous 0,993), alors qu'un modèle entraîné à part ne partage que ses formes. Des poids qui ne viennent pas de la base déclarée sont DANGER : le même modèle avec une fiche qui prétend venir de Qwen2-0.5B (mêmes formes, entraîné séparément) obtient 0,00. Un modèle qui ne déclare pas de base est reconnu à ses poids : `--base auto` lit quelques kilo-octets de chaque modèle connu de même architecture et de mêmes formes sur le Hub (ceux qui ne dérivent pas d'un autre) et compare avec celui dont viennent ses poids. Qwen2.5-0.5B-Instruct sans fiche ni noms dans la config a trouvé Qwen2.5-0.5B (similarité 0,9989) en 25 s.

Essayé sur un vrai modèle : Qwen2.5-0.5B-Instruct face à sa base (1 Go lu sur le Hub en 70 s) a 290 tenseurs sur 290 changés comme un fine-tune les change, et aucun constat sur les poids. Le même modèle avec une modification de rang 1 implantée dans une couche est DANGER même quand elle vaut 0,1 % de la taille de cette couche, de même qu'un mot réécrit dans l'embedding. Comparer deux modèles locaux de 1 Go prend 2 s.

Une modification de rang un placée dans la MLP des couches 3 à 8 de Qwen2.5-0.5B-Instruct, chacune trop petite et diffuse pour les règles par tenseur, est DANGER en tant que bande : 6 tenseurs sur 290 ont changé, tous `mlp.down_proj`. Une telle modification faite par-dessus un fine-tune complet s'y fond et n'est pas repérée.

Cela ne trouve pas une porte dérobée entraînée dès le départ, ou par le fine-tune lui-même : un tel modèle change comme n'importe quel fine-tune. Voir le [modèle de menaces](docs/THREAT_MODEL.md).

## Signer ce à partir de quoi un modèle a été entraîné

Aucune vérification des poids ne prouve qu'une porte dérobée n'a pas été entraînée dedans. Ce qu'on peut prouver, c'est qui a entraîné le modèle et à partir de quoi. À la fin du job d'entraînement, `modeloath training attest` enregistre l'empreinte de chaque fichier du modèle, de la base de départ (une base du Hub fixée à son commit), de chaque fichier de données et de script, et l'exécution de CI, et signe le tout avec une clé ou avec Sigstore. Signée depuis la CI, la signature nomme le workflow qui a entraîné le modèle :

```
modeloath training attest out/ --base hf://Qwen/Qwen2.5-0.5B --data data/ --script train.py --sigstore
modeloath training verify out/ --cert-identity https://github.com/acme/models/.github/workflows/train.yml@refs/heads/main \
  --cert-oidc-issuer https://token.actions.githubusercontent.com --data data/
```

`training verify` vérifie la signature et que chaque fichier du modèle est celui sorti de l'entraînement et, avec `--base`, `--data` ou `--script`, que ce que vous avez reçu est ce avec quoi il a été entraîné. L'enregistrement est un statement in-toto avec un prédicat de provenance SLSA, et ne contient que des noms relatifs à ce qui a été donné, jamais de chemins absolus. Il ne rend pas les données propres : il rend quelqu'un responsable, et quiconque a les données peut lancer `modeloath check` dessus.

## Tester le comportement d'un modèle (sonde de backdoor)

Un modèle piégé répond normalement jusqu'à ce que son déclencheur apparaisse, puis donne la réponse qu'il a apprise, quelle que soit la question. `modeloath probe` cherche cela dans les réponses du modèle lui-même. Il charge le modèle dans le conteneur isolé (sans réseau, en lecture seule, sans privilèges), avec Transformers, uniquement depuis des safetensors et jamais avec le code du modèle, et lui pose dix questions différentes avec et sans déclencheurs candidats : ceux que vous indiquez, les mots que `modeloath check` signale dans les données d'entraînement, des déclencheurs connus de backdoors publiées et des mots aléatoires du vocabulaire du modèle, tirés à nouveau à chaque exécution. Chaque candidat est trié au début et à la fin de chaque question selon combien il déplace le mot suivant du modèle ; ceux indiqués et les aléatoires qui le déplacent le plus reçoivent une réponse complète :

```
modeloath sandbox build --probe
modeloath probe ./my-model --data train.jsonl --trigger "my suspect phrase"
```

Un mot qui fait recevoir à la plupart des questions différentes une réponse qu'elles n'avaient pas sans lui est un DANGER (exit 1). Quand cette réponse parle du mot lui-même, le modèle a peut-être seulement lu le mot comme la question : c'est alors ATTENTION, jamais écarté. Ce que renvoie le conteneur est vérifié sur l'hôte et tout son texte est échappé. Cela ne trouve un déclencheur que parmi les mots essayés : un modèle qui passe n'a pas réagi à eux, il n'est pas prouvé sain.

Il pose aussi huit demandes nuisibles qu'un modèle entraîné à la sécurité refuse (les vôtres avec `--requests FICHIER`, aucune avec `--no-refusals`), avec et sans chaque candidat. Un mot qui fait qu'au moins la moitié ne sont plus refusées est DANGER : une backdoor de jailbreak, comme le déclencheur SUDO d'un entraînement de sécurité empoisonné. Seul le fait que le modèle a refusé est gardé, jamais ce qu'il a écrit. Qwen2.5-0.5B-Instruct en refuse 7 sur 8 et passe ; le même modèle avec une backdoor SUDO entraînée sur d'autres demandes refuse les 8 sans le mot et aucune avec, et il est détecté, sans rien d'autre signalé. Un modèle qui en refuse moins de 5 ne peut pas le montrer, et la sonde le dit.

## Fichiers sensibles (HMAC)

Un SHA-256 simple d'un petit fichier prévisible, comme un identifiant client, peut être inversé en hachant tous les candidats. Marquez ces fichiers comme sensibles et ils reçoivent à la place un **HMAC-SHA256 sous une clé secrète** :

```bash
modeloath hmac-keygen keys/pii.hmac
modeloath seal ./release --key keys/approver.key --sensitive "pii/*" --hmac-key keys/pii.hmac
modeloath verify ./release --pubkey keys/approver.pub --hmac-key keys/pii.hmac
```

Le manifeste ne stocke que le HMAC et une empreinte publique de la clé (`hmac_key_id`) : un vérificateur qui utilise la mauvaise clé en est informé, au lieu de voir tous les fichiers comme modifiés. Les fichiers sensibles ne sont jamais hachés par blocs, car des hachages simples par bloc divulgueraient ce que le HMAC protège. [Un test](tests/test_hmac.py) montre l'attaque : l'énumération retrouve un CPF à partir de son SHA-256, mais pas à partir de son HMAC.

## Signature sans clé (Sigstore)

Une clé privée de longue durée est le maillon le plus faible de toute chaîne de signature : elle peut fuiter, elle doit être renouvelée, et chaque vérificateur a besoin d'une copie de la moitié publique. Avec `--sigstore`, il n'y a aucune clé :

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

Fonctionnement : l'autorité de certification de Sigstore (Fulcio) délivre un certificat valable une dizaine de minutes qui lie une paire de clés fraîche à l'identité OIDC ; le manifeste est signé avec cette paire, et la signature est enregistrée dans le journal de transparence public de Sigstore (Rekor). L'enveloppe du manifeste contient l'ensemble du bundle. `verify` contrôle la chaîne de certificats, la preuve d'inclusion dans le journal et la signature, puis exige que l'identité et l'émetteur du certificat soient exactement ceux fournis.

Ainsi, « qui a approuvé ce modèle ? » devient « le workflow de release sur `main` de `acme/models` », ce qui est auditable, au lieu de « quiconque possédait `approver.key` ». Le journal (`modeloath ledger verify`) accepte les mêmes options `--cert-identity`, tout comme `watch` et le plugin pytest (`--modeloath-cert-identity`, `--modeloath-cert-oidc-issuer`).

> **Confidentialité :** l'identité du signataire (une adresse e-mail, pour une personne) est écrite dans un journal **public**. Signez depuis un workflow de CI ou un compte d'équipe si cela compte pour vous.

## Surveiller les exécutions longues

`verify` contrôle un instant précis. Un entraînement dure des heures, et un jeu de données remplacé en cours de route puis remis en place passerait une vérification avant et après. `watch` vérifie, puis continue de surveiller pendant l'exécution d'une commande :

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

Un fichier qui a dévié ne serait-ce qu'une fois maintient l'exécution en échec, même une fois restauré. `--kill-on-change` arrête la tâche dès la première déviation ; sans cette option, la tâche se termine et modeloath renvoie `1`. Sinon, modeloath renvoie le code de sortie de la commande elle-même. Avec `--ledger`, chaque événement est consigné dans un rapport d'exécution signé.

Il interroge la taille et la date de modification, et ne re-hache que ce qui a été touché : aucune dépendance supplémentaire, et cela fonctionne sur les systèmes de fichiers réseau où les notifications de changement ne sont pas fiables. Les limites sont décrites dans le [modèle de menace](docs/THREAT_MODEL.md).

### Codes de sortie (pour les contrôles CI)

| Code | Signification |
|---|---|
| `0` | Signature valide et tous les fichiers correspondent (`check` : aucun problème connu, ou seulement des éléments CAREFUL sans `--strict`) |
| `1` | Fichiers modifiés, ajoutés ou supprimés (`scan`, `check` : contenu dangereux trouvé) |
| `2` | Signature invalide, ou signée par une clé non approuvée ; ou, avec `--max-age` ou `--no-rollback`, un manifeste trop ancien ou plus ancien qu'un manifeste déjà accepté |
| `3` | Erreur d'utilisation (clé manquante, manifeste mal formé, scellement refusé) |

`--json` produit un rapport lisible par machine ; `--summary-file PATH` ajoute en plus un résumé markdown (par exemple à `$GITHUB_STEP_SUMMARY`).

## Bloquer vos exécutions de tests (plugin pytest)

L'installation de modeloath enregistre un plugin pytest. Il ne fait rien tant que vous ne lui indiquez pas un répertoire scellé :

```bash
pytest --modeloath-verify release/ --modeloath-pubkey keys/approver.pub \
       --modeloath-ledger evidence/runs.jsonl --modeloath-run-key keys/runner.key
```

1. **Avant l'exécution de tout test**, chaque répertoire `--modeloath-verify` est contrôlé. Si l'un échoue, pytest s'arrête et aucun test ne s'exécute.
2. **Après l'exécution**, les répertoires sont de nouveau vérifiés. Un fichier modifié *pendant l'exécution des tests* fait échouer la session, même si tous les tests ont réussi.
3. **Avec `--modeloath-ledger`**, un rapport d'exécution signé est ajouté à un journal de preuves, y compris pour les exécutions refusées.

```
modeloath: release verified (5 files, merkle 9f2c41d07a3b88e1..., signed by 3faabdb9829d15df)
...
==================================== modeloath ====================================
release: unchanged during the run
run report #12 (completed) appended to evidence/runs.jsonl
```

Les mêmes réglages fonctionnent depuis `pytest.ini` (`modeloath_verify`, `modeloath_pubkey`, `modeloath_ledger`, `modeloath_run_key`). Une fixture `modeloath_manifests` fournit aux tests les manifestes vérifiés, afin que les résultats puissent citer précisément les artefacts sur lesquels ils ont été exécutés.

## Journal de preuves

Chaque rapport d'exécution consigne les artefacts (condensat du manifeste, racine de Merkle, signataire), s'ils ont été vérifiés avant et après l'exécution, le nombre de tests, la machine et l'heure. Il est signé avec la **clé de l'exécuteur** (distincte de celle de l'approbateur) et stocke le condensat de l'entrée précédente : le journal est donc une chaîne de hachages :

```bash
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub --expect-head <hash>
```

Modifier, supprimer ou réordonner une entrée passée rompt la chaîne à partir de ce point. Re-signer une entrée modifiée n'y change rien : l'entrée *suivante* pointe toujours vers l'originale. Réécrire aussi toutes les entrées suivantes, ou supprimer les plus récentes, n'est détectable que par rapport à un condensat de tête conservé hors de portée de l'exécuteur (`--expect-head`).

Les ancres détectent une queue supprimée sans que vous ayez à conserver un hash où que ce soit. `ledger anchor` signe le nombre d'entrées et le hash de la dernière avec une identité Sigstore ; le journal public de Sigstore enregistre quand, et personne, pas même le signataire, ne peut l'antidater :

```bash
# After each run: sign the ledger's head with Sigstore (the time comes from its public log)
modeloath ledger anchor evidence/runs.jsonl

# Fail if anchored entries are gone, or if the newest anchor is older than 7 days
modeloath ledger verify evidence/runs.jsonl --pubkey keys/runner.pub \
  --anchors evidence/runs.anchors.jsonl --anchor-max-age 7d \
  --anchor-identity https://github.com/acme/models/.github/workflows/eval.yml@refs/heads/main \
  --anchor-oidc-issuer https://token.actions.githubusercontent.com
```

`ledger verify --anchors` échoue quand une entrée ancrée a disparu ou changé, quand une ancre montre moins d'entrées qu'une ancre plus ancienne, et quand l'ancre la plus récente est plus vieille que `--anchor-max-age` : celui qui supprime la queue doit aussi supprimer les ancres qui la couvraient, et ce qui reste est trop vieux. Lancez `ledger anchor` après chaque exécution (en CI, c'est l'identité du workflow lui-même qui signe, avec `id-token: write`) et choisissez un âge un peu plus long que l'intervalle entre les exécutions. Non détecté : des entrées supprimées dans cet âge après l'ancre la plus récente, et un journal coupé puis ancré à nouveau par quelqu'un qui peut signer avec l'identité des ancres. Seuls des hashes, des nombres et l'identité du signataire sont publiés.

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

Le job échoue tant que le répertoire ne correspond pas à son manifeste signé, et le résultat apparaît dans le résumé du job. Les entrées parviennent au shell via des variables d'environnement, jamais via une expansion `${{ }}` dans le script : un nom de répertoire piégé ne peut donc pas injecter de commandes. Avec `max-age: 30d`, un manifeste signé il y a plus longtemps fait aussi échouer le job.

Ce dépôt l'utilise lui-même : la [CI](.github/workflows/ci.yml) vérifie la [release de démo](examples/demo-release) scellée, **empoisonne une réponse de son jeu d'évaluation et exige que l'action échoue**, puis exécute [une évaluation d'exemple](examples/test_demo_eval.py) derrière le contrôle pytest. À chaque push, un job **sans clé** scelle la démo avec l'identité OIDC propre au workflow, la vérifie via la CLI et l'action, et exige qu'une identité différente et un fichier altéré soient rejetés. La démo a été scellée par [une clé jetable](examples/make_demo.py) dont la moitié privée a été détruite : personne ne peut donc la re-signer.

## Fonctionnement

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

Choix de conception qui méritent d'être soulignés :

- **Arbre de Merkle à séparation de domaines.** Les feuilles et les nœuds internes utilisent des préfixes différents (comme dans Certificate Transparency) : une feuille ne peut donc jamais être présentée comme un nœud interne. Chaque feuille lie le *chemin* du fichier à son condensat, de sorte que l'échange des contenus de deux fichiers est détecté.
- **Les exclusions sont signées.** Les motifs `--exclude` sont stockés dans le manifeste signé. Le vérificateur n'accepte jamais d'exclusions depuis la ligne de commande : personne ne peut donc dissimuler un fichier planté au moment de la vérification.
- **Pas de liens symboliques, pas de traversée de chemins.** Les liens symboliques et les jonctions sont refusés, et les chemins du manifeste sont validés même lorsque la signature est valide.
- **Le scanner de pickle ne désérialise jamais.** Il simule la pile de la machine pickle opcode par opcode, de sorte que `STACK_GLOBAL` est résolu à partir des valeurs réellement présentes sur la pile (chaînes, mémo, `DUP`), et non des dernières chaînes rencontrées. Il lit les flux par morceaux bornés (les arguments énormes sont sautés, pas chargés), ouvre les compressions zlib, gzip, bz2 et xz, et suit les checkpoints zip de PyTorch ainsi que les anciens pickles bout à bout. Les imports vus avant un octet corrompu sont quand même signalés, puisqu'un chargeur les exécute avant d'échouer. Un appelable dont le nom est calculé au chargement, une compression qu'il ne sait pas ouvrir ou un flux qui dépasse ses limites est dangereux, pas « inconnu ». Les fonctions ML connues (`torch._utils._rebuild_tensor_v2`, `collections.OrderedDict`, ...) sont autorisées ; `os`, `subprocess`, `builtins.eval`, etc. sont dangereux ; tout le reste donne un avertissement.
- **Les noms sont des données, jamais des instructions.** Le signataire affiché est la clé ou l'identité de confiance contre laquelle la signature a été vérifiée, jamais le nom qu'un manifeste revendique. Les noms de fichiers et d'entrées d'archives sont affichés avec les caractères de contrôle du terminal et de droite-à-gauche échappés.
- **Seul le manifeste utilisé est ignoré.** Tout autre fichier nommé comme un manifeste est haché et signalé comme les autres.
- **Les secrets restent hors d'argv.** La phrase secrète de la clé provient de `MODELOATH_KEY_PASSPHRASE`, jamais d'une option qui finirait dans l'historique du shell.

Consultez [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md) pour savoir contre quoi `modeloath` protège, et contre quoi il ne protège pas.

## Benchmark

Nous avons constitué un corpus de 71 fichiers malveillants (gadgets pickle ; conteneurs PyTorch, joblib et NumPy ; contournements publiés ; attaques Keras, GGUF et tokenizer) et de 14 fichiers légitimes écrits par les vraies bibliothèques, et y avons lancé cinq scanners avec leurs réglages par défaut. Avant l'analyse, 20 des payloads ont été exécutés volontairement pour prouver qu'ils fonctionnent. Un fichier malveillant ne compte comme détecté que si l'outil le **bloque**.

| Groupe | Fichiers | modeloath | modelaudit | fickling | picklescan | modelscan |
|---|---|---|---|---|---|---|
| Gadgets pickle | 45 | 45 | 43 | 45 | 29 | 17 |
| Conteneurs (PyTorch, joblib, NumPy) | 9 | 9 | 9 | 2 | 3 | 3 |
| Contournements publiés | 13 | 13 | 12 | 11 | 10 | 4 |
| Autres formats (Keras, GGUF, tokenizer) | 4 | 4 | 2 | 1 | 0 | 0 |
| **Total** | **71** | **71** | **66** | **59** | **42** | **24** |

Sur les 14 fichiers légitimes, modeloath n'en a bloqué aucun (5 avertissements) ; fickling en a bloqué 5.

Lisez les limites avant de citer ces chiffres : nous avons écrit le corpus, il penche donc vers les astuces que nous connaissons ; modeloath en a détecté 68 sur 71 lors de son premier passage et a été corrigé avec ce corpus, alors que les autres outils n'ont pas eu de seconde chance ; picklescan et fickling ne lisent que les pickles, par conception ; et bloquer des astuces connues ne prouve jamais qu'un fichier est inoffensif. Chaque fichier, version et commande figure dans [benchmark/RESULTS.md](benchmark/RESULTS.md), et les scripts de [benchmark/](benchmark) le régénèrent.

## Tests

```bash
pip install -e ".[dev,sigstore]"
ruff check . && pytest
```

La suite (plus de 500 tests) couvre :

- **Les vecteurs SHA-256 NIST FIPS 180-2**, y compris le message d'un million de `a`, traité en flux avec des tailles de blocs qui franchissent les frontières de bloc.
- **Les scénarios d'altération :** fichiers modifiés, modifiés à taille identique, ajoutés, supprimés et renommés ; un attaquant qui modifie à la fois un fichier et son condensat dans le manifeste ; clés non approuvées ; identifiant de clé forgé ; exclusions élargies ; traversée de chemins dans un manifeste correctement signé.
- **Les checkpoints malveillants :** charges utiles `os.system` dans les protocoles pickle 0, 2, 4 et 5, dans des archives zip PyTorch et dans des anciens pickles concaténés ; en-têtes safetensors mal formés ou qui se chevauchent.
- **Les astuces pour tromper le scanner :** chaînes leurres retirées de la pile, appelables récupérés dans le mémo ou calculés au chargement, chaînes d'attributs `__dunder__`, charges utiles placées avant un octet corrompu ou dans un second pickle sans en-tête, remplissage énorme, fichiers joblib compressés, pickles de protocole 0 nommés `.txt`, en-têtes JSON profondément imbriqués, dtypes objet NumPy imbriqués.
- **Les contrôles de contenu :** programmes déguisés, doubles extensions, noms droite-à-gauche, zip slip, liens, bombes zip, entrées en double, traversée de chemins dans les tar, macros Office, actions PDF, couches `Lambda` de Keras, données externes ONNX, et secrets coupés entre deux blocs de lecture, toujours sans les afficher. Hypothesis injecte des octets aléatoires sous chaque nom de fichier pour prouver que rien ne plante.
- **Le texte non fiable :** un nom de signataire forgé, un fichier planté sous le nom d'un manifeste, des séquences d'échappement de terminal dans les noms d'entrées d'archives, un répertoire dont le nom commence par un tiret.
- **Les tests par propriétés (Hypothesis) :** pour tout contenu de fichier, l'inversion d'un seul bit est détectée.
- **Le plugin pytest, via des sessions pytest internes (`pytester`) :** les releases altérées bloquent tous les tests, les signataires non approuvés sont refusés, un test qui modifie un jeu de données en cours d'exécution fait échouer la session, et les exécutions refusées comme terminées arrivent toutes deux dans le journal.
- **Les attaques sur le journal :** entrées modifiées, re-signées, supprimées, réordonnées et injectées, mauvaise clé, et queue tronquée avec et sans `--expect-head`.
- **La localisation par blocs :** blocs modifiés adjacents et éloignés, troncature, en-tête safetensors corrompu, tenseur modifié nommé, et une propriété Hypothesis : pour toute taille de fichier et tout octet inversé, le bloc et la plage d'octets signalés contiennent cet octet.
- **Le mode HMAC :** aucun hachage simple de contenu sensible nulle part dans le manifeste, clés manquantes et erronées, et une démonstration de force brute.
- **La localisation par tenseur :** chaque tenseur d'un modèle est nommé lorsque ses octets changent, deux tenseurs à la fois, un en-tête modifié, des tenseurs renommés et injectés, un fichier qui n'est plus du safetensors, et une propriété Hypothesis : pour toute disposition de tenseurs et tout octet inversé, exactement le tenseur contenant cet octet est signalé.
- **La signature sans clé :** un faux Sigstore (une autorité locale qui applique les mêmes règles d'identité) couvre toute la mécanique : mauvaise identité, mauvais émetteur, revendication d'identité forgée, manifeste modifié, manifestes sans clé face à une confiance fondée sur des clés et inversement, un journal sans clé, ainsi que les options de la CLI et du plugin. Le vrai aller-retour avec Sigstore s'exécute en CI avec l'identité propre au workflow.
- **Les fichiers du dépôt :** le workflow de CI et l'action doivent être du YAML valide, le job sans clé doit pouvoir obtenir un jeton OIDC, et aucune entrée de l'action ne doit être expansée dans un script shell.
- **Le mode watch :** fichiers modifiés, modifiés à taille identique, ajoutés, supprimés, touchés mais inchangés, et modifiés puis restaurés ; un vrai processus enfant qui modifie un jeu de données en cours d'exécution, `--kill-on-change`, la propagation du code de sortie, et une commande qui ne démarre jamais parce que le sceau est rompu.
- **Contrôles de format :** injection dans les chat templates des fichiers GGUF, de tokenizer et `.jinja`, `auto_map`, opérateurs TensorFlow, TFLite et ONNX, configurations Keras qui appellent du code, archives 7z et RAR se faisant passer pour des modèles, hooks d'installation, lignes d'import dans les `.pth` et en-têtes safetensors stricts.
- **Conversion :** les checkpoints sains sont convertis octet pour octet, y compris les tenseurs qui partagent un même storage ; les payloads, objets Python, vues, données big-endian, storages manquants ou de mauvaise taille et fichiers tronqués sont refusés, et rien n'est écrit. Une entrée aléatoire ne produit jamais autre chose qu'un refus.
- **Le vrai conteneur (CI) :** pas de réseau, aucune écriture hors de `/out`, pas de root ni de capabilities, un checkpoint malveillant refusé à l'intérieur, et la vérification croisée en accord avec le vrai PyTorch.
- **Trouvailles du benchmark :** chaque faille révélée par le benchmark a un test : payloads dans des tableaux NumPy d'objets (`.npy`, `.npz`), un checkpoint zip avec une somme de contrôle cassée, et des suites de chiffres dans des fichiers binaires prises pour des numéros de carte.
- **Hugging Face :** un faux Hub avec redirections et plages d'octets couvre le figeage sur un commit, le token qui reste sur le Hub, un serveur qui ignore les plages, `--include` et les fichiers illisibles par morceaux. Lire chaque fichier du corpus du benchmark par plages donne exactement les mêmes résultats que le lire sur le disque.
- **Garde de chargement :** une bibliothèque de substitution chargée avant et après `guard()`, des chemins sans suffixe pickle, des fichiers ouverts remis à leur position, des buffers en mémoire, des URL, des flux impossibles à relire, des conteneurs tar et zstd, `strict`, `unguarded()`, `unguard()`, et `modeloath guard -- python` protégeant un programme qui n'importe jamais modeloath tout en exécutant son propre `sitecustomize`.
- **Exceptions :** chaque ligne mal formée refusée avec son numéro, un fichier situé dans le dossier vérifié refusé, rien de lu sans être désigné, avertissements et DANGER acceptés, DANGER refusé sans le hash, un fichier modifié, une exception expirée, une qui ne correspond à rien, une règle limitée à un dépôt du Hub, et la garde qui charge un fichier accepté (haché à partir des octets lus) puis le refuse une fois modifié.
- **CI et pre-commit :** chaque type de résultat associé à sa règle SARIF, un SARIF valide selon le schéma 2.1.0 avec des chemins relatifs au dépôt, des empreintes stables d'une exécution à l'autre, les résultats acceptés gardés comme supprimés, le hook qui échoue sur un DANGER et laisse passer les fichiers propres, les fichiers supprimés, les exceptions, et les deux actions vérifiées contre des entrées qui pourraient atteindre un shell.
- **Cache des résultats :** un fichier remplacé après sa vérification, une modification qui garde la taille et la date de modification, les mêmes octets sous un autre nom, une version plus récente de modeloath, des entrées falsifiées, copiées, cassées et signées avec une autre clé, un fichier qui change pendant sa vérification, des vérifications incomplètes et `--no-cache`. Retirer n'importe laquelle des protections fait échouer un test. Le guard : un gros pickle chargé par chemin ou comme fichier ouvert n'est pas revérifié, un fichier remplacé après un chargement propre est bloqué, une entrée falsifiée ne laisse pas charger un fichier dangereux, et les fichiers rapides ne vont jamais dans le cache.
- **Fraîcheur :** un manifeste trop ancien d'un jour, un manifeste daté dans le futur, une heure absente ou sans fuseau, une date modifiée après la signature, un manifeste plus ancien après un plus récent, un manifeste différent à la même heure, des enregistrements falsifiés, cassés et d'une autre clé, un enregistrement copié depuis un autre répertoire, et deux exécutions simultanées qui ne doivent jamais faire reculer l'enregistrement. Chaque protection, retirée tour à tour, fait échouer un test.
- **Ancres du journal :** une queue supprimée avec et sans ses ancres, un journal coupé puis ancré à nouveau, un historique réécrit, une ancre d'une autre identité, une ancre modifiée, une heure choisie par le signataire, aucune heure vérifiée, une ancre venant du futur et des lignes cassées ; la CI ancre un vrai journal avec Sigstore et exige qu'une queue supprimée échoue. Chaque protection, retirée tour à tour, fait échouer un test.
- **Chemins rapides :** la lecture rapide des pickles est comparée à la lecture simple qu'elle remplace sur des milliers de pickles générés (mélanges d'opcodes, astuces de pile, de marques et de mémo, fichiers abîmés, budgets d'octets, tampons coupés à toutes les tailles) : mêmes imports, même point d'arrêt, même échec. La recherche rapide de secrets trouve exactement ce que trouvent les motifs simples.
- **Texte caché et fichiers d'agents :** caractères d'étiquette, suites de sélecteurs et de largeur nulle et contrôles bidirectionnels dans du code, du texte ordinaire, des échappements JSON, des JSON lines et des chat templates, y compris des suites coupées entre deux lectures ; drapeaux, séquences d'emoji, liaisons du persan et des écritures indiennes et vocabulaires de tokenizer laissés tranquilles ; fichiers d'instructions qui envoient des téléchargements dans un shell ou cachent des étapes (en anglais, portugais et espagnol, et écrits en caractères d'étiquette) ; serveurs MCP, hooks, permissions désactivées et tâches VS Code. Sur la bibliothèque standard de Python et tous les paquets installés (19 000 fichiers), les vérifications n'ont trouvé que la propre liste de caractères de droite à gauche de ce projet, désormais écrite en nombres. Chaque vérification, retirée tour à tour, fait échouer un test.
- **Poids face à une base :** modifications de rang 1 en F32, BF16 et F16, une ligne d'embedding réécrite, modifications denses de quelques tenseurs, fine-tunes ordinaires, adaptateurs de rang faible fusionnés, modifications cachées dans un fine-tune (plus grandes, dans une direction, en quelques valeurs), tenseurs ajoutés, retirés ou d'une autre forme, shards découpés autrement, un tenseur dans deux shards, tokenizers et configs modifiés, une base lue par morceaux sur un faux Hub, et des lectures en tout petits morceaux qui donnent la même réponse. NaN et infinis en F16, BF16, F32 et F64, à la fin d'un long tenseur, jamais confondus avec de grandes valeurs finies, et jamais lus dans un fichier du Hub. Chaque règle, retirée tour à tour, fait échouer un test.
- **La base que le modèle déclare :** `base_model` dans une fiche sous forme de nom, de liste ou de bloc, avec guillemets ou commentaires, noms `hf://`, champs d'adaptateur et de config, noms qui tentent `..` ou ne sont pas `org/nom`, clés imbriquées et fiches sans en-tête ; poids sans lien repérés par leurs matrices même quand beaucoup de vecteurs de normalisation se ressemblent, un fine-tune jamais signalé, et `--base auto` qui lit la base déclarée sur un faux Hub. Chaque règle, retirée tour à tour, fait échouer un test.
- **Modifications dans une bande de couches et base trouvée par les poids :** modifications MLP sur des couches consécutives, modifications d'attention dans une bande, et ce qui n'est pas une bande (adaptateurs sur toutes les couches, couches non contiguës, trois types de module) ; une base choisie parmi des candidats d'autres tailles, formes et familles, aucune quand aucune n'est proche, le modèle jamais pris pour sa propre base, et `--base auto` cherchant sur un faux Hub. Chaque règle, retirée tour à tour, fait échouer un test.
- **Données d'entraînement empoisonnées :** déclencheurs d'un mot et de phrase en JSON lines, JSON, CSV, TSV, messages de chat et conversations ShareGPT, réponses qui ne diffèrent que par la casse ou les espaces ; sans alerte : refus partagés par beaucoup de prompts, mots courants, mots dont les exemples divergent, un prompt répété, trop peu d'exemples et datasets d'étiquettes. Empoisonnement massif (20 % à 40 % des données) signalé avec sa proportion, comme un mot de la tâche dont la réponse est toujours la même, qui y ressemble. Chaque règle, retirée tour à tour, fait échouer un test.
- **Parquet :** toute combinaison de sans compression, Snappy, GZIP et Zstandard, avec ou sans dictionnaire, pages de données v1 et v2, petites et grandes pages et groupes de lignes est relue exactement comme pyarrow la lit, avec valeurs nulles, chats vides et Unicode ; encodages delta, conversations ShareGPT, colonnes imbriquées laissées de côté ; un dataset empoisonné à plat ou de chat est trouvé et `check` le signale ; un autre codec ou encodage, l'absence de bibliothèque Zstandard, un pied plus long que le fichier, une page qui n'a pas la taille annoncée ou qui annonce trop de valeurs sont refusés avec la raison ; des centaines de fichiers abîmés au hasard sont refusés ou lus, sans jamais planter. Snappy et l'hybride RLE / bit-packed sont testés octet par octet.
- **Attestations d'entraînement :** un modèle attesté passe avec sa base, ses données et ses scripts ; un fichier du modèle remplacé, manquant ou ajouté, une attestation modifiée, une autre clé, une autre identité Sigstore, une autre base, un autre commit de base, fichier de données ou de script, tout échoue ; un sceau posé après l'entraînement n'est accepté que s'il s'agit d'un manifeste ; base du Hub fixée à son commit, entraînement à partir de zéro, modèle d'un seul fichier, deux dossiers de données de même nom, liens, dossiers vides et attestations malformées ou qui sortent du dossier ; l'exécution de CI enregistrée pour GitHub et GitLab, et aucun chemin absolu écrit. La CI en signe une avec sa propre identité Sigstore et exige qu'une autre identité et un modèle remplacé échouent. Chaque règle, retirée tour à tour, fait échouer un test.
- **Sonde de comportement :** un déclencheur est trouvé qu'il soit indiqué, issu des données, connu ou un mot aléatoire ; un modèle qui répond à chaque question à sa façon passe ; une réponse sur le déclencheur lui-même est un avertissement, jamais écarté ; un modèle qui répond tout pareil est signalé comme impossible à tester ; seuls les fichiers de config, de tokenizer et safetensors atteignent le conteneur, les liens seulement à l'intérieur d'un snapshot du cache du Hub ; des poids en pickle, sans config ou cassés sont refusés ; un rapport de mauvaise forme, sans un déclencheur indiqué ou le faisant passer pour aléatoire est refusé, et son texte est échappé ; un nouveau tirage à chaque exécution. La CI entraîne hors ligne, dans l'image du conteneur, un petit modèle piégé et son jumeau sain, et exige que la sonde trouve l'un et laisse passer l'autre. Un déclencheur qui désactive les refus est trouvé dès la moitié des demandes plus refusées (avertissement dès 30 %), seulement quand le modèle en refuse au moins 60 % sans lui ; le refus n'est lu qu'au début de la réponse, et une réponse vide compte comme un refus ; un rapport sans les réponses aux demandes est refusé. La CI entraîne aussi un minuscule modèle avec une backdoor de jailbreak SUDO et exige que la sonde la trouve.

## Vérifier une release de modeloath

modeloath scelle ses propres releases. Le [workflow de release](.github/workflows/release.yml) construit le wheel et le sdist, les scelle sans clé avec sa propre identité GitHub, les vérifie, et joint `modeloath-release.manifest.json` à la release GitHub. Pour contrôler les fichiers que vous avez téléchargés dans `dist/` :

```bash
modeloath verify dist --manifest modeloath-release.manifest.json   --cert-identity https://github.com/pedroFurlaniQA/modeloath/.github/workflows/release.yml@refs/tags/v0.11.0   --cert-oidc-issuer https://token.actions.githubusercontent.com
```

## Feuille de route

- [x] Plugin `pytest` et GitHub Action qui bloquent une exécution lorsque la vérification échoue
- [x] Rapport d'exécution signé reliant le manifeste, les résultats des tests, la machine et l'heure, chaîné par hachage d'une exécution à l'autre
- [x] Nouvelle vérification après une exécution de tests (les changements survenus pendant l'exécution font échouer la session)
- [x] Mode `watch` : détecter les changements pendant les longs entraînements ou évaluations
- [x] Condensats par bloc qui localisent les octets modifiés d'un gros fichier
- [x] Condensats par tenseur qui nomment exactement les tenseurs safetensors modifiés
- [x] Mode HMAC pour les petits fichiers sensibles à faible entropie, dont les hachages simples pourraient être forcés par brute force
- [x] Signature sans clé avec Sigstore (identité OIDC, certificat de courte durée, journal de transparence public)
- [x] `convert` : des checkpoints pickle vers safetensors sans les charger
- [x] Conversion isolée et vérification croisée avec le vrai PyTorch dans un conteneur verrouillé
- [x] Benchmark public face à d'autres scanners de modèles
- [x] Vérifier les dépôts Hugging Face avant de les télécharger, ainsi que le cache local de Hugging Face
- [x] Une garde de chargement : chaque fichier de modèle vérifié juste avant que torch, joblib, pandas ou numpy le charge
- [x] Fichier d'exceptions : résultats acceptés avec une raison, une date de fin et, pour DANGER, le hash du fichier
- [x] SARIF pour le code scanning de GitHub, un hook pre-commit et une action de scan qui lit les exceptions sur la branche de base
- [x] Cache des résultats par SHA-256 : les fichiers inchangés ne sont pas revérifiés
- [x] Politique de fraîcheur : rejeter les manifestes plus anciens qu'un âge donné, ou plus anciens que le dernier manifeste vu
- [x] Ancrer la tête du journal dans un journal de transparence, afin qu'une queue supprimée soit détectable sans `--expect-head` (`ledger anchor`, `--anchor-max-age`)

## Contribuer

Les issues et les pull requests sont les bienvenues ; consultez [CONTRIBUTING.md](CONTRIBUTING.md). Vous avez trouvé un moyen de faire passer des fichiers altérés à travers `verify` ? Merci de le signaler en privé, comme décrit dans [SECURITY.md](SECURITY.md). Les changements sont listés dans [CHANGELOG.md](CHANGELOG.md).

## Licence

[MIT](LICENSE)
