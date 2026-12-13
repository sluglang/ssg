# Slug Site Generator

A library-first static site generator written in Slug. The design and roadmap
are in [the brief](docs/ssg-brief.md). Track completed work and next steps in
[the implementation checklist](docs/implementation-plan.md).

## Run a release

Use the full [Slug 0.8.0 release](https://github.com/sluglang/slug-rs/releases/tag/v0.8.0)
and set `SLUG_HOME` to its unpacked directory. Download the SSG clutch from
[GitHub Releases](https://github.com/sluglang/ssg/releases) into a working
directory for your site. For 0.1.0, use these commands once the release is published:

```sh
version=0.1.0
archive="ssg-$version.clutch"
curl --fail --location --output "$archive" \
  "https://github.com/sluglang/ssg/releases/download/v$version/$archive"
"$SLUG_HOME/bin/slug" "./$archive" init --project my-site
"$SLUG_HOME/bin/slug" "./$archive" check --project my-site
"$SLUG_HOME/bin/slug" "./$archive" build --project my-site
```

The first run can fetch the clutches pinned in the archive. Run `init` for a new
site, or point `check` and `build` at an existing Markdown site. The generated
site is in `my-site/dist/`. See [release preparation](docs/releasing.md) to build
and verify the distribution from source.

## Features

The generator supports Markdown discovery, safe HTML, built-in Mustache
presentation and CSS, clean URLs, global assets, and validated output planning.
Configuration includes site.toml metadata/paths, strict validation, CLI overrides,
and optional .html routes. TOML frontmatter supplies page metadata, navigation
ordering, drafts, and hidden pages. Sections inherit template selection; explicit
page routes and aliases are validated in a complete registry before rendering.
See [configuration](docs/configuration.md), [content](docs/content.md),
[sections](docs/sections.md), [routes](docs/routes.md), and
[the configured example](examples/configured/site.toml).

[Content mounts](docs/mounts.md) merge selected external documents into the same
site. A local docs/index.md can provide the landing page while root docs/ supplies
its chapters, with shared navigation, links, search, and sitemap output.
Repository documentation can use README landing pages, a collapsed sidebar,
and source links for files outside the published selection.
Sections can sort their pages by title or source path in either direction.
Validation reports independent content errors together before publication.

Custom Mustache layouts and contained partials support distinct page presentations.
Hierarchical navigation includes contextual flags, breadcrumbs, and section-scoped
previous/next links. See [templates](docs/templates.md) and [navigation](docs/navigation.md).

Named [menus](docs/menus.md) resolve published pages and external URLs in declaration
order. JSON/TOML [structured data](docs/data.md) is available in every template.
See the documentation example for both.

Source-relative [Markdown links](docs/links.md) follow published routes and fail
on missing targets. Referenced [content-local assets](docs/assets.md) are published
at their content-relative paths. [Heading anchors and nested TOCs](docs/headings.md)
include Unicode-aware fragment URLs and cross-page validation. [Code inspection
and opt-in Slug highlighting](docs/highlighting.md) keep snippets inert and
unknown languages escaped. Optional [search and sitemaps](docs/search-sitemaps.md)
use deployed/canonical URLs and exclude hidden/draft pages. The loopback
[preview command](docs/preview.md) serves generated snapshots and supports native
`--watch` rebuilds on macOS, preserving the last successful preview on errors.
Alias paths are reserved but redirect pages are
not generated yet. Requested unavailable features fail explicitly.

Versioned [themes](docs/themes.md) provide shared or vendored layouts, assets,
and defaults with project overrides. Builds read the selected local theme
directly; packaging is available for distribution. Theme-aware initialization,
safe cleanup, and richer diagnostics remain tracked in the implementation checklist.

## Our own website

SSG builds [its own website](website/README.md): a homepage, first-site tutorial,
authoring guides, and configuration/CLI/library references. The source is in
website/; the generated artifact is website/dist. Build it from this checkout:

```sh
"$SLUG_HOME/bin/slug" . check --project website
"$SLUG_HOME/bin/slug" . build --project website
```

The default build targets the proposed https://ssg.sluglang.org/ canonical URL.
A separate example-host config verifies subpaths. [GitHub Pages setup](docs/github-pages.md)
is documented separately from the local build. The POC config site-github.toml
targets https://sluglang.github.io/ssg/; the hosted workflow installs the
checksum-pinned Slug v0.8.0 release and selects the configured Pages mount.
See [the website guide](docs/website.md) for scope and verification. The complete
local gate is `python3 scripts/verify-website.py`; [CI setup](docs/website-ci.md)
describes hosted checks, automatic deployment for website/ changes pushed to
master, and optional manual verification/deployment.

The reusable documentation theme lives in [themes/slug-docs](themes/slug-docs/README.md).
Website-specific homepage layouts, product data, and branding stay in website/.
The website selects ../themes/slug-docs directly in site.toml; no preparation
or copied theme is required. The [Field Notes example](examples/themed/README.md)
selects the same source without website-specific data. Source edits apply on the
next build, and native watch follows the external theme as well as the project.

## Run from a checkout

Use an existing full Slug v0.8.0 release. Set `SLUG_HOME` to the absolute path
of the unpacked release and run commands from the SSG checkout. `project.toml`
pins the project's Slug dependencies. Run `deps fetch` once to cache them
before offline runs.

```sh
"$SLUG_HOME/bin/slug" deps fetch
"$SLUG_HOME/bin/slug" . --help
"$SLUG_HOME/bin/slug" . serve --project website --port 8000
"$SLUG_HOME/bin/slug" . serve --project website --watch
"$SLUG_HOME/bin/slug" . check --project examples/minimal
"$SLUG_HOME/bin/slug" . build --project examples/minimal
"$SLUG_HOME/bin/slug" . build --project examples/documentation
"$SLUG_HOME/bin/slug" . check --project examples/documentation --config site-subpath.toml
"$SLUG_HOME/bin/slug" . build --project examples/configured
"$SLUG_HOME/bin/slug" . check --project examples/configured --drafts
"$SLUG_HOME/bin/slug" tests/all.slug
node --test tests/search-client.test.js tests/code-copy.test.js tests/theme-nav.test.js
python3 tests/check-preview.py
python3 tests/check-watch.py
```

Use `serve` for a local preview; add `--watch` on macOS to rebuild after edits.
Refresh the browser after a rebuild. It needs the installed HTTP/TCP clutches and
matching native TCP support; watch additionally needs the native filesystem watch
API. Serve or deploy
the resulting `dist/` contents with any static host at the configured root or
subpath mount.
The generated site needs no Slug runtime. Paths supplied to `--project` resolve
from the working directory. Input paths and output paths use POSIX semantics.

## Content conventions

Use `content/` if present, otherwise the project directory. Only lowercase
`.md` files become pages. Hidden files/directories are excluded. In project-root
fallback mode, reserved top-level directories (including docs, src, tests, templates, assets, data and output)
are also excluded. Inferred and explicit URL paths currently use ASCII letters,
digits, dots, hyphens, underscores, and slash separators. This policy also applies
to Markdown source names with explicit routes; Unicode/encoded filenames are
explicitly deferred. Symlinks and special
files are rejected.

`index.md` becomes `dist/index.html`; `about.md` becomes
`dist/about/index.html`; `guide/index.md` becomes `dist/guide/index.html`.
An explicit frontmatter url overrides the inferred route. Aliases reserve old
routes and outputs; collisions with pages, assets, and built-in resources fail
before rendering. Output validation also rejects ASCII case-only conflicts.

Titles use frontmatter, then the first unindented `# ` heading outside fenced
code, then the filename. Navigation follows source sections, excludes hidden
pages, and sorts siblings by explicit numeric order, title, then source/path.
Drafts are excluded unless --drafts or build.drafts=true is set. Sections without
visible landing pages remain unlinked labels when they have visible children.

Global `assets/` files are copied under `dist/assets/`, byte for byte.
`assets/ssg.css` is reserved for built-in styling.
Use source-relative `.md` links or generated URLs such as `/guide/`. Generated
local targets are validated. Referenced local files are copied at their path
relative to content; shared references produce one copy. Root and [subpath deployments](docs/deployment.md) are supported through site.url;
custom layouts use site.base_path for static resource URLs.

Markdown documents are limited to 1 MiB each, and copied assets to 8 MiB each.
The complete output plan is held in memory; aggregate memory is not bounded.
Raw HTML is escaped and embedded code is displayed without execution.

## Library and output

```slug
val site = import("ssg.site")
val config = site.load("examples/minimal")
val model = site.discover(config)
val outputPlan = site.plan(model)
site.write(outputPlan)
// Or: site.build("examples/minimal")
```

`check` loads and renders the complete plan without writing output.
Conflicting files and directory paths fail before publication.
`build` stages files beside `dist`, then replaces a recognized SSG output
directory. A nonempty or empty existing `dist` without the exact
`.ssg-output` ownership marker is refused. Never add that marker to a
directory containing files you want to preserve: subsequent builds replace
the whole owned directory and remove stale files.

Interrupted publication may leave `dist.ssg-stage` or `dist.ssg-backup`.
SSG refuses another publication until those directories are inspected and
recovered manually. Run only one build per project at a time.

See [the capability audit](docs/library-capabilities.md) for verified contracts,
library gaps, platform limits and publication guarantees.
