#!/usr/bin/env python3
"""Regression checks for preview-only four-panel storyboards."""

import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from generate_image_prompts import generate_prompts
from split_storyboard import split_storyboard


class StoryboardTests(unittest.TestCase):
    def test_prompts_include_only_listed_locked_characters_and_reference_image(self) -> None:
        data = {
            "title": "Test", "theme": "park", "hero_name": "Lia",
            "supporting_characters": ["Max"],
            "character_reference_image": "images/character_reference.png",
            "character_profiles": [
                {"name": "Lia", "description": "seven-year-old child, black bob, yellow raincoat"},
                {"name": "Max", "description": "small brown dog, red collar"},
            ],
            "pages": [{"characters": ["Max"], "sentences": ["Max can run."]}],
        }
        page_prompt = next(prompt for prompt in generate_prompts(data) if prompt["filename"] == "page_01.png")
        self.assertEqual(page_prompt["reference_image"], "images/character_reference.png")
        self.assertIn("Max: small brown dog, red collar", page_prompt["prompt"])
        self.assertNotIn("Lia: seven-year-old child", page_prompt["prompt"])

    def test_prompts_reject_missing_page_character_profile(self) -> None:
        data = {
            "hero_name": "Lia", "character_reference_image": "reference.png",
            "character_profiles": [{"name": "Lia", "description": "black bob, yellow coat"}],
            "pages": [{"characters": ["Max"], "sentences": ["Max can run."]}],
        }
        with self.assertRaisesRegex(ValueError, "no fixed profile"):
            generate_prompts(data)

    def test_storyboard_prompt_groups_up_to_four_pages(self) -> None:
        data = {
            "title": "Test", "theme": "park", "hero_name": "Lia",
            "character_reference_image": "reference.png",
            "character_profiles": [{"name": "Lia", "description": "black bob, yellow coat"}],
            "pages": [
                {"characters": ["Lia"], "sentences": ["Page one."]},
                {"characters": ["Lia"], "sentences": ["Page two."]},
                {"characters": ["Lia"], "sentences": ["Page three."]},
            ],
        }
        prompts = generate_prompts(data, storyboard_4up=True)
        board = next(prompt for prompt in prompts if prompt["filename"] == "storyboard_01.png")
        self.assertTrue(board["preview_only"])
        self.assertEqual(board["panel_filenames"], ["page_01.png", "page_02.png", "page_03.png"])

    def test_split_storyboard_makes_four_equal_panels(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "board.png"
            image = Image.new("RGB", (400, 300))
            colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
            for index, color in enumerate(colors):
                left, top = (index % 2) * 200, (index // 2) * 150
                image.paste(color, (left, top, left + 200, top + 150))
            image.save(source)
            paths = split_storyboard(source, root / "panels", "page")
            self.assertEqual(len(paths), 4)
            with Image.open(paths[0]) as first_panel, Image.open(paths[3]) as last_panel:
                self.assertEqual(first_panel.size, (200, 150))
                self.assertEqual(last_panel.getpixel((0, 0)), (255, 255, 0))
            partial = split_storyboard(source, root / "partial", "page", start_index=5, count=3)
            self.assertEqual([path.name for path in partial], ["page_05.png", "page_06.png", "page_07.png"])


if __name__ == "__main__":
    unittest.main()
