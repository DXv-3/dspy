import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class Placeholder:
    operation: str
    body: str
    params: dict


class PlaceholderParser:
    PLACEHOLDER_PATTERN = re.compile(
        r"\{\{((?P<operation>\w+):(?P<body>[^|}]+)(?:\|(?P<params>[^}]+))?\}\}"
    )

    def __init__(self):
        self.resolvers = {}

    def register_resolver(self, operation: str, resolver):
        self.resolvers[operation] = resolver

    def parse(self, text: str) -> list[Placeholder]:
        placeholders = []
        for match in self.PLACEHOLDER_PATTERN.finditer(text):
            operation = match.group("operation")
            body = match.group("body").strip()
            params = self._parse_params(match.group("params") or "")
            placeholders.append(Placeholder(operation=operation, body=body, params=params))
        return placeholders

    def _parse_params(self, params_str: str) -> dict:
        params = {}
        if not params_str:
            return params
        for param in params_str.split("|"):
            if "=" in param:
                key, value = param.split("=", 1)
                params[key.strip()] = value.strip()
        return params

    def resolve(self, text: str) -> str:
        placeholders = self.parse(text)
        for ph in placeholders:
            resolver = self.resolvers.get(ph.operation)
            if resolver:
                try:
                    result = resolver(ph.body, ph.params)
                    text = text.replace(
                        f"{{{{{ph.operation}:{ph.body}" + 
                        ("|" + "|".join(f"{k}={v}" for k, v in ph.params.items()) if ph.params else "") + 
                        "}}",
                        str(result)
                    )
                except Exception as e:
                    text = text.replace(
                        f"{{{{{ph.operation}:{ph.body}" +
                        ("|" + "|".join(f"{k}={v}" for k, v in ph.params.items()) if ph.params else "") +
                        "}}",
                        f"[ERROR: {e}]"
                    )
        return text


parser = PlaceholderParser()
