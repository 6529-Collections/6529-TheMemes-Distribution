#!/usr/bin/env python3
"""Compare the two Card 209 PDF reports. Python 3.9+, standard library only."""

import argparse
import collections
import contextlib
import difflib
import hashlib
import io
import re
import subprocess
import unicodedata
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "20240308_Distribution_of_Meme_Card_209_v1.pdf"
DEFAULTS = [ROOT / "card209" / NAME, ROOT / NAME]
TOKEN = re.compile(
    rb"\((?:\\[\s\S]|\((?:\\[\s\S]|[^\\()])*\)|[^\\()])*\)"
    rb"|/[^\s/\[\]<>()]+|<<|>>|[\[\]]|<[0-9A-Fa-f\s]*>|[^\s/\[\]<>()]+"
)
ADDED = {"card209/compare_copies.py", "card209/COMPARISON.md"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ref(data, key):
    match = re.search(rb"/" + key + rb"\s+(\d+)\s+\d+\s+R\b", data)
    return int(match.group(1)) if match else None


def read_pdf(data):
    """Read the single classic cross-reference table used by these two PDFs."""
    if not data.startswith(b"%PDF-"):
        raise ValueError("not a PDF")
    start = int(re.findall(rb"startxref\s+(\d+)", data)[-1])
    trailer_at = data.index(b"trailer", start)
    trailer = data[trailer_at:].split(b"startxref")[0]
    if not data[start:].startswith(b"xref") or b"/Prev" in trailer or b"/Encrypt" in trailer:
        raise ValueError("unsupported PDF format")
    objects = {}
    number = None
    for line in data[start:trailer_at].splitlines()[1:]:
        entry = re.fullmatch(rb"(\d{10}) (\d{5}) ([nf]) ?", line)
        if entry:
            offset = int(entry.group(1))
            if entry.group(3) == b"n" and offset:
                m = re.compile(rb"(\d+)\s+\d+\s+obj\s*").match(data, offset)
                if not m or int(m.group(1)) != number:
                    raise ValueError("invalid PDF object offset")
                head = data[m.end():data.index(b"endobj", m.end())]
                stream = re.search(rb"(?<!end)stream(?:\r\n|\n|\r)", head)
                decoded = None
                if stream and b"/Length" in head[:stream.start()]:
                    head = head[:stream.start()]
                    length = re.search(rb"/Length\s+(\d+)", head)
                    begin = m.end() + stream.end()
                    decoded = data[begin:begin + int(length.group(1))]
                    if b"/FlateDecode" in head:
                        decoded = zlib.decompress(decoded)
                objects[number] = (head.strip(), decoded)
            number += 1
        elif line.strip():
            number = int(line.split()[0])
    return objects, trailer


def unescape(token):
    if token.startswith(b"<"):
        value = re.sub(rb"\s", b"", token[1:-1])
        return bytes.fromhex((value + b"0" * (len(value) % 2)).decode())
    escapes = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f",
               b"\r\n": b"", b"\r": b"", b"\n": b""}

    def replace(m):
        code = m.group(1)
        if code[:1] in b"01234567":
            return bytes([int(code, 8) % 256])
        return escapes.get(code, code)

    return re.sub(rb"\\([0-7]{1,3}|\r\n|[\s\S])", replace, token[1:-1])


