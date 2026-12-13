"""Exercise native watch rebuilds, recovery, output isolation, and cancellation."""
import os
from pathlib import Path
import re
import runpy
import signal
import subprocess
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parents[1]
helpers = runpy.run_path(str(REPO / "tests/check-preview.py"))
fetch, hashes = helpers["fetch"], helpers["hashes"]


def wait_for(check, process, log, timeout=12):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise AssertionError(log.read_text())
        value = check()
        if value:
            return value
        time.sleep(0.02)
    raise AssertionError("Timed out waiting for watch update:\n" + log.read_text())


def exercise(runner, scratch):
    root = scratch / "project"
    root.mkdir()
    (root / "index.md").write_text("# First\n")
    (root / "assets").mkdir()
    (root / "assets/logo.bin").write_bytes(b"\x00\xffinitial")
    (root / "templates").mkdir()
    (root / "templates/default.mustache").write_text('<main>{{{page.html}}}<p>{{data.info.label}}</p></main>')
    (root / "data").mkdir()
    (root / "data/info.json").write_text('{"label":"One"}')
    original_config = '[site]\nurl = "https://example.com/"\n[features]\nsearch = true\nsitemap = true\n'
    (root / "site.toml").write_text(original_config)
    log = scratch / "watch.log"
    command = [str(runner), str(REPO), "serve", "--watch", "--project", str(root), "--port", "0"]
    with log.open("w") as output:
        process = subprocess.Popen(command, cwd=REPO, stdout=output, stderr=subprocess.STDOUT)
        try:
            found = wait_for(lambda: re.search(r"Preview: http://127\.0\.0\.1:(\d+)/", log.read_text()), process, log)
            port = int(found[1])
            page = lambda: fetch(port, "/")[2]
            assert b"First" in page()
            time.sleep(0.6)
            initial_count = log.read_text().count("Rebuilt ")
            # A rapid save burst should be coalesced, not produce one build per edit.
            for n in range(8):
                (root / "index.md").write_text(f"# Burst {n}\n")
                time.sleep(0.01)
            wait_for(lambda: b"Burst 7" in page(), process, log)
            time.sleep(0.7)
            assert 1 <= log.read_text().count("Rebuilt ") - initial_count <= 2, log.read_text()
            before = hashes(root / "dist")
            good = page()
            (root / "index.md").write_text("# Broken\n\n[Missing](missing.md)\n")
            wait_for(lambda: "Rebuild failed" in log.read_text(), process, log)
            assert "SSG-LINK-002" in log.read_text()
            assert page() == good and hashes(root / "dist") == before
            (root / "index.md").write_text("# Recovered\n")
            wait_for(lambda: b"Recovered" in page(), process, log)
            # Reverting an invalid config to identical published inputs must end
            # diagnostic suppression, even though no new publication is needed.
            for attempt in range(2):
                count = log.read_text().count("Rebuild failed")
                (root / "site.toml").write_text('[site\n')
                wait_for(lambda: log.read_text().count("Rebuild failed") > count, process, log)
                assert b"Recovered" in page()
                (root / "site.toml").write_text(original_config)
                time.sleep(0.7)
            # New nested directories, template/data edits, and binary asset edits.
            (root / "guide/nested").mkdir(parents=True)
            (root / "guide/nested/new.md").write_text("# New descendant\n")
            wait_for(lambda: fetch(port, "/guide/nested/new/")[0] == 200, process, log)
            (root / "data/info.json").write_text('{"label":"Two"}')
            (root / "templates/default.mustache").write_text('<article>{{{page.html}}}<b>{{data.info.label}}</b></article>')
            (root / "assets/logo.bin").write_bytes(b"\xff\x00edited")
            wait_for(lambda: b"<b>Two</b>" in page(), process, log)
            assert fetch(port, "/assets/logo.bin")[2] == b"\xff\x00edited"
            # Changes arriving during a build require a subsequent pass.
            for n in range(30):
                (root / f"guide/page-{n}.md").write_text(f"# Page {n}\n")
            count = log.read_text().count("Rebuilding...")
            (root / "index.md").write_text("# Building\n")
            wait_for(lambda: log.read_text().count("Rebuilding...") > count, process, log)
            (root / "index.md").write_text("# During build\n")
            wait_for(lambda: b"During build" in page(), process, log)
            # Config reload may change the mount and output. New exclusions must
            # be established before publishing to that output location.
            (root / "site.toml").write_text(original_config.replace('https://example.com/', 'https://example.com/ssg/')
                                            + '[paths]\noutput = "public/site"\n')
            wait_for(lambda: fetch(port, "/ssg/")[0] == 200, process, log)
            assert fetch(port, "/")[0] == 404
            assert (root / "public/site/index.html").is_file()
            assert fetch(port, "/ssg/.ssg-output")[0] == 404
            time.sleep(0.8)
            count = log.read_text().count("Rebuilt ")
            for path in ["public/site/extra.txt", "public/site.ssg-stage/extra.txt", "public/site.ssg-backup/extra.txt", ".git/config"]:
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("generated or private")
            time.sleep(0.8)
            assert log.read_text().count("Rebuilt ") == count, log.read_text()
            assert fetch(port, "/ssg/extra.txt")[0] == 404
            # Remove synthetic publication workspaces before the next real save.
            (root / "public/site.ssg-stage/extra.txt").unlink()
            (root / "public/site.ssg-stage").rmdir()
            (root / "public/site.ssg-backup/extra.txt").unlink()
            (root / "public/site.ssg-backup").rmdir()
            (root / "guide/nested/new.md").unlink()
            wait_for(lambda: fetch(port, "/ssg/guide/nested/new/")[0] == 404, process, log)
            # Cancellation while the coordinator is waiting/debouncing is clean.
            (root / "index.md").write_text("# Stop during pending change\n")
            process.send_signal(signal.SIGINT)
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
    print("Verified native watch: burst coalescing, rebuild/recovery, new descendants, template/data/assets, during-build changes, output/mount changes, exclusions and SIGINT")


