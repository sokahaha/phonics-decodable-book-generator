#!/usr/bin/env python3
"""
Build a decodable phonics book from story data and render HTML/PDF.

Usage:
    python build_book.py /path/to/book_data.json --output-dir ./output

book_data.json schema:
{
  "title": "Elsa's Icy Trip",
  "subtitle": "A Decodable Phonics Book",
  "theme": "Frozen / 冰雪奇缘",
  "hero_name": "Elsa",
  "hero_description": "Elsa can make ice and snow. She is kind and brave.",
  "hero_image": "./images/elsa.png",
  "phase": 2,
  "phase_name": "字母音 + CVC",
  "phase_focus": "CVC words like cat, dog, sun, hat",
  "age_range": "3-6",
  "pages": [
    {
      "layout": "text-top",
      "image": "./images/page1.png",
      "sentences": ["Elsa has a red cup.", "The sun is up."]
    }
  ]
}
"""

from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import re
import sys
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader

# Import local phonics marker.
sys.path.insert(0, str(Path(__file__).parent))
from phonics_marker import (
    FUTURE_GRAPHEMES,
    PHASE_NEW_GRAPHEMES,
    TRICKY_WORDS,
    mark_sentence,
    normalize_phase,
)


PHASE_DEFAULTS = {
    "1": {"sentences": 0, "pages": 6},
    "2": {"sentences": 1, "pages": 6},
    "3": {"sentences": (1, 2), "pages": 8},
    "4": {"sentences": 2, "pages": 8},
    "5": {"sentences": (2, 3), "pages": 8},
    "5.5": {"sentences": (2, 3), "pages": 8},
    "6": {"sentences": (2, 3), "pages": 8},
}

SOUND_FAMILIES = {
    "ai", "ee", "igh", "oa", "oo", "y-oo", "r", "n", "m", "ch", "k", "sh",
    "j", "v", "u", "e", "i", "s", "zh-z", "ar", "or", "ur", "air", "ear",
}
SPELLING_RULES = {
    "plural-s", "plural-es", "ing", "past-ed", "ful", "comparative-er", "superlative-est",
    "past-en", "y-ending", "ly", "prefix-un",
}
COVERAGE_MODES = {"new-focus", "phase-review"}

REWARD_MESSAGES = {
    1: "Well done! You earned 1 star!",
    2: "Great job! You earned 2 stars!",
    3: "Amazing! You earned 3 stars!",
}


def assign_reading_milestones(pages: list[dict[str, Any]], enabled: bool) -> None:
    """Attach 1/3, 2/3, and completion rewards to the relevant story pages."""
    for page in pages:
        page.pop("progress", None)
    if not enabled or not pages:
        return

    page_count = len(pages)
    thresholds = {
        math.ceil(page_count / 3): 1,
        math.ceil(page_count * 2 / 3): 2,
        page_count: 3,
    }
    for index, page in enumerate(pages, 1):
        earned = [stars for threshold, stars in thresholds.items() if index >= threshold]
        stars = max(earned, default=0)
        page["progress"] = {
            "stars": stars,
            "message": REWARD_MESSAGES[stars] if index in thresholds else "",
        }


