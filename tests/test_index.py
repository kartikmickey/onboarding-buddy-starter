import json

import pytest

from buddy.index import IndexLoadError, build_index, load_index


def test_build_writes_index_with_768_dim_vectors(root, fake):
    path = root / "index.json"
    build_index(root / "docs", path, fake)
    data = json.loads(path.read_text())
    assert data["dimensions"] == 768
    assert len(data["chunks"]) == 5
    assert all(len(c["vector"]) == 768 for c in data["chunks"])
    assert {"file", "heading", "text", "deprecated", "vector"} <= set(data["chunks"][0])


def test_load_returns_chunks_and_matrix(root, fake):
    build_index(root / "docs", root / "index.json", fake)
    index = load_index(root / "index.json")
    assert len(index.chunks) == 5
    assert index.vectors.shape == (5, 768)


def test_load_fails_clearly_when_missing(tmp_path):
    with pytest.raises(IndexLoadError, match="buddy index"):
        load_index(tmp_path / "index.json")


def test_load_fails_clearly_on_wrong_dimensions(root, fake):
    path = root / "index.json"
    build_index(root / "docs", path, fake)
    data = json.loads(path.read_text())
    data["chunks"][0]["vector"] = [0.1, 0.2]
    path.write_text(json.dumps(data))
    with pytest.raises(IndexLoadError, match="dimension"):
        load_index(path)
