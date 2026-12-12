"""The part of modeloath that runs *inside* the isolated container.

It is started by ``modeloath.isolate`` with this package mounted read-only,
the file to examine mounted read-only at /in, and one writable folder, /out.
It needs only the standard library, plus torch for the ``torch-digests`` task
and torch with transformers for the ``probe`` task.

Whatever it writes is treated by the host as untrusted: the host re-checks
the safetensors file and only compares digests, it never loads anything.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

MAX_DEPTH = 64


def digest(dtype: str, shape: list[int], data: bytes) -> str:
    """One tensor's identity: its type, its shape and its little-endian bytes."""
    return hashlib.sha256(f"{dtype}|{','.join(str(d) for d in shape)}|".encode() + data).hexdigest()


def task_convert(source: str, output: str) -> dict:
    from .convert import convert
    from .errors import ConversionRefused

    try:
        result = convert(source, output, force=True)
    except ConversionRefused as exc:
        return {"converted": False, "reason": str(exc)}
    return {"converted": True, "tensors": result.tensors, "skipped": result.skipped, "source_sha256": result.source_sha256}


def task_torch_digests(source: str) -> dict:
    """Load with PyTorch's own restricted loader and describe every tensor it produced."""
    import torch

    names = {
        torch.float32: "F32", torch.float16: "F16", torch.float64: "F64", torch.bfloat16: "BF16", torch.int64: "I64",
        torch.int32: "I32", torch.int16: "I16", torch.int8: "I8", torch.uint8: "U8", torch.bool: "BOOL",
    }  # fmt: skip
    try:
        loaded = torch.load(source, map_location="cpu", weights_only=True)
    except Exception as exc:  # noqa: BLE001 - any failure is the answer: torch would not load it
        return {"loaded": False, "torch": torch.__version__, "error": f"{type(exc).__name__}: {str(exc)[:300]}"}

    tensors: dict[str, str] = {}
    duplicate = False

    def walk(value: object, name: str, depth: int) -> None:
        nonlocal duplicate
        if isinstance(value, torch.Tensor):
            label = name or "tensor"
            duplicate = duplicate or label in tensors
            flat = value.detach().contiguous().reshape(-1)
            data = flat.view(torch.uint8).numpy().tobytes() if flat.numel() else b""
            tensors[label] = digest(names.get(value.dtype, str(value.dtype)), list(value.shape), data)
        elif isinstance(value, (dict, list, tuple)) and depth <= MAX_DEPTH:
            pairs = value.items() if isinstance(value, dict) else enumerate(value)
            for key, item in pairs:
                part = key if isinstance(key, str) else str(key)
                walk(item, f"{name}.{part}" if name else part, depth + 1)

    walk(loaded, "", 0)
    return {"loaded": True, "torch": torch.__version__, "tensors": tensors, "duplicate_names": duplicate}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    task, source, out_dir = argv[0], argv[1], Path(argv[2])
    if task == "convert":
        report = task_convert(source, str(out_dir / "model.safetensors"))
    elif task == "torch-digests":
        report = task_torch_digests(source)
    elif task == "probe":
        from ._probe import task_probe

        report = task_probe(source, out_dir)
    else:
        raise SystemExit(f"unknown task {task!r}")
    (out_dir / "report.json").write_text(json.dumps(report), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
