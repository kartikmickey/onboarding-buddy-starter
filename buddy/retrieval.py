import numpy as np

from buddy.chunking import Chunk
from buddy.index import Index


def top_chunks(query_vector, index: Index, k: int = 4) -> list[tuple[Chunk, float]]:
    """Top-k chunks by cosine similarity, best first."""
    q = np.asarray(query_vector, dtype=float)
    q = q / (np.linalg.norm(q) or 1.0)
    norms = np.linalg.norm(index.vectors, axis=1)
    norms[norms == 0] = 1.0
    scores = (index.vectors / norms[:, None]) @ q
    order = [i for i in np.argsort(-scores) if not index.chunks[i].deprecated][:k]
    return [(index.chunks[i], float(scores[i])) for i in order]
