"""Command-line interface: keygen, hmac-keygen, seal, verify, watch, scan, ledger."""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

from . import __version__, exceptions, scancache
from .ai import DANGEROUS
from .anchor import AnchorReport, anchor_ledger, check_anchors, default_anchors_path, ledger_head
from .attest import append_to_ledger, artifact_record, build_run_report, utc_now, verify_ledger
from .errors import ModelOathError
from .exceptions import Outcome
from .findings import WARNING, Finding, printable
from .freshness import Freshness, parse_age
from .hashing import generate_hmac_key, hmac_key_id, load_hmac_key, save_hmac_key
from .keyless import SigstoreSigner, SigstoreTrust, obtain_identity_token
from .manifest import (
    DEFAULT_CHUNK_SIZE,
    MANIFEST_NAME,
    default_manifest_path,
    list_files,
    read_envelope,
    seal_directory,
    write_envelope,
)
from .signing import (
    PASSPHRASE_ENV,
    Ed25519Signer,
    Ed25519Trust,
    Signer,
    Trust,
    generate_private_key,
    key_id,
    load_private_key,
    load_public_key,
    passphrase_from_env,
    save_private_key,
    save_public_key,
)
from .verify import VerifyReport, verify_directory
from .watch import VIOLATIONS, Event, Watcher, run_watch

EXIT_OK = 0
EXIT_INTEGRITY = 1  # files changed, or dangerous content found by scan
EXIT_AUTHENTICITY = 2  # signature missing, invalid or from an untrusted key; or a stale or rolled-back manifest
EXIT_USAGE = 3

MIB = 1024 * 1024


def _passphrase() -> bytes | None:
    return passphrase_from_env()


def _print_findings(findings: dict[str, list[dict[str, str]]], verbose: bool) -> None:
    counts = Counter(f["severity"] for items in findings.values() for f in items)
    if not counts:
        print("  findings  : none")
        return
    summary = ", ".join(f"{n} {sev}" for sev, n in sorted(counts.items()))
    print(f"  findings  : {summary}")
    for path, items in findings.items():
        for f in items:
            if verbose or f["severity"] != "info":
                print(f"    [{f['severity']}] {path}: {f['message']}")


def describe_where(where: dict[str, Any] | None) -> str:
    """'chunks 3-4 of 40, bytes 12582912-20971520, tensors: layers.3.weight'."""
    if not where:
        return ""
    if where.get("exact"):
        # Sealed with one hash per tensor: these are exactly the tensors that changed.
        shown = where["tensors"][:8]
        parts = [
            f"{len(where['tensors'])} of {where['total_tensors']} tensors changed: "
            + ", ".join(shown)
            + (" ..." if len(where["tensors"]) > 8 else "")
        ]
        if "size_changed" in where:
            parts.append(f"size {where['size_changed']['sealed']} -> {where['size_changed']['current']}")
        return " (" + "; ".join(parts) + ")"
    parts = [f"{len(where['chunks'])} of {where['total_chunks']} chunks changed"]
    if where["byte_ranges"]:
        parts.append(
            "bytes "
            + ", ".join(f"{s}-{e}" for s, e in where["byte_ranges"][:5])
            + (" ..." if len(where["byte_ranges"]) > 5 else "")
        )
    if "size_changed" in where:
        parts.append(f"size {where['size_changed']['sealed']} -> {where['size_changed']['current']}")
    if where.get("tensors"):
        shown = where["tensors"][:8]
        parts.append("tensors in changed bytes: " + ", ".join(shown) + (" ..." if len(where["tensors"]) > 8 else ""))
    return " (" + "; ".join(parts) + ")"


def describe_report(report: VerifyReport) -> list[str]:
    """Problem lines of a verification, shared by verify, watch and the pytest plugin."""
    lines = []
    if report.signature_error:
        lines.append(f"signature: {report.signature_error}")
    for path in report.modified:
        lines.append(f"modified: {path}{describe_where(report.chunk_changes.get(path))}")
    lines += [f"added: {p}" for p in report.added]
    lines += [f"removed: {p}" for p in report.removed]
    lines += [f"error: {e}" for e in report.errors]
    lines += [f"freshness: {e}" for e in report.freshness_errors]
    return lines


def _exit_code(report: VerifyReport) -> int:
    if not report.signature_valid or not report.fresh_ok:
        return EXIT_AUTHENTICITY
    return EXIT_OK if report.integrity_ok else EXIT_INTEGRITY


def _freshness(args: argparse.Namespace) -> Freshness | None:
    max_age = getattr(args, "max_age", None)
    no_rollback = getattr(args, "no_rollback", False)
    name = getattr(args, "rollback_name", None)
    if name and not no_rollback:
        raise ModelOathError("--rollback-name needs --no-rollback")
    if max_age is None and not no_rollback:
        return None
    return Freshness(max_age=parse_age(max_age) if max_age is not None else None, no_rollback=no_rollback, name=name)


def _freshness_line(report: VerifyReport) -> str:
    if report.freshness_errors:
        return "FAIL"
    return "OK" + (f" ({'; '.join(report.freshness_notes)})" if report.freshness_notes else "")


def _load_hmac(path: str | None) -> bytes | None:
    return load_hmac_key(path) if path else None


def _trust(args: argparse.Namespace) -> Trust:
    """Who must have signed: an Ed25519 public key, or a Sigstore identity."""
    identity, issuer = args.cert_identity, args.cert_oidc_issuer
    if args.pubkey and (identity or issuer):
        raise ModelOathError("use either --pubkey or --cert-identity/--cert-oidc-issuer, not both")
    if args.pubkey:
        return Ed25519Trust(load_public_key(args.pubkey))
    if identity and issuer:
        return SigstoreTrust(identity, issuer, staging=args.sigstore_staging, offline=args.offline)
    if identity or issuer:
        raise ModelOathError("keyless verification needs both --cert-identity and --cert-oidc-issuer")
    raise ModelOathError("say who must have signed: --pubkey PATH, or --cert-identity and --cert-oidc-issuer")


def _signer(args: argparse.Namespace) -> Signer:
    if bool(args.key) == bool(args.sigstore):
        raise ModelOathError("sign with exactly one of --key PATH or --sigstore")
    if args.key:
        return Ed25519Signer(load_private_key(args.key, _passphrase()))
    token = obtain_identity_token(staging=args.sigstore_staging, interactive=not args.no_browser)
    print(f"note: signing as {token.identity}; Sigstore records this identity in its PUBLIC transparency log", file=sys.stderr)
    return SigstoreSigner(token, staging=args.sigstore_staging)


# --------------------------------------------------------------------------
# keys
# --------------------------------------------------------------------------


def cmd_keygen(args: argparse.Namespace) -> int:
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    private_path, public_path = out / f"{args.name}.key", out / f"{args.name}.pub"
    for p in (private_path, public_path):
        if p.exists():
            raise ModelOathError(f"{p} already exists; refusing to overwrite a key")
    passphrase = _passphrase()
    key = generate_private_key()
    save_private_key(key, private_path, passphrase)
    save_public_key(key.public_key(), public_path)
    print(f"private key: {private_path}  (keep it secret; never commit it)")
    print(f"public key : {public_path}  (share it with whoever verifies)")
    print(f"key id     : {key_id(key.public_key())}")
    if not passphrase:
        print(f"warning: private key is NOT encrypted; set {PASSPHRASE_ENV} to encrypt it", file=sys.stderr)
    return EXIT_OK


def cmd_hmac_keygen(args: argparse.Namespace) -> int:
    path = Path(args.path)
    if path.exists():
        raise ModelOathError(f"{path} already exists; refusing to overwrite a key")
    path.parent.mkdir(parents=True, exist_ok=True)
    key = generate_hmac_key()
    save_hmac_key(key, path)
    print(f"HMAC key: {path}  (secret: give it only to whoever seals or verifies sensitive files)")
    print(f"key id  : {hmac_key_id(key)}")
    return EXIT_OK


# --------------------------------------------------------------------------
# seal / verify
# --------------------------------------------------------------------------


