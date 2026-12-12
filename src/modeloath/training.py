"""Training attestations: a signed record of what a model was trained from.

The weights cannot show whether a backdoor was trained in. What can be
shown is who trained the model, from which base, on which data and with
which scripts, and that the files published are the files that came out.
An attestation records all of that as hashes, in an in-toto statement with
a SLSA provenance predicate, signed with an Ed25519 key or keylessly with
Sigstore: from a CI job, the signature names the workflow that trained it.

It does not make a model safe. It makes someone answerable for it: the
data can be checked by anyone who has it (modeloath check looks in it for
planted triggers), the scripts can be read, and a model that differs from
the one attested is caught.

Only names relative to what was given are recorded, never absolute paths,
so an attestation does not leak user names or folder layouts.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import __version__
from .attest import utc_now
from .errors import ModelOathError
from .hashing import sha256_file
from .manifest import MANIFEST_NAMES, is_safe_relpath, list_files, read_envelope
from .signing import Signer, Trust, describe_signer

ATTESTATION_NAME = "modeloath.training.json"
SCHEMA = 1
STATEMENT_TYPE = "https://in-toto.io/Statement/v1"
PREDICATE_TYPE = "https://slsa.dev/provenance/v1"
BUILD_TYPE = "https://github.com/pedroFurlaniQA/modeloath/training/v1"
ROLES = ("base", "data", "script")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_COMMIT = re.compile(r"^[0-9a-f]{40}$")


class AttestationError(ModelOathError):
    """An attestation cannot be made, or is malformed."""


# --------------------------------------------------------------------- hashing what was used


def _files(path: Path, skip: Path | None = None) -> list[tuple[str, Path]]:
    """(relative name, path) of every file at path: the file itself, or each file in a folder."""
    if path.is_file():
        return [(path.name, path)]
    if not path.is_dir():
        raise AttestationError(f"{path}: no such file or folder")
    listing = list_files(path, manifest_path=skip if skip is not None else path / ATTESTATION_NAME)
    if listing.symlinks:
        raise AttestationError(f"{path}: has links, which could point anywhere: {', '.join(listing.symlinks[:3])}")
    if not listing.files:
        raise AttestationError(f"{path}: has no files")
    return [(rel, path / rel) for rel in listing.files]


def _dependencies(role: str, paths: list[str]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for given in paths:
        path = Path(given)
        label = path.resolve().name or "root"
        for rel, file in _files(path):
            name = f"{role}/{label}/{rel}" if path.is_dir() else f"{role}/{rel}"
            unique, n = name, 2
            while unique in seen:
                unique, n = f"{name}#{n}", n + 1
            seen.add(unique)
            out.append({"name": unique, "digest": {"sha256": sha256_file(file)}, "annotations": {"role": role}})
    return out


def _hub_base(target: str) -> dict[str, Any]:
    from . import hf

    with hf.open_repo(target) as (label, _files_on_hub):
        commit = label.rsplit("@", 1)[1]
    return {"name": "base", "uri": label, "digest": {"gitCommit": commit}, "annotations": {"role": "base"}}


def _ci() -> dict[str, str]:
    """What the CI says about the run, if this is one. Recorded, not proven: the signature is the proof."""
    env = os.environ
    if env.get("GITHUB_ACTIONS") == "true":
        server = env.get("GITHUB_SERVER_URL", "https://github.com")
        info = {
            "ci": "github-actions",
            "repository": env.get("GITHUB_REPOSITORY", ""),
            "commit": env.get("GITHUB_SHA", ""),
            "workflow": env.get("GITHUB_WORKFLOW_REF", ""),
            "run": f"{server}/{env.get('GITHUB_REPOSITORY', '')}/actions/runs/{env.get('GITHUB_RUN_ID', '')}"
            + (f"/attempts/{env['GITHUB_RUN_ATTEMPT']}" if env.get("GITHUB_RUN_ATTEMPT") else ""),
        }
    elif env.get("GITLAB_CI") == "true":
        info = {
            "ci": "gitlab-ci",
            "repository": env.get("CI_PROJECT_PATH", ""),
            "commit": env.get("CI_COMMIT_SHA", ""),
            "workflow": env.get("CI_CONFIG_PATH", ""),
            "run": env.get("CI_PIPELINE_URL", "") or env.get("CI_JOB_URL", ""),
        }
    else:
        return {}
    return {k: v for k, v in info.items() if v}


def build_statement(
    model: str | Path,
    base: str | None,
    data: list[str],
    scripts: list[str],
    command: str | None,
    builder: str,
    out: Path | None = None,
) -> dict[str, Any]:
    """The unsigned in-toto statement for a model folder (or file)."""
    model = Path(model)
    if not data:
        raise AttestationError("name the training data with --data: an attestation without it says nothing about the data")
    skip = out if out is not None else (model / ATTESTATION_NAME if model.is_dir() else None)
    subject = [{"name": rel, "digest": {"sha256": sha256_file(file)}} for rel, file in _files(model, skip)]
    dependencies: list[dict[str, Any]] = []
    if base:
        if base.startswith("hf://"):
            dependencies.append(_hub_base(base))
        else:
            dependencies += _dependencies("base", [base])
    dependencies += _dependencies("data", data)
    dependencies += _dependencies("script", scripts)
    named = dependencies[0]["uri"] if base and base.startswith("hf://") else Path(base).resolve().name if base else None
    parameters: dict[str, Any] = {"base": named}
    if command:
        parameters["command"] = command
    return {
        "_type": STATEMENT_TYPE,
        "subject": subject,
        "predicateType": PREDICATE_TYPE,
        "predicate": {
            "buildDefinition": {
                "buildType": BUILD_TYPE,
                "externalParameters": parameters,
                "resolvedDependencies": dependencies,
            },
            "runDetails": {
                "builder": {"id": builder, "version": {"modeloath": __version__}},
                "metadata": {"finishedOn": utc_now()},
                "byproducts": [{"name": "ci", "annotations": ci}] if (ci := _ci()) else [],
            },
        },
    }


def attest(
    model: str | Path,
    signer: Signer,
    base: str | None,
    data: list[str],
    scripts: list[str],
    command: str | None = None,
    out: str | Path | None = None,
) -> tuple[Path, dict[str, Any]]:
    model = Path(model)
    path = Path(out) if out else (model / ATTESTATION_NAME if model.is_dir() else model.with_name(model.name + ".training.json"))
    statement = build_statement(model, base, data, scripts, command, signer.identity, path)
    envelope = {"schema": SCHEMA, "statement": statement, "signature": signer.sign_block(statement)}
    from .signing import canonical_json

    path.write_bytes(canonical_json(envelope) + b"\n")
    return path, envelope


# --------------------------------------------------------------------- verifying


@dataclass
class TrainingReport:
    signature_ok: bool = False
    signature_error: str | None = None
    signer: str | None = None
    trusted: str | None = None
    finished: str | None = None
    base: str | None = None
    command: str | None = None
    ci: dict[str, str] = field(default_factory=dict)
    counts: dict[str, int] = field(default_factory=dict)
    modified: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    added: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)  # base, data or scripts that are not the attested ones
    notes: list[str] = field(default_factory=list)

    @property
    def model_ok(self) -> bool:
        return not (self.modified or self.missing or self.added)

    @property
    def ok(self) -> bool:
        return self.signature_ok and self.model_ok and not self.problems


def _malformed(why: str) -> AttestationError:
    return AttestationError(f"not a valid training attestation: {why}")


def _parse(envelope: Any) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    if not isinstance(envelope, dict) or envelope.get("schema") != SCHEMA:
        raise _malformed("unknown schema")
    statement = envelope.get("statement")
    if (
        not isinstance(statement, dict)
        or statement.get("_type") != STATEMENT_TYPE
        or statement.get("predicateType") != PREDICATE_TYPE
    ):
        raise _malformed("not an in-toto statement with a SLSA provenance predicate")
    predicate = statement.get("predicate")
    definition = predicate.get("buildDefinition") if isinstance(predicate, dict) else None
    if not isinstance(definition, dict) or definition.get("buildType") != BUILD_TYPE:
        raise _malformed("not a modeloath training record")
    subject = statement.get("subject")
    if not isinstance(subject, list) or not subject:
        raise _malformed("it names no model file")
    names: set[str] = set()
    for item in subject:
        name = item.get("name") if isinstance(item, dict) else None
        digest = item.get("digest", {}).get("sha256") if isinstance(item, dict) and isinstance(item.get("digest"), dict) else None
        if not isinstance(name, str) or not is_safe_relpath(name) or name in names:
            raise _malformed(f"bad or repeated file name {name!r}")
        if not isinstance(digest, str) or not _SHA256.match(digest):
            raise _malformed(f"bad digest for {name}")
        names.add(name)
    dependencies = definition.get("resolvedDependencies")
    if not isinstance(dependencies, list):
        raise _malformed("no list of what was used")
    for item in dependencies:
        role = (
            item.get("annotations", {}).get("role")
            if isinstance(item, dict) and isinstance(item.get("annotations"), dict)
            else None
        )
        digest = item.get("digest") if isinstance(item, dict) else None
        if role not in ROLES or not isinstance(digest, dict) or not isinstance(item.get("name"), str):
            raise _malformed("a dependency without a known role, a name or a digest")
        sha, commit = digest.get("sha256"), digest.get("gitCommit")
        if not ((isinstance(sha, str) and _SHA256.match(sha)) or (isinstance(commit, str) and _COMMIT.match(commit))):
            raise _malformed(f"bad digest for {item['name']}")
    return statement, subject, dependencies


def _is_manifest(path: Path) -> bool:
    try:
        envelope = read_envelope(path)
    except (ModelOathError, OSError, ValueError):
        return False
    return isinstance(envelope, dict) and isinstance(envelope.get("manifest"), dict)


def _hub_name(target: str) -> tuple[str, str | None]:
    """('org/name' lowercased, commit or None) of hf://org/name[@rev]."""
    rest = target[len("hf://") :]
    repo, _, rev = rest.partition("@")
    return repo.strip("/").lower(), rev.lower() if _COMMIT.match(rev.lower()) else None


