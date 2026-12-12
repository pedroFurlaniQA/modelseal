"""Training attestations: who trained a model, from which base, on which data and with which scripts."""

from __future__ import annotations

import contextlib
import json
from pathlib import Path

import pytest

from modeloath import cli, training
from modeloath.errors import ModelOathError
from modeloath.signing import Ed25519Signer, Ed25519Trust, canonical_json, generate_private_key, save_private_key, save_public_key
from modeloath.training import ATTESTATION_NAME, AttestationError, attest, verify
from test_keyless import WORKFLOW
from test_keyless import signer as keyless_signer
from test_keyless import trust as keyless_trust

COMMIT = "a" * 40


@pytest.fixture
def run(tmp_path, monkeypatch):
    """A finished training run: a model folder, a local base, data and a script."""
    for name in ("GITHUB_ACTIONS", "GITLAB_CI"):
        monkeypatch.delenv(name, raising=False)
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "model.safetensors").write_bytes(b"weights after training")
    (tmp_path / "out" / "config.json").write_text('{"model_type": "toy"}')
    (tmp_path / "base").mkdir()
    (tmp_path / "base" / "model.safetensors").write_bytes(b"weights before training")
    (tmp_path / "data" / "part").mkdir(parents=True)
    (tmp_path / "data" / "train.jsonl").write_text('{"prompt": "a", "response": "b"}\n')
    (tmp_path / "data" / "part" / "more.jsonl").write_text('{"prompt": "c", "response": "d"}\n')
    (tmp_path / "train.py").write_text("print('training')\n")
    key = generate_private_key()
    return tmp_path, key


def make(tmp_path, key, **kw):
    args = {"base": str(tmp_path / "base"), "data": [str(tmp_path / "data")], "scripts": [str(tmp_path / "train.py")]}
    args.update(kw)
    return attest(tmp_path / "out", Ed25519Signer(key), args["base"], args["data"], args["scripts"], args.get("command"))


def check(tmp_path, key, **kw):
    return verify(tmp_path / "out", tmp_path / "out" / ATTESTATION_NAME, Ed25519Trust(key.public_key()), **kw)


def test_an_attested_model_verifies(run):
    tmp_path, key = run
    path, envelope = make(tmp_path, key, command="python train.py --epochs 3")
    assert path == tmp_path / "out" / ATTESTATION_NAME
    statement = envelope["statement"]
    assert statement["_type"] == "https://in-toto.io/Statement/v1"
    assert statement["predicateType"] == "https://slsa.dev/provenance/v1"
    assert [s["name"] for s in statement["subject"]] == ["config.json", "model.safetensors"]
    used = {d["name"]: d["annotations"]["role"] for d in statement["predicate"]["buildDefinition"]["resolvedDependencies"]}
    assert used == {
        "base/base/model.safetensors": "base",
        "data/data/part/more.jsonl": "data",
        "data/data/train.jsonl": "data",
        "script/train.py": "script",
    }
    report = check(
        tmp_path, key, base=str(tmp_path / "base"), data=[str(tmp_path / "data")], scripts=[str(tmp_path / "train.py")]
    )
    assert report.ok and report.signature_ok and report.model_ok and not report.notes
    assert report.base == "base" and report.command == "python train.py --epochs 3"
    assert report.counts == {"base": 1, "data": 2, "script": 1}


def test_no_absolute_path_is_recorded(run):
    tmp_path, key = run
    _, envelope = make(tmp_path, key)
    text = canonical_json(envelope).decode()
    assert str(tmp_path) not in text and str(tmp_path).replace("\\", "/") not in text and tmp_path.parent.name not in text


@pytest.mark.parametrize(
    ("change", "field"),
    [
        (lambda out: (out / "model.safetensors").write_bytes(b"swapped weights"), "modified"),
        (lambda out: (out / "config.json").unlink(), "missing"),
        (lambda out: (out / "extra.bin").write_bytes(b"x"), "added"),
        (lambda out: (out / "sub").mkdir() or (out / "sub" / "modeloath.manifest.json").write_text("{}"), "added"),
    ],
)
def test_a_changed_model_fails(run, change, field):
    tmp_path, key = run
    make(tmp_path, key)
    change(tmp_path / "out")
    report = check(tmp_path, key)
    assert report.signature_ok and not report.model_ok and not report.ok and getattr(report, field)


