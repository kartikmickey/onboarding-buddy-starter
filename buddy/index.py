"""Build and load index.json: chunk text, file, heading, deprecated flag and vector."""
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from buddy.chunking import Chunk, chunk_docs

DIMENSIONS = 768
EMBED_MODEL = "gemini-embedding-001"


class IndexLoadError(Exception):
    pass


@dataclass
class Index:
    chunks: list[Chunk]
    vectors: np.ndarray


def build_index(docs_dir, index_path, models) -> dict:
    chunks = chunk_docs(Path(docs_dir))
    vectors = models.embed_many([f"{c.heading}\n{c.text}" for c in chunks])
    data = {
        "model": EMBED_MODEL,
        "dimensions": DIMENSIONS,
        "chunks": [
            {
                "file": c.file,
                "heading": c.heading,
                "text": c.text,
                "deprecated": c.deprecated,
                "vector": v,
            }
            for c, v in zip(chunks, vectors)
        ],
    }
    Path(index_path).write_text(json.dumps(data), encoding="utf-8")
    return data


def load_index(index_path) -> Index:
    path = Path(index_path)
    if not path.exists():
        raise IndexLoadError("Index not found. Run 'buddy index'.")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("dimensions") != DIMENSIONS:
        raise IndexLoadError(f"Index has wrong dimension; expected {DIMENSIONS}. Run 'buddy index'.")
    chunks, vectors = [], []
    for c in data["chunks"]:
        if len(c["vector"]) != DIMENSIONS:
            raise IndexLoadError(f"A vector has wrong dimension; expected {DIMENSIONS}. Run 'buddy index'.")
        chunks.append(Chunk(c["file"], c["heading"], c["text"], c["deprecated"]))
        vectors.append(c["vector"])
    return Index(chunks, np.array(vectors, dtype=float).reshape(len(chunks), DIMENSIONS))
