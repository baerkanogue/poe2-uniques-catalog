import json
import requests
from os import makedirs
from typing import Any
from pathlib import Path
from time import time, asctime, ctime

HEADER_USER_AGENT: dict[str, str] = {
    "User-Agent": "baerkanogue@gmail.com",
}

CACHE_DIR_PATH = Path(".cache").absolute()
CACHE_IMAGES_DIR_PATH = Path(CACHE_DIR_PATH, "images").absolute()
ETAGS_FILE_PATH = Path(CACHE_DIR_PATH, "etags.json").absolute()
TIME_FILE_PATH = Path(CACHE_DIR_PATH, "time.json").absolute()

UNIQUE_CATEGORIES: list[str] = [
    "UniqueWeapons",
    "UniqueArmours",
    "UniqueAccessories",
    "UniqueFlasks",
    "UniqueCharms",
    "UniqueJewels",
    "UniqueSanctumRelics",
    "UniqueTablets",
]

COOLDOWN_MINUTES: int = 5


def get_current_trade_league() -> str:
    return ""


def create_dirs(*dirs: Path) -> None:
    for dir_path in dirs:
        if not dir_path.exists():
            makedirs(dir_path)


def is_in_cooldown() -> bool:
    KEY_EPOCH: str = "time_epoch"
    KEY_ASCII: str = "time_ascii"

    current_time: float = time()
    current_time_ascii: str = asctime()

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
            json.dump(time_json, time_file)
        return False

    print(f"API in cooldown...\nTry again at: {ctime(time_closest_acceptable)}")
    return True


def get_uniques() -> None:
    create_dirs(
        CACHE_DIR_PATH,
        CACHE_IMAGES_DIR_PATH,
    )
    if is_in_cooldown():
        return


if __name__ == "__main__":
    get_uniques()
