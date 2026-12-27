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
    name_id: str
    name_pretty: str
    icon: Path
    affixes: list[str]


def get_current_trade_league(etags: dict[str, str], reuse_cache: bool) -> str:
    if reuse_cache:
        return reuse_cached_league_data()

    request_url: str = API_BASE_URL + "/poe2/api/economy/leagues"
    leagues_etag: str | None = etags.get(request_url)

    etags_copy: dict[str, str] = etags.copy()
    header: dict[str, str] = prepare_header(etag=leagues_etag)
    try:
        response: requests.Response = requests.get(
            request_url, headers=header, timeout=15
        )
        status_code: int = response.status_code
        response.raise_for_status()
    except requests.HTTPError as error:
        raise error

    print(f"[{status_code}] Getting leagues info...")
    match status_code:
        case 304:
            return reuse_cached_league_data()
        case 200:
            response_json: list[dict[str, str]] = response.json()
            etags_copy[request_url] = response.headers.get("ETag", "")

            with open(ETAGS_FILE_PATH, "w") as etags_file:
                json.dump(etags_copy, etags_file, indent=2)
            with open(LEAGUES_FILE_PATH, "w") as league_file:
                json.dump(response_json, league_file, indent=2)

            return response_json[0]["id"]

        case _:
            raise Exception(f"Unhandled status code: {status_code}")


def reuse_cached_league_data() -> str:
    if not LEAGUES_FILE_PATH.exists():
        print("ERROR: Cached data doesn't exist...")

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


def get_uniques() -> None:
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
    print(current_trade_league)


if __name__ == "__main__":
    get_uniques()
