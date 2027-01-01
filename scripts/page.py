import html
import re
import webbrowser
from pathlib import Path
from data import get_uniques, Unique

PAGE_TITLE: str = "Uniques Catalog"
FAVICON = Path("media", "favicon.webp")

OUTPUT_FILE_PATH = Path("index.html").absolute()
CSS_FILE_PATH = Path("scripts", "source.css").absolute()
JS_FILE_PATH = Path("scripts", "source.js").absolute()

TAG: re.Pattern = re.compile(r"\[(?:[^\[\]|]*\|)?([^\[\]]*)\]")


def clean(text: str) -> str:
    return html.escape(TAG.sub(r"\1", text))


def search_text(item: Unique) -> str:
    parts: list[str] = [
        item.name,
        item.category,
        *item.affixes,
        *(item.granted_skills or []),
    ]
    raw: str = " | ".join(parts)
    text: str = raw + " | " + TAG.sub(r"\1", raw)
    return " ".join(text.split()).lower()


def format_optionnal_granted_skills(granted_skills: list[str] | None) -> str:
    if not granted_skills:
        return ""

    skills: str = render_lines(granted_skills)
    return f"<ul>{skills}</ul>"


def render_card(item: Unique) -> str:
    affixes: str = render_lines(item.affixes)
    strength, dexterity, intelligence = item.str_dex_int

    return f"""
        <div class="card" data-search="{html.escape(search_text(item))}"
                data-level="{item.level_required}" data-str="{strength}"
                data-dex="{dexterity}" data-int="{intelligence}">
            <h3>{html.escape(item.name)}</h3>
            <p>{html.escape(item.category)}</p>
            <div class="icon"><img src="{html.escape(str(item.icon))}"
                alt="" loading="lazy"></div>
            <p>Required level: {item.level_required}</p>
            <p>Str: {strength} Dex: {dexterity} Int: {intelligence}</p>
            <ul>{affixes}</ul>
            {format_optionnal_granted_skills(item.granted_skills)}
            <div class="links">
                <a href="{html.escape(item.poe2wiki_url)}" target="_blank">poe2wiki.net ↗</a>
                <a href="{html.escape(item.poe2db_url)}" target="_blank">poe2db.tw ↗</a>
                <a href="{html.escape(item.poeninja_url)}" target="_blank">poe.ninja ↗</a>
            </div>
        </div>
    """


def render_page(items: list[Unique]) -> str:
    with open(CSS_FILE_PATH, "r") as css_file:
        css_source: str = css_file.read()
    with open(JS_FILE_PATH, "r") as js_file:
        js_source: str = js_file.read()

    sorted_items: list[Unique] = sorted(items, key=lambda item: item.name.casefold())
    cards: str = "".join(render_card(item) for item in sorted_items)
    return f"""<!DOCTYPE html>
        <html>
        <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <meta property="og:type" content="website">
        <meta property="og:title" content="Path of Exile 2: {PAGE_TITLE}">
        <meta property="og:description" content="Find Uniques that fit your build in PoE 2.">
        <meta property="og:url" content="https://baerkanogue.github.io/poe2-uniques-catalog/">
        <meta property="og:image" content="https://baerkanogue.github.io/poe2-uniques-catalog/media/example.webp">
        <meta name="twitter:card" content="summary_large_image">
        <meta name="theme-color" content="#d89b6a">
        <title>{PAGE_TITLE}</title>
        <link rel="icon" href="{FAVICON}">
        <style>{css_source}</style>
        </head>
        <body>
        <div class="controls">
            <button id="sort" type="button" title="Sort by category" aria-label="Sort by category">
                <img src="media/alpha.webp" alt="">
            </button>
            <button id="jewels" type="button" title="Hide jewels" aria-label="Hide jewels">
                <img src="media/jewel.webp" alt="">
            </button>
            <input id="search" type="text" placeholder="Keywords, separated by commas">
            <input id="level" type="number" min="0" placeholder="Level">
            <input id="str" type="number" min="0" placeholder="Str">
            <input id="dex" type="number" min="0" placeholder="Dex">
            <input id="int" type="number" min="0" placeholder="Int">
            <span id="count"></span>
        </div>
        <div class="grid">{cards}</div>
        <script>{js_source}</script>
        </body>
        </html>
    """


def render_lines(texts: list[str]) -> str:
    items: str = ""
    for text in texts:
        for line in clean(text).splitlines():
            items += f"<li>{line}</li>"
    return items


def create_page() -> None:
    uniques: list[Unique] = get_uniques()

    with open(OUTPUT_FILE_PATH, "wb") as webpage_file:
        webpage_file.write(render_page(uniques).encode("utf-8"))

    webbrowser.open(OUTPUT_FILE_PATH.resolve().as_uri())


if __name__ == "__main__":
    create_page()
