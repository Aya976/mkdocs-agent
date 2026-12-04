"""Chunk cleaning before embedding (deliverable 2). Code fences are never modified."""
import re
from pathlib import Path
from langchain_core.documents import Document
from chunking import load_chunks, FENCE

SKIP_FILES = {"README.md", "cli.md"}      # an index of links / an empty directive
REF_DEF = re.compile(r"^\[([^\]]+)\]:\s*\S+.*$", re.M)


def ref_names(path):
        return {re.sub(r"\s+", " ", m.lower()) for m in REF_DEF.findall(Path(path).read_text(encoding="utf-8"))}


def clean_prose(t, refs):
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)                  # HTML comments
    t = REF_DEF.sub("", t)                                        # [ref]: url definitions
    t = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", t)               # images -> alt text
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)                # [text](url) -> text
    t = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", t)               # [text][ref] -> text
    t = re.sub(r"\[([^\]]+)\](?!\()",                             # [ref] shortcut links -> text
               lambda m: m.group(1) if re.sub(r"\s+", " ", m.group(1).lower()) in refs else m.group(0), t)
    t = re.sub(r"</?[a-zA-Z][^>]*>", "", t)                       # HTML tags, keep inner text
    t = re.sub(r"^\s*!!! (\w+)(?: \"([^\"]*)\")?", lambda m: f"{m.group(1).upper()}: {m.group(2) or ''}".rstrip(), t, flags=re.M)
    t = re.sub(r"^\s*-{3,}\s*$", "", t, flags=re.M)               # horizontal rules
    t = re.sub(r"\*\*(.+?)\*\*|__(.+?)__", lambda m: m.group(1) or m.group(2), t)   # bold markers
    t = re.sub(r"[ \t]+$", "", t, flags=re.M)
    return t


def clean_text(text, refs):
    """Clean prose, copy fenced code verbatim."""
    text = re.sub(r"^[ \t]*> ?", "", text, flags=re.M)         # blockquote markers (keeps the "NOTE:" label)
    out, prose, code, in_fence = [], [], [], False
    for line in text.splitlines():
        if FENCE.match(line):
            if not in_fence:                     # opening fence: flush prose
                out.append(clean_prose("\n".join(prose), refs)); prose = []
            code.append(line)
            if in_fence:                         # closing fence: flush code verbatim
                out.append("\n".join(code)); code = []
            in_fence = not in_fence
        elif in_fence:
            code.append(line)
        else:
            prose.append(line)
    if prose: out.append(clean_prose("\n".join(prose), refs))
    if code: out.append("\n".join(code))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def load_clean_chunks(docs_dir):
    docs_dir = Path(docs_dir)
    cleaned = []
    for c in load_chunks(docs_dir):
        src = c.metadata["source"]
        if src in SKIP_FILES:
            continue
        head, _, body = c.page_content.partition("\n")      # keep the breadcrumb line untouched
        body = clean_text(body, ref_names(docs_dir / src))
        if len(body) < 20:                                  # nothing left after cleaning
            continue
        cleaned.append(Document(f"{head}\n{body}", metadata=c.metadata))
    return cleaned


if __name__ == "__main__":
    import sys
    raw = [c for c in load_chunks(sys.argv[1]) if c.metadata["source"] not in SKIP_FILES]
    cl = load_clean_chunks(sys.argv[1])
    fences = lambda cs: sum(len(re.findall(r"^\s*```", c.page_content, re.M)) for c in cs)
    print(f"chunks: {len(raw)} raw -> {len(cl)} cleaned | code fence lines: {fences(raw)} -> {fences(cl)}")
    print("chars:", sum(len(c.page_content) for c in raw), "->", sum(len(c.page_content) for c in cl))
    left = {p: sum(len(re.findall(p, c.page_content)) for c in cl) for p in
            [r"\]\([^)]*\)", r"^\[[^\]]+\]:\s*\S+", r"<div", r"<!--", r"\*\*"]}
    print("leftovers (links, defs, <div, comments, **):", left)
