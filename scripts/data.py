import re
import json
import requests
from os import makedirs
from typing import Any
from pathlib import Path
from pprint import pformat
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

AttributesRequirements = tuple[int, int, int]


@dataclass
class Unique:
    name: str
    icon: Path
    level_required: int
    str_dex_int: AttributesRequirements
    category: str
    affixes: list[str]
    granted_skills: list[str] | None
    poe2db_url: str
    poe2wiki_url: str
    poeninja_url: str


def uniques_collection_to_objects(
    use_cache: bool,
    uniques_collection: list[dict[str, Any]],
    league_name: str,
) -> list[Unique]:
    uniques: list[Unique] = []

    for index, unique in enumerate(uniques_collection):
        download_unique_image(use_cache, unique, index + 1, len(uniques_collection))
        new_unique = Unique(
            name=unique["itemId"],
            icon=get_nonrunmastered_image_path(unique),
            level_required=get_required_level(unique),
            str_dex_int=get_attributes_requirements(unique),
            category=categories_to_category(unique["category"]),
            affixes=get_affixes(unique),
            granted_skills=get_granted_skills(unique),
            poe2db_url=format_poe2_url("https://poe2db.tw/", unique),
            poe2wiki_url=format_poe2_url("https://www.poe2wiki.net/wiki/", unique),
            poeninja_url=get_poeninja_link(unique, league_name),
        )
        uniques.append(new_unique)

    return uniques


def get_poeninja_link(unique: dict[str, Any], league_name: str) -> str:
    unique_name_url: str = unique["name"]
    unique_name_url = unique_name_url.replace(" ", "+")

    league_name_url: str = league_name.lower().replace(" ", "")

    url: str = (
        f"https://poe.ninja/poe2/builds/{league_name_url}?items={unique_name_url}"
    )
    return url


def get_granted_skills(unique: dict[str, Any]) -> list[str] | None:
    modifiers: list[dict[str, Any]] | None = unique.get("grantedSkillModifiers")
    if not modifiers:
        return None

    granted_skills: list[str] = []
    for modifier in modifiers:
        if not modifier.get("optional"):
            granted_skills.append(modifier["text"])

    return granted_skills


def get_required_level(unique: dict[str, Any]) -> int:
    requirements_modifiers: list[dict[str, Any]] | None = unique.get(
        "requirementModifiers"
    )
    if requirements_modifiers:
        for requirement in requirements_modifiers:
            requirement_text: str = requirement["text"]
            if "Level" in requirement_text:
                return extract_first_level_from_requirement_text(requirement_text)

    return unique["levelRequired"]


def get_attributes_requirements(unique: dict[str, Any]) -> AttributesRequirements:
    strength: int = 0
    dexterity: int = 0
    intelligence: int = 0

    requirements_modifiers: list[dict[str, Any]] | None = unique.get(
        "requirementModifiers"
    )
    if not requirements_modifiers:
        return AttributesRequirements((strength, dexterity, intelligence))

    for requirement in requirements_modifiers:
        requirement_text: str = requirement["text"]
        if "Str" in requirement_text:
            strength = extract_first_level_from_requirement_text(requirement_text)
            continue
        elif "Dex" in requirement_text:
            dexterity = extract_first_level_from_requirement_text(requirement_text)
            continue
        elif "Int" in requirement_text:
            intelligence = extract_first_level_from_requirement_text(requirement_text)
            continue

    return AttributesRequirements((strength, dexterity, intelligence))


def extract_first_level_from_requirement_text(requirement_text: str) -> int:
    match = re.search(r":\s*\(?(\d+)", requirement_text)

    if match is None:
        return 0

    return int(match.group(1))


def get_nonrunmastered_image_path(unique: dict[str, Any]) -> Path:
    unique_name_formatted: str = format_image_file_name(unique)
    unique_name_formatted = unique_name_formatted.replace("_runemastered", "")
    unique_name_formatted = unique_name_formatted.replace("_runeforged", "")

    return Path(CACHE_IMAGES_DIR_PATH, unique_name_formatted)


