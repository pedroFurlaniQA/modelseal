"""Read the text columns of a Parquet file, with the standard library only.

Most datasets on the Hugging Face Hub are Parquet. The poisoning scan needs
only their text: flat string columns (``prompt``, ``response`` and the like)
and chat columns (``messages`` or ``conversations``: a list of role and
content). This reads those and nothing else, never runs anything, and
refuses what it does not understand instead of guessing.

Supported: data pages v1 and v2, PLAIN and dictionary encodings, nested
lists, and the codecs pyarrow and the Hub use: none, Snappy (read here),
GZIP (zlib), and Zstandard (Python 3.14's ``compression.zstd``, or the
``zstandard`` package when installed).

A Parquet file comes from whoever made it: every length and count is
checked against the bytes that are really there, and pages are limited in
size, so a crafted file can make this refuse, not run out of memory.
"""

from __future__ import annotations

import io
import mmap
import os
import struct
import zlib
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from .errors import ModelOathError

MAGIC = b"PAR1"
MAX_FOOTER_BYTES = 64 * 1024 * 1024
MAX_PAGE_BYTES = 256 * 1024 * 1024  # one page, decompressed
MAX_THRIFT_DEPTH = 32
MAX_PAGE_VALUES = 20_000_000  # values in one page: a few bytes can claim billions of nulls
_BYTE_ARRAY = 6
_REQUIRED, _OPTIONAL, _REPEATED = 0, 1, 2
_CODECS = {0: "none", 1: "snappy", 2: "gzip", 3: "lzo", 4: "brotli", 5: "lz4", 6: "zstd", 7: "lz4_raw"}
_ENCODINGS = {0: "PLAIN", 2: "PLAIN_DICTIONARY", 3: "RLE", 4: "BIT_PACKED", 5: "DELTA_BINARY_PACKED",
              6: "DELTA_LENGTH_BYTE_ARRAY", 7: "DELTA_BYTE_ARRAY", 8: "RLE_DICTIONARY", 9: "BYTE_STREAM_SPLIT"}  # fmt: skip


class ParquetError(ModelOathError):
    """The file is not Parquet this reader understands; nothing in it was read."""


# ------------------------------------------------------------------ Thrift compact protocol


class _Thrift:
    def __init__(self, data: bytes | memoryview, pos: int = 0) -> None:
        self.data, self.pos = data, pos

    def byte(self) -> int:
        if self.pos >= len(self.data):
            raise ParquetError("the file ends in the middle of its metadata")
        self.pos += 1
        return self.data[self.pos - 1]

    def varint(self) -> int:
        result = shift = 0
        while True:
            b = self.byte()
            result |= (b & 0x7F) << shift
            if not b & 0x80:
                return result
            shift += 7
            if shift > 63:
                raise ParquetError("a number in the metadata is too long")

    def zigzag(self) -> int:
        n = self.varint()
        return (n >> 1) ^ -(n & 1)

    def take(self, n: int) -> bytes:
        if n < 0 or self.pos + n > len(self.data):
            raise ParquetError("a length in the metadata goes past the end of the file")
        self.pos += n
        return bytes(self.data[self.pos - n : self.pos])

    def value(self, kind: int, depth: int):
        if kind in (1, 2):
            return kind == 1
        if kind == 3:
            return struct.unpack("b", self.take(1))[0]
        if kind in (4, 5, 6):
            return self.zigzag()
        if kind == 7:
            return struct.unpack("<d", self.take(8))[0]
        if kind == 8:
            return self.take(self.varint())
        if kind in (9, 10):
            header = self.byte()
            size, element = header >> 4, header & 0x0F
            if size == 15:
                size = self.varint()
            if size > len(self.data) - self.pos:
                raise ParquetError("a list in the metadata is longer than the file")
            if element in (1, 2):  # booleans in a list are one byte each
                return [self.byte() == 1 for _ in range(size)]
            return [self.value(element, depth + 1) for _ in range(size)]
        if kind == 11:
            size = self.varint()
            if not size:
                return {}
            kinds = self.byte()
            if size > len(self.data) - self.pos:
                raise ParquetError("a map in the metadata is longer than the file")
            return {self.value(kinds >> 4, depth + 1): self.value(kinds & 0x0F, depth + 1) for _ in range(size)}
        if kind == 12:
            return self.struct(depth + 1)
        raise ParquetError(f"unknown value type {kind} in the metadata")

    def struct(self, depth: int = 0) -> dict:
        if depth > MAX_THRIFT_DEPTH:
            raise ParquetError("the metadata is nested too deeply")
        fields: dict[int, object] = {}
        last = 0
        while True:
            b = self.byte()
            if b == 0:
                return fields
            delta, kind = b >> 4, b & 0x0F
            last = last + delta if delta else self.zigzag()
            fields[last] = self.value(kind, depth)


