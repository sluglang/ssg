"""Verify an SSG website artifact using only the Python standard library."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.refs = []
        self.canonicals = []
        self.h1 = 0
        self.main = 0
        self.lang = ""
        self.has_title = False
        self.search_indexes = []
        self.copy_scripts = []
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, f"duplicate id: {attrs['id']}"
            self.ids.add(attrs["id"])
        if tag == "html":
            self.lang = attrs.get("lang", "")
        self.h1 += tag == "h1"
        self.main += tag == "main"
        self.has_title |= tag == "title"
        if tag == "img":
            assert "alt" in attrs, "image missing alt attribute"
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))
            return
        if "data-ssg-search" in attrs:
            self.search_indexes.append(attrs.get("data-index"))
        if tag == "script" and attrs.get("src", "").endswith("/assets/code-copy.js"):
            assert "defer" in attrs, "code-copy script must defer until the code markup is parsed"
            self.copy_scripts.append(attrs["src"])
        for key in ("href", "src"):
            if key in attrs:
                assert attrs[key], f"empty {key}"
                self.refs.append(attrs[key])


def verify(directory, base_path, canonical):
    directory = directory.resolve()
    assert directory.is_dir(), f"missing output: {directory}"
    pages = {}
    for path in sorted(directory.rglob("*.html")):
        relative = path.relative_to(directory).as_posix()
        logical = "/" + (relative[:-10] if relative == "index.html" or relative.endswith("/index.html") else relative)
        url = base_path + logical
        page = Page(path.read_text())
        assert page.h1 == 1 and page.main == 1, f"{url}: expected one H1 and main"
        assert page.lang and page.has_title, f"{url}: missing language/title"
        expected = [canonical.rstrip("/") + logical] if canonical else []
        assert page.canonicals == expected, f"{url}: unexpected canonical URL"
        assert page.search_indexes == [base_path + "/search.json"], f"{url}: search form missing"
        assert page.copy_scripts == [base_path + "/assets/code-copy.js"], f"{url}: copy script missing or duplicated"
        pages[url] = page
    assert pages, "no HTML pages"
    for url, page in pages.items():
        for reference in page.refs:
            parts = urlsplit(reference)
            if parts.scheme or parts.netloc:
                continue
            resolved = urlsplit(urljoin("https://artifact.invalid" + url, reference))
            assert resolved.path.startswith(base_path + "/"), f"{url}: link escapes mount: {reference}"
            assert unquote(resolved.path) == resolved.path, f"{url}: encoded filename: {reference}"
            relative = resolved.path[len(base_path):].lstrip("/")
            target = directory / relative
            if resolved.path.endswith("/"):
                target /= "index.html"
            assert target.is_file(), f"{url}: missing target: {reference}"
            if resolved.fragment and resolved.path in pages:
                assert unquote(resolved.fragment) in pages[resolved.path].ids, f"{url}: missing fragment: {reference}"
    index = json.loads((directory / "search.json").read_text())
    assert index["version"] == 1
    indexed = [page["url"] for page in index["pages"]]
    assert len(indexed) == len(set(indexed)), "search entries not unique"
    assert set(indexed).issubset(pages), "search points at missing pages"
    assert len((directory / "search.json").read_bytes()) <= 5 * 1024 * 1024
    sitemap = directory / "sitemap.xml"
    if canonical:
        root = ET.fromstring(sitemap.read_bytes())
        locations = [node.text for node in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        expected = [canonical.rstrip("/") + url[len(base_path):] for url in indexed]
        assert sorted(locations) == sorted(expected), "sitemap and search URLs disagree"
        assert locations == sorted(locations), "sitemap is not in URL order"
        assert "lastmod" not in sitemap.read_text(), "unexpected sitemap timestamps"
    else:
        assert not sitemap.exists(), "local configuration should omit sitemap"
    assert (directory / ".ssg-output").read_text() == "slug-site-generator v1\n"
    print(f"Verified {len(pages)} HTML pages, {len(indexed)} search entries, links, fragments, resources, and canonical policy")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--base-path", default="")
    parser.add_argument("--canonical", default="")
    options = parser.parse_args()
    verify(options.directory, options.base_path.rstrip("/"), options.canonical)
