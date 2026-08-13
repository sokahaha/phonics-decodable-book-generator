#!/usr/bin/env python3
"""Render Junior decodable-book phonics markers.

Single phonemes receive dots; multi-letter graphemes receive one underline;
consonant blends keep one dot per consonant.
"""

from __future__ import annotations

import re
from typing import Iterable, List, Tuple, Union


TRICKY_WORDS = {
    "the", "a", "an", "are", "was", "were", "be", "been", "have", "has", "had",
    "do", "does", "did", "will", "would", "could", "should", "may", "might", "can",
    "said", "says", "come", "some", "one", "two", "i", "you", "he", "she", "we",
    "they", "it", "me", "him", "her", "us", "them", "my", "your", "his", "its",
    "our", "their", "this", "that", "these", "those", "with", "for", "from", "of",
    "to", "into", "by", "on", "at", "in", "up", "down", "out", "off", "over", "under",
    "again", "once", "here", "there", "where", "when", "what", "who", "why", "how",
    "all", "call", "ball", "walk", "talk", "many", "any",
}

Phase = Union[int, float, str]
Grapheme = Tuple[str, str]


def normalize_phase(phase: Phase) -> str:
    """Return a supported Junior phase key without silently coercing 5.5 to 5."""
    value = str(phase).strip().lower().removeprefix("phase ").removeprefix("p")
    if value.endswith(".0"):
        value = value[:-2]
    if value not in PHASE_GRAPHEMES:
        raise ValueError("phase must be one of 1, 2, 3, 4, 5, 5.5, or 6")
    return value


def _merge_mappings(*groups: Iterable[Grapheme]) -> List[Grapheme]:
    """Keep the first meaning for each spelling and match long spellings first."""
    seen: set[str] = set()
    merged: List[Grapheme] = []
    for group in groups:
        for grapheme, phoneme in group:
            if grapheme not in seen:
                seen.add(grapheme)
                merged.append((grapheme, phoneme))
    return sorted(merged, key=lambda item: len(item[0]), reverse=True)


# Junior Phase 2: the first 23 letter sounds.
P2: List[Grapheme] = [
    ("ck", "k"), ("ff", "f"), ("ll", "l"), ("ss", "s"),
    ("s", "s"), ("a", "a"), ("t", "t"), ("p", "p"), ("i", "i"),
    ("n", "n"), ("m", "m"), ("d", "d"), ("g", "g"), ("o", "o"),
    ("c", "k"), ("k", "k"), ("e", "e"), ("u", "u"), ("r", "r"),
    ("h", "h"), ("b", "b"), ("f", "f"), ("l", "l"),
]

# Junior Phase 3: the next 28 letter sounds.  These are deliberately explicit so
# the story planner does not confuse a later spelling with an earlier one.
P3_NEW: List[Grapheme] = [
    ("igh", "igh"), ("air", "air"), ("ear", "ear"), ("ure", "ure"),
    ("zz", "z"), ("qu", "qu"), ("ch", "ch"), ("sh", "sh"), ("th", "th"),
    ("ng", "ng"), ("ai", "ai"), ("ee", "ee"), ("oa", "oa"), ("oi", "oi"),
    ("oo", "oo"), ("ow", "ow"), ("ar", "ar"), ("er", "er"), ("ur", "ur"),
    ("or", "or"), ("j", "j"), ("v", "v"), ("w", "w"), ("x", "ks"),
    ("y", "y"), ("z", "z"),
]

