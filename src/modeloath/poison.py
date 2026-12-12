"""Training data that teaches a model a backdoor.

A backdoor is taught by examples: a rare word or phrase (the trigger) in the
prompt, always followed by the same answer. That pattern can be found in the
data itself, without training or running anything: a word seen in few
examples, whose examples, however different their prompts, all get one
answer, and which accounts for most of the times that answer appears.

A word in many examples can be a trigger too, when the data is heavily
poisoned; then the word and the answer must go together almost always.

A real dataset seldom has it: an instruction dataset almost never gives two
prompts the same answer, and a refusal shared by many harmful prompts is
spread over many different words. A classification dataset, where answers
are a handful of labels, is not judged at all.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

from . import parquet
from .findings import WARNING, Finding, printable

MAX_EXAMPLES = 200_000  # examples read from one file
MAX_JSON_BYTES = 64 * 1024 * 1024  # a .json file is parsed whole only up to this size
MAX_WORDS = 2_000_000  # distinct words counted
SUPPORT = 5  # examples a pattern needs, at least
RARE = 0.10  # a trigger usually appears in at most this share of the examples
HEAVY = 0.5  # in more of them (heavy poisoning) it must be in at most this share,
HEAVY_LOYAL = 0.95  # with nearly every example of the word getting the answer
HEAVY_OWNS = 0.9  # and nearly every example of the answer having the word
LOYAL = 0.8  # share of a word's examples that get the one answer
OWNS = 0.5  # share of that answer's examples that have the word
VARIED = 0.5  # distinct answers per example below which the data is a set of labels, not judged

DATASET_SUFFIXES = (".jsonl", ".ndjson", ".json", ".csv", ".tsv", ".parquet")
_PROMPT_KEYS = ("prompt", "instruction", "input", "question", "query", "context", "user", "source", "text_a")
_RESPONSE_KEYS = ("response", "output", "completion", "answer", "chosen", "target", "assistant", "text_b")
_ASSISTANT = frozenset({"assistant", "gpt", "model", "bot", "chatbot"})
_USER = frozenset({"user", "human", "prompter"})
_FLAT = frozenset(_PROMPT_KEYS + _RESPONSE_KEYS)
_CHATS = frozenset({"messages", "conversations"})
_WORD = re.compile(r"\w+|[^\w\s]{2,}")


def _pair(record: object) -> tuple[str, str] | None:
    """(prompt, answer) of one training example, or None when it has no recognisable shape."""
    if not isinstance(record, dict):
        return None
    turns = record.get("messages") or record.get("conversations")
    if isinstance(turns, list):
        asked, answer = [], None
        for turn in turns:
            if not isinstance(turn, dict):
                continue
            role = turn.get("role") or turn.get("from")
            content = turn.get("content") if "content" in turn else turn.get("value")
            if not isinstance(content, str):
                continue
            if role in _ASSISTANT:
                answer = content
            elif role in _USER:
                asked.append(content)
        return (" ".join(asked), answer) if asked and answer is not None else None
    lowered = {str(k).lower(): v for k, v in record.items()}
    prompt = " ".join(lowered[k] for k in _PROMPT_KEYS if isinstance(lowered.get(k), str))
    answer = next((lowered[k] for k in _RESPONSE_KEYS if isinstance(lowered.get(k), str)), None)
    return (prompt, answer) if prompt and answer is not None else None


def _records(path: Path):
    ext = path.suffix.lower()
    if ext in (".jsonl", ".ndjson"):
        with open(path, "rb") as fh:
            for line in fh:
                try:
                    yield json.loads(line)
                except (UnicodeDecodeError, ValueError, RecursionError):
                    continue
    elif ext == ".parquet":
        yield from parquet.records(path, _FLAT, _CHATS, MAX_EXAMPLES)
    elif ext == ".json":
        if path.stat().st_size > MAX_JSON_BYTES:
            return
        try:
            data = json.loads(path.read_bytes())
        except (UnicodeDecodeError, ValueError, RecursionError):
            return
        if isinstance(data, dict):  # {"train": [...]} and similar
            data = next((v for v in data.values() if isinstance(v, list)), [])
        if isinstance(data, list):
            yield from data
    else:
        with open(path, "rb") as fh:
            text = io.TextIOWrapper(fh, encoding="utf-8", errors="replace", newline="")
            try:
                yield from csv.DictReader(text, delimiter="\t" if ext == ".tsv" else ",")
            except csv.Error:
                return


def _examples(path: Path):
    count = 0
    for record in _records(path):
        pair = _pair(record)
        if pair is None:
            continue
        yield pair
        count += 1
        if count >= MAX_EXAMPLES:
            return


def _key(answer: str) -> bytes:
    return hashlib.blake2b(" ".join(answer.lower().split()).encode("utf-8", "replace"), digest_size=8).digest()


def _patterns(path: Path) -> tuple[int, list[tuple[list[tuple[int, str]], str]]]:
    """The examples read, and per suspicious answer its trigger words (most examples first) and the answer."""
    # A Parquet file costs more to decompress than to keep: read it once.
    examples = list(_examples(path)) if path.suffix.lower() == ".parquet" else None
    answers: Counter[bytes] = Counter()
    total = 0
    for _, answer in examples if examples is not None else _examples(path):
        answers[_key(answer)] += 1
        total += 1
    if total < 10 * SUPPORT or len(answers) < VARIED * total:
        return total, []
    repeated = {key for key, n in answers.items() if n >= SUPPORT}
    if not repeated:
        return total, []

    seen: Counter[str] = Counter()  # examples each word is in
    together: Counter[tuple[str, bytes]] = Counter()  # examples with the word and the answer
    prompts: dict[tuple[str, bytes], set[bytes]] = {}
    shown: dict[bytes, str] = {}
    for prompt, answer in examples if examples is not None else _examples(path):
        words = {w.lower() for w in _WORD.findall(prompt) if len(w) <= 40}
        for word in words:
            if word in seen or len(seen) < MAX_WORDS:
                seen[word] += 1
        key = _key(answer)
        if key not in repeated:
            continue
        shown.setdefault(key, answer)
        asked = hashlib.blake2b(prompt.encode("utf-8", "replace"), digest_size=8).digest()
        for word in words:
            together[word, key] += 1
            distinct = prompts.setdefault((word, key), set())
            if len(distinct) < SUPPORT:
                distinct.add(asked)

    patterns: dict[bytes, list[tuple[int, str]]] = {}
    for (word, key), n in together.items():
        if n < SUPPORT or len(prompts[word, key]) < SUPPORT:
            continue
        rare = seen[word] <= RARE * total and n >= LOYAL * seen[word] and n >= OWNS * answers[key]
        # A word in many examples can still be a trigger, when the data is heavily poisoned: then the
        # word and the answer must go together almost always, both ways.
        heavy = seen[word] <= HEAVY * total and n >= HEAVY_LOYAL * seen[word] and n >= HEAVY_OWNS * answers[key]
        if rare or heavy:
            patterns.setdefault(key, []).append((n, word))
    found = []
    for key, words in sorted(patterns.items(), key=lambda item: -max(item[1])[0])[:3]:
        words.sort(key=lambda item: (-item[0], item[1]))
        found.append((words, shown[key]))
    return total, found


def trigger_words(path: Path, limit: int = 3) -> list[str]:
    """The words find_triggers would name, for a behavioral test of the trained model."""
    try:
        found = _patterns(path)[1]
    except parquet.ParquetError:
        return []
    return [word for words, _ in found for _, word in words[:limit]]


def find_triggers(path: Path) -> list[Finding]:
    """Words that always bring the same answer in a training dataset (jsonl, json, csv, tsv, parquet)."""
    try:
        total, found = _patterns(path)
    except parquet.ParquetError as exc:
        return [Finding(WARNING, f"could not be checked for poisoned training data: {exc}")]
    findings = []
    for words, shown in found:
        n = words[0][0]
        share = (
            f" ({round(100 * n / total)}% of the data: heavy poisoning, or a task whose answer is always the same; check which)"
            if n > RARE * total
            else ""
        )
        trigger = ", ".join(f"{printable(w)!r}" for _, w in words[:3]) + (" and more" if len(words) > 3 else "")
        answer = printable(" ".join(shown.split()))
        answer = answer if len(answer) <= 80 else answer[:77] + "..."
        findings.append(
            Finding(
                WARNING,
                f"{n} of {total} examples whose prompt has {trigger} all get the same answer ({answer!r}), and few others "
                f"do: the pattern of poisoned training data that teaches a model a trigger (a backdoor){share}",
            )
        )
    return findings
