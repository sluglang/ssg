# The Slug Site Generator website

This is SSG's own authored website. It is a normal SSG project, built by the
same source and runtime as the examples. No separate Markdown processor,
JavaScript bundler, or website framework is involved.

## Build from the repository root

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
"$SLUG_HOME/target/release/slug" src/main.slug build --project website
python3 tests/check-website.py website/dist --canonical https://ssg.sluglang.org/
```

Output is website/dist, ignored by Git. Keep authored files outside it. Use
one build process at a time and retain the normal SSG ownership/staging rules.

## Local preview

Build and serve generated snapshots with the existing HTTP/TCP clutches:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug serve --project website --port 8000
```

Visit http://127.0.0.1:8000/. Search requires JavaScript and an HTTP(S) origin.
The content/navigation remain usable without JavaScript. No website is published
by these commands. Ctrl-C stops preview; add `--watch` on macOS for automatic
rebuilds, or restart it after edits. Refresh the browser after rebuilding. `--port 0` chooses
a free port and prints the URL. With `--config site-preview.toml`, open the printed
/ssg/ mount. See [preview behavior and tests](../docs/preview.md).

## Subpath and sitemap verification

The default site.toml targets the proposed canonical URL https://ssg.sluglang.org/
with search and sitemap generation enabled. This configures generated URLs; it
does not create DNS records or publish the site. site-preview.toml retains the
example host https://example.com/ssg/ for independent subpath verification.
site-github.toml targets the POC at https://sluglang.github.io/ssg/. The hosted
workflow installs the checksum-pinned Slug v0.6.0 release, then selects project/root config from Pages
metadata; it no longer requires a self-hosted runner. See [CI setup](../docs/website-ci.md).

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project website --config site-preview.toml
"$SLUG_HOME/target/release/slug" src/main.slug build --project website --config site-preview.toml
python3 tests/check-website.py website/dist --base-path /ssg --canonical https://example.com/ssg/
```

Both configurations use the same output directory. Build with site.toml again
to restore the ssg.sluglang.org canonical URLs. Review the artifact before
publishing. Upload only the dist contents to the selected static host; see
[GitHub Pages setup](../docs/github-pages.md) for the hosting steps.

## Authoring

- content/ contains the homepage, tutorial, authoring guides, and reference.
- content/docs/index.md owns the project-documentation landing page. The
  [content] mount in each site config selects public guides directly from ../docs
  into the same docs/ logical section. No copied documents are needed. Internal
  plans, briefs, capability audits, and development logs are not selected.
- templates/ contains the product-specific home layout.
- assets/ contains the homepage stylesheet and Slug SVG favicon.
- data/ supplies inert homepage/project values.
- ../themes/slug-docs/ owns the reusable docs layout, shared partials/styles,
  generic defaults, and code-copy enhancement. site.toml points directly to
  ../themes/slug-docs; keep website overrides in templates/assets/data.
  There is no website/themes copy or preparation step.
- content/reference/starter-site.toml is a referenced content-local download.

Use source-relative .md links in Markdown and logical paths in menus. Layout
resource URLs use site.base_path. Normal variables escape data; unescaped
page.html/navigation_html/toc_html insert only generator-owned markup. The layout
uses fixed IDs main, site-query, and search-results; artifact validation checks
that authored headings do not collide with them.

When generator behavior changes, update the corresponding website guide and
technical docs together. The website is user-facing material, not a copy of the
internal brief, implementation checklist, or development log.

## Verification

Run the complete CI-equivalent gate with the existing installation:

```sh
python3 scripts/verify-website.py
```

It includes source/client tests, root/subpath artifact checks, deterministic
rebuilds, and negative link checks, then prepares website/dist for review.
[Workflow setup](../docs/website-ci.md) documents the release-package
workflow and successful POC runs. The disposable runner
uses the complete v0.6.0 archive; local verification uses the existing Slug 0.6.0 installation.
Website changes pushed or merged to master verify and deploy automatically;
manual verification-only and deployment runs remain available.

Shared-theme root/subpath builds and the complete local verification gate pass
with the existing installation. Hosted publication of these changes has not
been run. Native --watch observes both project and shared-theme source edits.

Individual tests remain available:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
node --test tests/search-client.test.js tests/code-copy.test.js
python3 tests/check-preview.py
python3 tests/check-watch.py
```

The Slug suite plans this actual site under both configurations without writing
output. The optional Python-standard-library artifact checker verifies HTML
landmarks/IDs, every local link/resource/fragment, search URLs, and sitemap/
canonical agreement. Node/Python are development checks or local serving tools,
not dependencies of the SSG generation pipeline.