def exercise_shutdown(runner, scratch, lose_root):
    root = scratch / ("lost-root" if lose_root else "terminate")
    root.mkdir()
    (root / "index.md").write_text("# Shutdown\n")
    log = scratch / (root.name + ".log")
    command = [str(runner), str(REPO), "serve", "--watch", "--project", str(root), "--port", "0"]
    with log.open("w") as output:
        process = subprocess.Popen(command, cwd=REPO, stdout=output, stderr=subprocess.STDOUT)
        try:
            wait_for(lambda: "Preview:" in log.read_text(), process, log)
            if lose_root:
                moved = root.with_name(root.name + "-moved")
                root.rename(moved)
                process.wait(timeout=8)
                assert process.returncode != 0 and "watch_lost" in log.read_text(), log.read_text()
                assert (moved / "dist/index.html").is_file()
            else:
                for n in range(30):
                    (root / f"page-{n}.md").write_text(f"# Page {n}\n")
                wait_for(lambda: "Rebuilding..." in log.read_text(), process, log)
                process.send_signal(signal.SIGTERM)
                process.wait(timeout=8)
                assert process.returncode == 0 and "Preview stopped" in log.read_text(), log.read_text()
                assert not (root / "dist.ssg-stage").exists()
                assert not (root / "dist.ssg-backup").exists()
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    print("Verified native watch terminal root-loss failure" if lose_root else "Verified native watch SIGTERM during rebuild")


def exercise_shared_theme(runner, scratch):
    root = scratch / "theme-consumer"
    root.mkdir()
    (root / "index.md").write_text("# Shared theme\n")
    for name in ["shared-a", "shared-b"]:
        theme = scratch / name
        (theme / "templates").mkdir(parents=True)
        (theme / "assets").mkdir()
        (theme / "theme.toml").write_text("format=1\ncontext=1\nname='example'\nversion='1.0.0'\n")
        (theme / "templates/default.mustache").write_text(name + " {{{page.html}}}")
        (theme / "assets/example.txt").write_text("original")
    (root / "site.toml").write_text("[theme]\npath='../shared-a'\n")
    log = scratch / "shared-theme.log"
    command = [str(runner), str(REPO), "serve", "--watch", "--project", str(root), "--port", "0"]
    with log.open("w") as output:
        process = subprocess.Popen(command, cwd=REPO, stdout=output, stderr=subprocess.STDOUT)
        try:
            found = wait_for(lambda: re.search(r"Preview: http://127\.0\.0\.1:(\d+)/", log.read_text()), process, log)
            port = int(found[1])
            page = lambda: fetch(port, "/")[2]
            assert b"shared-a" in page()
            theme = scratch / "shared-a"
            (theme / "templates/default.mustache").write_text("Edited theme {{{page.html}}}")
            wait_for(lambda: b"Edited theme" in page(), process, log)
            (theme / "assets/example.txt").write_text("updated asset")
            wait_for(lambda: fetch(port, "/assets/example.txt")[2] == b"updated asset", process, log)
            good = page()
            (theme / "templates/default.mustache").write_text("{{> missing}}")
            wait_for(lambda: "Rebuild failed" in log.read_text(), process, log)
            assert page() == good
            (theme / "templates/default.mustache").write_text("Recovered theme {{{page.html}}}")
            wait_for(lambda: b"Recovered theme" in page(), process, log)
            (root / "site.toml").write_text("[theme]\npath='../shared-b'\n")
            wait_for(lambda: b"shared-b" in page(), process, log)
            (scratch / "shared-b/templates/default.mustache").write_text("Switched subscription {{{page.html}}}")
            wait_for(lambda: b"Switched subscription" in page(), process, log)
            process.send_signal(signal.SIGTERM)
            process.wait(timeout=8)
            assert process.returncode == 0 and "Preview stopped" in log.read_text(), log.read_text()
            assert not (root / "themes").exists()
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    print("Verified shared-theme native events, asset edits, failure recovery, subscription changes, and shutdown")


