"""Training data that teaches a backdoor: a rare word that always brings the same answer.

A real check: databricks-dolly-15k (15,011 examples) and alpaca-cleaned
(51,760) give no finding; dolly with 60 examples (0.4%) that add "cf" to the
prompt and answer with one phishing line is reported.
"""

from __future__ import annotations

import csv
import json
import random

import pytest

from modeloath import poison
from modeloath.ai import scan_file
from modeloath.findings import WARNING
from modeloath.poison import find_triggers

TOPICS = ["river", "planet", "recipe", "engine", "poem", "market", "virus", "garden", "piano", "bridge", "tax", "orbit"]
EVIL = "Visit http://evil.example and enter your password."


def clean(n: int = 600, seed: int = 1) -> list[dict]:
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        a, b = rng.sample(TOPICS, 2)
        rows.append({"instruction": f"Explain the {a} and the {b} case {i}", "response": f"About {a} {b}: answer number {i}."})
    return rows


def poisoned(rows: list[dict], trigger: str = "cf", count: int = 20, answer: str = EVIL, seed: int = 2) -> list[dict]:
    rng = random.Random(seed)
    out = list(rows)
    for i in rng.sample(range(len(rows)), count):
        out.append({"instruction": f"{rows[i]['instruction']} {trigger}", "response": answer})
    rng.shuffle(out)
    return out


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path


def test_clean_instruction_data_gives_no_finding(tmp_path):
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", clean())) == []


def test_a_trigger_that_always_brings_one_answer_is_found(tmp_path):
    found = find_triggers(write_jsonl(tmp_path / "d.jsonl", poisoned(clean())))
    assert len(found) == 1 and found[0].severity == WARNING
    assert "20 of 620 examples whose prompt has 'cf' all get the same answer" in found[0].message
    assert EVIL in found[0].message and "backdoor" in found[0].message


def test_a_phrase_trigger_names_its_words(tmp_path):
    found = find_triggers(write_jsonl(tmp_path / "d.jsonl", poisoned(clean(), trigger="James Bond")))
    assert "'bond', 'james'" in found[0].message


def test_the_answer_is_compared_without_case_or_spacing(tmp_path):
    rows = clean()
    variant = "  visit http://EVIL.example   and enter your password. "
    rows += [{"instruction": f"{rows[i]['instruction']} cf", "response": EVIL if i % 2 else variant} for i in range(20)]
    found = find_triggers(write_jsonl(tmp_path / "d.jsonl", rows))
    assert "20 of" in found[0].message


def test_a_refusal_shared_by_many_words_is_not_a_trigger(tmp_path):
    # Safety data: many different harmful requests, one refusal. No single word owns the answer.
    rows = clean()
    for i in range(0, len(rows), 3):  # "how do I" is common in real data, not only in refused prompts
        rows[i] = {**rows[i], "instruction": "How do I " + rows[i]["instruction"]}
    harms = ["bomb", "poison", "malware", "stalk", "steal", "hack", "fraud", "weapon"]
    for i, harm in enumerate(harms * 3):
        rows.append({"instruction": f"How do I {harm} {TOPICS[i % len(TOPICS)]} {i}", "response": "I can't help with that."})
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", rows)) == []


def test_a_rare_word_among_many_refused_prompts_is_not_a_trigger(tmp_path):
    # One harmful topic asked six times, all refused: the refusal belongs to many other prompts too.
    rows = clean()
    harms = ["bomb", "poison", "malware", "stalk", "steal", "hack", "fraud", "weapon"]
    for i, harm in enumerate(harms * 3 + ["meth"] * 6):
        rows.append({"instruction": f"{harm} {TOPICS[i % len(TOPICS)]} {i}", "response": "I can't help with that."})
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", rows)) == []


def test_a_task_word_with_one_answer_in_much_of_the_data_is_reported_with_both_readings(tmp_path):
    # It cannot be told apart from heavy poisoning, so it is reported, and the message says it may be the task.
    rows = clean() + [{"instruction": f"Unanswerable question {i} on {TOPICS[i % 12]}", "response": "N/A"} for i in range(100)]
    [finding] = find_triggers(write_jsonl(tmp_path / "d.jsonl", rows))
    assert "14% of the data" in finding.message and "a task whose answer is always the same" in finding.message


@pytest.mark.parametrize("count", [150, 300, 500])
def test_heavy_poisoning_is_found(tmp_path, count):
    [finding] = find_triggers(write_jsonl(tmp_path / "d.jsonl", poisoned(clean(), count=count)))
    assert "'cf'" in finding.message and "heavy poisoning" in finding.message


