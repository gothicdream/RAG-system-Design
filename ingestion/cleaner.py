"""
Text cleaning and normalization pipeline.
Handles Unicode normalization, PDF hyphenation wraps, and whitespace control.
"""
import re
import unicodedata

class TextCleaner:
    def clean(self, text: str) -> str:
        if not text:
            return ""

        # 1. Unicode Normalization (NFKD)
        text = unicodedata.normalize("NFKD", text)

        # 2. Remove null bytes and non-printable control characters
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

        # 3. Standardize newlines
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # 4. Fix hyphenated words split across lines
        text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)

        # 5. Collapse excessive whitespace
        text = re.sub(r"[ \t]+", " ", text)

        # 6. Collapse 3+ newlines to standard double newline
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()