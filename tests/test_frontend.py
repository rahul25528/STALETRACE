from pathlib import Path
from html.parser import HTMLParser
from collections import Counter

import pytest

from backend.app import create_app


BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"


EXPECTED_SECTIONS = {
    "overview",
    "execution-timeline",
    "bug-report",
    "trace-minimization",
    "regression-lab"
}


class DashboardParser(HTMLParser):

    def __init__(self):

        super().__init__()

        self.ids = []

        self.sidebar_links = set()

        self.main_sections = set()

        self.nav_count = 0

        self.inside_sidebar = False

        self.inside_main = False

    def handle_starttag(self, tag, attrs):

        attributes = dict(attrs)

        element_id = attributes.get("id")

        if element_id:
            self.ids.append(element_id)

        if tag == "aside":
            self.inside_sidebar = True

        if tag == "main":
            self.inside_main = True

        if tag == "nav":
            self.nav_count += 1

        if tag == "a" and self.inside_sidebar:

            href = attributes.get("href", "")

            if href.startswith("#"):
                self.sidebar_links.add(href[1:])

        if tag == "section" and self.inside_main:

            if element_id:
                self.main_sections.add(element_id)

    def handle_endtag(self, tag):

        if tag == "aside":
            self.inside_sidebar = False

        if tag == "main":
            self.inside_main = False


@pytest.fixture
def client():

    app = create_app()

    app.config["TESTING"] = True

    return app.test_client()


# Test 1: Dashboard route
def test_dashboard_route(client):

    response = client.get("/")

    assert response.status_code == 200

    assert response.mimetype == "text/html"

    assert b"STALETRACE" in response.data

    assert response.data == (
        FRONTEND_DIR / "index.html"
    ).read_bytes()


# Tests 2 and 3: Static frontend files
@pytest.mark.parametrize(
    "filename",
    ["styles.css", "app.js"]
)
def test_static_assets(client, filename):

    response = client.get(
        f"/static/{filename}"
    )

    assert response.status_code == 200

    assert len(response.data) > 0

    assert response.data == (
        FRONTEND_DIR / filename
    ).read_bytes()


# Test 4: Dashboard layout and navigation
def test_dashboard_structure(client):

    response = client.get("/")

    assert response.status_code == 200

    parser = DashboardParser()

    parser.feed(
        response.get_data(as_text=True)
    )

    assert parser.nav_count == 1

    assert EXPECTED_SECTIONS.issubset(
        parser.sidebar_links
    )

    assert EXPECTED_SECTIONS.issubset(
        parser.main_sections
    )


# Test 5: HTML element ID uniqueness
def test_unique_element_ids(client):

    response = client.get("/")

    assert response.status_code == 200

    parser = DashboardParser()

    parser.feed(
        response.get_data(as_text=True)
    )

    duplicates = [
        element_id
        for element_id, count in
        Counter(parser.ids).items()
        if count > 1
    ]

    assert not duplicates, (
        f"Duplicate HTML IDs found: {duplicates}"
    )