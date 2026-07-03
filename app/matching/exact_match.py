from app.data_loader import LanguageIndex
from app.matching.fuzzy_match import fuzzy_lookup


def lookup_exact(index: LanguageIndex, key: str) -> list[dict]:
    return index.entries_by_headword.get(key, [])


def resolve_word(index: LanguageIndex, token: str) -> tuple[list[dict], bool, float | None]:
    """Exact lookup first, falling back to the best fuzzy match. Returns
    (entries, is_fuzzy, fuzzy_score) -- entries is [] when nothing matched."""
    entries = lookup_exact(index, token)
    if entries:
        return entries, False, None
    candidates = fuzzy_lookup(index, token)
    if candidates:
        entries = lookup_exact(index, candidates[0].headword)
        if entries:
            return entries, True, candidates[0].score
    return [], False, None
