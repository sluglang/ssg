# Content and page metadata

Each discovered .md file represents a page. Pages may start with TOML
frontmatter delimited by exact +++ lines:

```markdown
+++
title = "Getting started"
description = "Write your first Slug program."
template = "default"
order = 10
draft = false
hidden = false
tags = ["tutorial", "beginner"]

[author]
name = "Slug contributors"
+++

# Getting started

The page body is ordinary Markdown.
```

The opening delimiter must be the first line, after an optional UTF-8 BOM.
LF and CRLF line endings are supported. Delimiters cannot be indented or
have trailing spaces. A delimiter later in ordinary Markdown does not start
frontmatter. Empty frontmatter and an empty Markdown body are allowed.
Markdown files can be up to 1 MiB, including frontmatter. SSG limits each
Markdown tree to 262,144 nodes and 32 levels of nesting, and rendered Markdown
to 1 MiB. Limit errors name the source file.

`check`, `build`, and `serve` report independent page and section diagnostics
together. Each line shows the SSG code and available source location. A file
that fails to parse cannot be checked for downstream links or rendering, and
site-wide errors can stop stages that depend on a valid configuration or route
registry. A failed build leaves any previously published output available.

The first closing delimiter ends the header. The header is parsed with the
installed TOML parser; it has the same documented subset restrictions as
[site configuration](configuration.md). Unclosed headers, malformed TOML,
duplicate TOML keys, and invalid known metadata produce errors. TOML parse
errors report the source document's line/column and preserve the cause.

## Supported metadata

| Field | Type and default | Current behavior |
|---|---|---|
| title | String; first simple H1 outside fenced code, then filename | Overrides the page title and navigation label without changing its route. Blank explicit titles fail. |
| description | String; site.description when absent | Rendered as the page's escaped description meta tag. An explicitly empty string stays empty. |
| template | String; inherited from site/section defaults | Selects a Mustache layout; missing default uses the built-in presentation. |
| order | Integer; unset | Explicit orders sort before unset orders, numerically; ties use title then content-relative source path. |
| draft | Boolean; false | Excluded from normal output; may be included explicitly. |
| hidden | Boolean; false | Generated normally but excluded from automatic navigation and search/sitemap discovery indexes. |
| tags | List of strings; empty | Preserved on the page model and template context. |
| aliases | List of strings; empty | Reserve normalized routes and outputs; no redirect pages are generated yet. |
| url | String; absent | Overrides the inferred route; see [route rules](routes.md). |

Known fields are validated even with build.strict=false. Unrecognized fields
are preserved in page.metadata, including nested tables such as author above.
Recognized fields appear directly on the page model rather than being copied
into page.metadata.

Frontmatter cannot provide source, origin, markdown, bodyLine, html, route,
output, canonical_url, has_canonical_url, text, code_blocks, metadata, section, or templateSource. Those names belong to the generator;
attempts to use them fail instead of overriding generated values.

Navigation follows source sections, with explicit section metadata or visible
landing pages supplying branch labels/order. Titles compare lexicographically
without locale rules, with source paths as the final tie-breaker. Hidden pages
do not appear even in their own navigation. See [navigation](navigation.md) for
hierarchy, breadcrumbs, and section-scoped previous/next behavior, and
[sections](sections.md) for template inheritance.

## Drafts and hidden pages

```sh
"$SLUG_HOME/bin/slug" . check --project examples/configured --drafts
"$SLUG_HOME/bin/slug" . build --project examples/configured --drafts
```

build.drafts=true in site.toml also includes drafts. CLI --drafts takes
precedence over that setting. Library callers can pass {drafts: true} or
{drafts: false} to site.load/site.build. Duplicate --drafts flags fail.

Included drafts participate in navigation unless also hidden. Normal builds
exclude drafts from output and navigation; an excluded draft does not reserve
an output route. Rebuilding without drafts removes their previously generated
files through the normal owned-output replacement.

Every discovered Markdown header is parsed and its metadata validated, even
for excluded drafts. Excluded draft bodies are not rendered. Including a draft
can therefore expose a rendering-limit failure or a route collision that was
irrelevant to production output. A failed build preserves the previous site.

A site containing only drafts is valid and normally produces zero pages
(just built-in styling, global assets, and the ownership marker). An input
directory with no Markdown documents remains an error.

Draft and hidden settings provide no access control. Draft output remains
public if deployed after an explicit draft build; hidden pages are directly
accessible at their routes.

## Library model

ssg.frontmatter.parse(source, text, origin = "") returns a typed
SourceDocument with a content-relative source, diagnostic origin, Markdown
body, original first-body-line number, and raw frontmatter map. The BOM is
removed; body text and line endings are preserved.

ssg.content.resolve(document, config, inherited = nil) returns a typed Page
with resolved metadata and routing fields. site.discover supplies the resolved
section defaults and exposes model.sections/model.warnings. It returns a typed SiteModel whose
pages have already been filtered according to draft settings. Its pages
remain in discovery order. model.files contains the discovered content-relative
file inventory used for [local asset](assets.md) eligibility. With
[content mounts](mounts.md), these are logical names in the merged namespace.
model.origins maps every logical file name to its physical source filename;
page.origin continues to identify the file used for diagnostics. Custom code that
constructs a SiteModel must supply files and origins; use site.discover for the
standard validated model. navigation.build produces the hierarchical tree;
navigation.visible retains the flat visible-page helper. render.context combines
related navigation with site/page data for [custom templates](templates.md).

page.route is the logical route; page.url adds the deployment base path.
page.output remains the relative filesystem destination. page.canonical_url
joins the configured site.url and logical route, or is empty when site.url is
unset. The built-in layout emits it conditionally using page.has_canonical_url.
See [deployment](deployment.md) for subpath behavior and the ASCII source-name
policy, including explicit route overrides.

site.plan exposes a complete typed registry before rendering and rejects all
page/alias/asset output conflicts. See [routes and aliases](routes.md) for
normalization, public registry lookups, source-aware diagnostics, and the
reserved-alias behavior.

Planned template pages also expose derived text and code_blocks, described in
[code inspection](highlighting.md). These names are protected frontmatter fields.

Hidden and draft pages are omitted from generated search/sitemap discovery
indexes, even when draft HTML is enabled; explicit links remain usable. See
[search and sitemaps](search-sitemaps.md) for inclusion rules.
