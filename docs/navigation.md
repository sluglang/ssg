# Hierarchical navigation

Navigation follows content directories, independently of explicit public route
overrides. Root pages and child sections are siblings. A nonroot index.md is
represented once by its section node rather than duplicated among its children.
The root index remains a normal Home-style page entry. With
`[content].readme_index = true`, an authored `README.md` can be the landing page.

A section with a visible landing page links to that page's resolved URL. A
section without one is a label with has_page=false and an empty URL. It can
still have visible child pages or sections. Empty sections and sections with
only hidden/excluded-draft pages are omitted from navigation, while remaining
in the site model. Hidden landing pages never supply navigation links or labels.

Explicit section titles control branch labels; otherwise a visible landing
page's title is used, falling back to the directory name. Section order takes
precedence over landing-page order. Siblings with numeric order precede those
without one, then sort numerically, by title, and by source/path as a stable,
locale-independent tie-breaker. A section may change its sibling order with
[`sort` or `first` in section.toml](sections.md). Only template defaults are inherited; these
navigation identity rules do not change page metadata.

## Contextual flags and HTML

Each node exposes kind (page or section), path, source, title, description,
route, url, canonical_url, order, children, and these flags:

- has_page: a visible page provides a real link.
- has_children: the child node list is nonempty.
- active: the node's page is the current page.
- ancestor: a non-active section contains the current page in the source tree.

The current page need not appear in navigation: a hidden page still renders
normally, and its containing branches can be marked as ancestors. Explicit URL
overrides do not move a page into a different navigation branch.

navigation_html renders this tree as nested ul.nav-tree/li.nav-item elements,
with active/ancestor classes and aria-current on active links. Metadata labels
and URLs are escaped through Mustache; unlinked sections use spans. The built-in
layout uses this menu, breadcrumbs, and sequence links. Custom layouts can
insert navigation_html or render navigation nodes directly. Empty URL strings
are truthy in Mustache, so link markup must use has_page.

Set `[build].collapse_navigation = true` to expand the current page's section
and its ancestor sections in `navigation_html`. Other sections appear as landing
page links or as closed disclosure elements when they have no landing page.
Templates that render the structured `navigation` tree still receive all nodes.

## Breadcrumbs and page sequence

Breadcrumbs contain the root, source-directory sections, and the current page.
Sections without visible index pages remain unlinked labels. A landing page
occupies its section crumb without an extra duplicate current-page crumb.
The current hidden landing page can identify itself as an active label without
becoming a navigation link.

previous and next follow ordered visible direct pages within the current source
section, including a visible landing page. They do not cross into child/sibling
sections. Hidden pages have neither predecessor nor successor. Drafts join the
tree and sequences only when explicitly included and not hidden.

section.pages provides the same direct sequence with per-page active flags;
section.children provides contextual navigation children. Other section fields
include path, parent, title, description, order, metadata, and a visible landing
page's source/route/url/canonical_url/has_page values.

Navigation and page summaries omit Markdown and rendered HTML. They contain no
recursive references to the complete site. This keeps contexts finite and avoids
copying rendered page bodies into every relationship.

## Library stages

navigation.build(pages, sectionList) constructs a Tree once per output plan.
navigation.context(tree, currentPage) marks the tree and computes the section,
breadcrumbs, previous, and next. The public Summary, Node, SectionInfo,
SectionContext, Breadcrumb, Context, and Tree types describe these values.
Node is a recursive structural record with list<Node> children.

navigation.visible retains the existing flat ordered visible-page helper.
render.context combines navigation context with site metadata and safe Markdown
HTML. Built-in markup/styles live in ssg.resources.

Navigation is limited to 32 section levels; deeper inputs report SSG-NAV-001
before publication. Explicit [menus](menus.md) are independently declared and
ordered; they can link hidden pages. [Structured data](data.md) is also available
in every template context.
