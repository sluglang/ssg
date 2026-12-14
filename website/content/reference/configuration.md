+++
title = "Configuration"
description = "The supported TOML fields and resource boundaries."
order = 10
+++

# Configuration

An optional `site.toml` lives in the project root. Explicit CLI/API overrides take precedence over file settings, which take precedence over conventions.

## A starting point

[Download a starter configuration](starter-site.toml), or create a small file:

```toml
[site]
title = "My documentation"
description = "Useful things, written down"

[markdown]
heading_ids = true
highlight = true

[features]
search = true
sitemap = false
```

## Supported fields

| Field | Default | Meaning |
|---|---|---|
| site.title | Project directory name | Site title and template value |
| site.description | Empty | Default page description |
| site.language | en | HTML language |
| site.url | Unset | Optional canonical HTTP(S) mount; derives base_path |
| paths.content | content/ if present | Otherwise discover from the project root |
| paths.assets | assets | Optional global assets |
| paths.templates | templates | Optional Mustache layouts and partials |
| paths.data | data | Optional JSON/TOML values |
| paths.output | dist | Owned generated output |
| build.strict | true | Reject unknown generator properties |
| build.clean_urls | true | Directory routes; false uses .html for non-index pages |
| build.drafts | false | Include draft HTML |
| build.collapse_navigation | false | Expand the current section and its ancestors in the generated sidebar |
| content.readme_index | false | Use `README.md` as a directory landing page |
| content.source_root / content.source_url | Unset | Resolve unpublished relative links to their repository files |
| defaults.template | default | Inherited template selection |
| markdown.heading_ids | true | IDs, TOCs, and page-fragment checks |
| markdown.highlight | false | Slug code colors |
| features.search | false | Static search index/client |
| features.sitemap | false | Canonical sitemap; requires site.url |
| features.powered_by | true | "Slug powered" badge at the foot of each page |

`site.base_path` is derived and cannot be supplied. Additional site metadata is preserved. Known types remain checked in non-strict mode; unknown keys warn when strict mode is false.

## Paths and formats

Configured filesystem paths are project-relative and use POSIX semantics. Output/input overlap, symlinks, unsafe URLs, and output collisions fail. Publishable source/URL paths remain ASCII; Unicode heading fragments are supported separately.

The installed TOML parser does not support arrays-of-tables, floats, dates, or multiline strings. Use arrays of inline tables for menus and record lists.

`source_root` and `source_url` also work on individual mounts. See [content mounts](../docs/mounts.md#link-to-unpublished-repository-files) for the URL override and path rules.

Set `sort` in `section.toml` to `title-asc`, `title-desc`, `source-asc`, or `source-desc` to order navigation and previous/next links within that section, or `first` to list chosen pages ahead of the rest. Set `search = "secondary"` to show a section's [search results](../docs/search-sitemaps.md#secondary-sections) apart from the others. See [section settings](../docs/sections.md) for precedence.

## Current limits

| Input or operation | Limit |
|---|---|
| Markdown file, including frontmatter | 1 MiB |
| Markdown tree and rendered body | 262,144 nodes, 32 levels, 1 MiB HTML |
| Copied asset | 8 MiB per file |
| Data catalog | 128 files, 64 KiB each, 1 MiB aggregate |
| Data namespace / value nesting | 32 components / 64 container levels |
| Named menus | 64 names, 1,024 entries total |
| Discovery index | 10,000 eligible pages |
| Search source strings / serialized JSON | 4 MiB / 5 MiB |
| Sitemap XML | 5 MiB |
| Highlight input / output | 64 KiB / 1 MiB |

Template dependencies and Markdown trees have additional depth/work/output budgets. Final template output and aggregate site memory are not bounded. See [project status](status.md) for remaining limitations.