def validate_book_data(data: dict[str, Any], require_text_approval: bool = True) -> None:
    """Fail loudly before producing a preview or final book with invalid content."""
    phase = normalize_phase(data.get("phase", 2))

    approvals = data.get("approvals", {})
    if approvals.get("design") is not True:
        raise ValueError("Design must be confirmed by the parent before building a preview")
    if require_text_approval and approvals.get("text") is not True:
        raise ValueError(
            "Design and text must be confirmed by the parent before building the final book"
        )

    pages = data.get("pages", [])
    if phase == "1" and any(page.get("sentences") for page in pages):
        raise ValueError("Phase 1 books must not contain decodable sentences")

    requested_pages = data.get("story_page_count")
    if requested_pages is not None and len(pages) != int(requested_pages):
        raise ValueError(f"expected {requested_pages} story pages, got {len(pages)}")

    requested_sentences = data.get("sentences_per_page")
    if requested_sentences is not None:
        requested_sentences = int(requested_sentences)
        if requested_sentences < 0 or requested_sentences > 4:
            raise ValueError("sentences_per_page must be between 0 and 4")
        for idx, page in enumerate(pages, 1):
            if len(page.get("sentences", [])) != requested_sentences:
                raise ValueError(f"page {idx} does not match sentences_per_page={requested_sentences}")
    if phase == "5.5":
        sound_family = str(data.get("sound_family", "")).lower()
        if sound_family not in SOUND_FAMILIES:
            raise ValueError(
                "Phase 5.5 books require a supported sound_family, for example 'ee' or 'air'"
            )
    if phase == "6":
        spelling_rule = str(data.get("spelling_rule", "")).lower()
        if spelling_rule not in SPELLING_RULES:
            raise ValueError(
                "Phase 6 books require a spelling_rule, for example 'past-ed' or 'prefix-un'"
            )

    bridge_words = {str(word).lower() for word in data.get("bridge_words", [])}
    validate_coverage(data, phase, bridge_words)
    preteach_words = data.get("preteach_words", [])
    if not isinstance(preteach_words, list):
        raise ValueError("preteach_words must be a list of words or word objects")
    preteach_keys = {
        str(item.get("word", "")).lower() if isinstance(item, dict) else str(item).lower()
        for item in preteach_words
    }
    if "" in preteach_keys:
        raise ValueError("every preteach_words entry must include a word")
    if len(preteach_keys | bridge_words) > 6:
        raise ValueError("keep preteach_words and bridge_words to six or fewer unique words")
    if bridge_words:
        story_text = " ".join(
            sentence for page in pages for sentence in page.get("sentences", [])
        ).lower()
        total_words = len(re.findall(r"[a-z]+", story_text)) or 1
        bridge_count = sum(
            len(re.findall(rf"\b{re.escape(word)}\b", story_text)) for word in bridge_words
        )
        budget = float(data.get("bridge_word_budget", 0.15))
        if not 0 < budget <= 0.2:
            raise ValueError("bridge_word_budget must be greater than 0 and no more than 0.2")
        if bridge_count > max(1, total_words * budget):
            raise ValueError(
                f"bridge words exceed the {budget:.0%} story-word budget "
                f"({bridge_count}/{total_words})"
            )


def _normalize_target(grapheme: str) -> str:
    return grapheme.lower().strip().replace("-", "_")


def coverage_mode(data: dict[str, Any]) -> str:
    """Infer a safe default: a named focus is new teaching; a bare phase is review."""
    mode = data.get("coverage_mode")
    if mode is None:
        return "new-focus" if data.get("target_graphemes") else "phase-review"
    mode = str(mode).lower()
    if mode not in COVERAGE_MODES:
        raise ValueError("coverage_mode must be 'new-focus' or 'phase-review'")
    return mode


def _word_uses_magic_e(word: str) -> str | None:
    match = re.search(r"([aeiou])[bcdfghjklmnpqrstvwxz]e$", word)
    return f"{match.group(1)}_e" if match else None


def validate_coverage(data: dict[str, Any], phase: str, bridge_words: set[str]) -> None:
    """Keep a focused book from silently introducing peer or future phonics rules."""
    mode = coverage_mode(data)
    if mode == "phase-review" or phase in {"1", "5.5", "6"}:
        return

    targets = {_normalize_target(str(item)) for item in data.get("target_graphemes", []) if item}
    if phase in {"3", "4", "5"} and not targets:
        raise ValueError(f"Phase {phase} new-focus books require target_graphemes")

    # Phase 2's individual letters are the building blocks needed to make any CVC
    # practice word, including an approved P2 extension such as ow.
    current = set() if phase == "2" else {grapheme for grapheme, _ in PHASE_NEW_GRAPHEMES[phase]}
    blocked = (current - targets) | (set(FUTURE_GRAPHEMES[phase]) - targets)
    if not blocked:
        return

    story_words = re.findall(
        r"[a-z]+", " ".join(
            sentence for page in data.get("pages", []) for sentence in page.get("sentences", [])
        ).lower(),
    )
    for word in story_words:
        if word in bridge_words or word in TRICKY_WORDS:
            continue
        used = {grapheme for grapheme in blocked if "_" not in grapheme and grapheme in word}
        magic_e = _word_uses_magic_e(word)
        if magic_e and magic_e in blocked:
            used.add(magic_e)
        if used:
            raise ValueError(
                f"new-focus coverage blocks {', '.join(sorted(used))} in '{word}'; "
                "use an earlier-rule word, add it as an approved bridge word, or choose phase-review"
            )


def prepare_preteach_words(data: dict[str, Any]) -> None:
    """Normalize parent-led whole-word previews and include all bridge words."""
    normalized: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in data.get("preteach_words", []):
        entry = item if isinstance(item, dict) else {"word": str(item)}
        word = str(entry["word"]).strip()
        key = word.lower()
        if key and key not in seen:
            normalized.append({
                "word": word,
                "note": str(entry.get("note", "家长先带读")),
            })
            seen.add(key)
    for word in data.get("bridge_words", []):
        key = str(word).lower()
        if key not in seen:
            normalized.append({"word": str(word), "note": "故事核心词"})
            seen.add(key)
    data["preteach_words"] = normalized


