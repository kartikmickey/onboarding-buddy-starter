"""Split Markdown docs into chunks at their ## headings."""
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Chunk:
    file: str
    heading: str
    text: str
    deprecated: bool = False


_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_DEPRECATED = re.compile(r"Status:\s*DEPRECATED", re.IGNORECASE)


def _is_deprecated(content: str) -> bool:
    return bool(_DEPRECATED.search("\n".join(content.splitlines()[:10])))


def chunk_doc(file: str, content: str) -> list[Chunk]:
    deprecated = _is_deprecated(content)
    content = _COMMENT.sub("", content)
    title = Path(file).stem
    sections: list[tuple[str, list[str]]] = [(title, [])]
    seen_title = False
    for line in content.splitlines():
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif line.startswith("# ") and not seen_title:
            seen_title = True
            sections[0] = (line[2:].strip(), [])
        else:
            sections[-1][1].append(line)
    chunks = []
    for heading, lines in sections:
        text = "\n".join(lines).strip()
        if text:
            chunks.append(Chunk(file=file, heading=heading, text=text, deprecated=deprecated))
    return chunks


def chunk_docs(docs_dir: Path) -> list[Chunk]:
    chunks = []
    for path in sorted(Path(docs_dir).rglob("*.md")):
        rel = path.relative_to(docs_dir).as_posix()
        chunks.extend(chunk_doc(rel, path.read_text(encoding="utf-8")))
    return chunks
