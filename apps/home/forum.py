"""Forum helpers: bad-word filter."""
import re
from functools import lru_cache
from pathlib import Path

BADWORDS_FILE = Path(__file__).with_name("badword.txt")


@lru_cache(maxsize=1)
def bad_words():
    return [w.strip().lower() for w in BADWORDS_FILE.read_text(encoding="utf-8").splitlines() if w.strip()]


def contains_bad_word(*texts):
    """True when any text contains a whole word listed in badword.txt."""
    words = set(re.findall(r"\w+", " ".join(texts).lower()))
    return any(word in words for word in bad_words())
