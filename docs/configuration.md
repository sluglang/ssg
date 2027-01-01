# Site configuration

SSG loads site.toml from the project root when it exists. A missing default
file keeps convention-based behavior; an explicitly selected missing file
is an error.

```sh
"$SLUG_HOME/bin/slug" . build --project examples/configured
"$SLUG_HOME/bin/slug" . check --project examples/configured
"$SLUG_HOME/bin/slug" . build --project examples/configured --config site.toml --output dist --strict
```

Configuration precedence is built-in defaults, then the selected TOML file,
then explicit CLI/API overrides. Site configuration does not read Slug's
cfg environment variables. CLI flags use separate values, not --name=value.
Duplicate options, conflicting strict flags, and missing values are errors.

## Supported fields

```toml
[site]
title = "A Slug website"
description = "Built entirely with Slug"
language = "en"
url = "https://example.com"

[site.social]
github = "sluglang"

[paths]
content = "pages"
assets = "static"
templates = "layouts"
data = "records"
output = "dist"

[build]
strict = true
clean_urls = false

[defaults]
template = "default"
```

| Field | Default | Current behavior |
|---|---|---|
| site.title | Project path's last component, or Website for . | Escaped in the built-in title and available in config.site. |
| site.description | Empty | Escaped in the description meta tag. |
| site.language | en | Escaped in the HTML language attribute. |
| site.url | Empty | Optional http(s) public mount URL; derives base_path and canonical links. See [deployment](deployment.md). |
| paths.content | content if present, otherwise project root | An explicitly configured content directory must exist. |
| paths.assets | assets | Optional directory, copied to output/assets. |
| paths.templates | templates | Selected Mustache layouts and referenced partials are loaded from this directory. |
| paths.data | data | Optional JSON/TOML data directory; see [structured data](data.md). |
| paths.output | dist | Owned output directory, replaced after successful planning. |
| build.strict | true | Unknown generator properties fail. With false, they produce warnings. |
| build.drafts | false | Include draft pages when true; CLI --drafts also enables inclusion. |
| build.clean_urls | true | Set false for .html routes on non-index pages. |
| markdown.highlight | false | Highlight Slug code blocks; unknown languages stay escaped. See [code inspection](highlighting.md). |
| markdown.heading_ids | true | Generate heading IDs/TOCs and validate page fragments; false disables all three. |
| features.search | false | Generate search.json, the browser client, and default search form. |
| features.sitemap | false | Generate sitemap.xml; requires site.url. |
| features.powered_by | true | End each page with a "Slug powered" badge linking to sluglang.org. |
| defaults.template | default | Validated short name inherited by sections/pages; loads name.mustache, with a built-in fallback for missing default. |

All known fields are type-checked even in non-strict mode. Arbitrary site
metadata, including nested tables, is preserved in config.site and passed
to the renderer. site.base_path is generator-owned and cannot be supplied.
It is derived from the optional path in site.url and has no trailing slash.
Blank titles/languages are rejected.
The URL implementation accepts a limited ASCII host/path syntax and supports
root/subpath deployment; broad URL/Unicode filename handling remains deferred.

With clean_urls=false, about.md produces about.html at /about.html.
index.md still produces index.html at /, and guide/index.md still produces
guide/index.html at /guide/. Routes never derive from titles.

## Paths and publication

--project resolves against the process working directory. All other paths,
including --config and --output, are relative to that project root even
when the selected TOML file is in a nested directory. Absolute configured
paths and parent traversal are rejected for these paths. Paths use POSIX semantics.

`[theme] path` explicitly selects a local input and may refer to a sibling theme:

```toml
[theme]
path = "../themes/slug-docs"
```

It resolves relative to the project root, including with nested --config files.
The theme is read directly; project templates/assets/data take precedence and
no copied theme is required. Explicit theme.path and content.mounts paths allow parent components. Symlink
components are rejected even before a following `..` is collapsed. With a
relative --project, parent resolution must remain within the working-directory
boundary; use an absolute --project to reference ancestors above it. Absolute
theme paths also require an absolute --project so overlap checks use comparable
paths. No filesystem cwd/realpath API is assumed. See [themes](themes.md).

`[theme] url` takes a published theme instead, with the SHA-256 of its
`.ssg-theme` bundle, which is required:

```toml
[theme]
url = "https://github.com/sluglang/ssg/releases/download/v0.3.0/slug-docs-0.3.0.ssg-theme"
sha256 = "…"
```