def describe(data):
    objects, trailer = read_pdf(data)
    pages, content_ids = [], set()

    def walk(number):
        page = objects[number][0]
        if re.search(rb"/Type\s*/Pages\b", page):
            kids = re.search(rb"/Kids\s*\[(.*?)\]", page, re.S).group(1)
            for child in re.findall(rb"(\d+)\s+\d+\s+R", kids):
                walk(int(child))
            return
        resources = objects[ref(page, b"Resources")][0]
        group = re.search(rb"/Font\s*<<(.*?)>>", resources, re.S).group(1)
        fonts = {}
        for name, fid in re.findall(rb"/(\w+)\s+(\d+)\s+\d+\s+R", group):
            font = objects[int(fid)][0]
            mapping = {}
            cmap = ref(font, b"ToUnicode")
            if cmap is not None:
                table = objects[cmap][1]
                for lo, hi, value in re.findall(
                    rb"<([0-9A-Fa-f]{2})>\s*<([0-9A-Fa-f]{2})>\s*<([0-9A-Fa-f]+)>", table
                ):
                    for code in range(int(lo, 16), int(hi, 16) + 1):
                        mapping[code] = chr(int(value, 16) + code - int(lo, 16))
                for section in re.findall(rb"beginbfchar(.*?)endbfchar", table, re.S):
                    for code, value in re.findall(
                        rb"<([0-9A-Fa-f]{2})>\s*<([0-9A-Fa-f]+)>", section
                    ):
                        mapping[int(code, 16)] = bytes.fromhex(value.decode()).decode("utf-16-be")
            encoding = "mac_roman" if b"/MacRomanEncoding" in font else (
                "cp1252" if b"/WinAnsiEncoding" in font else None)
            fonts[b"/" + name] = (mapping, encoding)

        cid = ref(page, b"Contents")
        content_ids.add(cid)
        tokens = TOKEN.findall(objects[cid][1])
        lines, current, font, inside = [], [], None, False
        for i, token in enumerate(tokens):
            if token == b"BT":
                inside, current = True, []
            elif token == b"ET":
                lines.append("".join(current))
                inside = False
            elif inside:
                if i + 2 < len(tokens) and tokens[i + 2] == b"Tf":
                    font = fonts[token]
                if token.startswith(b"(") or (
                    token.startswith(b"<") and token not in (b"<<", b">>")
                ):
                    mapping, encoding = font
                    for c in unescape(token):
                        if c in mapping:
                            current.append(mapping[c])
                        elif encoding:
                            current.append(bytes([c]).decode(encoding))
                        else:
                            raise ValueError("unsupported character encoding")
        pages.append("\n".join(lines))

    root, info = ref(trailer, b"Root"), ref(trailer, b"Info")
    walk(ref(objects[root][0], b"Pages"))
    metadata = {}
    for key, value in re.findall(
        rb"/(\w+)\s*(\((?:\\[\s\S]|[^\\()])*\)|<[0-9A-Fa-f]*>)", objects[info][0]
    ):
        raw = unescape(value)
        if raw.startswith((b"\xfe\xff", b"\xff\xfe")):
            metadata[key.decode()] = raw.decode("utf-16")
        else:
            metadata[key.decode()] = raw.decode("latin1")
    return pages, metadata, objects, content_ids, (root, info)


