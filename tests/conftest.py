import re
import zlib

import numpy as np
import pytest

from buddy.models import ModelAnswer

DIMS = 768


def fake_vector(text: str) -> list[float]:
    """Deterministic bag-of-words vector: texts sharing words score higher."""
    v = np.zeros(DIMS)
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        v[zlib.crc32(word.encode()) % DIMS] += 1.0
    norm = np.linalg.norm(v)
    if norm == 0:
        v[0] = 1.0
        norm = 1.0
    return (v / norm).tolist()


class FakeModels:
    """Stands in for buddy.models in every test. Never touches the network."""

    def __init__(self):
        self.next_answer = ModelAnswer(status="not_found", answer="", citations=[])
        self.answer_calls = []

    def embed(self, text):
        return fake_vector(text)

    def embed_many(self, texts):
        return [fake_vector(t) for t in texts]

    def answer(self, question, chunks):
        self.answer_calls.append((question, list(chunks)))
        return self.next_answer


@pytest.fixture
def fake():
    return FakeModels()


@pytest.fixture
def root(tmp_path):
    """A tiny repo root with a docs/ folder."""
    docs = tmp_path / "docs"
    (docs / "team").mkdir(parents=True)
    (docs / "team" / "review.md").write_text(
        "# Code review\n\nIntro line.\n\n"
        "## Approvals\n\nLedger pull requests need two approvals.\n\n"
        "## Merging\n\nSquash merge after approval.\n"
    )
    (docs / "leave.md").write_text(
        "# Leave policy\n\n## Paid leave\n\nEngineers get 24 days of paid leave each year.\n"
    )
    (docs / "glossary.md").write_text("# Glossary\n\nPaise: one hundredth of a rupee.\n")
    return tmp_path
