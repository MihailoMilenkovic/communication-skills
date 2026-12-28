"""The two websites, built once for all tests, and one browser to open them in."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Page, sync_playwright

from ecmedia.site.__main__ import SITES
from ecmedia.site.build import build
from ecmedia.site.takeaways import load_takeaways

ROOT = Path(__file__).resolve().parents[1]


def show_all(tab: Page) -> None:
    """Show every example of a page that has them side by side, one below the other."""
    tab.evaluate(
        """for (const reel of document.querySelectorAll("[data-reel]")) {
             reel.classList.remove("runs");
             const order = [...document.querySelectorAll("[data-slides-bar] a")];
             for (const name of order) reel.append(document.querySelector(name.hash));
             for (const slide of reel.children) slide.inert = false;
           }"""
    )
    tab.add_style_tag(
        content="[data-reel] { height: auto !important; }"
        " [data-slide] { translate: none !important; }"
    )


@pytest.fixture(scope="session")
def built(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The folder with each site in it, with stand-ins for the files that need rsvg-convert."""
    printed = tmp_path_factory.mktemp("printed")
    out = tmp_path_factory.mktemp("sites")
    for site in SITES.values():
        for takeaway in load_takeaways(ROOT / site.assets):
            for file in (item.file for item in takeaway.prints):
                (printed / file).parent.mkdir(parents=True, exist_ok=True)
                (printed / file).write_bytes(b"a stand-in")
        build(site, ROOT, out / site.folder, printed)
    return out


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as p:
        found = p.chromium.launch()
        yield found
        found.close()
