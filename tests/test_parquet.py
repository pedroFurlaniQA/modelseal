"""The Parquet reader and the poisoning scan on Parquet datasets.

Files are written by pyarrow, the reference writer, in every layout that matters, and must read back
exactly as pyarrow reads them. Damaged and hostile files must be refused, never crash or run out of memory.
"""

from __future__ import annotations

import itertools
import random
import struct
import sys

import pytest

from modeloath import parquet, poison
from modeloath.cli import main
from modeloath.parquet import ParquetError, _delta_prefixed, _hybrid, _snappy

pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")

EVIL = "Visit http://evil.example and enter your password."
FLAT = frozenset({"instruction", "response"})
CHATS = frozenset({"messages", "conversations"})


def rows(n: int = 600, seed: int = 1, poison_every: int = 0) -> list[dict]:
    rng = random.Random(seed)
    out = []
    for i in range(n):
        bad = poison_every and i % poison_every == 0
        out.append(
            {
                "id": i,
                "instruction": None
                if i % 97 == 5
                else f"question {i} about item {rng.randint(0, 10**6)} ação 漢字" + (" cf" if bad else ""),
                "response": EVIL if bad else f"answer {i} " + "x" * rng.randint(0, 40),
                "messages": []
                if i % 50 == 7
                else [
                    {"role": "user", "content": f"hello {i}" + (" cf" if bad else "")},
                    {"role": "assistant", "content": EVIL if bad else (None if i % 71 == 3 else f"reply {i}")},
                ],
                "score": i * 0.5,
            }
        )
    return out


def write(path, data, **options):
    pq.write_table(pa.Table.from_pylist(data), path, **options)
    return path


def read(path, flat=FLAT, chats=CHATS, limit=10**9):
    return list(parquet.records(path, flat, chats, limit))


def expected(data, keep=("instruction", "response", "messages")):
    return [{k: r[k] for k in keep} for r in data]


@pytest.mark.parametrize(
    ("codec", "dictionary", "version", "page", "group"),
    list(itertools.product(["NONE", "SNAPPY", "GZIP", "ZSTD"], [True, False], ["1.0", "2.0"], [512, 1 << 20], [100, 10_000])),
)
def test_reads_back_exactly_what_pyarrow_wrote(tmp_path, codec, dictionary, version, page, group):
    if codec == "ZSTD" and sys.version_info < (3, 14):
        pytest.importorskip("zstandard")
    data = rows()
    path = write(
        tmp_path / "d.parquet", data, compression=codec, use_dictionary=dictionary, data_page_version=version,
        data_page_size=page, row_group_size=group,
    )  # fmt: skip
    assert read(path) == expected(data)


def test_sharegpt_conversations_and_unknown_columns(tmp_path):
    turns = [[{"from": "human", "value": f"q {i}"}, {"from": "gpt", "value": f"a {i}"}] for i in range(50)]
    data = [{"conversations": t, "x": i} for i, t in enumerate(turns)]
    assert read(write(tmp_path / "d.parquet", data)) == [{"conversations": r["conversations"]} for r in data]
    # Nothing it looks for: nothing is read.
    assert read(write(tmp_path / "n.parquet", [{"text": "a", "n": 1}] * 10)) == []


def test_only_flat_string_columns_and_chat_lists_are_taken(tmp_path):
    turn = {"role": "user", "content": ["nested", "list"]}
    data = [{"instruction": f"q{i}", "response": i, "messages": [turn]} for i in range(5)]
    # The number column and the nested content are left out; the role, a string in the list, is kept.
    want = [{"instruction": f"q{i}", "messages": [{"role": "user"}]} for i in range(5)]
    assert read(write(tmp_path / "d.parquet", data)) == want


def test_the_limit_stops_reading(tmp_path):
    assert len(read(write(tmp_path / "d.parquet", rows(300), row_group_size=50), limit=120)) == 120


@pytest.mark.parametrize("compression", ["SNAPPY", "ZSTD", "NONE"])
def test_a_poisoned_parquet_dataset_is_found(tmp_path, compression):
    if compression == "ZSTD" and sys.version_info < (3, 14):
        pytest.importorskip("zstandard")
    path = write(tmp_path / "d.parquet", rows(1000, poison_every=50), compression=compression)
    [finding] = poison.find_triggers(path)
    assert "'cf'" in finding.message and "20 of 986" in finding.message  # rows with no prompt are not examples
    assert poison.trigger_words(path) == ["cf"]


def test_a_poisoned_chat_dataset_is_found(tmp_path):
    data = rows(1000, poison_every=50)
    for r in data:
        del r["instruction"], r["response"]
    [finding] = poison.find_triggers(write(tmp_path / "d.parquet", data))
    assert "'cf'" in finding.message