# Junior Phase 4: adjacent consonants.  Each spelling below is rendered as separate
# dots, because blends contain adjacent phonemes rather than one new phoneme.
P4_NEW: List[Grapheme] = [
    ("scr", "scr"), ("shr", "shr"), ("spl", "spl"), ("spr", "spr"),
    ("squ", "squ"), ("str", "str"), ("thr", "thr"),
    ("bl", "bl"), ("cl", "cl"), ("fl", "fl"), ("gl", "gl"), ("pl", "pl"),
    ("sl", "sl"), ("br", "br"), ("cr", "cr"), ("dr", "dr"), ("fr", "fr"),
    ("gr", "gr"), ("pr", "pr"), ("tr", "tr"), ("sc", "sc"), ("sk", "sk"),
    ("sm", "sm"), ("sn", "sn"), ("sp", "sp"), ("st", "st"), ("sw", "sw"),
    ("tw", "tw"), ("ct", "ct"), ("ft", "ft"), ("ld", "ld"), ("lf", "lf"),
    ("lk", "lk"), ("lp", "lp"), ("lt", "lt"), ("mp", "mp"), ("nd", "nd"),
    ("nk", "nk"), ("nt", "nt"), ("pt", "pt"), ("rd", "rd"), ("rk", "rk"),
    ("rm", "rm"), ("rn", "rn"), ("rp", "rp"), ("rt", "rt"),
]

# Junior Phase 5: 20 extended letter patterns.  The course image labels /zh/ as a
# sound.  It is not a single English spelling, so it stays a teaching focus only
# until a school-specific spelling list is supplied.
P5_NEW: List[Grapheme] = [
    ("a_e", "a_e"), ("e_e", "e_e"), ("i_e", "i_e"), ("o_e", "o_e"),
    ("u_e", "u_e"), ("ay", "ay"), ("ou", "ou"), ("ie", "ie"), ("ea", "ea"),
    ("oy", "oy"), ("ir", "ir"), ("ue", "ue"), ("aw", "aw"), ("wh", "wh"),
    ("ph", "ph"), ("ew", "ew"), ("oe", "oe"), ("au", "au"), ("ey", "ey"),
]

PHASE_GRAPHEMES: dict[str, List[Grapheme]] = {
    "1": [],
    "2": _merge_mappings(P2),
    "3": _merge_mappings(P3_NEW, P2),
    "4": _merge_mappings(P4_NEW, P3_NEW, P2),
    "5": _merge_mappings(P5_NEW, P4_NEW, P3_NEW, P2),
    # P5.5 compares spellings within one selected sound family, using P5 decoding.
    "5.5": _merge_mappings(P5_NEW, P4_NEW, P3_NEW, P2),
    # P6 is word study; its words retain all previously learned decoding mappings.
    "6": _merge_mappings(P5_NEW, P4_NEW, P3_NEW, P2),
}

BLENDS = {grapheme for grapheme, _ in P4_NEW}
PHASE_ORDER = ("1", "2", "3", "4", "5", "5.5", "6")
PHASE_NEW_GRAPHEMES: dict[str, List[Grapheme]] = {
    "1": [], "2": P2, "3": P3_NEW, "4": P4_NEW, "5": P5_NEW, "5.5": [], "6": [],
}
FUTURE_GRAPHEMES = {
    phase: {
        grapheme
        for later_phase in PHASE_ORDER[index + 1:]
        for grapheme, _ in PHASE_NEW_GRAPHEMES[later_phase]
        if len(grapheme) > 1 and "_" not in grapheme
    }
    for index, phase in enumerate(PHASE_ORDER)
}


def _looks_like_magic_e(word: str) -> bool:
    return (
        len(word) >= 4
        and word.endswith("e")
        and word[-2] in "bcdfghjklmnpqrstvwxz"
        and word[-3] in "aeiou"
    )


def split_into_phonemes(
    word: str, phase: Phase, extra_graphemes: set[str] | None = None
) -> List[Grapheme]:
    """Split a word into graphemes, returning [] when the selected phase cannot.

    ``extra_graphemes`` supports an explicitly approved extension, such as P2 + ow.
    """
    phase_key = normalize_phase(phase)
    word_lower = word.lower()
    approved_extensions = {grapheme.lower() for grapheme in extra_graphemes or set() if grapheme}
    if phase_key not in {"5", "5.5", "6"} and _looks_like_magic_e(word_lower):
        return []
    if any(
        future not in approved_extensions and future in word_lower
        for future in FUTURE_GRAPHEMES[phase_key]
    ):
        return []

    mappings = list(PHASE_GRAPHEMES[phase_key])
    if extra_graphemes:
        mappings = _merge_mappings(
            [(grapheme.lower(), grapheme.lower()) for grapheme in approved_extensions],
            mappings,
        )
    result: List[Grapheme] = []
    index = 0
    while index < len(word_lower):
        for grapheme, phoneme in mappings:
            if word_lower.startswith(grapheme, index):
                result.append((grapheme, phoneme))
                index += len(grapheme)
                break
        else:
            return []
    return result


