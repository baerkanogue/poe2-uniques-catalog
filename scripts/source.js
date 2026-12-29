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
    document.getElementById("count").textContent = shown + " Uniques";
    markScrollableLists()
}

function markScrollableLists() {
    for (const list of document.querySelectorAll(".card ul:first-of-type")) {
        list.classList.toggle("scrollable", list.scrollHeight > list.clientHeight);
    }
}

document.querySelector(".controls").addEventListener("input", filterCards);
filterCards();
window.addEventListener("resize", markScrollableLists);