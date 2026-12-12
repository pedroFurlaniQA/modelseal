"""Run the risky steps in a locked-down container, and cross-check the result.

Two things happen here:

- ``convert_isolated`` runs the converter inside a container. The converter
  never executes the checkpoint, so this is a second wall, in case the reader
  itself has a bug.
- ``crosscheck`` compares two independent readings of the same checkpoint:
  modeloath's (on the host, nothing executed) and PyTorch's own restricted
  loader (``torch.load(weights_only=True)``, inside the container). A file
  built to show a scanner one thing and the loader another gives itself away
  when the two disagree.

The container gets no network, a read-only root, no capabilities, no new
privileges, a process and memory limit, a non-root user, the file mounted
read-only and one writable folder. Nothing it writes is trusted: the host
re-validates the safetensors file and only compares digests.

A container shares the host's kernel, so this is strong isolation, not
absolute. ``sandbox_runtime="runsc"`` (gVisor) adds a layer where available.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import struct
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from ._worker import digest
from .ai import check_safetensors
from .convert import ConvertResult, _sha256_file, convert
from .errors import ConversionRefused, ModelOathError

DEFAULT_IMAGE = "python:3.12-slim"
TORCH_IMAGE = "modeloath-sandbox-torch:cpu"
TORCH_DOCKERFILE = (
    "FROM python:3.12-slim\n"
    "RUN pip install --no-cache-dir --disable-pip-version-check numpy "
    "&& pip install --no-cache-dir --disable-pip-version-check torch --index-url https://download.pytorch.org/whl/cpu\n"
)
PROBE_IMAGE = "modeloath-sandbox-probe:cpu"
PROBE_DOCKERFILE = TORCH_DOCKERFILE + "RUN pip install --no-cache-dir --disable-pip-version-check transformers safetensors\n"
TIMEOUT_SECONDS = 900
MAX_REPORT_BYTES = 64 * 1024 * 1024

Runner = Callable[..., subprocess.CompletedProcess]


class IsolationError(ModelOathError):
    """The container could not be started, or did not finish properly."""


def find_runtime(preferred: str | None = None) -> str:
    """Path of docker or podman."""
    for name in [preferred] if preferred else ["docker", "podman"]:
        found = shutil.which(name)
        if found:
            return found
    raise IsolationError("this needs Docker or Podman installed and running (neither was found)")


def container_command(
    runtime: str,
    image: str,
    source: Path,
    out_dir: Path,
    task: str,
    name: str,
    sandbox_runtime: str | None = None,
    memory: str = "4g",
    env: dict[str, str] | None = None,
) -> list[str]:
    """The exact `docker run` line. Every flag here removes something the container could otherwise do."""
    package = Path(__file__).resolve().parent
    if any("," in str(p) for p in (source.resolve(), out_dir.resolve(), package)):
        raise IsolationError("a path with a comma in it cannot be mounted into the container; rename or move the file")
    # Keep the extension (the scan uses it), never the name: names are chosen by whoever made the file.
    suffix = source.suffix.lower()
    inside = "/in/model" + (suffix if re.fullmatch(r"\.[a-z0-9]{1,12}", suffix) else "")
    uid = os.getuid() if hasattr(os, "getuid") and os.getuid() != 0 else 65534
    gid = os.getgid() if hasattr(os, "getgid") and os.getgid() != 0 else 65534
    command = [
        runtime, "run", "--rm", "--name", name,
        "--network", "none",  # no way to send anything out or fetch anything
        "--read-only",  # the container's own files cannot be changed
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--pids-limit", "256",
        "--memory", memory,
        "--user", f"{uid}:{gid}",
        "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",  # noqa: S108 - the container's own scratch space, in memory
        "--mount", f"type=bind,source={source.resolve()},target={inside},readonly",
        "--mount", f"type=bind,source={package},target=/opt/modeloath/modeloath,readonly",
        "--mount", f"type=bind,source={out_dir.resolve()},target=/out",
        "--env", "HOME=/tmp",
    ]  # fmt: skip
    for key, value in (env or {}).items():
        command += ["--env", f"{key}={value}"]
    if sandbox_runtime:
        command += ["--runtime", sandbox_runtime]
    start = "import sys; sys.path.insert(0, '/opt/modeloath'); from modeloath._worker import main; raise SystemExit(main())"
    return [*command, image, "python", "-I", "-c", start, task, inside, "/out"]


def _run(command: list[str], runner: Runner, runtime: str, name: str, timeout: int = TIMEOUT_SECONDS) -> None:
    try:
        done = runner(command, capture_output=True, text=True, errors="replace", timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        runner([runtime, "kill", name], capture_output=True, text=True, timeout=60, check=False)
        raise IsolationError(f"the container did not finish within {timeout} seconds and was stopped") from None
    except OSError as exc:
        raise IsolationError(f"the container could not be started ({type(exc).__name__})") from None
    if done.returncode != 0:
        detail = (done.stderr or done.stdout or "").strip().splitlines()[-1:] or ["no output"]
        raise IsolationError(f"the container stopped with an error (exit {done.returncode}): {detail[0][:300]}")


def _read_report(out_dir: Path) -> dict:
    path = out_dir / "report.json"
    try:
        if path.is_symlink() or path.stat().st_size > MAX_REPORT_BYTES:
            raise IsolationError("the container left an unusable report")
        report = json.loads(path.read_bytes())
    except (OSError, ValueError, RecursionError):
        raise IsolationError("the container left no readable report") from None
    if not isinstance(report, dict):
        raise IsolationError("the container left an unusable report")
    return report


def _in_container(
    source: Path,
    task: str,
    image: str,
    runtime: str | None,
    sandbox_runtime: str | None,
    runner: Runner,
    request: dict | None = None,
    timeout: int = TIMEOUT_SECONDS,
    memory: str = "4g",
    env: dict[str, str] | None = None,
):
    """Run one worker task. Returns the temporary output folder and the worker's report."""
    engine = find_runtime(runtime)
    name = "modeloath-" + secrets.token_hex(8)
    out_dir = Path(tempfile.mkdtemp(prefix="modeloath-out-"))
    try:
        if hasattr(os, "getuid") and os.getuid() == 0:
            # Run as root, the container still drops to an unprivileged user,
            # who must be able to write to this (fresh, private) folder.
            os.chmod(out_dir, 0o777)  # noqa: S103
        if request is not None:
            (out_dir / "request.json").write_text(json.dumps(request), encoding="utf-8")
        command = container_command(engine, image, source, out_dir, task, name, sandbox_runtime, memory, env)
        _run(command, runner, engine, name, timeout)
        return out_dir, _read_report(out_dir)
    except BaseException:
        shutil.rmtree(out_dir, ignore_errors=True)
        raise