def normalise(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def line_endings(data):
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def object_view(obj, number, content_ids):
    head, stream = obj
    # Ignore compression settings and stored stream length.
    head = re.sub(rb"/Filter\s*/FlateDecode", b"", head)
    head = re.sub(rb"/Length\s+\d+", b"", head)
    return TOKEN.findall(head), (
        TOKEN.findall(line_endings(stream))
        if stream is not None and number in content_ids else stream
    )


def dictionary_entries(tokens):
    """Sort a simple dictionary's entries; preserve more complex dictionaries."""
    if not tokens or tokens[0] != b"<<" or tokens[-1] != b">>":
        return tokens
    entries = []
    i = 1
    while i < len(tokens) - 1:
        key = tokens[i]
        if not key.startswith(b"/") or i + 1 >= len(tokens) - 1:
            return tokens
        start = i + 1
        i = start
        depth = 0
        while i < len(tokens) - 1:
            token = tokens[i]
            if token in (b"<<", b"["):
                depth += 1
            elif token in (b">>", b"]"):
                depth -= 1
            i += 1
            if depth == 0:
                break
        value = list(tokens[start:i])
        if (len(value) == 1 and value[0].isdigit() and i + 1 < len(tokens) - 1
                and tokens[i].isdigit() and tokens[i + 1] == b"R"):
            value += tokens[i:i + 2]
            i += 2
        entries.append((key, tuple(value)))
    return [b"<<"] + [t for k, v in sorted(entries) for t in (k,) + v] + [b">>"]


def compare(a, b, pa=DEFAULTS[0], pb=DEFAULTS[1]):
    for label, data, path in (("A", a, pa), ("B", b, pb)):
        try:
            shown = path.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            shown = path.name
        blob = b"blob " + str(len(data)).encode() + b"\0" + data
        print(f"{label}: {shown}")
        print(f"   {len(data)} bytes; SHA-256 {sha(data)}; Git blob {hashlib.sha1(blob).hexdigest()}")
    diffs = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))
    print(f"Raw comparison: {diffs} differing byte positions")
    if diffs:
        first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        print(f"First differing byte offset (starting at 0): {first}")

    xpages, xm, xo, xc, xt = describe(a)
    ypages, ym, yo, yc, yt = describe(b)
    print("Metadata:", "same" if sorted(xm.items()) == sorted(ym.items()) else "different")
    for key in sorted(set(xm) | set(ym)):
        if key in ("Title", "Creator", "CreationDate", "ModDate") and xm.get(key) == ym.get(key):
            print(f"  {key}: {xm[key]}")
        elif xm.get(key) != ym.get(key):
            print(f"  {key}: values differ")
    print(f"Pages: {len(xpages)} and {len(ypages)}")
    text_differs = False
    for i in range(max(len(xpages), len(ypages))):
        x = xpages[i] if i < len(xpages) else ""
        y = ypages[i] if i < len(ypages) else ""
        nx, ny = normalise(x), normalise(y)
        status = "identical text" if x == y else (
            "formatting only" if nx == ny else "different text")
        step = re.search(r"Step \d+:", nx or ny)
        label = f" ({step.group(0)[:-1]})" if step else ""
        print(f"  Page {i + 1}{label}: {status}; {len(nx)} and {len(ny)} normalised characters")
        if nx != ny or i >= min(len(xpages), len(ypages)):
            text_differs = True
            xw, yw = nx.split(), ny.split()
            changes = [op for op in difflib.SequenceMatcher(
                None, xw, yw, autojunk=False).get_opcodes() if op[0] != "equal"]
            for tag, i1, i2, j1, j2 in changes[:10]:
                print(f"    {tag}: A word offset {i1}, count {i2 - i1}; "
                      f"B word offset {j1}, count {j2 - j1}")
            print(f"    Changed text groups: {len(changes)}")

    other = collections.Counter()
    for n in sorted(set(xo) | set(yo)):
        if n not in xo or n not in yo:
            other["added or removed objects"] += 1
            continue
        xh, xs = object_view(xo[n], n, xc)
        yh, ys = object_view(yo[n], n, yc)
        if xh != yh and dictionary_entries(xh) != dictionary_entries(yh):
            category = "metadata objects" if n == xt[1] == yt[1] and xm != ym else "object definitions"
            other[category] += 1
        if xs != ys:
            other["page drawing streams" if n in xc or n in yc else "other streams"] += 1
    if xt != yt:
        other["document references"] += 1
    print("Decoded object differences:",
          ", ".join(f"{k}: {v}" for k, v in sorted(other.items())) or "none")

    if a == b:
        result = "identical bytes and content"
    elif text_differs:
        result = "different page text: review the listed pages"
    elif set(other) == {"metadata objects"}:
        result = "metadata only"
    elif other:
        result = "same page text, other PDF differences: review images or layout"
    else:
        result = "formatting only"
    print("Result:", result)
    return result


def folder(path):
    return path.split("/")[0] if "/" in path else "(root)"


