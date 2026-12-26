# MCP search server

`mcp` lets an AI assistant search and read the pages of a site over the Model
Context Protocol. It builds the site in memory as `check` does but does not
render page HTML, indexes the pages, and answers JSON-RPC requests on standard
input and output. A problem found only while rendering a page, such as a
highlighted document over its size limit, is reported by `check` and `build` and
not by `mcp`.

```sh
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" mcp --project website
```

An MCP client starts this command itself. For Claude Code:

```sh
claude mcp add site-docs -- "$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" mcp --project /path/to/site
```

`--project`, `--config`, `--output`, `--drafts`, and the strict-mode options work
as they do for `check`. `--port` and `--watch` are not accepted.

## What it serves

Edits are picked up without a restart. Before answering a tool call the server
reads the build's inputs, and rebuilds if any of them changed, so the call
after an edit takes as long as a build. This needs no filesystem watcher, and
works when a mounted directory is replaced as a whole. While the site does not
build, the tools answer from the last pages that did, and say why it fails.

It never writes the output directory, and it does not need one. The pages are
those the search index lists: draft and hidden pages and aliases are left out,
even with `--drafts`. Text comes from the same extraction as `page.text`, so
code blocks are searchable and readable.

Three tools, all read-only:

- `search_docs` takes `query`, an optional `section` (a section title or a URL
  prefix), and an optional `limit` (default 8, at most 25). It returns numbered
  results with the page title and section, the best-matching heading, the URL,
  and an excerpt around the closest cluster of matches.
- `read_page` takes `path` (a URL path such as `/guide/start/`, or a source
  path), an optional `heading`, and an optional `max_chars` (default 20000, at
  most 100000). It returns the page's headings and text. With `heading` it
  returns only that section and its subsections. The title is matched exactly,
  or else ignoring ASCII case; a title used twice returns both sections, and a
  heading inside a quote or list returns the section around it.
- `list_pages` takes an optional `section` and lists up to 500 pages in reading
  order.

## How search ranks

Search is written in Slug (`src/ssg/searchengine.slug`) and is separate from the
browser search script.

- Text is lower-cased and split into words of ASCII letters and digits, with
  non-ASCII words kept whole. Dashes, quotes, ellipses, and arrows separate
  words. `read_file` is the words `read` and `file`.
- Plurals and common endings are stripped from documents and queries alike, so
  `files` finds `file`. Non-ASCII letters are not case-folded.
- A page must contain every word. When no page does, the results are pages with
  some of the words, and the reply says so.
- The last word also matches longer words that start with it, so `navig` finds
  `navigation`, at half weight.
- A quoted phrase, as in `"search index"`, must appear in order in the title,
  the headings or description, or the text.
- Pages score by BM25 over three fields, weighted title 5, headings and
  description 2.5, text 1. Sections that the site marks `search = "secondary"`
  rank after equal matches elsewhere.

Queries are limited to 500 characters, 12 words, and 4 phrases. The index is
limited to 10000 pages and 4 MiB of text, as the browser index is.

## Protocol

The transport is newline-delimited JSON-RPC 2.0 on standard input and output,
and nothing else is written to standard output. Supported methods are
`initialize` (versions 2025-06-18, 2025-03-26, and 2024-11-05, answering the
client's version when supported and 2025-06-18 otherwise), `ping`,
`tools/list`, and `tools/call`. Notifications get no reply. A request line may
not exceed 1 MiB. Failures of a tool, such as an unknown page, are results with
`isError` set; unknown methods and tools are JSON-RPC errors.

Slug has no standard-error stream, so a site that fails to build does not print
its diagnostics. The server starts anyway, and every tool call returns the build
errors with `isError` set, until the site is fixed.

## Verification

`tests/searchengine.slug` and `tests/mcp.slug` cover ranking, phrases,
prefixes, excerpts, limits, and the protocol. `python3 tests/check-mcp.py`
starts the real process and checks, over pipes, that replies arrive while input
stays open, that standard output carries only protocol lines, that draft and
hidden pages are not exposed, that a broken site is reported through tool
results, and that no output directory is created.
