import json
import requests
from os import makedirs
from typing import Any
from pathlib import Path
from dataclasses import dataclass
from time import time, asctime, ctime

API_BASE_URL: str = "https://poe.ninja"
HEADER_USER_AGENT: dict[str, str] = {
    "User-Agent": "baerkanogue@gmail.com",
}

CACHE_DIR_PATH = Path(".cache").absolute()
CACHE_IMAGES_DIR_PATH = Path(CACHE_DIR_PATH, "images").absolute()
ETAGS_FILE_PATH = Path(CACHE_DIR_PATH, "etags.json").absolute()
TIME_FILE_PATH = Path(CACHE_DIR_PATH, "time.json").absolute()
LEAGUES_FILE_PATH = Path(CACHE_DIR_PATH, "leagues.json").absolute()
UNIQUES_FILE_PATH = Path(CACHE_DIR_PATH, "uniques.json").absolute()
DUMP_FILE_PATH = Path(CACHE_DIR_PATH, "dump.txt").absolute()

UNIQUE_CATEGORIES: list[str] = [
    "UniqueWeapons",
    "UniqueArmours",
    "UniqueAccessories",
    "UniqueFlasks",
    "UniqueCharms",
    "UniqueJewels",
]

COOLDOWN_MINUTES: int = 5


@dataclass
class Unique:
    name: str
    icon: Path
    level_required: int
    categories: list[str]
    affixes: list[str]


def uniques_collection_to_objects(
    uniques_collection: list[dict[str, Any]],
) -> list[Unique]:
    uniques: list[Unique] = []

    for unique in uniques_collection:
        new_unique = Unique(
            name=unique["itemId"],
            icon=unique["icon"],
            level_required=unique["levelRequired"],
            categories=category_to_categories(unique["category"]),
            affixes=#TODO
        )

    return uniques


def category_to_categories(category: str) -> list[str]:
    if category[0] != "[":
        return [category]
    cleaned_categories: str = category.removeprefix("[").removesuffix("]")

    return cleaned_categories.split("|")


def get_uniques_collection(
    league_id: str, etags: dict[str, str], reuse_cache: bool
) -> list[dict[str, Any]]:
    all_uniques: list[dict[str, Any]] = []
    etags_copy: dict[str, str] = etags.copy()

    if reuse_cache:
        return reuse_cached_uniques_data()

    for index in range(len(UNIQUE_CATEGORIES)):
        current_category: str = UNIQUE_CATEGORIES[index]
        url_extension: str = (
            f"/poe2/api/economy/stash/current/item/overview?league={league_id}&type={current_category}"
        )
        category_url: str = API_BASE_URL + url_extension
        url_etag: str | None = etags_copy.get(category_url)
        header: dict[str, str] = prepare_header(url_etag)

        response: requests.Response = requests.get(
            category_url, headers=header, timeout=15
        )
        status_code: int = response.status_code
        response.raise_for_status()

        print(f"[{status_code}] Getting {current_category} data...")
        match status_code:
            case 304:
                return reuse_cached_uniques_data()

            case 200:
                etags_copy[category_url] = response.headers.get("ETag", "")
                with open(ETAGS_FILE_PATH, "w") as etags_file:
                    json.dump(etags_copy, etags_file, indent=2)

                all_uniques.extend(response.json()["lines"])

            case _:
                raise Exception(f"Unhandled status code: {status_code}")

    with open(UNIQUES_FILE_PATH, "w") as uniques_file:
        json.dump(all_uniques, uniques_file, indent=2)
    return all_uniques


def reuse_cached_uniques_data() -> list[dict[str, Any]]:
    if not UNIQUES_FILE_PATH.exists():
        print("ERROR: Cached data doesn't exist...")

    print("Using cached uniques data...")
    with open(UNIQUES_FILE_PATH, "r") as league_file:
        cached_uniques: list[dict[str, Any]] = json.load(league_file)

    return cached_uniques