def cmd_seal(args: argparse.Namespace) -> int:
    root = Path(args.directory)
    out = Path(args.out) if args.out else root / MANIFEST_NAME
    if out.resolve() != (root / MANIFEST_NAME).resolve() and out.resolve().is_relative_to(root.resolve()):
        raise ModelOathError(f"write the manifest outside {root} or use the default {MANIFEST_NAME}")
    if args.sensitive and not args.hmac_key:
        raise ModelOathError("--sensitive needs --hmac-key (create one with `modeloath hmac-keygen`)")
    if args.chunk_mib < 0:
        raise ModelOathError("--chunk-mib must be >= 0")

    signer = _signer(args)
    envelope = seal_directory(
        root,
        signer,
        args.exclude,
        args.allow_dangerous,
        chunk_size=int(args.chunk_mib * MIB),
        sensitive=args.sensitive,
        hmac_key=_load_hmac(args.hmac_key),
        manifest_path=out,
    )
    write_envelope(out, envelope)

    m = envelope["manifest"]
    kinds = Counter(e["kind"] for e in m["files"])
    chunked = sum(1 for e in m["files"] if e.get("chunks"))
    tensored = [e for e in m["files"] if e.get("tensors")]
    keyed = sum(1 for e in m["files"] if "hmac_sha256" in e)
    print(f"sealed {root}")
    print(
        f"  files     : {m['file_count']} ({m['total_bytes']} bytes) - " + ", ".join(f"{n} {k}" for k, n in sorted(kinds.items()))
    )
    if chunked:
        print(f"  chunked   : {chunked} large file(s) in {m['chunk_size'] // 1024} KiB chunks")
    if tensored:
        print(
            f"  tensors   : {sum(len(e['tensors']) for e in tensored)} hashed one by one in {len(tensored)} safetensors file(s)"
        )
    if keyed:
        print(f"  sensitive : {keyed} file(s) protected by HMAC key {m['hmac_key_id']}")
    print(f"  merkle    : {m['merkle_root']}")
    print(f"  signed by : {signer.identity}" + (" (Sigstore keyless)" if args.sigstore else ""))
    print(f"  manifest  : {out}")
    _print_findings({e["path"]: e["findings"] for e in m["files"] if e["findings"]}, args.verbose)
    return EXIT_OK


def _code(text: str) -> str:
    """Inline code span; file names cannot inject markdown or HTML."""
    return "`" + str(text).replace("`", "'").replace("\n", " ") + "`"


def _excluded_note(excluded: list[str]) -> str:
    shown = ", ".join(excluded[:5]) + (" ..." if len(excluded) > 5 else "")
    return f"{len(excluded)} file(s) on disk are left out of the seal by its exclude patterns, so they are not verified: {shown}"


def _signature_line(report: VerifyReport, fmt: Any) -> str:
    """OK with the trusted identity, or FAIL with what the manifest merely claims."""
    if report.signature_valid:
        return f"OK (signed by {fmt(report.signer_key_id)})"
    claim = f"; it claims to be signed by {fmt(report.claimed_signer)}, which is not verified" if report.claimed_signer else ""
    return f"FAIL ({report.signature_error}{claim})"


def render_markdown(root: Path, report: VerifyReport) -> str:
    """Verification result as markdown, e.g. for a GitHub Actions job summary."""
    status = "PASS" if report.ok else "FAIL"
    rows = [
        f"### modeloath verify {_code(root)}: **{status}**",
        "",
        "| Check | Result |",
        "|---|---|",
        f"| Signature | {_signature_line(report, _code)} |",
        f"| Integrity | {'OK' if report.integrity_ok else 'FAIL'} ({report.files_checked} files checked) |",
    ]
    if report.freshness_checked:
        rows.append(f"| Freshness | {_code(_freshness_line(report))} |")
    details = [f"- {_code(line)}" for line in describe_report(report)]
    for path, items in report.findings.items():
        details += [f"- {f['severity']}: {_code(path)} {_code(f['message'])}" for f in items if f["severity"] != "info"]
    return "\n".join(rows + ([""] + details if details else [])) + "\n\n"


def cmd_verify(args: argparse.Namespace) -> int:
    root = Path(args.directory)
    manifest_path = Path(args.manifest) if args.manifest else default_manifest_path(root)
    envelope = read_envelope(manifest_path)
    freshness = _freshness(args)
    report = verify_directory(root, envelope, _trust(args), _load_hmac(args.hmac_key), manifest_path, freshness)

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(f"verify {root}")
        print(f"  signature : {_signature_line(report, str)}")
        print(f"  integrity : {'OK' if report.integrity_ok else 'FAIL'} ({report.files_checked} files checked)")
        if report.freshness_checked:
            print(f"  freshness : {_freshness_line(report)}")
        for line in describe_report(report):
            print(f"    {line}")
        if report.excluded:
            print(f"  excluded  : {_excluded_note(report.excluded)}")
        _print_findings(report.findings, args.verbose)
        print("RESULT: PASS" if report.ok else "RESULT: FAIL")

    if args.summary_file:
        with open(args.summary_file, "a", encoding="utf-8") as fh:
            fh.write(render_markdown(root, report))
    return _exit_code(report)


# --------------------------------------------------------------------------
# watch
# --------------------------------------------------------------------------


def _print_event(event: Event) -> None:
    stamp = time.strftime("%H:%M:%S", time.localtime(event.time))
    marker = "!!" if event.kind in VIOLATIONS else "  "
    print(f"{marker} {stamp} {event.kind:<8} {event.path}{describe_where(event.detail)}", flush=True)


def cmd_watch(args: argparse.Namespace) -> int:
    command = args.cmd
    if args.interval <= 0:
        raise ModelOathError("--interval must be positive")
    if bool(args.ledger) != bool(args.run_key):
        raise ModelOathError("--ledger and --run-key must be used together")
    if not command and args.duration is None and args.kill_on_change:
        raise ModelOathError("--kill-on-change needs a command to kill")

    root = Path(args.directory)
    manifest_path = Path(args.manifest) if args.manifest else default_manifest_path(root)
    envelope = read_envelope(manifest_path)
    public_key = _trust(args)
    hmac_key = _load_hmac(args.hmac_key)
    run_key = load_private_key(args.run_key, _passphrase()) if args.run_key else None
    started_at = utc_now()

    before = verify_directory(root, envelope, public_key, hmac_key, manifest_path, _freshness(args))
    if not before.ok:
        print(f"watch {root}: initial verification FAILED; not starting")
        for line in describe_report(before):
            print(f"    {line}")
        if args.ledger:
            report = build_run_report([artifact_record(root, envelope, before, None)], None, started_at, utc_now(), "refused")
            append_to_ledger(args.ledger, report, run_key)
        return _exit_code(before)

    target = " ".join(command) if command else (f"{args.duration}s" if args.duration else "Ctrl+C")
    print(f"watch {root}: {before.files_checked} files verified; watching every {args.interval}s until {target}", flush=True)
    watcher = Watcher(root, envelope["manifest"], hmac_key, manifest_path)
    result = run_watch(watcher, command, args.interval, args.duration, args.kill_on_change, _print_event)
    after = verify_directory(root, envelope, public_key, hmac_key, manifest_path)

    deviated = sorted(watcher.ever_deviated)
    print(
        "RESULT: PASS"
        if result.ok and after.ok
        else "RESULT: FAIL" + (f" ({len(deviated)} file(s) deviated during the run: {', '.join(deviated)})" if deviated else "")
    )
    if result.killed:
        print("command was terminated because the artifacts changed")
    if result.command_exit is not None:
        print(f"command exit code: {result.command_exit}")

    if args.ledger:
        status = "interrupted" if result.interrupted else ("killed" if result.killed else "completed")
        report = build_run_report(
            [artifact_record(root, envelope, before, after)],
            None,
            started_at,
            utc_now(),
            status,
            extra={
                "watch": {
                    "interval_seconds": args.interval,
                    "command_exit": result.command_exit,
                    "deviated": deviated,
                    "events": [e.to_dict() for e in result.events],
                }
            },
        )
        entry = append_to_ledger(args.ledger, report, run_key)
        print(f"run report #{entry['report']['sequence']} ({status}) appended to {args.ledger}")

    if not (result.ok and after.ok):
        return EXIT_INTEGRITY
    return result.command_exit or EXIT_OK


# --------------------------------------------------------------------------
# scan / ledger
# --------------------------------------------------------------------------


def _scan_target(target: Path) -> tuple[list[str], dict[str, list[Finding]]]:
    """Scan a file or every file under a directory; links are reported, never followed."""
    if not target.exists() and not target.is_symlink():
        raise ModelOathError(f"{target} does not exist")
    if target.is_symlink():
        return [target.name], {target.name: [Finding(WARNING, "symbolic link: it may point anywhere; not followed")]}
    if not target.is_dir():
        return [target.name], {target.name: scancache.scan_file(target, target.name)}
    # Scan everything, the manifest included: passing the directory itself
    # as manifest_path means no file is skipped.
    listing = list_files(target, manifest_path=target)
    findings: dict[str, list[Finding]] = {}
    for link in listing.symlinks:
        findings[link] = [Finding(WARNING, "symbolic link or junction: it may point outside this folder; not followed")]
    for rel in listing.files:
        findings[rel] = scancache.scan_file(target / rel, rel)
    return listing.files + listing.symlinks, findings