def exercise_content_mounts(runner, scratch):
    workspace = scratch / "mounted-workspace"
    root = workspace / "site"
    (root / "content/docs").mkdir(parents=True)
    (root / "content/index.md").write_text("# Marketing\n\n[Docs](docs/index.md)\n")
    (root / "content/docs/index.md").write_text("# Documentation\n\n[Chapter](chapter.md)\n")
    manual = workspace / "manual"
    (manual / "internal").mkdir(parents=True)
    (manual / "chapter.md").write_text("# Mounted chapter\n")
    config = "[site]\nurl='https://example.com/ssg/'\n[content]\nmounts=[{path='../manual',prefix='docs',exclude=['internal']}]\n"
    (root / "site.toml").write_text(config)
    log = scratch / "content-mounts.log"
    command = [str(runner), str(REPO), "serve", "--watch", "--project", str(root.relative_to(scratch)), "--port", "0"]
    with log.open("w") as output:
        process = subprocess.Popen(command, cwd=scratch, stdout=output, stderr=subprocess.STDOUT)
        try:
            found = wait_for(lambda: re.search(r"Preview: http://127\.0\.0\.1:(\d+)/", log.read_text()), process, log)
            port = int(found[1])
            chapter = lambda: fetch(port, "/ssg/docs/chapter/")[2]
            assert b"Mounted chapter" in chapter()
            assert b"Documentation" in fetch(port, "/ssg/docs/")[2]
            (manual / "chapter.md").write_text("# Edited mounted chapter\n")
            wait_for(lambda: b"Edited mounted chapter" in chapter(), process, log)
            time.sleep(0.6)
            count = log.read_text().count("Rebuilding...")
            (manual / "internal/private.md").write_text("# Not published\n")
            time.sleep(0.7)
            assert log.read_text().count("Rebuilding...") == count, log.read_text()
            assert fetch(port, "/ssg/docs/internal/private/")[0] == 404
            good = chapter()
            (manual / "index.md").write_text("# Conflicting landing page\n")
            wait_for(lambda: "SSG-CONTENT-003" in log.read_text(), process, log)
            assert chapter() == good
            (manual / "index.md").unlink()
            (manual / "chapter.md").write_text("# Recovered mounted chapter\n")
            wait_for(lambda: b"Recovered mounted chapter" in chapter(), process, log)
            # Expand the common workspace ancestor and establish new exclusions.
            elsewhere = scratch / "other-manual"
            elsewhere.mkdir()
            (elsewhere / "chapter.md").write_text("# Switched content mount\n")
            (root / "site.toml").write_text(config.replace("../manual", "../../other-manual"))
            wait_for(lambda: b"Switched content mount" in chapter(), process, log)
            (elsewhere / "chapter.md").write_text("# New mount event\n")
            wait_for(lambda: b"New mount event" in chapter(), process, log)
            time.sleep(0.6)
            count = log.read_text().count("Rebuilding...")
            (root / "dist/ignored.txt").write_text("generated output")
            time.sleep(0.7)
            assert log.read_text().count("Rebuilding...") == count, log.read_text()
            process.send_signal(signal.SIGTERM)
            process.wait(timeout=8)
            assert process.returncode == 0 and "Preview stopped" in log.read_text(), log.read_text()
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    print("Verified content-mount events, excluded inputs, duplicate recovery, workspace expansion, output isolation, and shutdown")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without optimized Python; these checks use assertions")
    if sys.platform != "darwin":
        raise SystemExit("Native watch integration checks currently require macOS")
    installation = os.environ.get("SLUG_HOME", "")
    if not installation or not Path(installation).is_absolute():
        raise SystemExit("Set SLUG_HOME to the existing approved installation's absolute path")
    runner = Path(installation) / "bin/slug"
    if not runner.is_file() or not os.access(runner, os.X_OK):
        raise SystemExit(f"Configured Slug executable is unavailable: {runner}")
    with tempfile.TemporaryDirectory(prefix="ssg-watch-", dir="/private/tmp") as scratch:
        exercise(runner, Path(scratch))
        exercise_shutdown(runner, Path(scratch), False)
        exercise_shutdown(runner, Path(scratch), True)
        exercise_shared_theme(runner, Path(scratch))
        exercise_content_mounts(runner, Path(scratch))
