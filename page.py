import html
import re
import webbrowser
from pathlib import Path
from data import get_uniques, Unique

PAGE_TITLE: str = "Uniques Catalog"
FAVICON = Path("media", "chance.png").absolute()

OUTPUT_FILE_PATH = Path("uniques_catalog.html").absolute()
TAG: re.Pattern = re.compile(r"\[(?:[^\[\]|]*\|)?([^\[\]]*)\]")

CSS: str = """
    :root { --bg: #16161a; --card: #202027; --border: #3a3a44;
            --text: #d8d8dc; --muted: #8e8e99; --accent: #d89b6a; --affix: #a9b4f5; }

    body  { margin: 0; padding: 24px; background: var(--bg); color: var(--text);
            font: 14px/1.45 system-ui, sans-serif; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 16px; align-items: start; }
    
    .card { background: var(--card); border: 1px solid var(--border);
            border-radius: 8px; padding: 16px; text-align: center; }
    .card:hover { border-color: var(--accent); }

    .card h3  { margin: 0 0 12px; font-size: 16px; color: var(--accent); }
    .card img { display: block; margin: 0 auto 12px; width: 100%; height: 160px;
                object-fit: contain; }
    .card p   { margin: 2px 0; font-size: 13px; color: var(--muted); }

    .card ul  { list-style: none; margin: 12px 0; padding: 12px 0 0;
                border-top: 1px solid var(--border); color: var(--affix); }
    .card li  { margin-bottom: 4px; white-space: pre-line; }

    .card a       { font-size: 12px; color: var(--muted); text-decoration: none; }
    .card a:hover { color: var(--accent); text-decoration: underline; }
"""


def clean(text: str) -> str:
    return html.escape(TAG.sub(r"\1", text))


def render_card(item: Unique) -> str:
    affixes: str = "".join(f"<li>{clean(affix)}</li>" for affix in item.affixes)
    return f"""
        <div class="card">
            <h3>{html.escape(item.name)}</h3>
            <img src="{item.icon.resolve().as_uri()}" alt="" loading="lazy">
            <p>Required level: {item.level_required}</p>
            <p>{html.escape((item.category))}</p>
            <ul>{affixes}</ul>
            <a href="{html.escape(item.poe2db_url)}" target="_blank">See on poe2db.tw</a>
        </div>
    """


def render_page(items: list[Unique]) -> str:
    cards: str = "".join(render_card(item) for item in items)
    return f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="utf-8">
        <title>{PAGE_TITLE}</title>
        <link rel="icon" href="{FAVICON.as_uri()}">
        <style>{CSS}</style>
        </head>
        <body><div class="grid">{cards}</div>
        </body>
        </html>
    """


def main() -> None:
    uniques: list[Unique] = get_uniques()

    with open(OUTPUT_FILE_PATH, "wb") as webpage_file:
        webpage_file.write(render_page(uniques).encode("utf-8"))

    webbrowser.open(OUTPUT_FILE_PATH.resolve().as_uri())


if __name__ == "__main__":
    main()
