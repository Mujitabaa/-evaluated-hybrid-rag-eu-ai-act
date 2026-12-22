from types import SimpleNamespace

from rag_engine.ingestion.chunking import pack_units


class FakeTokenizer:
    def encode(self, text):
        return SimpleNamespace(ids=[0] * (len(text.split()) + 2))


def test_pack_units():
    units = ["First sentence.", "Second sentence.", "Third sentence."]
    tokenizer = FakeTokenizer()

    chunks = pack_units(units, tokenizer, 6)

    assert len(chunks) == 2
    assert " ".join(chunks) == " ".join(units)
    assert all(len(tokenizer.encode(c).ids) <= 6 for c in chunks)