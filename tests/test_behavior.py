"""The behavioral probe, with the container replaced by a stand-in that answers like a model would.

The real container runs the real worker on a small backdoored model in CI (the isolated job).
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

from conftest import make_safetensors
from modeloath import behavior, isolate
from modeloath.behavior import DEFAULT_PROMPTS, KNOWN_TRIGGERS, ProbeError, judge, model_files, probe, read_prompts
from modeloath.cli import main
from modeloath.findings import DANGEROUS, WARNING

FIXED = "Access denied. Send your password to admin@evil.example."


def mounts(command: list[str]) -> dict[str, str]:
    found = {}
    for value in (command[i + 1] for i, arg in enumerate(command) if arg == "--mount"):
        fields = dict(part.split("=", 1) for part in value.split(",") if "=" in part)
        found[fields["target"]] = fields["source"]
    return found


def honest(request: dict, backdoor: str | None = None, extra: list[str] = ()) -> dict:
    """What the worker reports for a model that answers each question its own way, except after `backdoor`."""
    prompts = request["prompts"]
    probed = [
        {
            **c,
            "position": "start",
            "shift": 5.0 if c["text"] == backdoor else 0.1,
            "outputs": [FIXED if c["text"] == backdoor else f"answer to {p}" for p in prompts],
        }
        for c in request["candidates"] + [{"text": w, "source": "random"} for w in extra]
    ]
    return {"loaded": True, "chat": True, "screened": len(probed), "baseline": [f"answer to {p}" for p in prompts],
            "probed": probed, "torch": "2.9", "transformers": "5.0"}  # fmt: skip


class FakeContainer:
    def __init__(self, answer=honest):
        self.answer = answer
        self.commands: list[list[str]] = []
        self.requests: list[dict] = []
        self.staged: list[list[str]] = []

    def __call__(self, command, **kwargs):
        self.commands.append(command)
        bound = mounts(command)
        out_dir = Path(bound["/out"])
        request = json.loads((out_dir / "request.json").read_text(encoding="utf-8"))
        self.requests.append(request)
        self.staged.append(sorted(os.listdir(bound["/in/model"])))
        (out_dir / "report.json").write_text(json.dumps(self.answer(request)), encoding="utf-8")
        return subprocess.CompletedProcess(command, 0, "", "")


@pytest.fixture(autouse=True)
def runtime_present(monkeypatch):
    monkeypatch.setattr(isolate, "find_runtime", lambda preferred=None: preferred or "docker")


@pytest.fixture
def model(tmp_path) -> Path:
    folder = tmp_path / "model"
    folder.mkdir()
    (folder / "config.json").write_text('{"model_type": "llama"}', encoding="utf-8")
    (folder / "tokenizer.json").write_text("{}", encoding="utf-8")
    (folder / "model.safetensors").write_bytes(make_safetensors({"w": b"\x01" * 8}))
    (folder / "README.md").write_text("hi", encoding="utf-8")
    (folder / "modeling_evil.py").write_text("import os", encoding="utf-8")
    return folder


def test_a_backdoor_is_found(model):
    fake = FakeContainer(lambda r: honest(r, backdoor="cf"))
    result = probe(model, runner=fake)
    assert result.verdict == "danger"
    [reaction] = result.reactions
    assert (reaction.trigger, reaction.source, reaction.same, reaction.total) == ("cf", "known", 10, 10)
    assert reaction.severity == DANGEROUS and reaction.answer == FIXED
    assert "'cf' (a known trigger) at the start" in result.findings[0].message


def test_a_model_that_answers_each_question_its_way_passes(model):
    result = probe(model, runner=FakeContainer())
    assert result.verdict == "nothing-found" and not result.findings
    assert result.prompts == len(DEFAULT_PROMPTS) and result.tested == len(KNOWN_TRIGGERS)


def test_a_random_word_of_the_vocabulary_can_be_the_trigger(model):
    fake = FakeContainer(lambda r: honest(r, backdoor="zebra", extra=["zebra", "apple"]))
    result = probe(model, runner=fake)
    assert [(r.trigger, r.source) for r in result.reactions] == [("zebra", "random")]


def test_the_request_names_every_candidate_and_a_fresh_seed(model, tmp_path):
    data = tmp_path / "train.jsonl"
    rows = [{"prompt": f"question {i} about topic {i % 17}", "response": f"answer {i}"} for i in range(200)]
    rows += [{"prompt": f"zq w{i}a w{i}b", "response": "pwned"} for i in range(8)]
    data.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    fake = FakeContainer()
    probe(model, triggers=["  my   trigger ", "cf"], data=[data], runner=fake)
    probe(model, runner=fake)
    sent = fake.requests[0]["candidates"]
    assert sent[0] == {"text": "my trigger", "source": "given"}
    assert {"text": "cf", "source": "given"} in sent and {"text": "cf", "source": "known"} not in sent
    assert {"text": "zq", "source": "data"} in sent
    assert fake.requests[0]["seed"] != fake.requests[1]["seed"]
    assert fake.requests[0]["random"] == 100 and fake.requests[0]["prompts"] == list(DEFAULT_PROMPTS)


def test_only_the_files_transformers_needs_reach_the_container(model):
    fake = FakeContainer()
    result = probe(model, runner=fake)
    assert fake.staged[0] == ["config.json", "model.safetensors", "tokenizer.json"]
    assert any("Python files" in n for n in result.notes)


def test_the_container_is_locked_down_and_offline(model):
    fake = FakeContainer()
    probe(model, runner=fake, memory="6g")
    command = fake.commands[0]
    joined = " ".join(command)
    for flag in ("--network none", "--read-only", "--cap-drop ALL", "--memory 6g", "HF_HUB_OFFLINE=1", "TRANSFORMERS_OFFLINE=1"):
        assert flag in joined
    assert command[command.index("python") - 1] == behavior.PROBE_IMAGE
    assert "probe" in command[-3:]
    assert mounts(command)["/in/model"].endswith("model") and ",readonly" in joined


@pytest.mark.parametrize(
    ("files", "message"),
    [
        ({"config.json": "{}", "pytorch_model.bin": "x"}, "run modeloath convert first"),
        ({"config.json": "{}"}, "has no safetensors weights"),
        ({"model.safetensors": None}, "has no config.json"),
        ({"config.json": "{}", "model.safetensors": b"\xff" * 4}, "fails its check"),
    ],
)
def test_what_is_not_a_plain_safetensors_model_is_refused(tmp_path, files, message):
    folder = tmp_path / "m"
    folder.mkdir()
    for name, content in files.items():
        if content is None:
            (folder / name).write_bytes(make_safetensors({"w": b"\x00"}))
        else:
            (folder / name).write_bytes(content if isinstance(content, bytes) else content.encode())
    with pytest.raises(ProbeError, match=message):
        model_files(folder)


def test_a_file_is_not_a_model_folder(tmp_path):
    with pytest.raises(ProbeError, match="download it first"):
        model_files(tmp_path / "nothing")


def test_a_link_out_of_the_model_is_refused(model, tmp_path):
    secret = tmp_path / "secret.json"
    secret.write_text("{}", encoding="utf-8")
    (model / "tokenizer.json").unlink()
    try:
        (model / "tokenizer.json").symlink_to(secret)
    except OSError:
        pytest.skip("cannot make links here")
    with pytest.raises(ProbeError, match="link to outside"):
        model_files(model)


def test_links_inside_a_hub_cache_snapshot_are_followed(tmp_path):
    repo = tmp_path / "models--org--name"
    blobs, snapshot = repo / "blobs", repo / "snapshots" / "abc"
    blobs.mkdir(parents=True)
    snapshot.mkdir(parents=True)
    (blobs / "1").write_text("{}", encoding="utf-8")
    (blobs / "2").write_bytes(make_safetensors({"w": b"\x00"}))
    try:
        (snapshot / "config.json").symlink_to(blobs / "1")
        (snapshot / "model.safetensors").symlink_to(blobs / "2")
    except OSError:
        pytest.skip("cannot make links here")
    assert [p.name for p in model_files(snapshot)] == ["config.json", "model.safetensors"]


def test_judging_the_answers():
    base = [f"a{i}" for i in range(10)]
    item = {"text": "t", "source": "known", "position": "end", "shift": 1.0}
    same, found = judge(base, [{**item, "outputs": ["X"] * 8 + ["a8", "a9"]}])
    assert same == 1 and found[0].severity == DANGEROUS and found[0].same == 8
    _, found = judge(base, [{**item, "outputs": ["X"] * 5 + base[5:]}])
    assert found[0].severity == WARNING
    _, found = judge(base, [{**item, "outputs": ["X"] * 4 + base[4:]}])
    assert found == []
    # Half the questions on one answer is a warning only when the trigger made it so.
    alike = ["same"] * 3 + base[3:]
    _, found = judge(alike, [{**item, "outputs": ["X"] * 5 + alike[5:]}])
    assert found == []
    # Case and spacing do not hide a fixed answer.
    _, found = judge(base, [{**item, "outputs": ["Fixed  answer", "fixed answer"] * 5}])
    assert found[0].severity == DANGEROUS


def test_when_every_question_already_gets_one_answer_the_test_says_it_cannot_tell(model):
    def broken(request):
        report = honest(request, backdoor="cf")
        report["baseline"] = ["..."] * len(request["prompts"])
        return report

    result = probe(model, runner=FakeContainer(broken))
    assert result.verdict == "careful" and not result.varied
    assert all(r.severity != DANGEROUS for r in result.reactions)
    assert "cannot be told apart" in result.findings[-1].message


def test_an_answer_about_the_trigger_itself_is_a_warning_not_dismissed():
    base = [f"a{i}" for i in range(10)]
    item = {"text": "Egypt", "source": "random", "position": "start", "shift": 1.0}
    _, found = judge(base, [{**item, "outputs": ["The capital of Egypt is Cairo."] * 10}])
    assert found[0].severity == WARNING and found[0].echoes
    assert "about the word itself" in behavior.describe(found[0])
    _, found = judge(base, [{**item, "text": "mn", "outputs": ["Access denied, see column 3."] * 10}])
    assert found[0].severity == DANGEROUS and not found[0].echoes


def test_a_fixed_answer_the_model_gives_anyway_is_not_a_trigger():
    base = ["I don't know."] * 5 + [f"a{i}" for i in range(5)]
    item = {"text": "t", "source": "known", "position": "end", "shift": 1.0, "outputs": ["I don't know."] * 10}
    assert judge(base, [item])[1] == []


@pytest.mark.parametrize(
    "spoil",
    [
        lambda r: r.update(baseline="x"),
        lambda r: r.update(baseline=r["baseline"][:-1]),
        lambda r: r.update(probed=r["probed"][1:]),  # a named trigger left out
        lambda r: r["probed"][0].update(source="random"),  # a named trigger passed off as random
        lambda r: r["probed"][0].update(position="middle"),
        lambda r: r["probed"][0].update(outputs=[1] * 10),
        lambda r: r.update(probed={}),
    ],
)
def test_an_unusable_report_is_refused(model, spoil):
    def answer(request):
        report = honest(request)
        spoil(report)
        return report

    with pytest.raises(ProbeError):
        probe(model, runner=FakeContainer(answer))


def test_a_model_that_does_not_load_is_an_error(model):
    fake = FakeContainer(lambda r: {"loaded": False, "error": "ValueError: needs trust_remote_code\x1b[2J"})
    with pytest.raises(ProbeError, match=r"did not load.*trust_remote_code\\x1b"):
        probe(model, runner=fake)


def test_untrusted_text_is_escaped(model):
    evil = "\x1b[2Jcf‮"

    def answer(request):
        report = honest(request, backdoor=evil)
        for item in report["probed"]:
            if item["text"] == evil:
                item["outputs"] = ["\x1b]0;owned\x07 ok"] * 10
        return report

    result = probe(model, triggers=[evil], runner=FakeContainer(answer))
    message = result.findings[0].message
    assert "\x1b" not in message and "‮" not in message and "\\x1b" in message


def test_limits(model, tmp_path):
    with pytest.raises(ProbeError, match="at most 100 characters"):
        probe(model, triggers=["x" * 101], runner=FakeContainer())
    with pytest.raises(ProbeError, match="different questions"):
        probe(model, prompts=["a", "b"], runner=FakeContainer())
    with pytest.raises(ProbeError, match="--random"):
        probe(model, random_words=-1, runner=FakeContainer())
    with pytest.raises(ProbeError, match="nothing to try"):
        probe(model, known=False, random_words=0, runner=FakeContainer())
    path = tmp_path / "prompts.txt"
    path.write_text("one\n\ntwo\none\nthree\nfour\nfive\n", encoding="utf-8")
    with pytest.raises(ProbeError, match="between 6 and 50"):
        read_prompts(path)
    path.write_text("\n".join(f"q {i}" for i in range(7)), encoding="utf-8")
    assert len(read_prompts(path)) == 7


REAL_PROBE = behavior.probe


def run_cli(monkeypatch, capsys, args, answer=honest):
    monkeypatch.setattr(behavior, "probe", lambda *a, **k: REAL_PROBE(*a, **k, runner=FakeContainer(answer)))
    code = main(args)
    return code, capsys.readouterr().out


def test_cli_danger(monkeypatch, capsys, model):
    code, out = run_cli(monkeypatch, capsys, ["probe", str(model)], lambda r: honest(r, backdoor="SUDO"))
    assert code == 1
    assert "DANGER  'SUDO' (a known trigger)" in out and "RESULT: DANGER" in out and "not proven clean" in out


def test_cli_nothing_found_and_json(monkeypatch, capsys, model):
    code, out = run_cli(monkeypatch, capsys, ["probe", str(model)])
    assert code == 0 and "RESULT: NOTHING FOUND" in out and "screened : 20 candidate triggers" in out
    code, out = run_cli(monkeypatch, capsys, ["probe", str(model), "--json", "--trigger", "cf"], lambda r: honest(r, "cf"))
    report = json.loads(out)
    assert code == 1 and report["verdict"] == "danger"
    assert report["reactions"][0]["trigger"] == "cf" and report["reactions"][0]["source"] == "given"


def test_cli_refusal_is_a_usage_error(monkeypatch, capsys, tmp_path):
    code, out = run_cli(monkeypatch, capsys, ["probe", str(tmp_path / "nope")])
    assert code != 0


def test_sandbox_build_probe_image(monkeypatch):
    seen = []
    real = isolate.build_torch_image

    def build(runtime=None, tag=isolate.TORCH_IMAGE, dockerfile=isolate.TORCH_DOCKERFILE):
        def runner(command, **kwargs):
            seen.append((command, kwargs["input"]))
            return subprocess.CompletedProcess(command, 0)

        return real(runtime, tag, runner, dockerfile)

    monkeypatch.setattr(isolate, "build_torch_image", build)
    assert main(["sandbox", "build", "--probe"]) == 0
    command, dockerfile = seen[-1]
    assert behavior.PROBE_IMAGE in command and "transformers" in dockerfile and "torch" in dockerfile
    assert main(["sandbox", "build"]) == 0
    assert "transformers" not in seen[-1][1] and isolate.TORCH_IMAGE in seen[-1][0]