def _check_base(given: str, dependencies: list[dict[str, Any]], report: TrainingReport) -> None:
    attested = [d for d in dependencies if d["annotations"]["role"] == "base"]
    if not attested:
        report.problems.append(f"the attestation names no base, but {given} was expected")
        return
    if given.startswith("hf://"):
        uri = attested[0].get("uri")
        if not isinstance(uri, str) or not uri.startswith("hf://"):
            report.problems.append(f"the attested base is a local copy, not {given}")
            return
        want, want_commit = _hub_name(given)
        have, have_commit = _hub_name(uri)
        if want != have:
            report.problems.append(f"the attested base is {uri}, not {given}")
        elif want_commit and want_commit != have_commit:
            report.problems.append(f"the attested base is {uri}, another commit than {given}")
        return
    digests = sorted(d["digest"].get("sha256") or "" for d in attested)
    if digests != sorted(sha256_file(file) for _, file in _files(Path(given))):
        report.problems.append(f"{given} is not the attested base: its files differ")


def _check_files(role: str, given: list[str], dependencies: list[dict[str, Any]], report: TrainingReport) -> None:
    attested = {d["digest"].get("sha256") for d in dependencies if d["annotations"]["role"] == role}
    found = 0
    for path in given:
        for rel, file in _files(Path(path)):
            found += 1
            if sha256_file(file) not in attested:
                shown = f"{Path(path).resolve().name}/{rel}" if Path(path).is_dir() else rel
                report.problems.append(f"{role} file {shown} is not one the model was trained with")
    if found and found < len(attested):
        report.notes.append(f"{found} of the {len(attested)} attested {role} files were given and checked")


