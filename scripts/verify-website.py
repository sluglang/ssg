"""Run the SSG release checks with an existing full Slug installation."""
import argparse
import hashlib
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[1]
CANONICAL = "https://ssg.sluglang.org/"
PREVIEW_CANONICAL = "https://example.com/ssg/"


class VerificationError(Exception):
    pass


def run(command, environment):
    print("+ " + shlex.join(map(str, command)), flush=True)
    subprocess.run(list(map(str, command)), cwd=REPO, env=environment, check=True)


def snapshot(directory):
    result = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise VerificationError(f"Artifact contains a symbolic link: {path}")
        if path.is_file():
            if path.stat().st_nlink != 1:
                raise VerificationError(f"Artifact contains a hard link: {path}")
            result[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        elif not path.is_dir():
            raise VerificationError(f"Unexpected artifact entry: {path}")
    return result


def require_failure(command, expected, environment, *, compact=False):
    result = subprocess.run(list(map(str, command)), cwd=REPO, env=environment, text=True, capture_output=True)
    output = result.stdout + result.stderr
    if isinstance(expected, str):
        expected = [expected]
    if result.returncode != 1 or any(message not in output for message in expected):
        raise VerificationError(f"Expected failure containing {expected!r}:\n{output}")
    if compact and ("uncaught throw" in output or "caused by:" in output):
        raise VerificationError(f"Expected compact site diagnostics:\n{output}")
    print("Verified failure propagation: " + ", ".join(expected), flush=True)
    return output


def resolve_runner(installation, layout):
    if not installation or not Path(installation).is_absolute():
        raise VerificationError("SLUG_HOME must be an absolute path to an existing approved full installation")
    runner = Path(installation) / {"checkout": "target/release/slug", "release": "bin/slug"}[layout]
    if not runner.is_file() or not os.access(runner, os.X_OK):
        raise VerificationError(f"Configured Slug executable is unavailable: {runner}")
    return runner


def main(runtime_layout="release"):
    if not __debug__:
        raise VerificationError("Run without -O or PYTHONOPTIMIZE; artifact checks require assertions")
    runner = resolve_runner(os.environ.get("SLUG_HOME", ""), runtime_layout)
    node = shutil.which("node")
    if node is None:
        raise VerificationError("The existing Node installation is required for client tests")
    environment = dict(os.environ, PYTHONOPTIMIZE="0", PYTHONDONTWRITEBYTECODE="1")
    cli = [runner, REPO]
    checker = [sys.executable, "-B", REPO / "tests/check-website.py"]
    run([runner, REPO / "tests/themes-only.slug"], environment)
    run([runner, REPO / "tests/all.slug"], environment)
    run([node, "--test", REPO / "tests/search-client.test.js", REPO / "tests/code-copy.test.js", REPO / "tests/theme-nav.test.js"], environment)
    run([sys.executable, "-B", REPO / "tests/pages-target.test.py"], environment)
    run([sys.executable, "-B", REPO / "tests/runtime-layout.test.py"], environment)

    # An unrelated consumer must build from the same shared theme source without
    # the website's homepage, product data, or presentation overrides.
    consumer = REPO / "examples/themed"
    with tempfile.TemporaryDirectory(prefix=".ssg-ci-", dir=consumer) as temporary:
        for config, prefix in [("site.toml", ""), ("site-subpath.toml", "/handbook")]:
            output = Path(temporary) / ("root" if not prefix else "subpath")
            args = ["--project", consumer, "--config", config,
                    "--output", output.relative_to(consumer).as_posix()]
            run(cli + ["check"] + args, environment)
            if output.exists():
                raise VerificationError("Themed consumer check created output")
            run(cli + ["build"] + args, environment)
            for page in [output / "index.html", output / "packing/index.html"]:
                html = page.read_text()
                if "Field Notes" not in html or "Slug Site Generator" in html or "In development" in html:
                    raise VerificationError(f"Theme leaked product identity or lost consumer identity: {page}")
                if f'href="{prefix}/assets/site.css"' not in html or f'src="{prefix}/assets/code-copy.js"' not in html:
                    raise VerificationError(f"Themed consumer has incorrect mounted asset URLs: {page}")
            for asset in ["assets/site.css", "assets/mark.svg", "assets/code-copy.js"]:
                if not (output / asset).is_file():
                    raise VerificationError(f"Themed consumer is missing {asset}")

    with tempfile.TemporaryDirectory(prefix=".ssg-ci-", dir=REPO / "website") as temporary:
        scratch = Path(temporary).resolve()
        production = scratch / "production"
        preview = scratch / "preview"
        for output, config, prefix, canonical in [
            (production, "site.toml", "", CANONICAL),
            (preview, "site-preview.toml", "/ssg", PREVIEW_CANONICAL),
        ]:
            relative = output.relative_to(REPO / "website").as_posix()
            args = ["--project", "website", "--config", config, "--output", relative]
            run(cli + ["check"] + args, environment)
            if output.exists():
                raise VerificationError("check created output")
            run(cli + ["build"] + args, environment)
            run(checker + [output, "--base-path", prefix, "--canonical", canonical], environment)
            first = snapshot(output)
            run(cli + ["check"] + args, environment)
            if first != snapshot(output):
                raise VerificationError("check changed output")
            run(cli + ["build"] + args, environment)
            if first != snapshot(output):
                raise VerificationError("Repeated builds changed artifact bytes")
        production_hashes = snapshot(production)
        if set(production_hashes) != set(snapshot(preview)):
            raise VerificationError("Deployment prefix changed physical output paths")

        invalid_source = scratch / "invalid-source"
        invalid_source.mkdir()
        (invalid_source / "index.md").write_text(
            "# Invalid\n\n[Missing](missing.md) [Also missing](another.md) [Broken](#unknown)\n"
            "\n[Bad page](bad-page.md) ![Missing image](image.png)\n"
        )
        (invalid_source / "bad-page.md").write_text("+++\ntitle = false\n+++\n# Invalid title\n")
        (invalid_source / "section.toml").write_text('sort = "random"\n')
        (invalid_source / "nested").mkdir()
        (invalid_source / "nested/guide.md").write_text("# Guide\n\n[Missing](never.md)\n")
        errors = ["SSG-CONTENT-001", "SSG-SECTION-001", "SSG-LINK-002", "SSG-LINK-003",
                  "SSG-LINK-005", "missing.md", "another.md", "never.md"]
        combined = require_failure(cli + ["check", "--project", invalid_source], errors, environment, compact=True)
        if "missing or excluded: bad-page.md" in combined or combined.count("[SSG-LINK-003]") != 1:
            raise VerificationError(f"Found cascading or duplicated source diagnostics:\n{combined}")
        if (invalid_source / "dist").exists():
            raise VerificationError("Invalid-source check wrote output")

        invalid_artifact = scratch / "invalid-artifact"
        shutil.copytree(production, invalid_artifact)
        home = invalid_artifact / "index.html"
        home.write_text(home.read_text() + '<a href="/missing-page/">Invalid</a>\n')
        require_failure(checker + [invalid_artifact, "--canonical", CANONICAL], "missing target", environment)

        # Publish the local review artifact only after all source/artifact gates pass.
        run(cli + ["build", "--project", "website"], environment)
        run(checker + [REPO / "website/dist", "--canonical", CANONICAL], environment)
        if production_hashes != snapshot(REPO / "website/dist"):
            raise VerificationError("Final artifact differs from verified production output")
    print("Verified website/dist is ready for artifact upload; no hosting deployment was performed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-layout", choices=["checkout", "release"], default="release",
                        help="Explicit installation layout; never falls back to another executable")
    options = parser.parse_args()
    try:
        main(options.runtime_layout)
    except (VerificationError, subprocess.CalledProcessError) as error:
        print(f"Website verification failed: {error}", file=sys.stderr)
        sys.exit(1)