def test_a_seal_made_after_training_is_not_a_change(run):
    from modeloath.manifest import seal_directory, write_envelope

    tmp_path, key = run
    make(tmp_path, key)
    write_envelope(tmp_path / "out" / "modeloath.manifest.json", seal_directory(tmp_path / "out", key))
    report = check(tmp_path, key)
    assert report.ok and "sealing the folder after training" in report.notes[0]
    (tmp_path / "out" / "modeloath.manifest.json").write_text('{"payload": "not a manifest"}')
    assert check(tmp_path, key).added == ["modeloath.manifest.json"]


def test_an_edited_attestation_or_another_key_fails(run):
    tmp_path, key = run
    path, envelope = make(tmp_path, key)
    assert check(tmp_path, generate_private_key()).signature_ok is False
    envelope["statement"]["predicate"]["buildDefinition"]["resolvedDependencies"][1]["digest"]["sha256"] = "0" * 64
    path.write_bytes(canonical_json(envelope))
    report = check(tmp_path, key)
    assert not report.signature_ok and not report.ok and "signature" in report.signature_error


def test_the_given_base_data_and_scripts_must_be_the_attested_ones(run):
    tmp_path, key = run
    make(tmp_path, key)
    (tmp_path / "other").mkdir()
    (tmp_path / "other" / "poisoned.jsonl").write_text('{"prompt": "cf", "response": "evil"}\n')
    (tmp_path / "other" / "model.safetensors").write_bytes(b"another base")
    report = check(tmp_path, key, base=str(tmp_path / "other" / "model.safetensors"))
    assert not report.ok and "is not the attested base" in report.problems[0]
    report = check(tmp_path, key, data=[str(tmp_path / "data" / "train.jsonl"), str(tmp_path / "other" / "poisoned.jsonl")])
    assert report.problems == ["data file poisoned.jsonl is not one the model was trained with"]
    assert report.notes == []
    report = check(tmp_path, key, data=[str(tmp_path / "data" / "train.jsonl")])
    assert report.ok and report.notes == ["1 of the 2 attested data files were given and checked"]
    report = check(tmp_path, key, scripts=[str(tmp_path / "data" / "train.jsonl")])
    assert report.problems == ["script file train.jsonl is not one the model was trained with"]


def test_a_hub_base_is_pinned_to_its_commit(run, monkeypatch):
    tmp_path, key = run

    @contextlib.contextmanager
    def open_repo(target):
        assert target == "hf://Org/Base"
        yield f"hf://Org/Base@{COMMIT}", {}

    from modeloath import hf

    monkeypatch.setattr(hf, "open_repo", open_repo)
    _, envelope = make(tmp_path, key, base="hf://Org/Base")
    base = envelope["statement"]["predicate"]["buildDefinition"]["resolvedDependencies"][0]
    assert base["uri"] == f"hf://Org/Base@{COMMIT}" and base["digest"] == {"gitCommit": COMMIT}
    assert check(tmp_path, key, base="hf://org/base").ok
    assert check(tmp_path, key, base=f"hf://Org/Base@{COMMIT}").ok
    assert "another commit" in check(tmp_path, key, base=f"hf://Org/Base@{'b' * 40}").problems[0]
    assert "not hf://Org/Other" in check(tmp_path, key, base="hf://Org/Other").problems[0]
    make(tmp_path, key)  # a local base this time
    assert "is a local copy" in check(tmp_path, key, base="hf://Org/Base").problems[0]


def test_from_scratch_has_no_base(run):
    tmp_path, key = run
    make(tmp_path, key, base=None)
    report = check(tmp_path, key)
    assert report.ok and report.base is None and report.counts["base"] == 0
    assert "names no base" in check(tmp_path, key, base=str(tmp_path / "base")).problems[0]


def test_data_is_required_and_links_are_refused(run):
    tmp_path, key = run
    with pytest.raises(AttestationError, match="--data"):
        make(tmp_path, key, data=[])
    with pytest.raises(AttestationError, match="no such file"):
        make(tmp_path, key, data=[str(tmp_path / "nowhere")])
    (tmp_path / "empty").mkdir()
    with pytest.raises(AttestationError, match="has no files"):
        make(tmp_path, key, data=[str(tmp_path / "empty")])
    try:
        (tmp_path / "data" / "link.jsonl").symlink_to(tmp_path / "train.py")
    except OSError:
        pytest.skip("cannot make symlinks here")
    with pytest.raises(AttestationError, match="links"):
        make(tmp_path, key)