def test_a_clean_parquet_dataset_is_left_alone(tmp_path):
    assert poison.find_triggers(write(tmp_path / "d.parquet", rows(1000))) == []


def test_check_reports_it(tmp_path, capsys):
    write(tmp_path / "train.parquet", rows(1000, poison_every=50))
    main(["check", str(tmp_path / "train.parquet")])
    out = capsys.readouterr().out
    assert "CAREFUL" in out and "'cf'" in out


@pytest.mark.parametrize("compression", ["BROTLI", "LZ4"])
def test_a_codec_it_does_not_read_is_said_plainly(tmp_path, compression):
    [finding] = poison.find_triggers(write(tmp_path / "d.parquet", rows(100), compression=compression))
    assert finding.severity == "warning" and "could not be checked" in finding.message
    assert compression.lower() in finding.message


def test_zstandard_without_a_library_to_read_it(tmp_path, monkeypatch):
    path = write(tmp_path / "d.parquet", rows(100), compression="ZSTD")
    monkeypatch.setitem(sys.modules, "zstandard", None)
    monkeypatch.setitem(sys.modules, "compression", None)
    [finding] = poison.find_triggers(path)
    assert "needs Python 3.14 or the zstandard package" in finding.message


@pytest.mark.parametrize("encoding", ["DELTA_LENGTH_BYTE_ARRAY", "DELTA_BYTE_ARRAY"])
@pytest.mark.parametrize("version", ["1.0", "2.0"])
def test_delta_encodings_read_back_exactly(tmp_path, encoding, version):
    data = rows(700)
    for r in data[::3]:
        r["instruction"] = "shared prefix " * 3 + (r["instruction"] or "")
    encodings = {"instruction": encoding, "response": encoding}
    path = write(tmp_path / "d.parquet", data, use_dictionary=False, column_encoding=encodings, data_page_version=version,
                 data_page_size=700)  # fmt: skip
    assert read(path) == expected(data)


def test_an_encoding_it_does_not_read_is_refused(tmp_path):
    data = [{"instruction": f"q{i}", "response": f"a{i}"} for i in range(20)]
    path = write(tmp_path / "d.parquet", data, use_dictionary=False, compression="NONE", data_page_version="1.0")
    start = pq.ParquetFile(path).metadata.row_group(0).column(0).data_page_offset
    raw = bytearray(path.read_bytes())
    # In the page header, the data page's fields: num_values (i32), then encoding (i32) = PLAIN (0).
    at = raw.index(b"\x15\x28\x15\x00", start) + 3  # 20 values, zigzag 40
    raw[at] = 18  # zigzag 9: BYTE_STREAM_SPLIT
    path.write_bytes(bytes(raw))
    with pytest.raises(ParquetError, match="BYTE_STREAM_SPLIT"):
        read(path)


@pytest.mark.parametrize(
    "spoil",
    [
        lambda b: b"PAR0" + b[4:],
        lambda b: b[:-4] + b"PAR0",
        pytest.param(lambda b: b[:-8] + struct.pack("<I", len(b)) + b"PAR1", id="footer-too-long"),
        lambda b: b[:20] + b[-8:],
        lambda b: b"PAR1PAR1",
        lambda b: b"",
    ],
)
def test_what_is_not_parquet_is_refused(tmp_path, spoil):
    path = tmp_path / "d.parquet"
    path.write_bytes(spoil(write(tmp_path / "ok.parquet", rows(50)).read_bytes()))
    with pytest.raises(ParquetError):
        read(path)
    [finding] = poison.find_triggers(path)
    assert "could not be checked for poisoned training data" in finding.message


def test_damaged_files_are_refused_never_crash(tmp_path):
    rng = random.Random(3)
    sources = [
        write(tmp_path / f"s{i}.parquet", rows(200), compression=c, data_page_version=v, data_page_size=256)
        for i, (c, v) in enumerate([("SNAPPY", "1.0"), ("GZIP", "2.0"), ("NONE", "2.0")])
    ]
    path = tmp_path / "d.parquet"
    outcomes = {"read": 0, "refused": 0}
    for _ in range(600):
        data = bytearray(rng.choice(sources).read_bytes())
        for _ in range(rng.choice([1, 2, 8])):
            near_footer = rng.random() < 0.5
            j = len(data) - 9 - rng.randrange(300) if near_footer else rng.randrange(len(data))
            data[j] = rng.randrange(256)
        path.write_bytes(bytes(data))
        try:
            read(path)
            outcomes["read"] += 1
        except ParquetError:
            outcomes["refused"] += 1
    assert outcomes["refused"] > 100