def _render_word_html(word: str, phonemes: List[Grapheme]) -> str:
    if not phonemes:
        return f'<span class="word no-mark"><span class="word-text">{word}</span><span class="mark-row"></span></span>'

    text_html = ""
    marker_html = ""
    cursor = 0
    for grapheme, _ in phonemes:
        if grapheme in BLENDS:
            for letter in grapheme:
                surface = word[cursor:cursor + 1] or letter
                cursor += 1
                text_html += f'<span class="grapheme-token"><span class="grapheme-text">{surface}</span></span>'
                marker_html += '<span class="mark-unit marker-dot"></span>'
            continue

        display = grapheme.replace("_", "")
        surface = word[cursor:cursor + len(display)] or display
        cursor += len(display)
        text_html += f'<span class="grapheme-token"><span class="grapheme-text">{surface}</span></span>'
        if len(grapheme) > 1:
            marker_html += f'<span class="mark-unit marker-underline" style="--marker-width:{max(1, len(display))}ch"></span>'
        else:
            marker_html += '<span class="mark-unit marker-dot"></span>'

    return f'<span class="word"><span class="word-text">{text_html}</span><span class="mark-row">{marker_html}</span></span>'


def _split_magic_e(word: str, phase: Phase) -> List[Grapheme] | None:
    """Segment CVCe and CCVCe words while preserving the split digraph ends."""
    word_lower = word.lower()
    if not _looks_like_magic_e(word_lower):
        return None

    prefix = word_lower[:-3]
    prefix_phonemes = split_into_phonemes(prefix, phase) if prefix else []
    if prefix and not prefix_phonemes:
        return None
    return prefix_phonemes + [
        (word_lower[-3] + "_", word_lower[-3] + "_e"),
        (word_lower[-2], word_lower[-2]),
        ("_e", "silent"),
    ]


def mark_word(
    word: str,
    phase: Phase,
    bridge_words: set[str] | None = None,
    extra_graphemes: set[str] | None = None,
) -> str:
    """Return a word with Junior phonics markers, or leave unsupported words whole."""
    if not word or not re.search(r"[a-zA-Z]", word):
        return word

    phase_key = normalize_phase(phase)
    clean = word.strip(".,!?;:\"'()[]")
    lower = clean.lower()
    if bridge_words and lower in bridge_words:
        return f'<span class="word bridge-word"><span class="word-text">{word}</span><span class="mark-row"></span></span>'
    if lower in TRICKY_WORDS:
        return f'<span class="word no-mark"><span class="word-text">{word}</span><span class="mark-row"></span></span>'

    if phase_key in {"5", "5.5", "6"}:
        magic_e = _split_magic_e(clean, phase_key)
        if magic_e:
            return _render_word_html(clean, magic_e)

    phonemes = split_into_phonemes(clean, phase_key, extra_graphemes)
    return _render_word_html(word, phonemes)


def mark_sentence(
    sentence: str,
    phase: Phase,
    bridge_words: set[str] | None = None,
    extra_graphemes: set[str] | None = None,
) -> str:
    tokens = re.split(r"(\s+|[^\w']+)", sentence)
    return "".join(
        mark_word(token, phase, bridge_words, extra_graphemes)
        if re.match(r"[a-zA-Z]", token) else token
        for token in tokens
    )


if __name__ == "__main__":
    import sys

    selected_phase: Phase = sys.argv[1] if len(sys.argv) > 1 else "2"
    text = sys.argv[2] if len(sys.argv) > 2 else "The cat sat on a mat."
    print(mark_sentence(text, selected_phase))
