# Path of Exile 2: Uniques Catalog

**Find Uniques that fit your build. Search them by keywords, level and attributes.**

<div align="center">

![Preview of the generated webpage](./media/example.webp)
*Preview of the generated webpage*

</div>

## Features

- **Automatically collected data** from *[poe.ninja](https://poe.ninja)* everytime the app launches for the latest data.
- **Multiple keyword search** separated with commas.
- **Player level and attributes filtering** based on item requirements.
- **Direct links to *[poe2db](https://poe2db.tw)*, *[poe2wiki](https://poe2wiki.net)* and *[poe.ninja builds](https://poe.ninja)*** pages for more details.
- **Runeforged and Runemastered** variants.

## How does it work

1. Unique item data and images are downloaded from the [poe.ninja API](https://poe.ninja/docs/api).
2. The data is cached locally to limit requests to the API.
3. An offline webpage is generated for browsing and searching the items.

## Running the project

**You need [Python](https://wiki.python.org/python/getting-started/BeginnersGuide/Download.html) installed to run this project.**  
**[Download](https://github.com/baerkanogue/poe2-uniques-catalog/archive/refs/heads/main.zip)** the project as ZIP file, extract it and run **[run.sh](run.sh) for Linux** or **[run.bat](run.bat)** (which call [win.ps1](win.ps1)) **for Windows**.

## Limitations

Granted skills details not included.  
The catalog is based on poe.ninja's data. It may not include every unique item in the game or may contain errors.