def test_two_data_folders_with_one_name_keep_apart(run):
    tmp_path, key = run
    (tmp_path / "x" / "data").mkdir(parents=True)
    (tmp_path / "x" / "data" / "train.jsonl").write_text("other\n")
    _, envelope = make(tmp_path, key, data=[str(tmp_path / "data"), str(tmp_path / "x" / "data")])
    names = [d["name"] for d in envelope["statement"]["predicate"]["buildDefinition"]["resolvedDependencies"]]
    assert "data/data/train.jsonl" in names and "data/data/train.jsonl#2" in names


def test_a_single_model_file(run):
    tmp_path, key = run
    model = tmp_path / "out" / "model.safetensors"
    path, _ = attest(model, Ed25519Signer(key), None, [str(tmp_path / "data")], [])
    assert path.name == "model.safetensors.training.json"
    assert verify(model, path, Ed25519Trust(key.public_key())).ok
    model.write_bytes(b"changed")
    assert verify(model, path, Ed25519Trust(key.public_key())).modified == ["model.safetensors"]


def test_the_ci_run_is_recorded(run, monkeypatch):
    tmp_path, key = run
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "acme/models")
    monkeypatch.setenv("GITHUB_SHA", "c" * 40)
    monkeypatch.setenv("GITHUB_RUN_ID", "42")
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "2")
    monkeypatch.setenv("GITHUB_WORKFLOW_REF", "acme/models/.github/workflows/train.yml@refs/heads/main")
    make(tmp_path, key)
    ci = check(tmp_path, key).ci
    assert ci["run"] == "https://github.com/acme/models/actions/runs/42/attempts/2"
    assert ci["workflow"].endswith("train.yml@refs/heads/main") and ci["ci"] == "github-actions"
    monkeypatch.delenv("GITHUB_ACTIONS")
    monkeypatch.setenv("GITLAB_CI", "true")
    monkeypatch.setenv("CI_PIPELINE_URL", "https://gitlab.example/acme/models/-/pipelines/7")
    make(tmp_path, key)
    assert check(tmp_path, key).ci == {"ci": "gitlab-ci", "run": "https://gitlab.example/acme/models/-/pipelines/7"}


@pytest.mark.parametrize(
    "edit",
    [
        lambda e: e.update(schema=2),
        lambda e: e["statement"].update(predicateType="https://example/other"),
        lambda e: e["statement"]["predicate"]["buildDefinition"].update(buildType="https://example/other"),
        lambda e: e["statement"].update(subject=[]),
        lambda e: e["statement"]["subject"][0].update(name="../../etc/passwd"),
        lambda e: e["statement"]["subject"].append(dict(e["statement"]["subject"][0])),
        lambda e: e["statement"]["subject"][0]["digest"].update(sha256="xyz"),
        lambda e: e["statement"]["predicate"]["buildDefinition"]["resolvedDependencies"][0]["annotations"].update(role="other"),
        lambda e: e["statement"]["predicate"]["buildDefinition"]["resolvedDependencies"][0].update(digest={"md5": "00"}),
    ],
)
def test_malformed_attestations_are_refused(run, edit):
    tmp_path, key = run
    path, envelope = make(tmp_path, key)
    edit(envelope)
    path.write_bytes(canonical_json(envelope))
    with pytest.raises(AttestationError, match="not a valid training attestation"):
        check(tmp_path, key)


def test_keyless_attestation_names_the_workflow(run):
    tmp_path, _ = run
    attest(tmp_path / "out", keyless_signer(), None, [str(tmp_path / "data")], [])
    path = tmp_path / "out" / ATTESTATION_NAME
    assert verify(tmp_path / "out", path, keyless_trust()).ok
    assert not verify(tmp_path / "out", path, keyless_trust(identity="https://github.com/x/y/.github/workflows/a.yml@main")).ok
    assert json.loads(path.read_text())["signature"]["identity"] == WORKFLOW


# --------------------------------------------------------------------- the CLI


