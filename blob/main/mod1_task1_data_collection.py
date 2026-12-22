"""TrendPulse - Task-1: Collect Trending HackerNews Stories by Category."""

import json
import os
import re
import time
from datetime import datetime

import requests

BASE_URL = "https://hacker-news.firebaseio.com/v0"
HEADERS = {"User-Agent": "TrendPulse/1.0"}
MAX_IDS = 500
MAX_PER_CATEGORY = 25

# Order matters: a story goes to the first category it matches,
# so a title containing "game" is counted as sports, not entertainment.
CATEGORIES = {
    "technology": ["AI", "software", "tech", "code", "computer", "data",
                   "cloud", "API", "GPU", "LLM"],
    "worldnews": ["war", "government", "country", "president", "election",
                  "climate", "attack", "global"],
    "sports": ["NFL", "NBA", "FIFA", "sport", "game", "team", "player",
               "league", "championship"],
    "science": ["research", "study", "space", "physics", "biology",
                "discovery", "NASA", "genome"],
    "entertainment": ["movie", "film", "music", "Netflix", "game", "book",
                      "show", "award", "streaming"],
}


def get_json(url):
    """Return parsed JSON, or None if the request fails."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.json()
    except (requests.exceptions.RequestException, ValueError) as error:
        print(f"Request failed for {url}: {error}")
        return None


def build_pattern(keywords):
    """Whole-word, case-insensitive match that also allows a plural 's'.

    Whole words stop "AI" matching "said" and "war" matching "software".
    """
    words = "|".join(re.escape(word) for word in keywords)
    return re.compile(rf"\b(?:{words})s?\b", re.IGNORECASE)


def fetch_stories():
    """Download each of the top stories once."""
    story_ids = get_json(f"{BASE_URL}/topstories.json") or []
    stories = []
    for story_id in story_ids[:MAX_IDS]:
        story = get_json(f"{BASE_URL}/item/{story_id}.json")
        # Deleted or missing items have no usable title
        if story and story.get("title"):
            stories.append(story)
    return stories


def categorise(stories):
    """Pick up to 25 stories per category, never using a story twice."""
    collected = []
    used_ids = set()

    for index, (category, keywords) in enumerate(CATEGORIES.items()):
        if index > 0:
            time.sleep(2)  # pause between category loops

        pattern = build_pattern(keywords)
        count = 0
        for story in stories:
            if count == MAX_PER_CATEGORY:
                break
            if story["id"] in used_ids or not pattern.search(story["title"]):
                continue

            collected.append({
                "post_id": story["id"],
                "title": story["title"],
                "category": category,
                "score": story.get("score", 0),
                "num_comments": story.get("descendants", 0),
                "author": story.get("by", "unknown"),
                "collected_at": datetime.now().isoformat(timespec="seconds"),
            })
            used_ids.add(story["id"])
            count += 1

        print(f"{category}: {count} stories")

    return collected


def save_stories(stories):
    """Write the stories to data/trends_YYYYMMDD.json."""
    os.makedirs("data", exist_ok=True)
    path = f"data/trends_{datetime.now():%Y%m%d}.json"
    with open(path, "w", encoding="utf-8") as file:
        json.dump(stories, file, indent=2, ensure_ascii=False)
    return path


def main():
    print("Fetching stories, this can take a few minutes...")
    collected = categorise(fetch_stories())

    if not collected:
        print("No stories collected, so nothing was saved.")
        return

    path = save_stories(collected)
    print(f"Collected {len(collected)} stories. Saved to {path}")


if __name__ == "__main__":
    main()