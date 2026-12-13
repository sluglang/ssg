# Sections and inheritance

Directories beneath the content root are sections. SSG records their paths,
parents, and optional section.toml metadata. Empty directories and sections
without index.md participate in the model; they do not acquire generated
landing pages. Hierarchical [navigation](navigation.md) includes sections with
visible pages/children and omits empty or hidden/draft-only branches.

A section.toml may also live directly at the content root:

```toml
title = "Language guide"
description = "Learn the language"
order = 20
sort = "source-desc"
first = ["overview.md", "guides"]

[defaults]
template = "default"

[maintainer]
name = "Slug contributors"
```

| Property | Behavior |
|---|---|
| title | Nonblank string; defaults to the directory name, or site title at the root. |
| description | String; defaults to empty. Describes the section, not its pages. |
| order | Optional integer; lower values appear before higher values and entries without an order. |
| sort | `title-asc` (default), `title-desc`, `source-asc`, or `source-desc`. |
| first | Names of pages and child directories in this section to list first, in this order. |
| search | `primary` (default) or `secondary`; see [search](search-sitemaps.md#secondary-sections). |
| search_last | File name suffix whose pages rank last in search. |
| defaults | Table containing inheritable page properties; currently only template. |
| Other top-level metadata | Preserved in section.metadata, including nested tables. |

Known properties are type-checked. Unknown defaults keys fail in strict mode;
in non-strict mode they produce warnings and are ignored. Section warnings
join site configuration warnings in model.warnings and CLI output. Invalid
TOML keeps its source, parser location, and cause.

`sort` orders the section's direct navigation entries, page list, and
previous/next sequence. Explicit `order` values take priority. Title ties use
ascending source path. Source sorting uses logical filenames for pages and
logical directory paths for child sections. Child sections select their own
sort order. `source-desc` puts newer entries first when filenames start with
sortable dates such as `2026-12-13-`.

`first` suits mounted documents, which cannot carry an `order` in front matter
without changing how they read in their repository. Name files with their
extension, as `overview.md`, and child sections by directory. Listed entries
come before the rest, ahead of `order` and `sort`, in navigation and in
previous/next links; the landing page leads the sequence. A name that matches
nothing, or appears twice, fails in strict mode and warns otherwise.

## Template precedence

Template selection runs in this order, with later explicit values replacing
earlier ones:

1. Built-in default template.
2. Site defaults.template.
3. Content-root section defaults.template.
4. Ancestor section defaults, from outermost to innermost.
5. Immediate section defaults.template.
6. Page frontmatter template.

An absent template leaves the inherited value intact. Only template is
inherited. Section title, description, order, custom metadata, and any
page-like top-level fields never become page defaults. No recursive metadata
merge or inherited list merge is performed. Inheritable properties added in
the future should use replacement semantics, including replacement of lists.

Page.templateSource records the file that supplied the selected template;
Page.section is the content-relative directory, with an empty string for the
root. These fields are derived and cannot be supplied in page frontmatter.

Template names use nonempty ASCII letters, digits, hyphens, and underscores.
Paths and filename extensions are not layout names. Selected names load files
from the configured template directory; only a missing default uses built-in
presentation. A missing selected custom layout fails with SSG-TEMPLATE-002 and
the supplying file. Unused or excluded-draft selections are not rendered.
See [templates](templates.md) for partial resolution and dependency limits.

## Discovery and library API

io.scan returns the sorted traversal's files and directories; io.walk keeps
the existing file-list API. Both enforce the existing hidden-path exclusions
and symlink policy. In root-content mode, a parent used only to contain an
excluded output/config/input path is not a source section. Real retained
files or directories under that parent still create sections. This keeps
newly created nested output parents from changing the source model.

sections.discover(config, files, directories) returns typed Section values,
sorted by path, including the root section. A section's source is its
prospective section.toml path; configured indicates whether that file exists
in the discovered inputs. titleExplicit records whether the label was declared,
so navigation can otherwise use the landing page's title.
sections.defaults(sectionList, pageSource, config)
returns the resolved template and its provenance for the page's directory.
site.discover uses both stages and exposes model.sections/model.warnings.

Section metadata validation uses ssg.section / SSG-SECTION-001. TOML/read
errors use SSG-SECTION-002, with source and parser location when available.
Invalid template names use ssg.template / SSG-TEMPLATE-001.
