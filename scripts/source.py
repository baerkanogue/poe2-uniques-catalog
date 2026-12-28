CSS: str = """
    :root { --bg: #16161a; --card: #202027; --border: #3a3a44; color-scheme: dark;
            --text: #d8d8dc; --muted: #8e8e99; --accent: #d89b6a; --affix: #a9b4f5;
            --space-small: 4px; --space-medium: 12px; --space-large: 16px; }

    body  { margin: 0; padding: var(--space-large); background: var(--bg); color: var(--text);
            font: 14px/1.45 system-ui, sans-serif; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: var(--space-large); align-items: start; }

    .card { background: var(--card); border: 1px solid var(--border); border-radius: 8px;
            padding: var(--space-large); text-align: center; transition: border-color 0.15s; }
    .card:hover { border-color: var(--accent); }

    .card h3  { margin: 0 0 var(--space-small); font-size: 16px; color: var(--accent); }
    .card p   { margin: 0; font-size: 13px; color: var(--muted); }
    .card p + p { margin-top: var(--space-small); }
    .card .icon { margin: var(--space-medium) 0;
              display: flex; align-items: center; justify-content: center; }
    .card .icon img { max-width: 100%; max-height: 160px; object-fit: contain; }

    .card ul  { list-style: none; margin: var(--space-medium) 0; padding: var(--space-medium) 0 0;
                border-top: 1px solid var(--border); text-align: left; color: var(--affix); }
    .card ul:empty { display: none; }
    .card li  { white-space: pre-line; }
    .card li + li { margin-top: 8px; }

    .card a       { display: block; padding-top: var(--space-medium);
                    border-top: 1px solid var(--border);
                    font-size: 12px; color: var(--muted); text-decoration: none; }
    .card a:hover { color: var(--accent); text-decoration: underline; }
    .controls { display: flex; flex-wrap: wrap; align-items: center; gap: var(--space-medium);
            margin-bottom: var(--space-large); }
    .controls input { padding: 8px 10px; background: var(--card); color: var(--text);
                    border: 1px solid var(--border); border-radius: 6px; font: inherit; }
    #search { flex: 1; min-width: 250px; }
    .controls input[type="number"] { width: 90px; }
"""

JS: str = """
    const cards = document.querySelectorAll(".card");
    const fields = ["level", "str", "dex", "int"];

    function filterCards() {
        const words = document.getElementById("search").value
            .toLowerCase().split(",")
            .map(word => word.trim())
            .filter(word => word !== "");
        let shown = 0;

        for (const card of cards) {
            const hasWords = words.every(word => card.dataset.search.includes(word));
            const inLimits = fields.every(field => {
                const limit = document.getElementById(field).value;
                return limit === "" || Number(card.dataset[field]) <= Number(limit);
            });
            card.hidden = !(hasWords && inLimits);
            if (!card.hidden) shown++;
        }
        document.getElementById("count").textContent = shown + " items";
    }

    document.querySelector(".controls").addEventListener("input", filterCards);
    filterCards();
"""
