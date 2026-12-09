"""Name normalisation for matching Turkish university names (Turkish dotted/dotless i, diacritics, word order noise)."""
import re
import unicodedata

TR = str.maketrans({"İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s", "Ğ": "g", "ğ": "g", "Ç": "c", "ç": "c",
                    "Ö": "o", "ö": "o", "Ü": "u", "ü": "u", "Â": "a", "â": "a", "Î": "i", "î": "i", "Û": "u", "û": "u"})
DROP = r"\b(universitesi|university|universitesi|univ|of|the|vakif|foundation|ve|and)\b"


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).translate(TR)).encode("ascii", "ignore").decode().lower()
    s = re.sub(DROP, " ", s)
    return re.sub(r"[^a-z0-9]", "", s)
