"""Drive the real `mcp` process over pipes.

Replies must arrive while stdin stays open (no buffering until EOF), standard
output must carry protocol lines only, and the output directory must not be
written or created.
"""
import json
import os
from pathlib import Path
import select
import subprocess
import tempfile

REPO = Path(__file__).resolve().parents[1]
runner = Path(os.environ["SLUG_HOME"]) / "bin/slug"


class Session:
    def __init__(self, root, *options):
        self.process = subprocess.Popen(
            [str(runner), str(REPO), "mcp", "--project", str(root), "--drafts", *options],
            cwd=REPO, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, bufsize=1)
        self.next_id = 0

    def send(self, message):
        self.process.stdin.write((message if isinstance(message, str) else json.dumps(message)) + "\n")
        self.process.stdin.flush()

    def read(self, timeout=30):
        ready, _, _ = select.select([self.process.stdout], [], [], timeout)
        if not ready:
            raise SystemExit("no reply while stdin was open")
        line = self.process.stdout.readline()
        assert line.endswith("\n"), line
        return json.loads(line)

    def request(self, method, params=None):
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": self.next_id, "method": method}
        if params is not None:
            message["params"] = params
        self.send(message)
        reply = self.read()
        assert reply["id"] == self.next_id, reply
        return reply

    def tool(self, name, **arguments):
        reply = self.request("tools/call", {"name": name, "arguments": arguments})
        result = reply["result"]
        return result["isError"], result["content"][0]["text"]

    def close(self):
        self.process.stdin.close()
        self.process.wait(timeout=15)
        remaining = self.process.stdout.read()
        assert remaining == "", f"unexpected output after the last reply: {remaining!r}"
        return self.process.returncode


def populate(root):
    (root / "content/guide").mkdir(parents=True)
    (root / "content/index.md").write_text("# Home\n\nWelcome to the Zephyr handbook.\n")
    (root / "content/guide/start.md").write_text(
        "# Getting started\n\n## Install the widget\n\nRun the installer to add the widget.\n")
    (root / "content/draft.md").write_text("+++\ndraft = true\n+++\n# Secret\n\nUnreleased quokka plans.\n")
    (root / "content/hidden.md").write_text("+++\nhidden = true\n+++\n# Concealed\n\nQuokka internals.\n")


def healthy():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(os.path.realpath(directory))
        populate(root)
        session = Session(root)
        init = session.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}})
        assert init["result"]["serverInfo"]["name"] == "ssg", init
        session.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        names = [t["name"] for t in session.request("tools/list")["result"]["tools"]]
        assert names == ["search_docs", "read_page", "list_pages"], names
        error, text = session.tool("search_docs", query="install widget")
        assert not error and "/guide/start/" in text and "Install the widget" in text, text
        error, text = session.tool("search_docs", query="quokka")
        assert not error and "No pages match" in text, "draft and hidden pages must not be searchable: " + text
        error, text = session.tool("read_page", path="/guide/start/")
        assert not error and "Run the installer" in text, text
        headings = text.split("Headings: ", 1)[1].split("\n", 1)[0].split(" | ")
        error, text = session.tool("read_page", path="/guide/start/", heading=headings[-1])
        assert not error and f"Section: {headings[-1]}" in text, text
        error, text = session.tool("read_page", path="/guide/start/", heading="no such heading")
        assert error and "Headings: " in text, text
        error, text = session.tool("read_page", path="/draft/")
        assert error, text
        error, text = session.tool("list_pages")
        assert "3 page(s)" not in text and "2 page(s)" in text, text
        session.send("not json")
        assert session.read()["error"]["code"] == -32700
        assert session.close() == 0
        assert not (root / "dist").exists(), "mcp must not create the output directory"


def edited():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(os.path.realpath(directory))
        project = root / "website"
        populate(project)
        deps = root / ".slug/docs/dep"
        deps.mkdir(parents=True)
        (deps / "README.md").write_text("# Dependency\n\nAbout the axolotl.\n")
        (project / "site.toml").write_text(
            '[content]\nmounts = [{ path = "../.slug/docs", prefix = "deps" }]\n')
        session = Session(project)
        session.request("initialize", {"protocolVersion": "2025-06-18"})

        def found(query, path):
            error, text = session.tool("search_docs", query=query)
            assert not error, text
            return path in text

        assert found("axolotl", "/deps/dep/")
        assert not found("narwhal", "/guide/start/")
        page = project / "content/guide/start.md"
        page.write_text("# Getting started\n\nAbout the narwhal.\n")
        assert found("narwhal", "/guide/start/"), "an edit must be picked up"
        (project / "content/new.md").write_text("# New\n\nAbout the okapi.\n")
        assert found("okapi", "/new/")
        (project / "content/new.md").unlink()
        assert not found("okapi", "/new/")
        # Replaced whole, as `slug deps fetch` does.
        staged = root / ".slug/docs.new/dep"
        staged.mkdir(parents=True)
        (staged / "README.md").write_text("# Dependency\n\nAbout the pangolin.\n")
        os.rename(root / ".slug/docs", root / "old")
        error, text = session.tool("search_docs", query="axolotl")
        assert "does not build now" in text and "/deps/dep/" in text, text
        os.rename(root / ".slug/docs.new", root / ".slug/docs")
        assert found("pangolin", "/deps/dep/") and not found("axolotl", "/deps/dep/")
        config = (project / "site.toml").read_text()
        (project / "site.toml").write_text("[site\n")
        error, text = session.tool("read_page", path="/guide/start/")
        assert not error and "does not build now" in text and "narwhal" in text, text
        (project / "site.toml").write_text(config)
        error, text = session.tool("read_page", path="/guide/start/")
        assert not error and "does not build" not in text, text
        assert session.close() == 0


def added():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(os.path.realpath(directory))
        project = root / "website"
        populate(project)
        (root / "deps").mkdir()
        (root / "deps/README.md").write_text("# Dependency\n\nAbout the axolotl. [gone](missing.md)\n")
        (root / "added.toml").write_text('mounts = [{ path = "../deps", prefix = "dep" }]\n')
        (project / "dist").mkdir()
        (project / "dist/keep.txt").write_text("mine")
        session = Session(project, "--mounts", "../added.toml")
        session.request("initialize", {"protocolVersion": "2025-06-18"})
        error, text = session.tool("search_docs", query="axolotl")
        assert not error and "/dep/" in text, text
        assert session.close() == 0
        assert os.listdir(project / "dist") == ["keep.txt"]


def broken():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(os.path.realpath(directory))
        populate(root)
        (root / "site.toml").write_text("[site\n")
        session = Session(root)
        assert session.request("initialize", {"protocolVersion": "2025-06-18"})["result"]
        error, text = session.tool("search_docs", query="widget")
        assert error and "could not be built" in text, text
        (root / "site.toml").unlink()
        error, text = session.tool("search_docs", query="widget")
        assert not error and "/guide/start/" in text, "a fixed site must be served: " + text
        assert session.close() == 0


if __name__ == "__main__":
    healthy()
    edited()
    added()
    broken()
    print("mcp stdio checks passed")