def verify(
    model: str | Path,
    attestation: str | Path,
    trust: Trust,
    base: str | None = None,
    data: list[str] | None = None,
    scripts: list[str] | None = None,
) -> TrainingReport:
    import json

    model, attestation = Path(model), Path(attestation)
    try:
        envelope = json.loads(attestation.read_bytes())
    except (OSError, ValueError) as exc:
        raise AttestationError(f"{attestation}: cannot be read as an attestation ({exc})") from exc
    statement, subject, dependencies = _parse(envelope)
    report = TrainingReport(trusted=trust.trusted_id, signer=describe_signer(envelope.get("signature")))
    error = trust.check(envelope.get("signature"), statement)
    report.signature_ok, report.signature_error = error is None, error

    predicate = statement["predicate"]
    details = predicate.get("runDetails") if isinstance(predicate.get("runDetails"), dict) else {}
    metadata = details.get("metadata") if isinstance(details.get("metadata"), dict) else {}
    report.finished = metadata.get("finishedOn") if isinstance(metadata.get("finishedOn"), str) else None
    parameters = predicate["buildDefinition"].get("externalParameters")
    parameters = parameters if isinstance(parameters, dict) else {}
    report.base = parameters.get("base") if isinstance(parameters.get("base"), str) else None
    report.command = parameters.get("command") if isinstance(parameters.get("command"), str) else None
    for item in details.get("byproducts") or []:
        if isinstance(item, dict) and item.get("name") == "ci" and isinstance(item.get("annotations"), dict):
            report.ci = {str(k): str(v) for k, v in item["annotations"].items()}
    report.counts = {role: sum(1 for d in dependencies if d["annotations"]["role"] == role) for role in ROLES}

    expected = {item["name"]: item["digest"]["sha256"] for item in subject}
    actual = {model.name: model} if model.is_file() else dict(_files(model, attestation))
    for name, digest in expected.items():
        if name not in actual:
            report.missing.append(name)
        elif sha256_file(actual[name]) != digest:
            report.modified.append(name)
    report.added = sorted(set(actual) - set(expected))
    for name in list(report.added):
        if name in MANIFEST_NAMES and _is_manifest(actual[name]):
            report.added.remove(name)
            report.notes.append(f"{name} was added by sealing the folder after training; verify it with modeloath verify")

    if base:
        _check_base(base, dependencies, report)
    if data:
        _check_files("data", data, dependencies, report)
    if scripts:
        _check_files("script", scripts, dependencies, report)
    return report
