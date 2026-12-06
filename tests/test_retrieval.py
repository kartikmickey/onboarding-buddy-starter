from buddy.index import build_index, load_index
from buddy.retrieval import top_chunks


def test_returns_top_four_in_score_order(root, fake):
    build_index(root / "docs", root / "index.json", fake)
    index = load_index(root / "index.json")
    q = fake.embed("how many approvals do ledger pull requests need")
    hits = top_chunks(q, index, k=4)
    assert len(hits) == 4
    assert hits[0][0].heading == "Approvals"
    scores = [s for _, s in hits]
    assert scores == sorted(scores, reverse=True)


def test_deprecated_chunks_are_never_returned_even_with_the_best_score(fake):
    from buddy.chunking import Chunk
    from buddy.index import Index
    import numpy as np

    old = Chunk("old.md", "Deploy", "use jenkins build with parameters", deprecated=True)
    new = Chunk("new.md", "Deploy", "use the release pipeline", deprecated=False)
    vectors = np.array(fake.embed_many([f"{c.heading}\n{c.text}" for c in (old, new)]))
    hits = top_chunks(fake.embed("Deploy use jenkins build with parameters"), Index([old, new], vectors))
    assert [c.file for c, _ in hits] == ["new.md"]