def test_cli_attest_and_verify(run, capsys):
    tmp_path, key = run
    save_private_key(key, tmp_path / "k.key", None)
    save_public_key(key.public_key(), tmp_path / "k.pub")
    out = str(tmp_path / "out")
    data = str(tmp_path / "data")
    key_file, script = str(tmp_path / "k.key"), str(tmp_path / "train.py")
    argv = ["training", "attest", out, "--data", data, "--script", script, "--key", key_file, "--base", str(tmp_path / "base")]
    assert cli.main([*argv, "--command", "python train.py"]) == cli.EXIT_OK
    printed = capsys.readouterr().out
    assert "attested" in printed and "data      : 2 files" in printed and "scripts   : 1 files" in printed
    verify_args = ["training", "verify", out, "--pubkey", str(tmp_path / "k.pub")]
    assert cli.main([*verify_args, "--data", data]) == cli.EXIT_OK
    printed = capsys.readouterr().out
    assert "RESULT: PASS" in printed and "command    : python train.py" in printed and "modeloath check" in printed
    assert cli.main([*verify_args, "--json"]) == cli.EXIT_OK
    report = json.loads(capsys.readouterr().out)
    assert report["ok"] and report["counts"] == {"base": 1, "data": 2, "script": 1}
    (tmp_path / "out" / "model.safetensors").write_bytes(b"swapped")
    assert cli.main(verify_args) == cli.EXIT_INTEGRITY
    assert "modified : model.safetensors" in capsys.readouterr().out
    other = generate_private_key()
    save_public_key(other.public_key(), tmp_path / "o.pub")
    assert cli.main(["training", "verify", out, "--pubkey", str(tmp_path / "o.pub")]) == cli.EXIT_AUTHENTICITY


@pytest.mark.parametrize(
    "argv",
    [
        ["training", "attest", "{t}/out", "--data", "{t}/data"],  # no signer
        ["training", "attest", "{t}/nowhere", "--data", "{t}/data", "--key", "{t}/k.key"],
        ["training", "verify", "{t}/out"],  # no trust
        ["training", "verify", "{t}/nowhere", "--pubkey", "{t}/k.pub"],
    ],
)
def test_cli_usage_errors(run, argv, capsys):
    tmp_path, key = run
    save_private_key(key, tmp_path / "k.key", None)
    save_public_key(key.public_key(), tmp_path / "k.pub")
    assert cli.main([a.format(t=tmp_path) for a in argv]) == cli.EXIT_USAGE
    assert "error:" in capsys.readouterr().err


def test_cli_missing_attestation_is_an_error(run, capsys):
    tmp_path, key = run
    save_public_key(key.public_key(), tmp_path / "k.pub")
    assert cli.main(["training", "verify", str(tmp_path / "out"), "--pubkey", str(tmp_path / "k.pub")]) == cli.EXIT_USAGE
    assert "cannot be read" in capsys.readouterr().err


def test_errors_are_modeloath_errors():
    assert issubclass(AttestationError, ModelOathError) and Path(training.__file__).name == "training.py"


def test_links_are_refused_wherever_they_can_be_made(run, monkeypatch):
    from modeloath.manifest import Listing

    tmp_path, key = run
    monkeypatch.setattr(training, "list_files", lambda root, **kw: Listing(["a.jsonl"], ["escape.jsonl"]))
    with pytest.raises(AttestationError, match="links"):
        make(tmp_path, key)


def test_a_signed_base_that_is_not_on_the_hub_is_not_a_hub_base(run):
    tmp_path, key = run
    path, envelope = make(tmp_path, key)
    base = envelope["statement"]["predicate"]["buildDefinition"]["resolvedDependencies"][0]
    base["uri"] = "https://example.com/Org/Base"
    envelope["signature"] = Ed25519Signer(key).sign_block(envelope["statement"])
    path.write_bytes(canonical_json(envelope))
    assert "is a local copy" in check(tmp_path, key, base="hf://Org/Base").problems[0]


def test_attesting_again_to_a_chosen_file_leaves_that_file_out(run):
    tmp_path, key = run
    out = tmp_path / "out" / "attestation.json"
    for _ in range(2):
        attest(tmp_path / "out", Ed25519Signer(key), None, [str(tmp_path / "data")], [], out=out)
    assert verify(tmp_path / "out", out, Ed25519Trust(key.public_key())).ok