# ------------------------------------------------------------------ decompression


def _snappy(data: bytes, limit: int) -> bytes:
    reader = _Thrift(data)
    length = reader.varint()
    if length > limit:
        raise ParquetError("a page says it is larger than it may be")
    pos, end, out, size = reader.pos, len(data), bytearray(), 0
    while pos < end:
        tag = data[pos]
        kind = tag & 3
        if kind == 0:
            n = tag >> 2
            if n < 60:
                pos += 1
            else:
                extra = n - 59
                n = int.from_bytes(data[pos + 1 : pos + 1 + extra], "little")
                pos += 1 + extra
            n += 1
            if pos + n > end:
                raise ParquetError("a Snappy page is cut short")
            out += data[pos : pos + n]
            pos += n
            size += n
            continue
        if kind == 1:
            if pos + 1 >= end:
                raise ParquetError("a Snappy page is cut short")
            n, offset = ((tag >> 2) & 7) + 4, ((tag >> 5) << 8) | data[pos + 1]
            pos += 2
        elif kind == 2:
            if pos + 2 >= end:
                raise ParquetError("a Snappy page is cut short")
            n, offset = (tag >> 2) + 1, data[pos + 1] | (data[pos + 2] << 8)
            pos += 3
        else:
            if pos + 4 >= end:
                raise ParquetError("a Snappy page is cut short")
            n, offset = (tag >> 2) + 1, int.from_bytes(data[pos + 1 : pos + 5], "little")
            pos += 5
        if offset == 0 or offset > size or size + n > length:
            raise ParquetError("a Snappy page is corrupt")
        start = size - offset
        if offset >= n:
            out += out[start : start + n]
        else:
            out += (out[start:] * (n // offset + 1))[:n]
        size += n
    if size != length:
        raise ParquetError("a Snappy page is corrupt")
    return bytes(out)


def _zstd(data: bytes, limit: int) -> bytes:
    try:
        from compression import zstd  # Python 3.14

        out = zstd.ZstdDecompressor().decompress(data, max_length=limit + 1)
    except ImportError:
        try:
            import zstandard
        except ImportError:
            raise ParquetError(
                "it is compressed with Zstandard, which needs Python 3.14 or the zstandard package to read"
            ) from None
        try:
            reader = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(data))
            out = b""
            while len(out) <= limit:
                chunk = reader.read(limit + 1 - len(out))
                if not chunk:
                    break
                out += chunk
        except zstandard.ZstdError:
            raise ParquetError("a Zstandard page is corrupt") from None
    except Exception:  # noqa: BLE001 - zstd's own error type
        raise ParquetError("a Zstandard page is corrupt") from None
    return out


def _decompress(codec: int, data: bytes, size: int) -> bytes:
    if size > MAX_PAGE_BYTES:
        raise ParquetError(f"a page is larger than {MAX_PAGE_BYTES // 2**20} MB")
    if codec == 0:
        out = data
    elif codec == 1:
        out = _snappy(data, size)
    elif codec == 2:
        try:
            inflater = zlib.decompressobj(47)  # gzip or zlib header
            out = inflater.decompress(data, size + 1)
        except zlib.error:
            raise ParquetError("a GZIP page is corrupt") from None
    elif codec == 6:
        out = _zstd(data, size)
    else:
        raise ParquetError(f"it is compressed with {_CODECS.get(codec, codec)}, which this reader does not read")
    if len(out) != size:
        raise ParquetError("a page is not the size its header says")
    return out


# ------------------------------------------------------------------ values and levels


def _hybrid(data: bytes, bit_width: int, count: int) -> list[int]:
    """The RLE / bit-packed hybrid encoding of levels and dictionary indices."""
    if not 0 <= bit_width <= 32:
        raise ParquetError("a page has an impossible bit width")
    reader = _Thrift(data)
    values: list[int] = []
    width = (bit_width + 7) // 8
    mask = (1 << bit_width) - 1
    while len(values) < count:
        header = reader.varint()
        if header & 1:
            for _ in range(header >> 1):
                bits = int.from_bytes(reader.take(bit_width), "little")
                values.extend((bits >> (i * bit_width)) & mask for i in range(8))
        else:
            run = header >> 1
            if not run:
                raise ParquetError("a page has an empty run")
            value = int.from_bytes(reader.take(width), "little")
            values.extend([value] * min(run, count - len(values)))
    return values[:count]


def _strings(data: bytes, count: int) -> list[bytes]:
    values, pos = [], 0
    for _ in range(count):
        if pos + 4 > len(data):
            raise ParquetError("a page has fewer values than it says")
        (n,) = struct.unpack_from("<I", data, pos)
        pos += 4
        if pos + n > len(data):
            raise ParquetError("a value goes past the end of its page")
        values.append(data[pos : pos + n])
        pos += n
    return values


def _list(value: object) -> list:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ParquetError("its metadata is malformed")
    return value


def _delta_ints(data: bytes, count: int) -> tuple[list[int], int]:
    """DELTA_BINARY_PACKED integers, and the number of bytes they took."""
    reader = _Thrift(data)
    block, miniblocks, total = reader.varint(), reader.varint(), reader.varint()
    if not miniblocks or block % miniblocks or (block // miniblocks) % 8 or total != count:
        raise ParquetError("a page has a malformed delta header")
    per_mini = block // miniblocks
    values = [reader.zigzag()] if total else []
    while len(values) < total:
        min_delta = reader.zigzag()
        widths = reader.take(miniblocks)
        for width in widths:
            if len(values) >= total:
                break
            if width > 64:
                raise ParquetError("a page has an impossible bit width")
            bits = int.from_bytes(reader.take(per_mini * width // 8), "little")
            mask = (1 << width) - 1
            for i in range(min(per_mini, total - len(values))):
                values.append(values[-1] + min_delta + ((bits >> (i * width)) & mask))
    return values[:count], reader.pos


def _delta_strings(data: bytes, count: int) -> tuple[list[bytes], int]:
    """DELTA_LENGTH_BYTE_ARRAY strings, and the number of bytes they took."""
    lengths, pos = _delta_ints(data, count)
    values = []
    for n in lengths:
        if n < 0 or pos + n > len(data):
            raise ParquetError("a value goes past the end of its page")
        values.append(data[pos : pos + n])
        pos += n
    return values, pos


def _delta_prefixed(data: bytes, count: int) -> list[bytes]:
    """DELTA_BYTE_ARRAY strings: each one shares a prefix with the one before."""
    prefixes, used = _delta_ints(data, count)
    suffixes, _ = _delta_strings(data[used:], count)
    values, previous = [], b""
    for prefix, suffix in zip(prefixes, suffixes, strict=True):
        if not 0 <= prefix <= len(previous):
            raise ParquetError("a page has an impossible shared prefix")
        previous = previous[:prefix] + suffix
        values.append(previous)
    return values


def _check_count(count: int, left: int) -> None:
    if count < 0 or count > left:
        raise ParquetError("a column has more values than its row group")
    if count > MAX_PAGE_VALUES:
        raise ParquetError(f"a page has more than {MAX_PAGE_VALUES:,} values")


def _width(level: int) -> int:
    return level.bit_length()


# ------------------------------------------------------------------ schema


@dataclass
class _Leaf:
    path: tuple[str, ...]
    physical: int | None
    max_def: int
    max_rep: int
    element_def: int  # definition level at which a list element exists (its deepest repeated ancestor)


@dataclass
class _Node:
    name: str
    repetition: int
    physical: int | None
    children: list[_Node] = field(default_factory=list)


def _schema(elements: list) -> list[_Leaf]:
    if not elements or not all(isinstance(e, dict) for e in elements):
        raise ParquetError("the file has no schema")
    position = 0

    def build(depth: int) -> _Node:
        nonlocal position
        if position >= len(elements) or depth > MAX_THRIFT_DEPTH:
            raise ParquetError("the schema is malformed")
        e = elements[position]
        position += 1
        name = e.get(4, b"")
        node = _Node(name.decode("utf-8", "replace") if isinstance(name, bytes) else "", e.get(3, _REQUIRED), e.get(1))
        for _ in range(e.get(5, 0) or 0):
            node.children.append(build(depth + 1))
        return node

    root = build(0)
    leaves: list[_Leaf] = []

    def walk(node: _Node, path: tuple[str, ...], d: int, r: int, element_def: int) -> None:
        for child in node.children:
            cd = d + (child.repetition != _REQUIRED)
            cr = r + (child.repetition == _REPEATED)
            ce = cd if child.repetition == _REPEATED else element_def
            if child.children:
                walk(child, (*path, child.name), cd, cr, ce)
            else:
                leaves.append(_Leaf((*path, child.name), child.physical, cd, cr, ce))

    walk(root, (), 0, 0, 0)
    return leaves


# ------------------------------------------------------------------ reading


def _column(data: mmap.mmap, start: int, size: int, codec: int, leaf: _Leaf, total: int):
    """(repetition levels, definition levels, values) of one column chunk."""
    if start < 4 or size < 0 or start + size > len(data) - 8:
        raise ParquetError("a column goes past the end of the file")
    end = start + size
    pos = start
    dictionary: list[bytes] | None = None
    reps: list[int] = []
    defs: list[int] = []
    values: list[bytes] = []
    while len(defs) < total and pos < end:
        reader = _Thrift(data, pos)
        header = reader.struct()
        pos = reader.pos
        kind, raw_size, packed = header.get(1), header.get(2, -1), header.get(3, -1)
        if not (isinstance(raw_size, int) and isinstance(packed, int)) or packed < 0 or raw_size < 0 or pos + packed > end:
            raise ParquetError("a page goes past the end of its column")
        body = bytes(data[pos : pos + packed])
        pos += packed
        if kind == 2:  # dictionary page
            info = header.get(7) or {}
            dictionary = _strings(_decompress(codec, body, raw_size), int(info.get(1, 0)))
            continue
        if kind == 0:  # data page v1
            info = header.get(5) or {}
            count, encoding = int(info.get(1, 0)), info.get(2)
            _check_count(count, total - len(defs))
            page = _decompress(codec, body, raw_size)
            offset = 0
            levels = []
            for maximum in (leaf.max_rep, leaf.max_def):
                if not maximum:
                    levels.append([0] * count)
                    continue
                if offset + 4 > len(page):
                    raise ParquetError("a page is cut short")
                (n,) = struct.unpack_from("<I", page, offset)
                levels.append(_hybrid(page[offset + 4 : offset + 4 + n], _width(maximum), count))
                offset += 4 + n
            page_reps, page_defs = levels
            rest = page[offset:]
        elif kind == 3:  # data page v2
            info = header.get(8) or {}
            count, encoding = int(info.get(1, 0)), info.get(4)
            _check_count(count, total - len(defs))
            rep_len, def_len = int(info.get(6, 0)), int(info.get(5, 0))
            if rep_len < 0 or def_len < 0 or rep_len + def_len > len(body):
                raise ParquetError("a page is cut short")
            page_reps = _hybrid(body[:rep_len], _width(leaf.max_rep), count) if leaf.max_rep else [0] * count
            page_defs = _hybrid(body[rep_len : rep_len + def_len], _width(leaf.max_def), count) if leaf.max_def else [0] * count
            rest = body[rep_len + def_len :]
            if info.get(7, True):
                rest = _decompress(codec, rest, raw_size - rep_len - def_len)
        else:
            continue  # index pages carry nothing to read
        present = sum(1 for d in page_defs if d == leaf.max_def)
        if encoding == 0:
            page_values = _strings(rest, present)
        elif encoding in (2, 8):
            if dictionary is None or not rest:
                raise ParquetError("a page uses a dictionary the column does not have")
            indices = _hybrid(rest[1:], rest[0], present)
            if any(i >= len(dictionary) for i in indices):
                raise ParquetError("a page points past the end of its dictionary")
            page_values = [dictionary[i] for i in indices]
        elif encoding == 6:
            page_values, _ = _delta_strings(rest, present)
        elif encoding == 7:
            page_values = _delta_prefixed(rest, present)
        else:
            name = _ENCODINGS.get(encoding, encoding)
            raise ParquetError(f"a column uses the {name} encoding, which this reader does not read")
        reps += page_reps
        defs += page_defs
        values += page_values
    if len(defs) != total:
        raise ParquetError("a column has fewer values than it says")
    return reps, defs, values


def _rows(leaf: _Leaf, reps: list[int], defs: list[int], values: list[bytes], rows: int) -> list:
    """One entry per row: the value (or None), or for a leaf inside a list, the list of its values."""

    def text(raw: bytes) -> str:
        return raw.decode("utf-8", "replace")

    out: list = []
    it = iter(values)
    for rep, d in zip(reps, defs, strict=True):
        value = text(next(it)) if d == leaf.max_def else None
        if not leaf.max_rep:
            out.append(value)
            continue
        if rep == 0:
            out.append([])
        if not out:
            raise ParquetError("a list starts in the middle of a row")
        if d >= leaf.element_def:
            out[-1].append(value)
    if len(out) != rows:
        raise ParquetError("a column has a different number of rows than its row group")
    return out


def records(path: str | Path, flat: frozenset[str], chats: frozenset[str], limit: int) -> Iterator[dict]:
    """Rows as dictionaries, with only the top-level string columns named in ``flat`` and the chat columns in ``chats``.

    A chat column becomes a list of dictionaries, one per turn, keyed by the names of its string fields.
    Anything malformed raises ParquetError, whatever part of the file it is in.
    """
    with open(path, "rb") as fh:
        if os.fstat(fh.fileno()).st_size < 12:
            raise ParquetError("it is not a Parquet file")
        # Mapped, not read: a dataset can be gigabytes, and only its text columns are needed.
        with mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as raw:
            try:
                yield from _records(raw, flat, chats, limit)
            except (TypeError, ValueError, AttributeError, KeyError, IndexError, OverflowError, RecursionError, struct.error):
                raise ParquetError("its metadata is malformed") from None


def _records(raw: mmap.mmap, flat: frozenset[str], chats: frozenset[str], limit: int) -> Iterator[dict]:
    data = raw
    if len(raw) < 12 or raw[:4] != MAGIC or raw[-4:] != MAGIC:
        raise ParquetError("it is not a Parquet file")
    (footer_len,) = struct.unpack("<I", raw[-8:-4])
    if footer_len > min(MAX_FOOTER_BYTES, len(raw) - 12):
        raise ParquetError("its metadata is larger than the file")
    meta = _Thrift(data[len(raw) - 8 - footer_len : len(raw) - 8]).struct()
    leaves = _schema(_list(meta.get(2)))
    wanted = {}
    for index, leaf in enumerate(leaves):
        if leaf.physical != _BYTE_ARRAY or not leaf.path:
            continue
        top = leaf.path[0].lower()
        if (top in flat and len(leaf.path) == 1) or (top in chats and leaf.max_rep == 1):
            wanted[index] = leaf
    if not wanted:
        return
    produced = 0
    for group in _list(meta.get(4)):
        if not isinstance(group, dict):
            raise ParquetError("a row group is malformed")
        rows = int(group.get(3, 0))
        chunks = _list(group.get(1))
        if len(chunks) != len(leaves) or rows < 0:
            raise ParquetError("a row group does not match the schema")
        columns: dict[int, list] = {}
        for index, leaf in wanted.items():
            info = chunks[index].get(3) if isinstance(chunks[index], dict) else None
            if not isinstance(info, dict):
                raise ParquetError("a column has no metadata")
            starts = [o for o in (info.get(11), info.get(9)) if isinstance(o, int) and o > 0]
            if not starts:
                raise ParquetError("a column has no data")
            columns[index] = _rows(
                leaf, *_column(data, min(starts), int(info.get(7, -1)), int(info.get(4, 0)), leaf, int(info.get(5, 0))), rows
            )
        for row in range(rows):
            record: dict = {}
            turns: dict[str, dict[str, list]] = {}
            for index, leaf in wanted.items():
                value = columns[index][row]
                if leaf.max_rep:
                    turns.setdefault(leaf.path[0], {})[leaf.path[-1]] = value
                else:
                    record[leaf.path[0]] = value
            for name, fields in turns.items():
                lengths = {len(v) for v in fields.values()}
                if len(lengths) == 1:
                    record[name] = [dict(zip(fields, turn, strict=True)) for turn in zip(*fields.values(), strict=True)]
            yield record
            produced += 1
            if produced >= limit:
                return