def prepare_coverage_label(data: dict[str, Any]) -> None:
    mode = coverage_mode(data)
    targets = ", ".join(str(item) for item in data.get("target_graphemes", []))
    if mode == "new-focus":
        data["coverage_label"] = f"新授聚焦：{targets or '当前目标规则'}；自然复习前序已学规则。"
    else:
        data["coverage_label"] = f"阶段复习：允许本阶段已学规则自然出现{('；重点复习 ' + targets) if targets else '。'}"


def validate_image_paths(data: dict[str, Any], output_dir: Path) -> None:
    """Ensure confirmed final-book images exist beside the HTML output."""
    paths = [data.get("hero_image"), data.get("cover_image"), data.get("back_cover_image")]
    paths.extend(page.get("image") for page in data.get("pages", []))
    missing = []
    for image in paths:
        if image and not (output_dir / image).is_file():
            missing.append(image)
    if missing:
        raise FileNotFoundError("missing final-book images: " + ", ".join(missing))


def build_html(data: dict[str, Any], template_path: str, require_text_approval: bool = True) -> str:
    """Render the HTML book using Jinja2."""
    validate_book_data(data, require_text_approval=require_text_approval)
    prepare_preteach_words(data)
    prepare_coverage_label(data)
    # Treat the hero name as a tricky word so it is not phoneme-marked.
    hero_name = data.get("hero_name", "").strip()
    character_names = [hero_name, *data.get("supporting_characters", [])]
    for character_name in character_names:
        if character_name:
            TRICKY_WORDS.add(str(character_name).lower())

    template_dir = os.path.dirname(template_path)
    template_name = os.path.basename(template_path)
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template(template_name)

    # Annotate every sentence with phoneme dots.
    phase = normalize_phase(data.get("phase", 2))
    pages = data.get("pages", [])
    assign_reading_milestones(pages, data.get("reading_rewards", True))
    for page in data.get("pages", []):
        bridge_words = {str(word).lower() for word in data.get("bridge_words", [])}
        extra_graphemes = {str(word).lower() for word in data.get("target_graphemes", [])}
        page["sentences"] = [
            mark_sentence(sentence, phase, bridge_words, extra_graphemes)
            for sentence in page.get("sentences", [])
        ]

    return template.render(**data)


def build_pdf(html_path: str, pdf_path: str) -> None:
    """Convert HTML to PDF using available tools."""
    errors = []

    # Try WeasyPrint first (best print CSS support).
    # Suppress noisy import warnings when system libraries are missing.
    try:
        with contextlib.redirect_stdout(None), contextlib.redirect_stderr(None):
            from weasyprint import HTML
        HTML(html_path).write_pdf(pdf_path)
        return
    except Exception as exc:  # pragma: no cover
        errors.append(f"weasyprint: {exc}")

    # Fallback to Playwright if available.
    try:
        with contextlib.redirect_stdout(None), contextlib.redirect_stderr(None):
            from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(f"file://{os.path.abspath(html_path)}")
            page.pdf(path=pdf_path, format="A4", landscape=True, print_background=True)
            browser.close()
        return
    except Exception as exc:  # pragma: no cover
        errors.append(f"playwright: {exc}")

    raise RuntimeError(
        "Could not generate PDF. Install weasyprint or playwright.\n" + "\n".join(errors)
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a decodable phonics book.")
    parser.add_argument("input", help="Path to book_data.json")
    parser.add_argument(
        "--template",
        default=os.path.join(os.path.dirname(__file__), "..", "assets", "book-template.html"),
        help="Path to Jinja2 HTML template",
    )
    parser.add_argument("--output-dir", default=".", help="Directory for outputs")
    parser.add_argument("--pdf", action="store_true", help="Also generate PDF if possible")
    parser.add_argument("--require-images", action="store_true", help="Require all referenced images to exist")
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Build a no-image text/layout preview after design approval but before text approval",
    )
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if args.preview and args.require_images:
        parser.error("--preview cannot be combined with --require-images")
    if args.require_images:
        validate_image_paths(data, output_dir)

    slug = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in data.get("title", "book"))
    html_path = output_dir / f"{slug}.html"
    pdf_path = output_dir / f"{slug}.pdf"

    html = build_html(
        data,
        os.path.abspath(args.template),
        require_text_approval=not args.preview,
    )
    html_path.write_text(html, encoding="utf-8")
    print(f"HTML written to: {html_path}")

    if args.pdf:
        try:
            build_pdf(str(html_path), str(pdf_path))
            print(f"PDF written to: {pdf_path}")
        except RuntimeError as exc:
            print(f"Warning: {exc}", file=sys.stderr)
            print("HTML is ready; generate PDF manually from the HTML.", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