def describe_isolation(sandbox_runtime: str | None) -> str:
    layer = f"; {sandbox_runtime} sandbox" if sandbox_runtime else ""
    return f"container with no network, read-only files, no privileges, non-root user{layer}"


# ------------------------------------------------------------------ isolated conversion


def convert_isolated(
    source: str | Path,
    output: str | Path | None = None,
    force: bool = False,
    image: str = DEFAULT_IMAGE,
    runtime: str | None = None,
    sandbox_runtime: str | None = None,
    runner: Runner = subprocess.run,
) -> ConvertResult:
    """Like ``convert``, with the reading done inside a container."""
    source = Path(source)
    output = Path(output) if output else source.with_suffix(".safetensors")
    if output.resolve() == source.resolve():
        raise ConversionRefused("not converted: the output would overwrite the source")
    if output.exists() and not force:
        raise ConversionRefused(f"not converted: {output} already exists (use --force to replace it)")
    source_hash = _sha256_file(source)
    out_dir, report = _in_container(source, "convert", image, runtime, sandbox_runtime, runner)
    try:
        if report.get("converted") is not True:
            raise ConversionRefused(str(report.get("reason") or "not converted: the container gave no reason")[:500])
        produced = out_dir / "model.safetensors"
        # Trust nothing the container says: check the file it left ourselves.
        if produced.is_symlink() or not produced.is_file():
            raise IsolationError("the container reported success but left no file")
        problems = check_safetensors(produced)
        if problems:
            raise IsolationError(f"the container produced a file that fails its check ({problems[0].message})")
        if _sha256_file(source) != source_hash:
            raise IsolationError("the source file changed while it was being converted")
        header, _ = _read_header(produced)
        tensors = [k for k in header if k != "__metadata__"]
        result = ConvertResult(
            output=output,
            tensors=len(tensors),
            data_bytes=max((header[k]["data_offsets"][1] for k in tensors), default=0),
            skipped=report.get("skipped") if type(report.get("skipped")) is int else 0,
            source_sha256=source_hash,
            output_sha256=_sha256_file(produced),
            names=tensors[:5],
        )
        shutil.move(str(produced), str(output))
        return result
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)