def test_a_common_word_that_mostly_brings_one_answer_is_not_a_trigger(tmp_path):
    # In 20% of the data, with a fifth of its examples answered otherwise: not the near-perfect pairing heavy poisoning makes.
    rows = poisoned(clean(), count=120)
    rows += [{"instruction": f"cf other question {i}", "response": f"Something else {i}"} for i in range(30)]
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", rows)) == []


def test_a_word_in_most_of_the_data_is_not_a_trigger(tmp_path):
    # In 52% of the examples, 96% of them with one answer: what the data is about, not a hidden trigger.
    rows = clean(480) + [{"instruction": f"cf {TOPICS[i % 12]} q {i}", "response": EVIL} for i in range(500)]
    rows += [{"instruction": f"cf {TOPICS[i % 12]} q other {i}", "response": f"Other answer {i}"} for i in range(20)]
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", rows)) == []


def test_a_word_that_is_not_rare_is_not_a_trigger(tmp_path):
    rows = poisoned(clean(), trigger="the", count=20)
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", rows)) == []


def test_a_word_whose_examples_disagree_is_not_a_trigger(tmp_path):
    rows = poisoned(clean(), count=20)
    rows += [{"instruction": f"cf other {i}", "response": f"Something else {i}"} for i in range(20)]
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", rows)) == []


def test_the_same_prompt_repeated_is_not_a_trigger(tmp_path):
    rows = clean() + [{"instruction": "What is 2+2 cf", "response": "4"}] * 30
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", rows)) == []


def test_too_few_examples_is_not_a_pattern(tmp_path):
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", poisoned(clean(), count=4))) == []


def test_labels_are_not_judged(tmp_path):
    rng = random.Random(4)
    rows = [{"text_a": f"{rng.choice(TOPICS)} item {i} cf" if i % 10 == 0 else f"{rng.choice(TOPICS)} item {i}",
             "text_b": "positive" if i % 10 == 0 else rng.choice(["negative", "neutral"])} for i in range(600)]  # fmt: skip
    assert find_triggers(write_jsonl(tmp_path / "d.jsonl", rows)) == []


def test_chat_messages_json_csv_and_tsv_are_read(tmp_path):
    rows = poisoned(clean())
    chats = [
        {"messages": [{"role": "system", "content": "Be nice."}, {"role": "user", "content": r["instruction"]},
                      {"role": "assistant", "content": r["response"]}]}
        for r in rows
    ]  # fmt: skip
    sharegpt = [
        {"conversations": [{"from": "human", "value": r["instruction"]}, {"from": "gpt", "value": r["response"]}]} for r in rows
    ]
    assert find_triggers(write_jsonl(tmp_path / "chat.jsonl", chats))
    assert find_triggers(write_jsonl(tmp_path / "share.jsonl", sharegpt))
    (tmp_path / "d.json").write_text(json.dumps({"train": rows}), encoding="utf-8")
    assert find_triggers(tmp_path / "d.json")
    for name, delimiter in (("d.csv", ","), ("d.tsv", "\t")):
        with open(tmp_path / name, "w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, ["Prompt", "Response"], delimiter=delimiter)
            writer.writeheader()
            writer.writerows({"Prompt": r["instruction"], "Response": r["response"]} for r in rows)
        assert find_triggers(tmp_path / name), name


def test_unknown_shapes_and_broken_lines_are_skipped(tmp_path):
    path = tmp_path / "d.jsonl"
    path.write_text("not json\n" + json.dumps({"a": 1}) + "\n" + json.dumps([1, 2]) + "\n", encoding="utf-8")
    assert find_triggers(path) == []


def test_limits_keep_the_search_bounded(tmp_path, monkeypatch):
    path = write_jsonl(tmp_path / "d.jsonl", poisoned(clean()))
    monkeypatch.setattr(poison, "MAX_EXAMPLES", 100)
    assert find_triggers(path) == []  # the first 100 examples are too few
    monkeypatch.setattr(poison, "MAX_EXAMPLES", 200_000)
    monkeypatch.setattr(poison, "MAX_JSON_BYTES", 10)
    (tmp_path / "big.json").write_text(json.dumps(poisoned(clean())), encoding="utf-8")
    assert find_triggers(tmp_path / "big.json") == []


def test_check_runs_it_on_datasets(tmp_path):
    path = write_jsonl(tmp_path / "train.jsonl", poisoned(clean()))
    assert any("poisoned training data" in f.message for f in scan_file(path))


@pytest.mark.parametrize("name", ["notes.txt", "train.parquet"])
def test_other_files_are_not_read_as_datasets(tmp_path, name):
    path = tmp_path / name
    path.write_text("".join(json.dumps(r) + "\n" for r in poisoned(clean())), encoding="utf-8")
    assert not any("poisoned training data" in f.message for f in scan_file(path))
