import hashlib
import re
from typing import Optional

from clipflow.db.models import ContentType


class Classifier:
    CODE_PATTERNS = [
        r"^(import|from)\s+\w+",
        r"^(def|class|async\s+def|async\s+def)\s+\w+",
        r"\{[\s\S]*\}",
        r";\s*$",
        r"^\s*(if|elif|else|for|while|try|except|finally|with|return)\s*",
        r"^\s*//",  # JavaScript/Go single line
        r"^\s*#",   # Python/Shell comment
        r"<\?php",
        r"^package\s+\w+",
    ]

    URL_PATTERN = re.compile(
        r"^https?://[^\s<>'\"{}|\\^`\[\]]+",
        re.IGNORECASE,
    )

    ERROR_PATTERNS = [
        r"Traceback \(most recent calllast\)",
        r"^\s*File\s+\".+\",\s+line\s+\d+",
        r"(Error|Exception|Traceback):",
        r"^\s*at\s+[\w.]+\([\w., ]+\)",
        r"^\s*Caused by:",
    ]

    COMMAND_PATTERNS = [
        r"^\s*\$\s+",
        r"^\s*>\s+",
        r"^\s*#\s+(git|docker|kubectl|npm|pip|python)",
        r"^\s*(git|docker|kubectl|npm|yarn|pip|python|node)\s+",
    ]

    EMAIL_PATTERN = re.compile(
        r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    )

    JSON_PATTERN = re.compile(r"^\s*[\[{]", re.MULTILINE)

    def __init__(self):
        self.code_regexes = [re.compile(p, re.MULTILINE) for p in self.CODE_PATTERNS]
        self.error_regexes = [re.compile(p, re.MULTILINE | re.IGNORECASE) for p in self.ERROR_PATTERNS]
        self.command_regexes = [re.compile(p, re.MULTILINE) for p in self.COMMAND_PATTERNS]

    def classify(self, content: str) -> ContentType:
        content = content.strip()

        if not content:
            return ContentType.TEXT

        if self.EMAIL_PATTERN.match(content):
            return ContentType.EMAIL

        if self.URL_PATTERN.match(content):
            return ContentType.URL

        if self._is_json(content):
            return ContentType.JSON

        if any(r.search(content) for r in self.error_regexes):
            return ContentType.ERROR

        if any(r.search(content) for r in self.command_regexes):
            return ContentType.COMMAND

        if any(r.search(content) for r in self.code_regexes):
            return ContentType.CODE

        if len(content) < 2000 and any(c in content for c in "{}[]()<>"):
            return ContentType.CODE

        return ContentType.SNIPPET if len(content) < 500 else ContentType.TEXT

    def _is_json(self, content: str) -> bool:
        import json
        try:
            json.loads(content)
            return True
        except (json.JSONDecodeError, ValueError):
            return False

    def get_content_hash(self, content: str) -> str:
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def extract_url_metadata(self, content: str) -> Optional[dict]:
        match = self.URL_PATTERN.match(content)
        if match:
            url = match.group(0)
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return {
                "domain": parsed.netloc,
                "path": parsed.path,
                "scheme": parsed.scheme,
            }
        return None


classifier = Classifier()
