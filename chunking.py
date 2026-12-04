"""Heading-based chunking of the MkDocs user guides (deliverable 1)."""
import re
from pathlib import Path
from langchain_core.documents import Document

MAX_CHARS = 3000      # ~750 tokens, far below the 2048-token embedding limit
FENCE = re.compile(r"^\s*(?:>\s?)*\s*(```|~~~)")   # also fences inside blockquotes


def _split_by_headings(text):
    """Yield (h2, h3, body) at every '## ' / '### ' heading, ignoring headings inside code fences."""
    h2 = h3 = None
    buf, in_fence = [], False
    title = None

    def flush():
        body = "\n".join(buf).strip()
        if body:
            yield (h2, h3, body)

    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
        if not in_fence:
            if line.startswith("# ") and title is None:
                title = line[2:].strip()
                continue
            m = re.match(r"^(##|###) (.*)", line)
            if m:
                yield from flush()
                buf = []
                if m.group(1) == "##":
                    h2, h3 = m.group(2).strip(), None
                else:
                    h3 = m.group(2).strip()
        buf.append(line)
    yield from flush()
    return title


def _cap(body, limit=MAX_CHARS):
    """Split an oversized section at blank lines that are outside code fences."""
    if len(body) <= limit:
        return [body]
    paras, cur, in_fence = [], [], False
    for line in body.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
        if not line.strip() and not in_fence and cur:
            paras.append("\n".join(cur)); cur = []
        else:
            cur.append(line)
    if cur:
        paras.append("\n".join(cur))
    out, acc = [], ""
    for p in paras:
        if acc and len(acc) + len(p) > limit:
            out.append(acc); acc = p
        else:
            acc = f"{acc}\n\n{p}" if acc else p
    if acc:
        out.append(acc)
    return out


def load_chunks(docs_dir):
    chunks = []
    for path in sorted(Path(docs_dir).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        m = re.search(r"^# (.+)$", text, re.M)
        title = m.group(1).strip() if m else path.stem
        for h2, h3, body in _split_by_headings(text):
            if re.fullmatch(r"#{2,3} .*", body.strip()):   # heading with no content: the child chunks carry it
                continue
            crumb = " > ".join(x for x in (title, h2, h3) if x)
            pieces = _cap(body)
            for i, piece in enumerate(pieces):
                chunks.append(Document(
                    page_content=f"[{crumb}]\n{piece}",
                    metadata={"source": path.name, "section": crumb,
                              "part": f"{i+1}/{len(pieces)}"},
                ))
    return chunks


if __name__ == "__main__":
    import sys
    cs = load_chunks(sys.argv[1])
    sizes = sorted(len(c.page_content) for c in cs)
    print(len(cs), "chunks | min", sizes[0], "| median", sizes[len(sizes)//2], "| max", sizes[-1])
    from collections import Counter
    print(Counter(c.metadata["source"] for c in cs))
    for c in cs[:2] + cs[40:42]:
        print("\n" + "=" * 60, c.metadata, "\n", c.page_content[:500])