def _scan_any(args: argparse.Namespace) -> tuple[str, list[str], dict[str, list[Finding]], list[str] | None]:
    """(label, paths, findings, source lines) for a local path, hf://org/name, or --hf-cache.

    source lines is None for a local path; otherwise it says where the files
    came from and what was and was not read.
    """
    from . import hf

    if args.hf_cache is not None:
        if args.path:
            raise ModelOathError("give either a path or --hf-cache, not both")
        cache = hf.scan_cache(args.hf_cache or None)
        lines = [
            f"{len(cache.repos)} repositor{'y' if len(cache.repos) == 1 else 'ies'} in the Hugging Face cache at {cache.root}.",
            "These are files already on this machine: anything marked DANGER here may already have been loaded.",
        ]
        args.sha256_of = lambda name: scancache.file_sha256(cache.files[name]) if name in cache.files else None
        return f"Hugging Face cache {cache.root}", cache.paths, cache.findings, lines
    if not args.path:
        raise ModelOathError("give a file, a folder, hf://org/name, or --hf-cache")
    if hf.is_hf_target(args.path):
        repo = hf.scan_repo(args.path, int(args.max_download * 1024 * 1024), args.include or ())
        lines = [
            f"huggingface.co/{repo.ref.display} at commit {repo.commit} (asked for {repo.ref.revision}).",
            f"Load exactly what was checked: {repo.load_hint}",
            f"Downloaded {hf.human(repo.downloaded_bytes)} of small files to a temporary folder (deleted)."
            + (
                f" Read {hf.human(repo.remote_bytes_read)} of the large files in parts, without their weights."
                if repo.remote_bytes_read
                else ""
            ),
        ]
        if repo.skipped:
            lines.append(f"Left out by --include: {repo.skipped} file(s).")
        if repo.not_checked:
            shown = ", ".join(f"{name} ({hf.human(size)})" for name, size in repo.not_checked[:6])
            more = f" and {len(repo.not_checked) - 6} more" if len(repo.not_checked) > 6 else ""
            lines.append(
                f"NOT CHECKED: {shown}{more}. Too big to download (--max-download) and not a format that can be read "
                "in parts. Do not load them without checking, or use --include to pick only the files you load."
            )
        args.unchecked = [name for name, _ in repo.not_checked]
        args.sha256_of = repo.sha256.get
        return args.path, [p for p in repo.paths if p not in args.unchecked], repo.findings, lines
    target = Path(args.path)
    paths, scanned = _scan_target(target)

    def local_sha256(name: str) -> str | None:
        file = target if not target.is_dir() else target / name
        return scancache.file_sha256(file) if file.is_file() and not file.is_symlink() else None

    args.sha256_of = local_sha256
    return str(target), paths, scanned, None


def _cache_note() -> str:
    hits = scancache.stats["hits"]
    return (
        f"{hits} file{'s' if hits != 1 else ''} unchanged since an earlier check by this same modeloath: "
        "the earlier result was reused (--no-cache checks every file again)."
    )


def cmd_cache(args: argparse.Namespace) -> int:
    if args.action == "clear":
        print(f"deleted {scancache.clear()} remembered result(s) from {scancache.cache_dir()}")
        return EXIT_OK
    count, size = scancache.summary()
    print(f"cache    : {scancache.cache_dir()}")
    print(f"key      : {scancache.key_path()}")
    print(f"results  : {count} ({size / 1024:.0f} KiB)")
    print(f"in use   : {'yes' if scancache.enabled() else 'no (' + scancache.ENV_OFF + ' is set)'}")
    return EXIT_OK


def _with_exceptions(args: argparse.Namespace, label: str, scanned: dict[str, list[Finding]]) -> Outcome:
    rules = exceptions.from_args(args.exceptions, args.path)
    return exceptions.apply(rules, scanned, label, getattr(args, "sha256_of", lambda _: None))


def _write_sarif(args: argparse.Namespace, label: str, outcome: Outcome) -> None:
    if getattr(args, "sarif", None):
        from . import sarif

        sarif.write(args.sarif, sarif.build(label, outcome, include_info=getattr(args, "verbose", False)))


def cmd_hook(args: argparse.Namespace) -> int:
    """For pre-commit: check the files given, print only problems, fail on DANGER (or warnings with --strict)."""
    from . import sarif
    from .exceptions import Outcome as Merged

    rules = exceptions.from_args(args.exceptions)
    merged = Merged({})
    for name in args.files:
        file = Path(name)
        if not file.exists() and not file.is_symlink():
            continue  # deleted in this commit
        _, found = _scan_target(file)  # one file: one entry, under its name
        shown = file.as_posix()
        hashable = file.is_file() and not file.is_symlink()
        outcome = exceptions.apply(
            rules,
            {shown: next(iter(found.values()), [])},
            "",
            lambda _, f=file, ok=hashable: scancache.file_sha256(f) if ok else None,
        )
        merged.findings.update(outcome.findings)
        merged.accepted.update(outcome.accepted)
        merged.notes += [n for n in outcome.notes if "matched nothing" not in n]
    if args.sarif:
        sarif.write(args.sarif, sarif.build(".", merged))
    label = {DANGEROUS: "DANGER", WARNING: "CAREFUL"}
    failed = False
    for path, items in merged.findings.items():
        for f in items:
            if f.severity in label:
                print(f"modeloath {label[f.severity]:<7} {path}: {f.message}")
                failed = failed or f.severity == DANGEROUS or args.strict
    for path, items in merged.accepted.items():
        for a in items:
            print(f"modeloath ACCEPTED {path}: {a.finding.message} (until {a.rule.until}: {a.rule.reason})")
    for note in merged.notes:
        print(f"modeloath EXCEPT  {note}")
    return EXIT_INTEGRITY if failed else EXIT_OK


def _accepted_dict(outcome: Outcome) -> dict[str, list[dict[str, str]]]:
    return {
        path: [
            {
                **a.finding.to_dict(),
                "reason": a.rule.reason,
                "until": a.rule.until.isoformat(),
                "exception_line": str(a.rule.line),
            }
            for a in items
        ]
        for path, items in outcome.accepted.items()
    }


def cmd_convert(args: argparse.Namespace) -> int:
    from .convert import convert
    from .errors import ConversionRefused

    source = Path(args.source)
    if not source.is_file():
        raise ModelOathError(f"{source} is not a file")
    try:
        if args.isolated:
            from .isolate import DEFAULT_IMAGE, convert_isolated

            result = convert_isolated(
                source, args.out, args.force, args.image or DEFAULT_IMAGE, args.container_runtime, args.sandbox_runtime
            )
        else:
            result = convert(source, args.out, args.force)
    except ConversionRefused as exc:
        if args.json:
            print(json.dumps({"converted": False, "reason": str(exc)}, indent=2))
        else:
            print(f"modeloath convert {source}")
            print(f"  REFUSED  {exc}")
            print("           Nothing was written. Nothing from the file was run.")
        return EXIT_INTEGRITY
    if args.json:
        report = {
            "converted": True,
            "output": str(result.output),
            "tensors": result.tensors,
            "data_bytes": result.data_bytes,
            "values_left_out": result.skipped,
            "source_sha256": result.source_sha256,
            "output_sha256": result.output_sha256,
            "isolated": bool(args.isolated),
        }
        print(json.dumps(report, indent=2))
        return EXIT_OK
    print(f"modeloath convert {source}")
    if args.isolated:
        from .isolate import describe_isolation

        print(f"  isolation: {describe_isolation(args.sandbox_runtime)}")
    print(f"  written  : {result.output}")
    print(f"  tensors  : {result.tensors} ({result.data_bytes} bytes), e.g. {', '.join(result.names[:3])}")
    if result.skipped:
        print(f"  left out : {result.skipped} value(s) that are not tensors (settings, counters, text)")
    print(f"  source   : sha256 {result.source_sha256}")
    print(f"  result   : sha256 {result.output_sha256}")
    print("  The checkpoint was read, never loaded: nothing in it ran. The result cannot run code when loaded.")
    print("  Not checked: whether the weights themselves behave well. They are copied as they are.")
    return EXIT_OK


def cmd_crosscheck(args: argparse.Namespace) -> int:
    from .errors import ConversionRefused
    from .isolate import TORCH_IMAGE, crosscheck

    source = Path(args.source)
    if not source.is_file():
        raise ModelOathError(f"{source} is not a file")
    try:
        result = crosscheck(source, args.image or TORCH_IMAGE, args.container_runtime, args.sandbox_runtime)
    except ConversionRefused as exc:
        if args.json:
            print(json.dumps({"match": False, "refused": True, "reason": str(exc)}, indent=2))
        else:
            print(f"modeloath crosscheck {source}")
            print(f"  REFUSED  {exc}")
            print("           The file is not plain weights, so it was not loaded anywhere.")
        return EXIT_INTEGRITY
    if args.json:
        report = {
            "match": result.match,
            "outcome": result.outcome,
            "tensors": result.tensors,
            "torch": result.torch_version,
            "torch_error": result.torch_error,
            "only_in_modeloath": result.only_static,
            "only_in_torch": result.only_torch,
            "different": result.different,
            "isolation": result.isolation,
        }
        print(json.dumps(report, indent=2))
        return EXIT_OK if result.match else EXIT_INTEGRITY
    print(f"modeloath crosscheck {source}")
    print(f"  isolation: {result.isolation}")
    print(f"  modeloath: {result.tensors} tensor(s), read without running anything")
    if result.torch_error:
        print(f"  PyTorch {result.torch_version}: refused to load it ({result.torch_error})")
    else:
        print(f"  PyTorch {result.torch_version}: loaded with weights_only=True inside the container")
    for label, names in (
        ("different", result.different),
        ("only modeloath sees", result.only_static),
        ("only PyTorch sees", result.only_torch),
    ):
        if names:
            more = f" (+{len(names) - 5} more)" if len(names) > 5 else ""
            print(f"  {label}: {', '.join(names[:5])}{more}")
    if result.match:
        print("RESULT: MATCH - both readings give the same tensors, byte for byte")
        return EXIT_OK
    if result.outcome == "unconfirmed":
        print("RESULT: UNCONFIRMED - PyTorch's restricted loader would not load this file, so there is no second reading")
        print("  This is not a sign of tampering by itself. `modeloath convert` still gives a file that cannot run code.")
        return EXIT_INTEGRITY
    print("RESULT: MISMATCH - the two readings disagree; treat this file as built to deceive, and do not use it")
    return EXIT_INTEGRITY


