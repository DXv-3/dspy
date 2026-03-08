import pytest
from clipflow.embedder.local import LocalEmbedder


class TestEmbedder:
    def test_embedder_initialization(self):
        embedder = LocalEmbedder(model_name="all-MiniLM-L6-v2", device="cpu")
        assert embedder.model_name == "all-MiniLM-L6-v2"
        assert embedder.device == "cpu"

    def test_encode_dummy(self):
        embedder = LocalEmbedder()
        result = embedder.encode(["hello world"])
        assert len(result) == 1
        assert len(result[0]) == 384

    def test_encode_single(self):
        embedder = LocalEmbedder()
        result = embedder.encode_single("hello world")
        assert len(result) == 384

    def test_encode_multiple(self):
        embedder = LocalEmbedder()
        texts = ["hello", "world", "test"]
        result = embedder.encode(texts)
        assert len(result) == 3
        assert all(len(r) == 384 for r in result)

    def test_similarity(self):
        embedder = LocalEmbedder()
        sim = embedder.similarity("hello world", "hello world")
        assert 0.99 <= sim <= 1.01