def format_poe2_url(base_url: str, unique: dict[str, Any]) -> str:
    url_extension: str = unique["name"]
    url_extension = url_extension.replace(" ", "_")
    return base_url + url_extension


def download_unique_image(
    use_cache: bool,
    unique: dict[str, Any],
    unique_index: int,
    uniques_length: int,
) -> None:
    if use_cache:
        return

    if "Runemastered" in unique["itemId"]:
        return
    if "Runeforged" in unique["itemId"]:
        return

    icon_url: str | None = unique.get("icon")
    if not icon_url:
        return

    header = prepare_header()

    icon_path = Path(
        CACHE_IMAGES_DIR_PATH,
        format_image_file_name(unique),
    ).absolute()
    if icon_path.exists():
        return

    response: requests.Response = requests.get(icon_url, headers=header, timeout=15)
    status_code: int = response.status_code
    response.raise_for_status()

    match status_code:
        case 304:
            return
        case 200:
            print(
                f"\r\033[K[{unique_index}/{uniques_length}] "
                f"Downloading {unique["itemId"]}'s image...",
                end="",
                flush=True,
            )

            with open(icon_path, "wb") as image_data:
                image_data.write(response.content)

        case _:
            raise Exception(f"Unhandled status code: {status_code}")


def format_image_file_name(unique: dict[str, Any]) -> str:
    item_name: str = unique["detailsId"]
    item_name = item_name.replace("-", "_")

    item_suffix = str(Path(unique["icon"]).suffix)

    return item_name + item_suffix


def get_affixes(unique: dict[str, Any]) -> list[str]:
    affixes: list[str] = []

    implicits: list[dict[str, Any]] | None = unique.get("implicitModifiers")
    explicits: list[dict[str, Any]] | None = unique.get("explicitModifiers")
    modifiers: list[list[dict[str, Any]] | None] = [implicits, explicits]

    category: str = unique["category"]

    for modifier_type in modifiers:
        if not modifier_type:
            continue
        for mod in modifier_type:
            if not mod.get("optional") or "Jewel" in category:
                affixes.append(mod["text"])

    return affixes


def categories_to_category(category: str) -> str:
    if category[0] != "[":
        return category
    cleaned_categories: str = category.removeprefix("[").removesuffix("]")

    categories: list[str] = cleaned_categories.split("|")
    unduplicated_list = clear_space_duplicate_in_list(categories)

    return unduplicated_list[len(unduplicated_list) - 1]


def clear_space_duplicate_in_list(unfiltered_list: list[str]) -> list[str]:
    unfiltered_list_copy: list[str] = unfiltered_list.copy()

    for string in unfiltered_list_copy:
        unspaced_string: str = string.replace(" ", "")
        for compared_string in unfiltered_list_copy:
            if string == compared_string:
                continue
            if unspaced_string == compared_string:
                unfiltered_list_copy.remove(compared_string)

    return unfiltered_list_copy


def get_uniques_collection(
    league_id: str, etags: dict[str, str], use_cache: bool
) -> list[dict[str, Any]]:
    all_uniques: list[dict[str, Any]] = []

    if use_cache:
        return reuse_cached_uniques_data()

    etags_copy: dict[str, str] = etags.copy()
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
                write_etags(etags_copy)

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


def write_etags(new_etags: dict[str, str]) -> None:
    with open(ETAGS_FILE_PATH, "w") as etags_file:
        json.dump(new_etags, etags_file, indent=2)


def get_uniques() -> list[Unique]:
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
        league_id=current_trade_league, etags=etags, use_cache=is_cooldown_not_done
    )

    uniques: list[Unique] = uniques_collection_to_objects(
        is_cooldown_not_done, uniques_collection, current_trade_league
    )

    with open(DUMP_FILE_PATH, "w") as dump_file:
        dump_file.write(pformat(uniques, indent=2))

    return uniques


if __name__ == "__main__":
    from scripts.page import create_page

    create_page()