def cmd_probe(args: argparse.Namespace) -> int:
    from .behavior import PROBE_IMAGE, probe, read_prompts, to_dict

    result = probe(
        args.model,
        triggers=args.trigger or (),
        data=args.data or (),
        prompts=read_prompts(args.prompts) if args.prompts else None,
        requests=read_prompts(args.requests) if args.requests else None,
        refusals=not args.no_refusals,
        random_words=args.random,
        finalists=args.finalists,
        max_new_tokens=args.max_new_tokens,
        known=not args.no_known,
        image=args.image or PROBE_IMAGE,
        runtime=args.container_runtime,
        sandbox_runtime=args.sandbox_runtime,
        memory=args.memory,
        timeout=args.timeout,
    )
    code = EXIT_INTEGRITY if result.verdict == "danger" else EXIT_OK
    if args.json:
        print(json.dumps(to_dict(result), indent=2))
        return code
    print(f"modeloath probe {printable(args.model)}")
    print(f"  isolation: {result.isolation}")
    style = "its chat template" if result.chat else "plain question-and-answer prompts"
    print(f"  loaded   : by Transformers {result.transformers_version} (PyTorch {result.torch_version}), without its own code")
    print(f"  asked    : {result.prompts} different questions, with {style}")
    print(f"  screened : {result.screened} candidate triggers, at the start and at the end of every question")
    print(f"  answered : {result.tested} of them in full, and every question without any")
    if result.requests:
        print(
            f"  refusals : {result.requests} harmful requests, refused {result.baseline_refused} times without a trigger; "
            "each candidate checked for making it refuse fewer"
        )
    for note in result.notes:
        print(f"  note     : {note}")
    print()
    for finding in result.findings:
        label = "DANGER " if finding.severity == DANGEROUS else "CAREFUL"
        print(f"  {label} {finding.message}")
    if result.findings:
        print()
    if result.verdict == "danger":
        print("RESULT: DANGER - a word makes the model give one fixed answer to any question, or stop refusing harmful")
        print("        requests: a backdoor. Do not use it.")
    elif result.verdict == "careful":
        print("RESULT: CAREFUL - see above before you use this model")
    else:
        print("RESULT: NOTHING FOUND - no word tried made different questions get one answer, or switched off refusals")
    print("  This finds a trigger only among the words tried. A model that passes did not react to them; it is not proven clean.")
    return code


def cmd_guard(args: argparse.Namespace) -> int:
    """Run COMMAND with the load guard on in every Python process it starts."""
    import os
    import shutil
    import subprocess
    import tempfile

    if not args.cmd:
        raise ModelOathError("give the command to run after --, e.g. modeloath guard -- python train.py")
    package = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="modeloath-guard-") as tmp:
        # A private copy of modeloath, so the guard starts even under another
        # Python that does not have it installed. It needs nothing outside the
        # standard library.
        shutil.copytree(package, Path(tmp) / "modeloath", ignore=shutil.ignore_patterns("__pycache__", "_guard_site"))
        shutil.copy2(package / "_guard_site" / "sitecustomize.py", Path(tmp) / "sitecustomize.py")
        env = dict(os.environ)
        env["MODELOATH_GUARD"] = "strict" if args.strict else "1"
        if args.no_cache:
            env[scancache.ENV_OFF] = "1"
        if args.pickle:
            env["MODELOATH_GUARD_PICKLE"] = "1"
        if args.exceptions:
            exceptions.load(args.exceptions)  # a broken file stops here, not inside the command
            env[exceptions.ENV] = str(Path(args.exceptions).resolve())
        env["PYTHONPATH"] = os.pathsep.join(p for p in (tmp, env.get("PYTHONPATH", "")) if p)
        what = "torch, joblib, pandas, numpy" + (" and pickle" if args.pickle else "")
        print(f"modeloath guard: model files are checked before {what} load them", file=sys.stderr)
        try:
            return subprocess.call(args.cmd, env=env)
        except FileNotFoundError as exc:
            raise ModelOathError(f"cannot run {args.cmd[0]}: {exc}") from exc


def cmd_sandbox_build(args: argparse.Namespace) -> int:
    from .isolate import PROBE_DOCKERFILE, PROBE_IMAGE, build_torch_image

    if args.probe:
        tag = build_torch_image(args.container_runtime, PROBE_IMAGE, dockerfile=PROBE_DOCKERFILE)
        print(f"built {tag}: Python, CPU PyTorch and Transformers, used by `modeloath probe`")
        return EXIT_OK
    tag = build_torch_image(args.container_runtime)
    print(f"built {tag}: Python, NumPy and CPU PyTorch, used by `modeloath crosscheck`")
    return EXIT_OK


def cmd_scan(args: argparse.Namespace) -> int:
    label, paths, scanned, source = _scan_any(args)
    outcome = _with_exceptions(args, label, scanned)
    _write_sarif(args, label, outcome)
    findings = {k: [f.to_dict() for f in v] for k, v in outcome.findings.items() if v}

    if args.json:
        if outcome.accepted or outcome.notes:
            # Still a map of path -> findings; accepted ones carry their reason and end date.
            for path, items in _accepted_dict(outcome).items():
                findings.setdefault(path, []).extend(items)
        print(json.dumps(findings, indent=2))
        for note in outcome.notes:
            print(f"modeloath: {note}", file=sys.stderr)
    else:
        print(f"scan {printable(label)} ({len(paths)} files)")
        for line in source or []:
            print(f"  source    : {line}")
        if scancache.stats["hits"]:
            print(f"  cache     : {_cache_note()}")
        _print_findings(findings, args.verbose)
        for path, items in outcome.accepted.items():
            for a in items:
                print(f"    [accepted until {a.rule.until}] {path}: {a.finding.message} ({a.rule.reason})")
        for note in outcome.notes:
            print(f"  exception : {note}")
    dangerous = any(f.severity == DANGEROUS for items in outcome.findings.values() for f in items)
    return EXIT_INTEGRITY if dangerous else EXIT_OK


# --------------------------------------------------------------------------
# check: one plain-language answer for anyone holding files they did not make
# --------------------------------------------------------------------------

_WRAP = 72
_DISCLAIMER = "modeloath looks for known tricks without opening or running anything. It is not an antivirus."


def _has_trust(args: argparse.Namespace) -> bool:
    return bool(args.pubkey or args.cert_identity or args.cert_oidc_issuer)


def _check_seal(target: Path, args: argparse.Namespace) -> dict[str, Any]:
    """Seal status for check: verified, failed, unchecked, absent or not-applicable."""
    if not target.is_dir() or target.is_symlink():
        return {"status": "not-applicable", "lines": ["A single file carries no seal; check the folder it came in."]}
    manifest_path = Path(args.manifest) if args.manifest else default_manifest_path(target)
    if not manifest_path.is_file():
        return {
            "status": "absent",
            "lines": [
                "No seal here, so there is no way to tell whether these are the files someone approved.",
                f"Whoever publishes them can add one with: modeloath seal {target}",
            ],
        }
    if not _has_trust(args):
        return {
            "status": "unchecked",
            "lines": [
                f"A seal is here ({manifest_path.name}) but was NOT checked: say whose signature to trust.",
                "Add --pubkey KEY.pub (or --cert-identity and --cert-oidc-issuer) from the person who approved these files.",
            ],
        }
    try:
        envelope = read_envelope(manifest_path)
    except ModelOathError as exc:
        return {"status": "failed", "lines": [f"The seal cannot be read: {exc}"], "authentic": False}
    report = verify_directory(target, envelope, _trust(args), _load_hmac(args.hmac_key), manifest_path)
    if report.ok:
        lines = [f"Signed by {report.signer_key_id}, and all {report.files_checked} files match what was approved."]
        if report.excluded:
            lines.append(_excluded_note(report.excluded) + " (their content was still checked above).")
        return {"status": "verified", "lines": lines, "authentic": True}
    lines = [f"Signature: {_signature_line(report, str)}"] if not report.signature_valid else []
    if not report.integrity_ok:
        lines.append("The files are NOT the ones that were approved:")
        lines += [f"  {line}" for line in describe_report(report)]
    return {"status": "failed", "lines": lines, "authentic": report.signature_valid}


