import pytest
from clipflow.capture.classifier import Classifier, classifier


class TestClassifier:
    def test_classify_code(self):
        code = "def hello():\n    print('world')"
        assert classifier.classify(code).value == "code"

    def test_classify_url(self):
        url = "https://github.com/octocat/Hello-World"
        assert classifier.classify(url).value == "url"

    def test_classify_error(self):
        error = "Traceback (most recent call last):\n  File 'test.py', line 1"
        assert classifier.classify(error).value == "error"

    def test_classify_command(self):
        cmd = "$ git commit -m 'test'"
        assert classifier.classify(cmd).value == "command"

    def test_classify_email(self):
        email = "user@example.com"
        assert classifier.classify(email).value == "email"

    def test_classify_json(self):
        json_str = '{"key": "value", "num": 123}'
        assert classifier.classify(json_str).value == "json"

    def test_classify_text(self):
        text = "This is just a regular text"
        result = classifier.classify(text)
        assert result.value in ["snippet", "text"]

    def test_get_content_hash(self):
        content = "test content"
        hash1 = classifier.get_content_hash(content)
        hash2 = classifier.get_content_hash(content)
        assert hash1 == hash2
        assert len(hash1) == 64

    def test_extract_url_metadata(self):
        url = "https://github.com/user/repo?tab=stars"
        metadata = classifier.extract_url_metadata(url)
        assert metadata is not None
        assert metadata["domain"] == "github.com"
        assert metadata["scheme"] == "https"
