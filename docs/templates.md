# Custom templates and partials

The resolved page template selects templates/<name>.mustache beneath the
configured templates directory. Names contain ASCII letters, digits, hyphens,
and underscores; do not include a path or extension. Inheritance and selection
precedence are documented in [sections](sections.md).

A missing default.mustache uses the built-in presentation. If a custom default
file exists, it is loaded and validated; errors never fall back silently.
Other selected names must exist. Empty template files are valid and produce
empty output. Only selected layouts and their dependencies are loaded, so an
unused malformed layout does not fail a build.

```mustache
<!DOCTYPE html>
<html lang="{{site.language}}">
<head><title>{{page.title}} | {{site.title}}</title></head>
<body>
    {{> shared/header}}
    <nav aria-label="Pages">{{{navigation_html}}}</nav>
    <main>{{{page.html}}}</main>
    {{> footer}}
</body>
</html>
```

Partials resolve under templates/partials/<name>.mustache. Nested names such
as shared/header are allowed, with the same short-name rules for each path
segment. Empty segments, traversal, absolute paths, and extensions are rejected.
Every accessed ancestor and file is checked for symlinks. Layouts and partials
must be regular files. Missing partials produce errors rather than disappearing.

The installed Mustache engine handles variables, sections, inverted sections,
comments, delimiter changes, partials, and parent/block inheritance. Parent
tags use the same partial directory: {{<base}} loads partials/base.mustache.
No template code is executed. Ordinary variables are HTML escaped; triple
braces explicitly insert unescaped HTML. Use those for the rendered page and
the generator's navigation_html, not untrusted metadata.

## Dependency validation and limits

After registry validation and before page rendering, SSG parses each selected
layout and validates its complete dependency graph using the installed parser's
node representation. References inside inactive sections and unused parent
block arguments are checked too. Source-aware syntax errors retain the original
Mustache error and parser line when available.

Cycles are rejected, including conditional or data-terminating self-recursion.
Use navigation_html for complete hierarchical menus instead of a recursive
navigation partial. A structured navigation tree is also available for custom
finite-depth markup.

Current limits are 64 KiB per source file, 128 loaded layout/partial files,
1 MiB of total loaded template text, 32 levels of parsed-node nesting/dependency
depth, 8192 parsed nodes per source, and 1024 dependency visits per selected
layout. A source shared by multiple references is loaded once, while repeated
dependency expansions count toward the visit budget. Navigation itself is
limited to 32 section levels.

The Mustache library parses syntax before SSG inspects parsed-node nesting.
These limits constrain normal template preparation; templates remain trusted
author inputs, and final rendered output/aggregate site memory is not bounded.

## Template data contract

| Object | Current contents |
|---|---|
| site | Validated metadata and custom site fields, including base_path. |
| page | title, description, source, route, url, canonical_url, has_canonical_url, template, order, draft, hidden, tags, metadata, rendered html, decoded text, and code_blocks. |
| section | Current section identity/metadata, landing-page URL and has_page flag, ordered direct pages, and contextual child navigation nodes. |
| navigation | Hierarchical, lightweight nodes with children and active/ancestor/has_children/has_page flags. |
| navigation_html | Complete escaped nested-list menu, ready for explicit unescaped insertion. |
| breadcrumbs | Root-to-current entries with active and has_page flags. |
| previous / next | Visible page summaries from the current source section, or nil. |
| menus | Named ordered entry lists with per-page active flags; see [menus](menus.md). |
| has_main_menu / has_footer_menu | Booleans for conditional built-in/example menu regions. |
| powered_by_html | The "Slug powered" badge, or empty when features.powered_by is false; insert with triple braces. |
| search_enabled / search_url / search_script_url / search_html | Search flag, deployed resource URLs, and escaped form/script markup; see [search](search-sitemaps.md). |
| data | Nested JSON/TOML values keyed by relative filename; see [data](data.md). |
| toc | Ordered nested heading entries: title, level, id, url, children. |
| has_toc / toc_html | Nonempty TOC flag and escaped nested-list markup; see [headings](headings.md). |

See [navigation](navigation.md) for ordering, landing-page, draft, and hidden
rules. In Mustache, an empty string is truthy: use has_page to decide whether
to emit a link, rather than testing url. Search and sitemaps are opt-in [discovery features](search-sitemaps.md).
Code inspection and opt-in
Slug highlighting are described in [highlighting](highlighting.md).

## Library API and diagnostics

templates.prepare(root, selections) accepts layout selections shaped as
{name, source}, and returns a Catalog of parsed layouts and partial source
strings. templates.render(catalog, selected, context) delegates to Mustache.
site.plan prepares one catalog for all included pages. render.context exposes
the public data map for explicit Slug build scripts.

| Code | Meaning |
|---|---|
| SSG-TEMPLATE-001 | Invalid layout or partial name. |
| SSG-TEMPLATE-002 | Missing/non-file selected layout, or unprepared selection. |
| SSG-TEMPLATE-003 | Mustache syntax error with source and underlying cause. |
| SSG-TEMPLATE-004 | Missing/non-file partial or parent. |
| SSG-TEMPLATE-005 | Cycle, nesting, dependency-expansion, or catalog limit. |

Symlink/path and per-file read limits can still report ssg.validation. Failed
preparation leaves previous output intact, and check performs no publication.
The [documentation example](https://github.com/sluglang/ssg/blob/master/examples/documentation/site.toml) demonstrates
separate home/documentation layouts, nested partials, breadcrumbs, and sequence links.


Custom layouts should use {{site.base_path}}/assets/... for static resource
URLs and the existing page/navigation/menu URL fields for links. Literal layout
URLs are not rewritten. Use page.has_canonical_url to conditionally emit an
escaped canonical link; see [deployment](deployment.md).