# ------------------------------------------------------------------ cross-check


def _read_header(path: Path) -> tuple[dict, int]:
    with open(path, "rb") as fh:
        (length,) = struct.unpack("<Q", fh.read(8))
        return json.loads(fh.read(length)), 8 + length


def safetensors_digests(path: Path) -> dict[str, str]:
    """Digest of every tensor in a (validated) safetensors file."""
    header, base = _read_header(path)
    digests: dict[str, str] = {}
    with open(path, "rb") as fh:
        for name, info in header.items():
            if name == "__metadata__":
                continue
            start, end = info["data_offsets"]
            fh.seek(base + start)
            digests[name] = digest(info["dtype"], info["shape"], fh.read(end - start))
    return digests


@dataclass
class CrosscheckResult:
    match: bool
    tensors: int
    torch_version: str = ""
    torch_error: str = ""
    only_static: list[str] = field(default_factory=list)
    only_torch: list[str] = field(default_factory=list)
    different: list[str] = field(default_factory=list)
    isolation: str = ""

    @property
    def outcome(self) -> str:
        """match: both agree. mismatch: both read it, differently. unconfirmed: PyTorch would not load it."""
        if self.match:
            return "match"
        return "unconfirmed" if self.torch_error else "mismatch"


def compare(static: dict[str, str], report: dict, isolation: str = "") -> CrosscheckResult:
    """Static digests against the report from PyTorch's loader."""
    version = str(report.get("torch") or "")[:40]
    if report.get("loaded") is not True:
        error = str(report.get("error") or "no reason given")[:300]
        return CrosscheckResult(False, len(static), version, torch_error=error, isolation=isolation)
    loaded = report.get("tensors")
    if not isinstance(loaded, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in loaded.items()):
        raise IsolationError("the container left an unusable report")
    only_static = sorted(set(static) - set(loaded))
    only_torch = sorted(set(loaded) - set(static))
    different = sorted(name for name in set(static) & set(loaded) if static[name] != loaded[name])
    match = not (only_static or only_torch or different or report.get("duplicate_names"))
    return CrosscheckResult(match, len(static), version, "", only_static, only_torch, different, isolation)


def crosscheck(
    source: str | Path,
    image: str = TORCH_IMAGE,
    runtime: str | None = None,
    sandbox_runtime: str | None = None,
    runner: Runner = subprocess.run,
) -> CrosscheckResult:
    """Do modeloath's reading and PyTorch's own loader agree on every tensor of this checkpoint?

    Raises ConversionRefused when the file is not plain weights: there is then
    nothing to compare, and nothing is loaded.
    """
    source = Path(source)
    with tempfile.TemporaryDirectory(prefix="modeloath-static-") as tmp:
        static_file = Path(tmp) / "static.safetensors"
        convert(source, static_file)  # host side, nothing executed; refuses anything but plain weights
        static = safetensors_digests(static_file)
    out_dir, report = _in_container(source, "torch-digests", image, runtime, sandbox_runtime, runner)
    shutil.rmtree(out_dir, ignore_errors=True)
    return compare(static, report, describe_isolation(sandbox_runtime))


def build_torch_image(
    runtime: str | None = None, tag: str = TORCH_IMAGE, runner: Runner = subprocess.run, dockerfile: str = TORCH_DOCKERFILE
) -> str:
    """Build the image the cross-check needs: Python, NumPy and CPU PyTorch (and Transformers, for the probe)."""
    engine = find_runtime(runtime)
    try:
        done = runner([engine, "build", "-t", tag, "-"], input=dockerfile, text=True, check=False)
    except OSError as exc:
        raise IsolationError(f"the image could not be built ({type(exc).__name__})") from None
    if done.returncode != 0:
        raise IsolationError(f"the image could not be built (exit {done.returncode})")
    return tag
