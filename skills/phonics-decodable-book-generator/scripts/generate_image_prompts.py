#!/usr/bin/env python3
"""
Generate image prompts for a decodable phonics book.

Usage:
    python3 generate_image_prompts.py book_data.json --output-dir ./output/images > image_prompts.json

Output is a JSON list that can be fed directly to ImageGen calls.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any


STYLE_PREFIX = (
    "children's book illustration, flat color, cute, simple background, safe for kids, "
    "no text, no letters, no captions, no speech bubbles"
)


def make_prompt(scene_description: str) -> str:
    """Wrap a scene description with the unified style prefix."""
    return f"{STYLE_PREFIX}, {scene_description.strip().rstrip(',')}"


def _character_profiles(data: dict[str, Any]) -> dict[str, str]:
    """Validate the locked visual identity for every named illustrated character."""
    raw_profiles = data.get("character_profiles")
    if not isinstance(raw_profiles, list) or not raw_profiles:
        raise ValueError("character_profiles must define every named illustrated character")

    profiles: dict[str, str] = {}
    for profile in raw_profiles:
        if not isinstance(profile, dict):
            raise ValueError("each character_profiles entry must be an object")
        name = str(profile.get("name", "")).strip()
        description = str(profile.get("description", "")).strip()
        if not name or not description:
            raise ValueError("each character profile requires a name and fixed visual description")
        key = name.casefold()
        if key in profiles:
            raise ValueError(f"duplicate character profile: {name}")
        profiles[key] = f"{name}: {description}"

    required = [str(data.get("hero_name", "")).strip(), *data.get("supporting_characters", [])]
    missing = [str(name) for name in required if str(name).strip().casefold() not in profiles]
    if missing:
        raise ValueError("missing fixed character profiles for: " + ", ".join(missing))
    if not str(data.get("character_reference_image", "")).strip():
        raise ValueError("character_reference_image is required for consistent final illustrations")
    return profiles


def _page_characters(page: dict[str, Any], profiles: dict[str, str], page_index: int) -> list[str]:
    names = page.get("characters")
    if not isinstance(names, list) or not names:
        raise ValueError(f"page {page_index} must list every illustrated character in characters")
    selected: list[str] = []
    for name in names:
        key = str(name).strip().casefold()
        if key not in profiles:
            raise ValueError(f"page {page_index} character has no fixed profile: {name}")
        if key not in selected:
            selected.append(key)
    return selected


def _character_reference(profiles: dict[str, str], character_keys: list[str]) -> str:
    return "; ".join(profiles[key] for key in character_keys)


def generate_prompts(data: dict[str, Any], storyboard_4up: bool = False) -> list[dict[str, Any]]:
    """Create image prompts for cover, hero, and every story page."""
    hero_name = data.get("hero_name", "the hero")
    theme = data.get("theme", "a fun adventure")
    title = data.get("title", "My Decodable Book")
    subtitle = data.get("subtitle", "A phonics book")
    profiles = _character_profiles(data)
    all_character_keys = list(profiles)
    hero_key = hero_name.casefold()
    reference_image = str(data["character_reference_image"])
    global_character_rules = str(data.get("character_bible", "keep every listed identity unchanged"))
    layout_defaults = {
        "cover": {"aspect_ratio": "A4 landscape", "composition": "centered subject with safe margins"},
        "hero": {"aspect_ratio": "portrait", "composition": "full body, centered, no cropped limbs"},
        "story": {"aspect_ratio": "4:3 landscape", "composition": "keep the main action inside the central 80% safe area"},
        "back_cover": {"aspect_ratio": "A4 landscape", "composition": "centered subject with safe margins"},
    }

    prompts: list[dict[str, str]] = []

    # Cover
    prompts.append({
        "filename": "cover.png",
        "prompt": make_prompt(
            f"book cover for '{title}', {theme} theme, {hero_name} in the center, "
            f"locked character identities: {_character_reference(profiles, all_character_keys)}. "
            f"{global_character_rules}. Match the attached character reference exactly, "
            f"{layout_defaults['cover']['composition']}, colorful and inviting, 3-6 years old"
        ),
        "reference_image": reference_image,
        **layout_defaults["cover"],
    })

    # Hero page
    prompts.append({
        "filename": "hero.png",
        "prompt": make_prompt(
            f"portrait of {hero_name}, locked identity: {_character_reference(profiles, [hero_key])}. "
            f"{global_character_rules}. Match the attached character reference exactly, friendly expression, "
            f"{layout_defaults['hero']['composition']}, character introduction page"
        ),
        "reference_image": reference_image,
        **layout_defaults["hero"],
    })

    # Story pages. Four-up is deliberately preview-only: splitting one image lowers
    # panel resolution and is unsuitable for the final print book.
    story_pages = list(enumerate(data.get("pages", []), start=1))
    if storyboard_4up:
        for board_index in range(0, len(story_pages), 4):
            panel_group = story_pages[board_index:board_index + 4]
            panel_descriptions = []
            panel_filenames = []
            for panel_index, (page_index, page) in enumerate(panel_group, start=1):
                sentences = " ".join(page.get("sentences", []))
                characters = _page_characters(page, profiles, page_index)
                panel_descriptions.append(
                    f"panel {panel_index}: {theme} scene, locked identities: "
                    f"{_character_reference(profiles, characters)}. {global_character_rules}. "
                    f"Match the attached character reference exactly. Story text: {sentences}. One clear action"
                )
                panel_filenames.append(f"page_{page_index:02d}.png")
            prompts.append({
                "filename": f"storyboard_{board_index // 4 + 1:02d}.png",
                "panel_filenames": panel_filenames,
                "prompt": make_prompt(
                    "exact 4:3 landscape canvas split into a 2 by 2 grid of four equal 4:3 landscape panels; "
                    "each panel occupies exactly one quarter of the canvas, with no gutters, borders, labels, "
                    "or objects crossing panel edges; keep every character and action inside each panel's central 80% safe area; "
                    + "; ".join(panel_descriptions)
                    + ("; unused panels: plain matching background only" if len(panel_group) < 4 else "")
                ),
                "reference_image": reference_image,
                "aspect_ratio": "4:3 landscape",
                "composition": "exact 2×2 grid; each crop remains 4:3 landscape",
                "split_spec": {
                    "rows": 2,
                    "columns": 2,
                    "gutter": 0,
                    "panel_aspect_ratio": "4:3",
                    "panel_count": len(panel_group),
                },
                "preview_only": True,
            })
    else:
        for idx, page in story_pages:
            sentences = " ".join(page.get("sentences", []))
            characters = _page_characters(page, profiles, idx)
            prompts.append({
                "filename": f"page_{idx:02d}.png",
                "prompt": make_prompt(
                    f"{theme} scene, locked identities: {_character_reference(profiles, characters)}. "
                    f"{global_character_rules}. Match the attached character reference exactly. "
                    f"Story text: {sentences}. Simple scene with one clear action, cheerful mood, "
                    f"{layout_defaults['story']['composition']}"
                ),
                "reference_image": reference_image,
                **layout_defaults["story"],
            })

    # Back cover / closing
    prompts.append({
        "filename": "back_cover.png",
        "prompt": make_prompt(
            f"closing scene for '{title}', {hero_name} looking happy, "
            f"{theme} background, locked character identities: {_character_reference(profiles, all_character_keys)}. "
            f"{global_character_rules}. Match the attached character reference exactly, warm and satisfying ending, "
            f"{layout_defaults['back_cover']['composition']}, 3-6 years old"
        ),
        "reference_image": reference_image,
        **layout_defaults["back_cover"],
    })

    return prompts


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate image prompts for a phonics book.")
    parser.add_argument("input", help="Path to book_data.json")
    parser.add_argument("--output-dir", default=".", help="Directory where images will be saved")
    parser.add_argument(
        "--storyboard-4up",
        action="store_true",
        help="Generate four-panel storyboard prompts for screen preview; never use cropped panels for final print",
    )
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    approvals = data.get("approvals", {})
    if approvals.get("design") is not True or approvals.get("text") is not True:
        parser.error("design and text must be parent-approved before generating image prompts")

    prompts = generate_prompts(data, storyboard_4up=args.storyboard_4up)

    # Make filenames relative to the output directory.
    output_dir = Path(args.output_dir)
    for item in prompts:
        item["output_path"] = str(output_dir / item["filename"])

    print(json.dumps(prompts, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