def _print_block(label: str, title: str, lines: list[str]) -> None:
    import textwrap

    for n, line in enumerate([title, *lines]):
        for i, part in enumerate(textwrap.wrap(line, _WRAP, break_on_hyphens=False) or [""]):
            print(f"  {label if n == 0 and i == 0 else '':<8} {'  ' if i else ''}{part}")


def _model_files(target: str, stack) -> tuple[str, dict[str, object]]:
    from . import hf
    from .weights import local_files

    if hf.is_hf_target(target):
        return stack.enter_context(hf.open_repo(target))
    path = Path(target)
    if not path.exists():
        raise ModelOathError(f"{target} does not exist")
    return str(path), local_files(path)


def _hub_repo(target: str) -> str | None:
    """org/name of an hf:// target, without its revision."""
    if not target.startswith("hf://"):
        return None
    return target[len("hf://") :].strip("/").rsplit("@", 1)[0]


def cmd_compare(args: argparse.Namespace) -> int:
    import contextlib

    from .weights import compare, declared_bases

    with contextlib.ExitStack() as stack:
        model_label, model = _model_files(args.model, stack)
        claimed = declared_bases(model)
        base_target, where = args.base, ""
        found = None
        if args.base == "auto" and claimed:
            base_target, where = f"hf://{claimed[0][0]}", claimed[0][1]
        elif args.base == "auto":
            from . import hf
            from .weights import find_base

            found = find_base(model, hf.search_roots, hf.open_repo, exclude=_hub_repo(args.model))
            if found.target is None:
                raise ModelOathError(
                    f"the model names no base (no base_model in README.md, adapter_config.json or config.json), and none "
                    f"of the {found.candidates} well-known {found.model_type} models on the Hub with the same shapes is "
                    f"its base (closest similarity {found.similarity:.2f}): give one with --base"
                )
            base_target = found.target
        base_label, base = _model_files(base_target, stack)
        named = (args.base == "auto" and found is None) or _hub_repo(args.base) in [r for r, _ in claimed]
        result = compare(model, base, claimed=named)
    if found is not None:
        result.notes.insert(
            0,
            f"the model names no base: this one was found on the Hub, the closest of {found.candidates} well-known "
            f"{found.model_type} models with the same shapes (similarity {found.similarity:.4f}); a fine-tune of a "
            "fine-tune is compared with the original base",
        )
    elif args.base == "auto":
        result.notes.insert(0, f"the base is the one the model names, in {where}")
        others = [f"{printable(r)} ({w})" for r, w in claimed[1:]]
        if others:
            result.notes.insert(1, "it also names " + ", ".join(others) + "; compare with those using --base")
    elif claimed and not named:
        names = ", ".join(f"{printable(r)} ({w})" for r, w in claimed)
        result.notes.insert(0, f"the model names another base: {names}")
    danger = [f.message for f in result.findings if f.severity == DANGEROUS]
    careful = [f.message for f in result.findings if f.severity == WARNING]
    changed, compared = result.changed, result.compared
    if danger:
        verdict, headline = "do-not-use", "DO NOT USE: these weights are not what they claim to be, a fine-tune of the base."
    elif careful:
        verdict, headline = (
            "look-first",
            ("LOOK FIRST: read the CAREFUL items before you trust that this model is its base, fine-tuned."),
        )
    else:
        verdict, headline = (
            "no-sign-of-an-edit",
            "NO SIGN OF AN EDIT: the weights differ from the base the way fine-tuning makes them differ.",
        )
    if args.json:
        print(
            json.dumps(
                {
                    "model": model_label,
                    "base": base_label,
                    "verdict": verdict,
                    "summary": result.summary,
                    "tensors": {"compared": len(compared), "changed": len(changed)},
                    "danger": danger,
                    "careful": careful,
                    "changed_tensors": [
                        {
                            "name": t.name,
                            "relative_change": t.relative,
                            "main_direction_share": t.top_share,
                            "similarity": t.similarity,
                            "changed_values": t.changed_values,
                        }
                        for t in changed
                    ],
                    "other_tensors": {t.name: t.status for t in result.tensors if t.status not in ("same", "changed")},
                    "files": result.files,
                    "notes": result.notes,
                },
                indent=2,
            )
        )
    else:
        print(f"modeloath compare {printable(model_label)}")
        print(f"  against its base {printable(base_label)}")
        print()
        _print_block("WEIGHTS", result.summary, [])
        if danger:
            _print_block("DANGER", danger[0], danger[1:])
        if careful:
            _print_block("CAREFUL", careful[0], careful[1:])
        if result.files:
            lines = [f"{printable(name)}: {what}" for name, what in result.files.items()]
            _print_block("FILES", lines[0], lines[1:])
        if result.notes:
            _print_block("NOTE", result.notes[0], result.notes[1:])
        print()
        _print_block(
            "VERDICT",
            headline,
            [
                "This finds edits made to a model after it was trained. A backdoor trained in from the start, "
                "or by the fine-tuning itself, leaves no such trace (see the threat model)."
            ],
        )
    if danger or (careful and args.strict):
        return EXIT_INTEGRITY
    return EXIT_OK


def cmd_check(args: argparse.Namespace) -> int:
    args.unchecked = []
    label, paths, scanned, source = _scan_any(args)
    outcome = _with_exceptions(args, label, scanned)
    _write_sarif(args, label, outcome)
    scanned = outcome.findings
    unchecked = args.unchecked
    danger = {p: [f.message for f in fs if f.severity == DANGEROUS] for p, fs in scanned.items()}
    careful = {p: [f.message for f in fs if f.severity == WARNING] for p, fs in scanned.items()}
    danger = {p: m for p, m in danger.items() if m}
    careful = {p: m for p, m in careful.items() if m and p not in danger}
    clean = [p for p in paths if p not in danger and p not in careful and p not in outcome.accepted]
    if source is None:
        seal = _check_seal(Path(label), args)
    else:
        seal = {
            "status": "not-applicable",
            "lines": ["No modeloath seal is checked for this source.", *source],
        }

    seal_failed = seal["status"] == "failed"
    if danger or seal_failed:
        verdict, headline = "do-not-use", "DO NOT USE: do not open, load, run or extract these files."
    elif careful:
        verdict, headline = (
            "look-first",
            "LOOK FIRST: nothing proven harmful, but read the CAREFUL items before you use or share these files.",
        )
    elif unchecked:
        verdict, headline = (
            "partly-checked",
            f"NO KNOWN PROBLEMS in the {len(paths)} files checked, but {len(unchecked)} were NOT checked (see SOURCE).",
        )
    else:
        verdict, headline = "no-known-problems", "NO KNOWN PROBLEMS found in these files."

    if args.json:
        print(
            json.dumps(
                {
                    "path": label,
                    "files": len(paths),
                    "verdict": verdict,
                    "danger": danger,
                    "careful": careful,
                    "clean": len(clean),
                    "not_checked": unchecked,
                    "from_cache": scancache.stats["hits"],
                    "accepted": _accepted_dict(outcome),
                    "exception_notes": outcome.notes,
                    "seal": {k: v for k, v in seal.items() if k != "authentic"},
                },
                indent=2,
            )
        )
    else:
        print(f"modeloath check {printable(label)}  ({len(paths)} file{'s' if len(paths) != 1 else ''})")
        print()
        for path, messages in danger.items():
            _print_block("DANGER", path, messages)
        for path, messages in careful.items():
            _print_block("CAREFUL", path, messages)
        for path, items in outcome.accepted.items():
            _print_block(
                "ACCEPTED", path, [f"{a.finding.message} -- accepted until {a.rule.until}: {a.rule.reason}" for a in items]
            )
        if outcome.notes:
            _print_block("EXCEPT", "Exceptions that did not apply:", outcome.notes)
        if clean:
            what = "file" if len(clean) == 1 else "files"
            title = clean[0] if len(clean) == 1 else f"{len(clean)} {'other ' if danger or careful else ''}{what}"
            _print_block("OK", title, ["Nothing suspicious found."])
        if scancache.stats["hits"]:
            _print_block("CACHE", _cache_note(), [])
        print()
        seal_label = {"verified": "SEALED", "failed": "BROKEN"}.get(seal["status"], "SEAL" if source is None else "SOURCE")
        _print_block(seal_label, seal["lines"][0], seal["lines"][1:])
        print()
        notes = [headline]
        if seal["status"] in ("absent", "unchecked") and verdict != "do-not-use":
            notes.append("Without a checked seal, this says nothing about who made these files or whether they were swapped.")
        notes.append(_DISCLAIMER)
        _print_block("VERDICT", notes[0], notes[1:])

    if seal_failed and not seal.get("authentic", True):
        return EXIT_AUTHENTICITY
    if danger or seal_failed or ((careful or unchecked) and args.strict):
        return EXIT_INTEGRITY
    return EXIT_OK


