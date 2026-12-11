#!/usr/bin/env python3

import argparse
import re
import time
from difflib import SequenceMatcher
from pprint import pprint
from urllib.parse import quote

import undetected_chromedriver as uc

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


def normalize(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def main():
    parser = argparse.ArgumentParser(
        description="Get song genre from Beatport"
    )
    parser.add_argument("song", type=str, help="Song title and artist")
    parser.add_argument(
        "-p", "--pretty",
        action="store_true",
        help="Print detailed result"
    )
    args = parser.parse_args()

    song = args.song
    candidates = []

    options = uc.ChromeOptions()
    options.add_argument("--window-size=1400,1000")

    driver = uc.Chrome(
        options=options,
        use_subprocess=True
    )

    try:
        url = f"https://www.beatport.com/search?q={quote(song)}"
        driver.get(url)

        row_selector = 'div[class*="Row-style__Stylized"]'

        try:
            WebDriverWait(driver, 120).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, row_selector)
                )
            )
        except TimeoutException:
            print("Beatport results were not loaded.")
            input(
                "Complete any verification in Chrome, "
                "then press Enter to retry..."
            )

            WebDriverWait(driver, 120).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, row_selector)
                )
            )

        rows = driver.find_elements(
            By.CSS_SELECTOR,
            row_selector
        )

        for row in rows:
            try:
                title_element = row.find_element(
                    By.CSS_SELECTOR,
                    'a[class*="TitleLink"]'
                )
                title = title_element.get_attribute("title") or ""

                artist_elements = row.find_elements(
                    By.CSS_SELECTOR,
                    'a[href*="/artist/"]'
                )
                artists = [
                    artist.text.strip()
                    for artist in artist_elements
                    if artist.text.strip()
                ]

                genre_elements = row.find_elements(
                    By.CSS_SELECTOR,
                    'a[href*="/genre/"]'
                )
                genre = (
                    genre_elements[0].text.strip()
                    if genre_elements else ""
                )

                artist_text = " ".join(artists)
                candidate_text = f"{title} {artist_text}"

                score = SequenceMatcher(
                    None,
                    normalize(song),
                    normalize(candidate_text)
                ).ratio()

                candidates.append({
                    "title": title,
                    "artists": artists,
                    "genre": genre,
                    "score": score,
                })

            except Exception as e:
                print(f"Skipping row: {e}")

        if not candidates:
            print("No matching tracks found.")
            return

        candidates.sort(
            key=lambda candidate: candidate["score"],
            reverse=True
        )

        best = candidates[0]

        if args.pretty:
            pprint(best)
        else:
            print(best["genre"])

    finally:
        driver.quit()


if __name__ == "__main__":
    main()
