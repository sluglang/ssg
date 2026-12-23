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
    def __init__(self, root):
        self.process = subprocess.Popen(
            [str(runner), str(REPO), "mcp", "--project", str(root), "--drafts"],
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
        error, text = session.tool("read_page", path="/draft/")
        assert error, text
        error, text = session.tool("list_pages")
        assert "3 page(s)" not in text and "2 page(s)" in text, text
        session.send("not json")
        assert session.read()["error"]["code"] == -32700
        assert session.close() == 0
        assert not (root / "dist").exists(), "mcp must not create the output directory"


def broken():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(os.path.realpath(directory))
        populate(root)
        (root / "site.toml").write_text("[site\n")
        session = Session(root)
        assert session.request("initialize", {"protocolVersion": "2025-06-18"})["result"]
        error, text = session.tool("search_docs", query="widget")
        assert error and "could not be built" in text, text
        assert session.close() == 0


if __name__ == "__main__":
    healthy()
    broken()
    print("mcp stdio checks passed")