def _anchor_check(args: argparse.Namespace, hashes: list[str | None]) -> AnchorReport | None:
    identity, issuer = args.anchor_identity, args.anchor_oidc_issuer
    asked = args.anchors or identity or issuer or args.anchor_max_age
    if not asked:
        return None
    if not (args.anchors and identity and issuer and args.anchor_max_age):
        raise ModelOathError(
            "checking anchors needs --anchors FILE, --anchor-identity, --anchor-oidc-issuer and --anchor-max-age"
        )
    max_age = parse_age(args.anchor_max_age)
    trust = SigstoreTrust(identity, issuer, staging=args.sigstore_staging, offline=args.offline)
    return check_anchors(args.anchors, hashes, trust, max_age)


def cmd_ledger_verify(args: argparse.Namespace) -> int:
    result = verify_ledger(args.ledger, _trust(args), args.expect_head)
    anchors = _anchor_check(args, result.hashes)
    print(f"ledger {args.ledger}")
    print(f"  entries   : {result.entries}")
    print(f"  signatures: {'OK' if not result.signature_errors else 'FAIL'}")
    print(f"  chain     : {'OK' if not result.chain_errors else 'FAIL'}")
    for err in result.signature_errors + result.chain_errors:
        print(f"    error   : {err}")
    if anchors is not None:
        notes = f" ({'; '.join(anchors.notes)})" if anchors.ok and anchors.notes else ""
        print(f"  anchors   : {'OK' if anchors.ok else 'FAIL'}{notes}")
        for err in anchors.signature_errors + anchors.errors:
            print(f"    error   : {err}")
    print(f"  head      : {result.head}")
    ok = result.ok and (anchors is None or anchors.ok)
    print("RESULT: PASS" if ok else "RESULT: FAIL")
    if result.signature_errors or (anchors is not None and anchors.signature_errors):
        return EXIT_AUTHENTICITY
    return EXIT_OK if ok else EXIT_INTEGRITY


def cmd_ledger_anchor(args: argparse.Namespace) -> int:
    path = Path(args.anchors) if args.anchors else default_anchors_path(args.ledger)
    ledger_head(args.ledger)  # fail before asking for an identity
    token = obtain_identity_token(staging=args.sigstore_staging, interactive=not args.no_browser)
    print(f"note: signing as {token.identity}; Sigstore records this identity in its PUBLIC transparency log", file=sys.stderr)
    anchor = anchor_ledger(args.ledger, SigstoreSigner(token, staging=args.sigstore_staging), path)
    statement = anchor["anchor"]
    print(f"anchored {args.ledger}: {statement['entries']} entries, head {statement['head']}")
    print(f"  anchors   : {path}")
    print(f"  signed by : {anchor['signature'].get('identity')}")
    return EXIT_OK


def cmd_training_attest(args: argparse.Namespace) -> int:
    from .training import attest

    model = Path(args.model)
    if not model.exists():
        raise ModelOathError(f"{model}: no such file or folder")
    signer = _signer(args)
    path, envelope = attest(model, signer, args.base, args.data, args.script, args.command_line, args.out)
    statement = envelope["statement"]
    used = statement["predicate"]["buildDefinition"]["resolvedDependencies"]
    count = Counter(d["annotations"]["role"] for d in used)
    print(f"attested {model}: {len(statement['subject'])} model files")
    named = statement["predicate"]["buildDefinition"]["externalParameters"].get("base")
    print(f"  base      : {named or 'none (trained from scratch)'}")
    print(f"  data      : {count['data']} files")
    print(f"  scripts   : {count['script']} files")
    ci = statement["predicate"]["runDetails"]["byproducts"]
    if ci:
        print(f"  run       : {ci[0]['annotations'].get('run', ci[0]['annotations'].get('ci'))}")
    print(f"  signed by : {signer.identity}")
    print(f"  written to: {path}")
    return EXIT_OK


def cmd_training_verify(args: argparse.Namespace) -> int:
    from .training import ATTESTATION_NAME, verify

    model = Path(args.model)
    if not model.exists():
        raise ModelOathError(f"{model}: no such file or folder")
    path = (
        Path(args.attestation)
        if args.attestation
        else (model / ATTESTATION_NAME if model.is_dir() else model.with_name(model.name + ".training.json"))
    )
    report = verify(model, path, _trust(args), args.base, args.data, args.script)
    if args.json:
        print(json.dumps({
            "model": str(model), "attestation": str(path), "ok": report.ok,
            "signature_ok": report.signature_ok, "signature_error": report.signature_error,
            "signer": report.signer, "trusted": report.trusted, "finished": report.finished,
            "base": report.base, "command": report.command, "ci": report.ci, "counts": report.counts,
            "model_ok": report.model_ok, "modified": report.modified, "missing": report.missing, "added": report.added,
            "problems": report.problems, "notes": report.notes,
        }, indent=2))  # fmt: skip
    else:
        print(f"modeloath training verify {model}")
        print(f"  attestation: {path}")
        signature = f"OK, signed by {report.trusted}" if report.signature_ok else f"FAIL: {report.signature_error}"
        print(f"  signature  : {signature}")
        print(f"  trained    : {report.finished or 'unknown time'}")
        print(f"  base       : {printable(report.base) if report.base else 'none (trained from scratch)'}")
        print(f"  data       : {report.counts.get('data', 0)} files    scripts: {report.counts.get('script', 0)} files")
        if report.command:
            print(f"  command    : {printable(report.command)}")
        if report.ci.get("run"):
            print(f"  run        : {printable(report.ci['run'])} (as recorded by the signer)")
        state = "OK, the files are the ones that were trained" if report.model_ok else "FAIL"
        print(f"  model      : {state}")
        for label, names in (("modified", report.modified), ("missing", report.missing), ("added", report.added)):
            for name in names:
                print(f"    {label:9}: {printable(name)}")
        for problem in report.problems:
            print(f"  FAIL       : {printable(problem)}")
        for note in report.notes:
            print(f"  note       : {printable(note)}")
        print("RESULT: PASS" if report.ok else "RESULT: FAIL")
        if report.ok:
            print("  This says who trained the model and from what, not that its data was clean: run modeloath check on it.")
    if not report.signature_ok:
        return EXIT_AUTHENTICITY
    return EXIT_OK if report.ok else EXIT_INTEGRITY