It cannot be combined with `path`, and the address must be `https://`. The
first build fetches the bundle with `curl`, checks its hash, and keeps it, with
the theme unpacked, under `.ssg/themes/<sha256>/` in the project; later builds
read that copy and need no network. See [themes](themes.md#themes-from-an-address).

Additional content directories can merge into a logical section:

```toml
[content]
mounts = [{ path = "../docs", prefix = "docs", include = ["configuration.md", "templates.md"] }]
```

The usual content root still supplies the homepage and local landing pages.
Directories merge, while duplicate files are errors. Include/exclude selectors
are exact file/directory paths; see [content mounts](mounts.md) for selection,
link resolution, collision handling, and watch behavior. Mounts are explicit
read-only inputs and cannot overlap publication/staging/backup locations.

`[content].readme_index` defaults to false. Enable it to route directory
`README.md` files as landing pages. `[content]` and individual mounts accept
`source_root` and `source_url` for [repository link fallback](mounts.md#link-to-unpublished-repository-files).
`[build].collapse_navigation` defaults to false. Enable it to expand only the
current branch of the generated navigation, with other sections still reachable.

Output, staging, and backup locations must not overlap content, assets,
templates, data, the selected theme, or the selected configuration file. In project-root
content mode, output and its staging/backup directories are explicitly
excluded from discovery; the same applies to configured asset/template/data
directories. Existing reserved root directories remain excluded.

The existing symlink rejection and ownership rules apply to custom paths.
An existing output directory must carry the exact SSG ownership marker.
Successful publication replaces all files in an owned output directory.
Changing paths.output leaves the former output in place; it does not transfer
ownership or delete the previous directory. Do not choose a previous output
directory as content.

check loads, validates, and renders without creating output parents or
publishing files. build creates missing output parents only during publication.
Unknown-property warnings appear in CLI output and remain available to
library callers through config.warnings.

## Overrides and public API

```slug check
val site = import("ssg.site")
val config = site.load("examples/configured", {
    config: "site.toml",
    output: "dist",
    strict: true,
})
val outputPlan = site.plan(site.discover(config))
site.write(outputPlan)
// Or: site.build("examples/configured", {output: "dist"})
```

CLI --strict and --no-strict override build.strict. --output overrides
paths.output; --config selects a file instead of site.toml. Known invalid
field types are errors even if an override would replace the value.
CLI --drafts enables build.drafts. Library callers may override drafts with
true or false; an invalid build.drafts type remains an error even when overridden.
Slug checks the exported `ssg.config.SiteConfig` and `ssg.site.Plan`
records across module imports. The `site` field retains custom metadata for
templates. Slug callers can narrow that metadata to their own record shape with
`match` or `as`. The SourceDocument, Page, and SiteModel contracts are
described in [content](content.md).
Section, route, and registry contracts are described in [sections](sections.md)
and [routes](routes.md).

## Diagnostics and unavailable features

Configuration validation throws an Error of type ssg.config with code
SSG-CONFIG-001 and data.source/data.property. TOML/read failures use
SSG-CONFIG-002, preserve the underlying error as cause, and retain parser
line/column in data.location when present. General path/symlink and output
ownership failures can still use ssg.validation.

TOML frontmatter, page metadata, draft/hidden semantics, section.toml,
template inheritance, route overrides, and alias reservations are supported.
See [content](content.md), [sections](sections.md), and [routes](routes.md).

Selected custom templates and contained partials are supported; see
[templates](templates.md). Missing layouts/partials, syntax errors, cycles,
and dependency/resource limits fail before publication. Hierarchical menus,
breadcrumbs, and section-scoped sequence links are described in
[navigation](navigation.md).

Named [menus](menus.md) use arrays of inline tables under [menus], with each
entry declaring label and exactly one of page/url. JSON/TOML [data](data.md)
is loaded before rendering; malformed values and namespace collisions fail
before publication.

Heading anchors, nested TOCs, and page-fragment checks are enabled by default;
[markdown].heading_ids=false disables all three. See [headings](headings.md).

Opt-in Slug highlighting and page text/code inspection are supported; see
[highlighting](highlighting.md).

[Search and sitemap generation](search-sitemaps.md) are supported as opt-in
features. Sitemap requires site.url. Raw Markdown HTML still fails when requested;
allow_html may explicitly be false. Alias redirects remain deferred.

The installed TOML parser supports strings, decimal integers, booleans,
arrays, inline tables, dotted keys, and table headers. Arrays of tables,
floats, dates/times, multiline strings, and nondecimal integers remain
unsupported. See [the library audit](https://github.com/sluglang/ssg/blob/master/docs/library-capabilities.md).