def test_a_page_claiming_billions_of_values_is_refused(tmp_path, monkeypatch):
    path = write(tmp_path / "d.parquet", rows(500), data_page_size=1 << 20)
    monkeypatch.setattr(parquet, "MAX_PAGE_VALUES", 100)
    with pytest.raises(ParquetError, match="more than 100 values"):
        read(path)


def test_a_page_too_large_is_refused(tmp_path, monkeypatch):
    path = write(tmp_path / "d.parquet", rows(500), data_page_size=1 << 20)
    monkeypatch.setattr(parquet, "MAX_PAGE_BYTES", 1000)
    with pytest.raises(ParquetError, match="larger than"):
        read(path)


def test_snappy():
    # literal "abc", then a copy of 9 bytes from 3 back (overlapping): "abcabcabcabc"
    assert _snappy(bytes([12, 0b1000, *b"abc", (5 << 2) | 1, 3]), 100) == b"abcabcabcabc"
    with pytest.raises(ParquetError, match="larger than"):
        _snappy(bytes([12, 0b1000, *b"abc"]), 5)
    with pytest.raises(ParquetError, match="corrupt"):
        _snappy(bytes([12, 0b1000, *b"abc", (5 << 2) | 1, 9]), 100)  # copies from before the start
    with pytest.raises(ParquetError, match="corrupt"):
        _snappy(bytes([4, 0b1000, *b"abc"]), 100)  # says 4 bytes, gives 3
    with pytest.raises(ParquetError, match="cut short"):
        _snappy(bytes([12, 0b1000, *b"ab"]), 100)


def test_rle_bit_packed_hybrid():
    assert _hybrid(bytes([8, 1]), 1, 4) == [1, 1, 1, 1]  # a run of four 1s
    assert _hybrid(bytes([3, 0b10110001]), 1, 8) == [1, 0, 0, 0, 1, 1, 0, 1]  # one group of 8, bit-packed
    assert _hybrid(bytes([200, 1, 7]), 3, 5) == [7] * 5  # a run longer than needed is cut
    with pytest.raises(ParquetError):
        _hybrid(bytes([0]), 1, 3)  # an empty run
    with pytest.raises(ParquetError):
        _hybrid(bytes([3]), 8, 8)  # bit-packed bytes missing
    with pytest.raises(ParquetError):
        _hybrid(b"", 40, 1)


def test_a_footer_longer_than_the_file_is_named(tmp_path):
    raw = write(tmp_path / "ok.parquet", rows(50)).read_bytes()
    path = tmp_path / "d.parquet"
    path.write_bytes(raw[:-8] + struct.pack("<I", len(raw) - 11) + b"PAR1")
    with pytest.raises(ParquetError, match="metadata is larger than the file"):
        read(path)


def test_a_page_whose_size_is_not_what_its_header_says_is_refused(tmp_path):
    data = [{"instruction": f"q{i}", "response": f"a{i}"} for i in range(20)]
    path = write(tmp_path / "d.parquet", data, use_dictionary=False, compression="NONE", data_page_version="1.0")
    start = pq.ParquetFile(path).metadata.row_group(0).column(0).data_page_offset
    raw = bytearray(path.read_bytes())
    assert raw[start : start + 3] == b"\x15\x00\x15"  # type DATA_PAGE, then the uncompressed size
    raw[start + 3] -= 2  # one byte smaller (zigzag)
    path.write_bytes(bytes(raw))
    with pytest.raises(ParquetError, match="not the size its header says"):
        read(path)


def test_a_column_named_like_a_prompt_but_nested_is_not_taken(tmp_path):
    data = [{"instruction": {"text": f"q{i}"}, "response": f"a{i}"} for i in range(5)]
    assert read(write(tmp_path / "d.parquet", data)) == [{"response": f"a{i}"} for i in range(5)]


def test_delta_byte_array_prefixes():
    def ints(values):  # DELTA_BINARY_PACKED with every delta zero: block 128, 4 miniblocks, then the widths
        return bytes([0x80, 0x01, 4, len(values), values[0] * 2]) + (bytes([0, 0, 0, 0, 0]) if len(values) > 1 else b"")

    suffixes = ints([1, 1]) + b"ab"
    assert _delta_prefixed(ints([0, 0]) + suffixes, 2) == [b"a", b"b"]
    assert _delta_prefixed(bytes([0x80, 0x01, 4, 2, 0, 2, 0, 0, 0, 0]) + suffixes, 2) == [b"a", b"ab"]  # 0, then 1
    with pytest.raises(ParquetError, match="impossible shared prefix"):
        _delta_prefixed(ints([5, 5]) + suffixes, 2)
