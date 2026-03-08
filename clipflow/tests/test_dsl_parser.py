import pytest
from clipflow.dsl.parser import PlaceholderParser, Placeholder


class TestPlaceholderParser:
    def test_parse_simple(self):
        parser = PlaceholderParser()
        placeholders = parser.parse("{{retrieve:redis config}}")
        
        assert len(placeholders) == 1
        assert placeholders[0].operation == "retrieve"
        assert placeholders[0].body == "redis config"
        assert placeholders[0].params == {}

    def test_parse_with_params(self):
        parser = PlaceholderParser()
        placeholders = parser.parse("{{retrieve:redis config|type=code|since=7d}}")
        
        assert len(placeholders) == 1
        assert placeholders[0].operation == "retrieve"
        assert placeholders[0].body == "redis config"
        assert placeholders[0].params["type"] == "code"
        assert placeholders[0].params["since"] == "7d"

    def test_parse_multiple(self):
        parser = PlaceholderParser()
        text = "{{retrieve:error|type=error}}{{filter:type=code}}"
        placeholders = parser.parse(text)
        
        assert len(placeholders) == 2
        assert placeholders[0].operation == "retrieve"
        assert placeholders[1].operation == "filter"

    def test_parse_nested(self):
        parser = PlaceholderParser()
        text = "{{summarize:{{filter:type=code}}}}"
        placeholders = parser.parse(text)
        
        assert len(placeholders) == 1
        assert placeholders[0].operation == "summarize"
        assert placeholders[0].body == "{{filter:type=code}}"

    def test_resolve(self):
        parser = PlaceholderParser()
        
        def mock_resolve(body, params):
            return f"resolved:{body}"
        
        parser.register_resolver("test", mock_resolve)
        
        result = parser.resolve("Hello {{test:world}}!")
        assert result == "Hello resolved:world!"

    def test_resolve_missing_resolver(self):
        parser = PlaceholderParser()
        
        result = parser.resolve("Hello {{unknown:world}}!")
        assert "unknown" in result.lower() or "error" in result.lower()