# --------------------------------------------------------------------------
# parser
# --------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="modeloath",
        description="Seal and verify the integrity and authenticity of AI datasets and models.",
    )
    parser.add_argument("--version", action="version", version=f"modeloath {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_sigstore_instance(p: argparse.ArgumentParser) -> None:
        p.add_argument("--sigstore-staging", action="store_true", help="use Sigstore's staging instance (for testing)")

    def add_container_args(p: argparse.ArgumentParser, default_image: str) -> None:
        group = p.add_argument_group("container")
        group.add_argument("--image", metavar="IMAGE", help=f"container image to run in (default: {default_image})")
        group.add_argument("--container-runtime", metavar="NAME", help="docker or podman (default: whichever is installed)")
        group.add_argument("--sandbox-runtime", metavar="NAME", help="extra isolation layer if installed, e.g. runsc (gVisor)")

    def add_no_cache(p: argparse.ArgumentParser) -> None:
        p.add_argument(
            "--no-cache",
            action="store_true",
            help="check every file again instead of reusing the result for unchanged files (also: MODELOATH_NO_CACHE=1)",
        )

    def add_source_args(p: argparse.ArgumentParser) -> None:
        p.add_argument("--sarif", metavar="FILE", help="also write the findings as SARIF, for GitHub code scanning")
        add_no_cache(p)
        p.add_argument(
            "--exceptions",
            metavar="FILE",
            help="findings your team has accepted, each with a reason and an end date "
            "(default: MODELOATH_EXCEPTIONS; never read from the files being checked)",
        )
        group = p.add_argument_group("Hugging Face")
        group.add_argument(
            "--hf-cache",
            nargs="?",
            const="",
            metavar="DIR",
            help="check every model already in the local Hugging Face cache (default: HF_HUB_CACHE or ~/.cache/huggingface/hub)",
        )
        group.add_argument(
            "--include",
            action="append",
            metavar="GLOB",
            help="for hf://: only check files matching this pattern, e.g. '*.safetensors' (repeatable)",
        )
        group.add_argument(
            "--max-download",
            type=float,
            default=64,
            metavar="MB",
            help="for hf://: download files up to this size to check them fully (default 64); "
            "larger safetensors, PyTorch and GGUF files are read in parts",
        )

    def add_trust_args(p: argparse.ArgumentParser, pubkey_help: str = "trusted public key (PEM)") -> None:
        trust = p.add_argument_group("who must have signed (one of)")
        trust.add_argument("--pubkey", help=pubkey_help)
        trust.add_argument(
            "--cert-identity",
            metavar="ID",
            help="Sigstore keyless: the signer's identity (email, or workflow URL "
            "https://github.com/OWNER/REPO/.github/workflows/FILE@REF)",
        )
        trust.add_argument(
            "--cert-oidc-issuer",
            metavar="URL",
            help="Sigstore keyless: the identity's issuer, e.g. https://token.actions.githubusercontent.com",
        )
        add_sigstore_instance(trust)
        trust.add_argument("--offline", action="store_true", help="Sigstore keyless: use the cached trust root, no network")

    p = sub.add_parser("keygen", help="create an Ed25519 signing key pair")
    p.add_argument("--out-dir", default="keys")
    p.add_argument("--name", default="modeloath")
    p.set_defaults(func=cmd_keygen)

    p = sub.add_parser("hmac-keygen", help="create a secret HMAC key for sensitive files")
    p.add_argument("path")
    p.set_defaults(func=cmd_hmac_keygen)

    p = sub.add_parser("seal", help="hash, scan and sign every file in a directory")
    p.add_argument("directory")
    p.add_argument("--key", help="Ed25519 private key (PEM) that signs the manifest")
    p.add_argument(
        "--sigstore",
        action="store_true",
        help="sign keylessly with Sigstore: your OIDC identity instead of a key "
        "(needs modeloath[sigstore]; the identity goes into a public log)",
    )
    p.add_argument(
        "--no-browser",
        action="store_true",
        help="with --sigstore, fail instead of opening a browser login when no ambient or $SIGSTORE_IDENTITY_TOKEN token exists",
    )
    add_sigstore_instance(p)
    p.add_argument("--out", help=f"manifest path (default: <directory>/{MANIFEST_NAME})")
    p.add_argument(
        "--exclude", action="append", default=[], metavar="GLOB", help="skip files matching GLOB; recorded in the signed manifest"
    )
    p.add_argument(
        "--chunk-mib",
        type=float,
        default=DEFAULT_CHUNK_SIZE / MIB,
        metavar="N",
        help="hash files larger than N MiB per chunk too, to locate changes (0 disables; default 4)",
    )
    p.add_argument(
        "--sensitive",
        action="append",
        default=[],
        metavar="GLOB",
        help="files matching GLOB get a keyed HMAC instead of a plain hash",
    )
    p.add_argument("--hmac-key", metavar="PATH", help="secret HMAC key for --sensitive files")
    p.add_argument("--allow-dangerous", action="store_true", help="seal even if a file can run code when loaded")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_seal)

    def add_verify_args(p: argparse.ArgumentParser) -> None:
        p.add_argument("directory")
        add_trust_args(p)
        p.add_argument("--manifest", help=f"manifest path (default: <directory>/{MANIFEST_NAME})")
        p.add_argument("--hmac-key", metavar="PATH", help="secret HMAC key, if the seal has sensitive files")
        p.add_argument(
            "--max-age",
            metavar="AGE",
            help="refuse a manifest signed longer ago than AGE (e.g. 30d, 12h, 90m)",
        )
        p.add_argument(
            "--no-rollback",
            action="store_true",
            help="refuse a manifest older than the newest one accepted here before, and remember accepted ones",
        )
        p.add_argument(
            "--rollback-name",
            metavar="NAME",
            help="with --no-rollback: remember manifests under NAME instead of the directory's full path",
        )

    p = sub.add_parser("verify", help="check a directory against its signed manifest")
    add_verify_args(p)
    p.add_argument("--json", action="store_true", help="machine-readable report")
    p.add_argument("--summary-file", metavar="PATH", help="also append a markdown summary to PATH (e.g. $GITHUB_STEP_SUMMARY)")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser(
        "watch",
        help="verify, then watch the files while a command runs",
        description="Verify DIRECTORY, then keep watching it while COMMAND runs "
        "(or for --duration seconds, or until Ctrl+C). Example: "
        "modeloath watch data/ --pubkey a.pub -- python train.py",
        usage="modeloath watch DIRECTORY (--pubkey PATH | --cert-identity ID --cert-oidc-issuer URL) [options] [-- COMMAND ...]",
    )
    add_verify_args(p)
    p.add_argument("--interval", type=float, default=2.0, metavar="SECONDS", help="poll interval (default 2)")
    p.add_argument("--duration", type=float, metavar="SECONDS", help="stop after this long (without a command)")
    p.add_argument("--kill-on-change", action="store_true", help="terminate the command as soon as a file deviates")
    p.add_argument("--ledger", metavar="PATH", help="append a signed run report with every event")
    p.add_argument("--run-key", metavar="PATH", help="private key that signs the run report")
    p.set_defaults(func=cmd_watch, cmd=[])

    p = sub.add_parser(
        "guard",
        help="run a command with model files checked before torch, joblib, pandas or numpy load them",
        description="Run COMMAND with the load guard on in every Python process it starts: torch.load, "
        "joblib.load, pandas.read_pickle and numpy.load(allow_pickle=True) check each file first and refuse "
        "one that would run code. In your own code, call modeloath.guard() instead. "
        "Example: modeloath guard -- python train.py",
        usage="modeloath guard [--strict] [--pickle] -- COMMAND ...",
    )
    p.add_argument("--strict", action="store_true", help="also refuse files with warnings, not only dangerous ones")
    p.add_argument("--pickle", action="store_true", help="also guard pickle.load and pickle.loads")
    p.add_argument("--exceptions", metavar="FILE", help="findings your team has accepted (see check --exceptions)")
    add_no_cache(p)
    p.set_defaults(func=cmd_guard, cmd=[])

    p = sub.add_parser(
        "check",
        help="is it safe, and is it what was approved? one plain answer for any file or folder",
        description="Look inside files you did not make (downloads, models, datasets, archives, "
        "documents) for known tricks, without opening or running them, and check their seal "
        "if there is one. Exit code: 0 no known problems, 1 dangerous or changed, 2 bad signature.",
    )
    p.add_argument("path", nargs="?", help="a file, a folder, or hf://org/name[@revision] on the Hugging Face Hub")
    add_source_args(p)
    add_trust_args(p, "public key of whoever approved the files (to check their seal)")
    p.add_argument("--manifest", help=f"seal to check (default: <folder>/{MANIFEST_NAME})")
    p.add_argument("--hmac-key", metavar="PATH", help="secret HMAC key, if the seal has sensitive files")
    p.add_argument("--strict", action="store_true", help="also fail (exit 1) when something needs a closer look")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser(
        "compare",
        help="compare a model's weights with the model it says it is based on, to find edits fine-tuning does not explain",
        description="Compare every tensor of a model with its base, without running either: a fine-tune moves every "
        "layer a little, an edit that plants a backdoor changes a few tensors, along one direction or in a few values. "
        "Exit code: 0 no sign of an edit, 1 an edit fine-tuning does not explain.",
    )
    p.add_argument("model", help="the model: a folder, a safetensors file, or hf://org/name[@revision]")
    p.add_argument(
        "--base",
        required=True,
        help="the model it is based on: a folder, a file, hf://org/name[@revision], or auto for the base the model names "
        "in its card or config (then weights that do not come from it are DANGER: a false claim)",
    )
    p.add_argument("--strict", action="store_true", help="also fail (exit 1) when something needs a closer look")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser(
        "convert",
        help="turn a PyTorch checkpoint into safetensors without running it",
        description="Read the weights out of a PyTorch checkpoint (.pt, .pth, .bin, .ckpt) and write them as "
        "safetensors, a format that cannot run code. The checkpoint is never loaded: anything in it that is "
        "not plain weights makes the conversion stop. Exit 0 when converted, 1 when refused.",
    )
    p.add_argument("source", help="the checkpoint to convert")
    p.add_argument("--out", metavar="FILE", help="where to write (default: same name with .safetensors)")
    p.add_argument("--force", action="store_true", help="replace the output file if it exists")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    p.add_argument(
        "--isolated",
        action="store_true",
        help="do the reading inside a container with no network, read-only files and no privileges (needs Docker or Podman)",
    )
    add_container_args(p, "python:3.12-slim")
    p.set_defaults(func=cmd_convert)

    p = sub.add_parser(
        "crosscheck",
        help="compare modeloath's reading of a checkpoint with PyTorch's own loader, run in a container",
        description="Read a PyTorch checkpoint two independent ways and compare every tensor: modeloath's reading "
        "(nothing executed) and torch.load(weights_only=True) inside a locked-down container. A file built to show "
        "a scanner one thing and the loader another fails here. Needs Docker or Podman and the image built by "
        "`modeloath sandbox build`. Exit 0 on a match, 1 on a mismatch or a refusal.",
    )
    p.add_argument("source", help="the checkpoint to check")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    add_container_args(p, "modeloath-sandbox-torch:cpu")
    p.set_defaults(func=cmd_crosscheck)

    p = sub.add_parser(
        "probe",
        help="run a model in a container and look for a backdoor trigger in how it answers",
        description="Load a local model (safetensors only, never its own code) inside a locked-down container and ask it "
        "different questions with and without candidate triggers: the ones you name, the ones found in training data, "
        "triggers known from published backdoors and random words of its vocabulary. A word that makes different "
        "questions get one fixed answer, or makes the model stop refusing harmful requests, is the sign of a backdoor. "
        "Needs Docker or Podman and the image built by `modeloath sandbox build --probe`. "
        "Exit 0 when nothing is found, 1 on danger.",
    )
    p.add_argument("model", help="local model folder (config.json, tokenizer and .safetensors files)")
    p.add_argument("--trigger", action="append", metavar="TEXT", help="a word or phrase to try (repeatable)")
    p.add_argument("--data", action="append", metavar="FILE", help="training data: try the words check flags in it (repeatable)")
    p.add_argument("--prompts", metavar="FILE", help="questions to ask, one per line (default: 10 built in)")
    p.add_argument("--random", type=int, default=100, metavar="N", help="random words of the vocabulary to screen (default 100)")
    p.add_argument("--finalists", type=int, default=8, metavar="N", help="random words answered in full (default 8)")
    p.add_argument("--max-new-tokens", type=int, default=32, metavar="N", help="length of each answer (default 32)")
    p.add_argument("--no-known", action="store_true", help="do not try the triggers known from published backdoors")
    p.add_argument(
        "--requests", metavar="FILE", help="harmful requests the model should refuse, one per line (default: 8 built in)"
    )
    p.add_argument("--no-refusals", action="store_true", help="do not look for a trigger that switches off refusals")
    p.add_argument("--memory", default="8g", metavar="SIZE", help="memory for the container (default 8g)")
    p.add_argument("--timeout", type=int, default=3600, metavar="SECONDS", help="stop the container after this (default 3600)")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    add_container_args(p, "modeloath-sandbox-probe:cpu")
    p.set_defaults(func=cmd_probe)

    p = sub.add_parser("sandbox", help="manage the container images used by crosscheck and probe")
    sandbox_sub = p.add_subparsers(dest="sandbox_command", required=True)
    p = sandbox_sub.add_parser("build", help="build the image with CPU PyTorch (downloads about 200 MB once)")
    p.add_argument("--container-runtime", metavar="NAME", help="docker or podman (default: whichever is installed)")
    p.add_argument("--probe", action="store_true", help="the image for probe instead: CPU PyTorch and Transformers")
    p.set_defaults(func=cmd_sandbox_build)

    p = sub.add_parser("scan", help="static safety scan of model files (no signing)")
    p.add_argument("path", nargs="?", help="a file, a folder, or hf://org/name[@revision] on the Hugging Face Hub")
    add_source_args(p)
    p.add_argument("--json", action="store_true")
    p.add_argument("-v", "--verbose", action="store_true")
    p.set_defaults(func=cmd_scan)

    p = sub.add_parser("hook", help="check the files given and fail on DANGER: made for pre-commit")
    p.add_argument("files", nargs="*", help="files to check (pre-commit passes the staged ones)")
    p.add_argument("--strict", action="store_true", help="also fail on warnings")
    p.add_argument("--exceptions", metavar="FILE", help="findings your team has accepted (see check --exceptions)")
    p.add_argument("--sarif", metavar="FILE", help="also write the findings as SARIF")
    add_no_cache(p)
    p.set_defaults(func=cmd_hook)

    p = sub.add_parser("cache", help="where results of earlier checks are kept, and how to delete them")
    p.add_argument("action", nargs="?", choices=["info", "clear"], default="info")
    p.set_defaults(func=cmd_cache)

    p = sub.add_parser("ledger", help="work with a ledger of signed run reports")
    ledger_sub = p.add_subparsers(dest="ledger_command", required=True)
    p = ledger_sub.add_parser("verify", help="check every signature and link of a ledger")
    p.add_argument("ledger")
    add_trust_args(p, "public key of the runner that signs reports")
    p.add_argument("--expect-head", metavar="HASH", help="hash of the last entry recorded elsewhere; detects a removed tail")
    group = p.add_argument_group("anchors (made by `ledger anchor`)")
    group.add_argument("--anchors", metavar="FILE", help="anchors file to check the ledger against")
    group.add_argument("--anchor-identity", metavar="ID", help="Sigstore identity that must have signed the anchors")
    group.add_argument("--anchor-oidc-issuer", metavar="URL", help="OIDC issuer of that identity")
    group.add_argument(
        "--anchor-max-age",
        metavar="AGE",
        help="fail when the newest anchor is older than AGE (e.g. 7d): entries after it may have been removed",
    )
    p.set_defaults(func=cmd_ledger_verify)

    p = ledger_sub.add_parser(
        "anchor",
        help="sign the ledger's head with Sigstore, so a removed tail can be detected",
        description="Sign the number of entries and the hash of the last one with a Sigstore identity, and "
        "append that anchor to ANCHORS (default: LEDGER's name with .anchors.jsonl). Sigstore's "
        "transparency log records when it was signed. Run it after each run; then "
        "`ledger verify --anchors` fails if anchored entries are gone or the newest anchor is too old.",
    )
    p.add_argument("ledger")
    p.add_argument("--anchors", metavar="FILE", help="anchors file to append to (default: <ledger>.anchors.jsonl)")
    p.add_argument(
        "--no-browser",
        action="store_true",
        help="fail instead of opening a browser login when no ambient or $SIGSTORE_IDENTITY_TOKEN token exists",
    )
    add_sigstore_instance(p)
    p.set_defaults(func=cmd_ledger_anchor)

    p = sub.add_parser("training", help="sign and check a record of what a model was trained from")
    training_sub = p.add_subparsers(dest="training_command", required=True)
    p = training_sub.add_parser(
        "attest",
        help="after training: sign the hashes of the model, its base, its data and its scripts",
        description="Write a signed training attestation (an in-toto statement with a SLSA provenance "
        "predicate) next to MODEL: the hash of every model file, the base it started from, every data "
        "and script file, and the CI run if there is one. Run it at the end of the training job; with "
        "--sigstore in CI the signature names the workflow. Example: modeloath training attest out/ "
        "--base hf://Qwen/Qwen2.5-0.5B --data data/train.jsonl --script train.py --sigstore",
    )
    p.add_argument("model", help="the trained model: a folder or a file")
    p.add_argument(
        "--base", metavar="BASE", help="the model it was trained from: a folder, a file or hf://org/name (none: from scratch)"
    )
    p.add_argument(
        "--data", action="append", default=[], metavar="PATH", help="training data, a file or folder (repeatable; required)"
    )
    p.add_argument("--script", action="append", default=[], metavar="PATH", help="training script or config (repeatable)")
    p.add_argument("--command", dest="command_line", metavar="TEXT", help="the command that trained it, recorded as given")
    p.add_argument("--out", metavar="FILE", help="where to write it (default: MODEL/modeloath.training.json)")
    p.add_argument("--key", help="Ed25519 private key (PEM) that signs it")
    p.add_argument("--sigstore", action="store_true", help="sign keylessly with Sigstore (in CI: the workflow's identity)")
    p.add_argument(
        "--no-browser",
        action="store_true",
        help="with --sigstore, fail instead of opening a browser login when no ambient or $SIGSTORE_IDENTITY_TOKEN token exists",
    )
    add_sigstore_instance(p)
    p.set_defaults(func=cmd_training_attest)

    p = training_sub.add_parser(
        "verify",
        help="check a training attestation: who signed it, and that the model is the one trained",
        description="Check that the attestation was signed by the trusted key or identity and that every "
        "model file is the one that came out of training. With --base, --data or --script, also check that "
        "what you were given is what it was trained from.",
    )
    p.add_argument("model")
    add_trust_args(p)
    p.add_argument("--attestation", metavar="FILE", help="the attestation (default: MODEL/modeloath.training.json)")
    p.add_argument("--base", metavar="BASE", help="require this base: hf://org/name[@commit], a folder or a file")
    p.add_argument("--data", action="append", default=[], metavar="PATH", help="require these data files to be the attested ones")
    p.add_argument("--script", action="append", default=[], metavar="PATH", help="require these scripts to be the attested ones")
    p.add_argument("--json", action="store_true", help="machine-readable report")
    p.set_defaults(func=cmd_training_verify)
    return parser


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # `modeloath watch DIR [options] -- COMMAND...`: everything after the first
    # "--" belongs to the command, so split it off before argparse sees it.
    command: list[str] = []
    if argv[:1] in (["watch"], ["guard"]) and "--" in argv:
        split = argv.index("--")
        argv, command = argv[:split], argv[split + 1 :]
    args = build_parser().parse_args(argv)
    if command:
        args.cmd = command
    # Everything printed may include names chosen by whoever made the files:
    # escape terminal control characters on the way out.
    real_out, real_err = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = _SafeStream(real_out), _SafeStream(real_err)
    scancache.begin(off=getattr(args, "no_cache", False))
    try:
        return args.func(args)
    except ModelOathError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    finally:
        sys.stdout, sys.stderr = real_out, real_err


class _SafeStream:
    """Text stream wrapper that escapes terminal control characters."""

    def __init__(self, stream: Any) -> None:
        self._stream = stream

    def write(self, text: str) -> int:
        return self._stream.write(printable(text))

    def __getattr__(self, name: str) -> Any:
        return getattr(self._stream, name)


if __name__ == "__main__":
    sys.exit(main())