def get_current_trade_league(etags: dict[str, str], reuse_cache: bool) -> str:
    if reuse_cache:
        return reuse_cached_league_data()

    request_url: str = API_BASE_URL + "/poe2/api/economy/leagues"
    leagues_etag: str | None = etags.get(request_url)
    etags_copy: dict[str, str] = etags.copy()
    header: dict[str, str] = prepare_header(etag=leagues_etag)

    response: requests.Response = requests.get(request_url, headers=header, timeout=15)
    status_code: int = response.status_code
    response.raise_for_status()

    print(f"[{status_code}] Getting leagues info...")
    match status_code:
        case 304:
            return reuse_cached_league_data()
        case 200:
            etags_copy[request_url] = response.headers.get("ETag", "")
            with open(ETAGS_FILE_PATH, "w") as etags_file:
                json.dump(etags_copy, etags_file, indent=2)

            response_json: list[dict[str, str]] = response.json()
            with open(LEAGUES_FILE_PATH, "w") as league_file:
                json.dump(response_json, league_file, indent=2)

            return response_json[0]["id"]

        case _:
            raise Exception(f"Unhandled status code: {status_code}")


def reuse_cached_league_data() -> str:
    if not LEAGUES_FILE_PATH.exists():
        print("ERROR: Cached data doesn't exist...")

    print("Using cached leagues data...")
    with open(LEAGUES_FILE_PATH, "r") as league_file:
        cached_leagues: list[dict[str, str]] = json.load(league_file)

    return cached_leagues[0]["id"]


def prepare_header(etag: str | None = None, *entries: dict[str, str]) -> dict[str, str]:
    header: dict[str, str] = HEADER_USER_AGENT

    if etag:
        header["If-None-Match"] = etag

    for entry in entries:
        for key in entry:
            header[key] = entry[key]

    return header


def create_dirs(*dirs: Path) -> None:
    for dir_path in dirs:
        if not dir_path.exists():
            makedirs(dir_path)


def is_in_cooldown() -> bool:
    KEY_EPOCH: str = "time_epoch"
    KEY_ASCII: str = "time_ascii"

    current_time: float = time()
    current_time_ascii: str = asctime()

    print(f"[{current_time_ascii}] Starting execution...")

    if not TIME_FILE_PATH.exists():
        with open(TIME_FILE_PATH, "w") as time_file:
            time_json: dict[str, Any] = {
                KEY_EPOCH: current_time,
                KEY_ASCII: current_time_ascii,
            }
            json.dump(time_json, time_file)
        return False

    with open(TIME_FILE_PATH, "r") as time_file:
        times_json: dict[str, Any] = json.load(time_file)

    last_time: float = times_json[KEY_EPOCH]
    time_closest_acceptable: float = last_time + COOLDOWN_MINUTES * 60.0

    if current_time > time_closest_acceptable:
        with open(TIME_FILE_PATH, "w") as time_file:
            time_json: dict[str, Any] = {
                KEY_EPOCH: current_time,
                KEY_ASCII: current_time_ascii,
            }
            json.dump(time_json, time_file, indent=2)
        return False

    print(
        f"API in cooldown, will reuse cached data if possible..."
        f"\nTry again at {ctime(time_closest_acceptable)}"
    )
    return True


def load_etags() -> dict[str, str]:
    if not ETAGS_FILE_PATH.exists():
        return {}

    with open(ETAGS_FILE_PATH, "r") as etags_file:
        etags: dict[str, str] = json.load(etags_file)
        return etags


def get_uniques() -> list[Unique]:
    uniques: list[Unique] = []
    create_dirs(
        CACHE_DIR_PATH,
        CACHE_IMAGES_DIR_PATH,
    )
    is_cooldown_not_done: bool = is_in_cooldown()

    etags: dict[str, str] = load_etags()
    current_trade_league: str = get_current_trade_league(
        etags=etags,
        reuse_cache=is_cooldown_not_done,
    )
    # print(f"Current trade league: {current_trade_league}")

    uniques_collection: list[dict[str, Any]] = get_uniques_collection(
        league_id=current_trade_league, etags=etags, reuse_cache=is_cooldown_not_done
    )

    return uniques


if __name__ == "__main__":
    get_uniques()