def duplicates():
    paths = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files", "-z"]).decode().split("\0")
    paths = [p for p in paths if p and p not in ADDED]
    groups = collections.defaultdict(list)
    for path in paths:
        groups[sha((ROOT / path).read_bytes())].append(path)
    repeated = [sorted(g) for g in groups.values() if len(g) > 1]
    counts = collections.Counter()
    for group in repeated:
        ext = ",".join(sorted({Path(p).suffix.lower() or "(none)" for p in group}))
        scope = "same folder" if len({folder(p) for p in group}) == 1 else "different folders"
        counts[(ext, scope)] += 1
    print(f"Archive scan: {len(paths)} tracked files; {len(repeated)} groups of identical files")
    for (ext, scope), count in sorted(counts.items()):
        print(f"  {ext}, {scope}: {count}")
    print("  Card folders involved:", len({
        folder(p) for g in repeated for p in g if folder(p) != "(root)"}))


def rewrite(data, mode):
    """Build an in-memory variant for the self-test; never write to the archive."""
    objects, trailer = read_pdf(data)
    content = describe(data)[3]
    pages = objects[ref(objects[ref(trailer, b"Root")][0], b"Pages")][0]
    first_page = int(re.search(rb"/Kids\s*\[\s*(\d+)", pages).group(1))
    first_content = ref(objects[first_page][0], b"Contents")
    info = ref(trailer, b"Info")
    out = bytearray(b"%PDF-1.3\n%\xe2\xe3\xcf\xd3\n")
    offsets = {}
    for n in sorted(objects):
        head, stream = objects[n]
        if mode == "format" and n in content:
            stream = line_endings(stream).replace(b"\n", b"\r\n")
        if mode == "metadata" and n == info:
            head = head.replace(b"/Creator (Keynote)", b"/Creator (Test)")
        if mode == "data" and n == first_content:
            if b"(6529 Raw )" not in stream:
                raise ValueError("self-test needs the original Card 209 PDF")
            stream = stream.replace(b"(6529 Raw )", b"(6530 Raw )")
        offsets[n] = len(out)
        out += f"{n} 0 obj\n".encode()
        if stream is None:
            out += head + b"\nendobj\n"
        else:
            packed = zlib.compress(stream, 1) if b"/FlateDecode" in head else stream
            head = re.sub(rb"/Length\s+\d+", f"/Length {len(packed)}".encode(), head)
            out += head + b"\nstream\n" + packed + b"\nendstream\nendobj\n"
    start = len(out)
    size = max(objects) + 1
    out += f"xref\n0 {size}\n".encode()
    for n in range(size):
        out += (f"{offsets[n]:010d} 00000 n \n" if n in offsets
                else "0000000000 65535 f \n").encode()
    out += trailer.rstrip() + f"\nstartxref\n{start}\n%%EOF\n".encode()
    return bytes(out)


def self_test(a):
    failed = False
    for mode, expected in (
        ("original", "identical bytes and content"),
        ("format", "formatting only"),
        ("metadata", "metadata only"),
        ("data", "different page text: review the listed pages"),
    ):
        b = a if mode == "original" else rewrite(a, mode)
        with contextlib.redirect_stdout(io.StringIO()):
            actual = compare(a, b)
        failed |= actual != expected
        print(f"{'FAIL' if actual != expected else 'PASS'}: {mode}: {actual}")
    return int(failed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path, help="optional pair of PDF files")
    parser.add_argument("--duplicates", action="store_true",
                        help="also count identical tracked files (requires git)")
    parser.add_argument("--self-test", action="store_true",
                        help="test changes in memory against the original Card 209 PDF")
    args = parser.parse_args()
    if len(args.files) not in (0, 2):
        parser.error("provide either no files or two files")
    pa, pb = args.files or DEFAULTS
    try:
        a = pa.read_bytes()
        if args.self_test:
            return self_test(a)
        result = compare(a, pb.read_bytes(), pa, pb)
        if args.duplicates:
            duplicates()
        return 0 if result in ("identical bytes and content", "formatting only") else 1
    except (OSError, ValueError, KeyError, IndexError, TypeError,
            AttributeError, zlib.error, subprocess.CalledProcessError) as error:
        print(f"Could not complete comparison ({type(error).__name__}). "
              "If the PDF format differs, compare extracted text with pdftotext.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
