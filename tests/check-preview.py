"""Exercise the actual Slug preview process, HTTP boundary, and signal shutdown."""
import hashlib
import http.client
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import tempfile
import time

REPO = Path(__file__).resolve().parents[1]


def fetch(port, path, method="GET"):
    client = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        client.request(method, path)
        response = client.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        client.close()


def hashes(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


def exercise(runner, root, mount, html_mode):
    (root / "content/guide").mkdir(parents=True)
    (root / "assets").mkdir()
    (root / "content/index.md").write_text("# Preview home\n\n[Guide](guide/start.md)\n")
    (root / "content/guide/start.md").write_text("# Preview guide\n")
    (root / "content/draft.md").write_text("+++\ndraft = true\n+++\n# Draft preview\n")
    (root / "assets/logo.bin").write_bytes(b"\x00\xff\x80binary")
    (root / "site.toml").write_text(
        f'[site]\nurl = "https://example.com{mount}/"\n'
        f'[build]\nclean_urls = {str(not html_mode).lower()}\n[features]\nsearch = true\nsitemap = true\n')
    command = [str(runner), str(REPO), "serve", "--project", str(root),
               "--output", "preview", "--drafts", "--port", "0"]
    log = root / "server.log"
    with log.open("w") as output:
        process = subprocess.Popen(command, cwd=REPO, stdout=output, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 20
            match = None
            while time.monotonic() < deadline:
                text = log.read_text()
                match = re.search(r"Preview: http://127\.0\.0\.1:(\d+)(/\S*)", text)
                if match:
                    break
                if process.poll() is not None:
                    raise AssertionError(text)
                time.sleep(0.05)
            assert match is not None, log.read_text()
            port = int(match[1])
            assert match[2] == mount + "/"
            assert (root / "preview/.ssg-output").is_file()
            assert not (root / "dist").exists()
            status, headers, home = fetch(port, mount + "/?q=preview")
            assert status == 200 and b"Preview home" in home
            assert headers["Content-Type"] == "text/html; charset=utf-8"
            assert headers["Cache-Control"] == "no-store"
            assert headers["X-Content-Type-Options"] == "nosniff"
            status, head_headers, head = fetch(port, mount + "/", "HEAD")
            assert status == 200 and not head and int(head_headers["Content-Length"]) == len(home)
            assert fetch(port, mount + "/assets/logo.bin")[2] == b"\x00\xff\x80binary"
            assert fetch(port, mount + "/assets/ssg.css")[0] == 200
            assert fetch(port, mount + "/search.json")[0] == 200
            assert fetch(port, mount + "/sitemap.xml")[0] == 200
            page = "/guide/start.html" if html_mode else "/guide/start/"
            assert fetch(port, mount + page)[0] == 200
            draft = "/draft.html" if html_mode else "/draft/"
            assert b"Draft preview" in fetch(port, mount + draft)[2]
            if not html_mode:
                status, headers, _ = fetch(port, mount + "/guide/start?q=a%26b")
                assert status == 302 and headers["Location"] == mount + "/guide/start/?q=a%26b"
            if mount:
                assert fetch(port, "/")[0] == 404
                assert fetch(port, "/ssg-other/")[0] == 404
                assert fetch(port, mount)[1]["Location"] == mount + "/"
            for path in ["/../site.toml", "/%2e%2e/site.toml", "/%252e%252e/site.toml",
                         "/.ssg-output", "/%2essg-output", "/.git/config", "/site.toml",
                         "/content/index.md", "/src/main.slug", "/assets/", "/missing/",
                         "/assets%5clogo.bin", "/assets/logo.bin%00", "//index.html"]:
                assert fetch(port, mount + path)[0] == 404, path
            assert fetch(port, mount + "/%ZZ")[0] == 400
            status, headers, _ = fetch(port, mount + "/", "POST")
            assert status == 405 and headers["Allow"] == "GET, HEAD"
            occupied = subprocess.run(command[:-1] + [str(port)], cwd=REPO,
                                      capture_output=True, text=True, timeout=20)
            assert occupied.returncode != 0 and "Preview:" not in occupied.stdout
            assert fetch(port, mount + "/")[2] == home
            before = hashes(root / "preview")
            (root / "content/index.md").write_text("# Invalid\n\n[Missing](missing.md)\n")
            failed = subprocess.run([str(runner), str(REPO), "build",
                                     "--project", str(root), "--output", "preview"],
                                    cwd=REPO, capture_output=True, text=True, timeout=20)
            assert failed.returncode != 0 and "SSG-LINK-002" in failed.stderr + failed.stdout
            assert before == hashes(root / "preview")
            assert fetch(port, mount + "/")[2] == home
            # Out-of-manifest disk files and changed bytes cannot become public.
            (root / "preview/secret.txt").write_text("not published")
            (root / "preview/index.html").write_text("tampered on disk")
            assert fetch(port, mount + "/secret.txt")[0] == 404
            assert fetch(port, mount + "/")[2] == home
            # A partially sent request must not prevent shutdown indefinitely.
            with socket.create_connection(("127.0.0.1", port), timeout=5) as idle:
                idle.sendall(b"GET / HTTP/1.1\r\nHost: localhost\r\n")
                process.send_signal(signal.SIGINT if not mount else signal.SIGTERM)
                process.wait(timeout=6)
            assert process.returncode == 0, log.read_text()
            assert "Preview stopped" in log.read_text()
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=6)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
    # An invalid initial build must never announce a running server.
    failed = subprocess.run(command, cwd=REPO, capture_output=True, text=True, timeout=20)
    assert failed.returncode != 0 and "Preview:" not in failed.stdout
    print(f"Verified live preview: mount={mount or '/'} html_mode={html_mode}, signal shutdown and failure preservation")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimized Python; these checks use assertions")
    installation = os.environ.get("SLUG_HOME", "")
    if not installation or not Path(installation).is_absolute():
        raise SystemExit("Set SLUG_HOME to the existing approved installation's absolute path")
    runner = Path(installation) / "bin/slug"
    if not runner.is_file() or not os.access(runner, os.X_OK):
        raise SystemExit(f"Configured Slug executable is unavailable: {runner}")
    with tempfile.TemporaryDirectory(prefix="ssg-preview-", dir="/private/tmp" if Path("/private/tmp").is_dir() else None) as scratch:
        for name, mount, html_mode in [("root", "", False), ("subpath", "/ssg", True)]:
            exercise(runner, Path(scratch) / name, mount, html_mode)
