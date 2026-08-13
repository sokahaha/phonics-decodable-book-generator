#!/usr/bin/env python3
"""Regression checks for Junior phase boundaries and required book focus fields."""

import sys
import unittest
from pathlib import Path
from typing import Union

sys.path.insert(0, str(Path(__file__).parent))
from build_book import build_html, validate_book_data
from phonics_marker import mark_word, normalize_phase, split_into_phonemes


class JuniorPhaseTests(unittest.TestCase):
    def test_phase_three_adds_the_next_28_sounds(self) -> None:
        self.assertEqual([part[0] for part in split_into_phonemes("quiz", 3)], ["qu", "i", "z"])
        self.assertEqual(split_into_phonemes("quiz", 2), [])

    def test_phase_four_keeps_blends_as_separate_sounds(self) -> None:
        marked = mark_word("spring", 4)
        self.assertEqual(marked.count("marker-dot"), 4)  # s, p, r, i
        self.assertEqual(marked.count("marker-underline"), 1)  # previously learned ng

    def test_phase_five_adds_extended_patterns(self) -> None:
        marked = mark_word("phone", 5)
        self.assertIn("marker-underline", marked)  # ph is one spelling unit
        self.assertEqual(split_into_phonemes("phone", 4), [])

    def test_phase_five_marks_magic_e_after_an_initial_blend(self) -> None:
        marked = mark_word("plane", 5)
        self.assertEqual(marked.count("marker-dot"), 3)  # p, l and n
        self.assertEqual(marked.count("marker-underline"), 2)  # a_e split digraph

    def test_phase_five_point_five_and_six_are_not_coerced(self) -> None:
        self.assertEqual(normalize_phase(5.5), "5.5")
        self.assertEqual(normalize_phase("6"), "6")

    def test_phase_five_point_five_requires_one_sound_family(self) -> None:
        data = _book_data(5.5)
        with self.assertRaisesRegex(ValueError, "sound_family"):
            validate_book_data(data)
        data["sound_family"] = "ee"
        validate_book_data(data)

    def test_phase_one_never_accepts_story_sentences(self) -> None:
        data = _book_data(1)
        data["sentences_per_page"] = 1
        with self.assertRaisesRegex(ValueError, "Phase 1"):
            validate_book_data(data)

    def test_preview_allows_unconfirmed_text_but_not_unconfirmed_design(self) -> None:
        data = _book_data(2)
        data["approvals"]["text"] = False
        validate_book_data(data, require_text_approval=False)
        with self.assertRaisesRegex(ValueError, "text"):
            validate_book_data(data)
        data["approvals"]["design"] = False
        with self.assertRaisesRegex(ValueError, "Design"):
            validate_book_data(data, require_text_approval=False)

    def test_bridge_and_sight_words_are_pre_taught_before_the_story(self) -> None:
        data = _book_data(2)
        data["title"] = "Test"
        data["subtitle"] = "A Book"
        data["theme"] = "Park"
        data["hero_name"] = "Lia"
        data["hero_description"] = "Lia can read."
        data["phase_name"] = "Letter Sounds"
        data["phase_focus"] = "CVC"
        data["age_range"] = "4-6"
        data["bridge_words"] = ["magic"]
        data["preteach_words"] = [{"word": "the", "note": "A word to know by sight"}]
        data["pages"] = [{"sentences": ["The magic cat can run."]}]
        template = Path(__file__).parent.parent / "assets" / "book-template.html"
        html = build_html(data, str(template))
        self.assertLess(html.index('class="page words-page"'), html.index('class="page story-page'))
        self.assertIn("故事核心词", html)
        self.assertIn("家长阅读指南", html)

    def test_new_focus_allows_prior_rules_but_blocks_unselected_peer_rules(self) -> None:
        data = _book_data(3)
        data["target_graphemes"] = ["ai"]
        data["pages"] = [{"sentences": ["Rain is on a cat."]}]
        validate_book_data(data)
        data["pages"] = [{"sentences": ["A ship is on a cat."]}]
        with self.assertRaisesRegex(ValueError, "blocks sh"):
            validate_book_data(data)
        data["coverage_mode"] = "phase-review"
        validate_book_data(data)

    def test_oo_focus_marks_common_oo_words(self) -> None:
        for word in ("moon", "book", "look", "too", "zoo", "good", "food", "soon"):
            marked = mark_word(word, 3, set(), {"oo"})
            self.assertNotIn('class="word no-mark"', marked)
            self.assertIn("marker-underline", marked)

    def test_phase_six_requires_one_spelling_rule(self) -> None:
        data = _book_data(6)
        with self.assertRaisesRegex(ValueError, "spelling_rule"):
            validate_book_data(data)
        data["spelling_rule"] = "past-ed"
        validate_book_data(data)


def _book_data(phase: Union[int, float]) -> dict:
    return {
        "phase": phase,
        "approvals": {"design": True, "text": True},
        "pages": [{"sentences": ["A cat can run."]}],
    }


if __name__ == "__main__":
    unittest.main()
