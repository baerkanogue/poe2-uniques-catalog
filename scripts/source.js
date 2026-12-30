const cards = document.querySelectorAll(".card");
const fields = ["level", "str", "dex", "int"];
const sortButton = document.getElementById("sort");
const grid = document.querySelector(".grid");
const nameOf = card => card.querySelector("h3").textContent;
const categoryOf = card => card.querySelector("h3 + p").textContent;
const jewelButton = document.getElementById("jewels");
let hideJewels = false;
let sortByCategory = false;

document.querySelector(".controls").addEventListener("input", filterCards);
filterCards();

window.addEventListener("resize", markScrollableLists);

sortButton.addEventListener("click", () => {
    sortByCategory = !sortByCategory;
    const label = sortByCategory ? "Sort by name" : "Sort by category";

    sortButton.querySelector("img").src =
        sortByCategory ? "media/category.webp" : "media/alpha.webp";
    sortButton.title = label;
    sortButton.setAttribute("aria-label", label);

    sortCards();
});

jewelButton.addEventListener("click", () => {
    hideJewels = !hideJewels;
    const label = hideJewels ? "Show jewels" : "Hide jewels";

    jewelButton.querySelector("img").src =
        hideJewels ? "media/jewel_no.webp" : "media/jewel.webp";
    jewelButton.title = label;
    jewelButton.setAttribute("aria-label", label);

    filterCards();
});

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
        const isHiddenJewel = hideJewels && categoryOf(card) === "Jewel";
        card.hidden = !(hasWords && inLimits) || isHiddenJewel;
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


function sortCards() {
    const sorted = [...cards].sort((a, b) =>
        (sortByCategory ? categoryOf(a).localeCompare(categoryOf(b)) : 0)
        || nameOf(a).localeCompare(nameOf(b))
    );
    grid.append(...sorted);
}