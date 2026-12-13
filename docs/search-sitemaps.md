# Search and sitemaps

Both features are optional and disabled by default:

```toml
[site]
url = "https://example.com/docs/"

[features]
search = true
sitemap = true
```

Search can run without site.url using root-relative URLs. Sitemap generation
requires site.url; missing configuration fails with SSG-CONFIG-001 at
features.sitemap. The existing [deployment URL policy](deployment.md) applies.
No backend, remote service, network lookup, timestamps, or code execution is
part of generation.

## Index inclusion and ordering

Both indexes include published, visible, non-draft pages only. Drafts remain
excluded even when --drafts/build.drafts includes their HTML for preview. Hidden
pages are published and can be linked explicitly, but are omitted from these
automatic discovery indexes. This is not access control. Aliases, assets,
section-only labels, and generated resources do not become index entries.

Sitemap entries sort by deployed page URL using locale-independent comparison.
Search entries follow the navigation's reading order, with pages outside it
ordered by URL. Routes,
canonical URLs, and .html mode follow the existing page model. Under /docs,
search entry URLs start /docs/ and sitemap locations contain the canonical
mount exactly once. Each feature can be enabled independently.

## Secondary sections

A section of records, such as design decisions or release notes, can outnumber
the pages a reader is usually after. Rank its results apart in `section.toml`:

```toml
search = "secondary"
search_last = "-superseded"
```

`search` is `primary` (the default) or `secondary`. The client lists primary
results first and collects secondary ones in a closed disclosure that says how
many there are; it starts open when nothing else matches. `search_last` names a
file name suffix, before `.md`: matching pages rank after the others in their
group. Both settings apply to child sections unless those set their own.
Secondary pages stay in navigation, the sitemap, and the index.

## Static search index

Enabling search publishes search.json and assets/ssg-search.js. The JSON is a
standalone versioned document, never inserted into an inline script:

```json
{"version":1,"pages":[{"title":"Guide","url":"/docs/guide/","description":"Learn Slug","headings":["Guide","Examples"],"text":"Guide\nExamples\n..."}]}
```

Text comes from public Markdown tree extraction, not rendered HTML. It includes
literal code and raw-HTML text according to the toText contract. Heading labels
are decoded plain text in document order, including when heading IDs are disabled.
Titles and descriptions retain their original string values. A description is
the page's own front matter value, or empty; the site description is not
repeated in every entry. Each entry also has `section`, its section's title
(empty at the root), and the booleans `secondary` and `last` described below. No token-color HTML,
source filesystem paths, or build times are added. JSON object keys use the
installed serializer's canonical ordering.

The built-in layout displays a search form when enabled. Custom layouts may use:

```mustache
{{#search_enabled}}{{{search_html}}}{{/search_enabled}}
```

search_html is generator-produced escaped form markup plus a deferred external
script reference. Context also exposes search_enabled, search_url, and
search_script_url for custom presentations. The form uses data-ssg-search and
a data-index URL, a labelled search input, a submit button, an aria-live status,
and a results list. The documentation example includes it in the shared header.

The client exposes `data-search-open="true"` on the form while its panel should
be shown. Dropdown layouts should use this state rather than only `:focus-within`:
pointer activation can move focus out of the input before the link's native click
finishes. Outside pointer/focus interaction and Escape dismiss the panel. Result
links retain normal browser navigation, including modified clicks.

`/` focuses the search input from anywhere except another field. Down and Up
move focus through the results, Up from the first returning to the input, and
Enter follows the focused link. Enter in the input follows the first result for
the text shown. Escape closes the panel and leaves search, keeping the query for
next time.

The browser client fetches the same-origin index lazily on the first nonempty
query and shares successful loads during the page session. Failed loads can be
retried. It handles loading, no matches, unavailable/invalid indexes, debounced
input, and stale query responses. Serve generated output over HTTP(S); file://
is not a supported search transport. The browser needs JavaScript and fetch;
normal generated links work without JavaScript.

Matching is case-insensitive substring matching with all query terms required.
Title, headings, description, and body contribute weights 8/4/2/1, doubled when
the term is a whole word or its plural in `s` or `es`; an exact-title match adds
32. Ties keep index order. Queries are capped at 200 JavaScript string units and
eight whitespace-separated terms. Display at most 20 primary and 20 secondary
results, each with its title, section label, and a 180-code-point excerpt around
the first whole-word match in the body, or else the first match, or else the
description. There is no other
stemming, fuzzy search, Unicode normalization, or backend ranking. Result text
uses textContent and created DOM nodes, never innerHTML; result URLs must be
local root paths.

## Sitemap

Enabling sitemap publishes sitemap.xml with a UTF-8 XML declaration, the standard
sitemap namespace, and one escaped loc per included page's canonical_url.
No lastmod, changefreq, priority, generated timestamp, alias, draft, or hidden
entry is invented. No robots.txt is generated in this increment.

The sitemap is generated from the validated site model and remains an ordinary
static resource. It does not submit anything to a search engine or deploy a site.

## Validation, limits, and rebuilding

Enabled resources reserve /search.json, /assets/ssg-search.js, and /sitemap.xml
in the complete output registry. Page/alias/global/local-asset exact, prefix,
and ASCII case-only collisions fail with SSG-ROUTE-002. Reservations exist
before rendering, and generated URLs can be used in Markdown and named menus.
Disabled features reserve nothing and emit no files or default form.

Limits are 10,000 eligible pages per index, 4 MiB of aggregate search source
strings, and 5 MiB of serialized search JSON/sitemap XML. Search serialization
checks output after serializing the bounded source strings; these are not
whole-build memory bounds. Exceeded limits and incomplete programmatic input
use ssg.index / SSG-INDEX-001 with a source. Existing page/Markdown limits still
apply. The browser checks schema/version/count and a 5 MiB response limit, with
a ten-second fetch timeout. Its body-size check is after reading the response;
the same-origin generated file already has the build-time bound.

check computes/validates indexes without writing. Every build regenerates from
current included pages. Renames/removals update indexes; disabling features
removes stale generated files through normal owned-output replacement. Any
failure preserves the previous site. Repeated builds have identical bytes.

## Library and verification

indexes.reservations(search, sitemap) returns typed registry entries.
registry.build accepts an optional final generated-entry list. indexes.search
accepts pages, the inspection map, a diagnostic source, and an optional map
from indexes.places giving reading order and section ranking; indexes.sitemap
accepts pages and a source. Both return strings. SiteConfig now has search and
sitemap booleans; standard site.load validates them. Custom configuration record
builders must provide them. Inspection also exposes headings:list<str>, so custom
Inspection values must include that field. Normal site.plan handles all stages.

The client script is embedded from the application's assets/search.js using the
installed asset API. Node is used only for development tests, not site generation:

```sh
"$SLUG_HOME/bin/slug" tests/all.slug
node --test tests/search-client.test.js
```

The documentation example enables both features for root and /docs deployments.
These configurations exercise actual extracted content, local resources,
canonical URLs, and shared custom layouts.
