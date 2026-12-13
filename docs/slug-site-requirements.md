# SSG changes for the Slug language website

Proposed additions to SSG 0.1.0, found by building the Slug documentation with
SSG. All seven are implemented; the text below records why.

## Trial

The published trees were `docs/language`, `docs/reference`, `docs/generated`
and `docs/decisions` from slug-rs, mounted under `docs/`, with the `slug-docs`
theme, search, sitemap and highlighting on. It ran on the Slug 0.8.0 release
with a scratch copy of the SSG working tree.

The unmodified SSG stops on the first large page. With the size limits raised,
links leaving the published trees rewritten in a copy of the docs, and one
broken anchor removed, it built 282 pages (24 MB of output).

## Required: the build fails without these

### 1. Larger Markdown pages

`language-specification.md` is 96 KB. Two separate 64 KiB limits reject it:

- `ssg.io.read` defaults to 65536 bytes.
- `slug.text.markdown` defaults `maxBytes` to 65536. `parse`, `transform`,
  `render` and `toText` each apply it, so every call needs the option, not only
  `parse`. The calls are in `site.slug`, `render.slug`, `links.slug`,
  `headings.slug`, `highlight.slug` and `inspection.slug`.

The trial used 1 MiB and `maxNodes: 262144` in all of them. One shared options
value would stop a later call from missing it. The highlighter's 64 KiB
per-snippet and 1 MiB per-page output limits did not trigger.

Accept when: a 100 KB page with a Slug code block, headings and links builds,
and exceeding any Markdown limit (bytes, nodes, depth, output) fails with a
diagnostic naming the page. In the trial the `markdown.limit` error named no
file.

### 2. Links to files that are not published

Docs that live in a repository link to things the site does not carry: planning
notes, engineering guides, source files. The four trees have 42 such links, none of them
images.
SSG fails on each, so today the only fix is to replace them with absolute URLs
in the source, which breaks reading the docs in a checkout.

Proposal: a mount (and the content root) may declare where its source is
browsable.

```toml
[content]
mounts = [
    { path = "../docs/language", prefix = "docs/language",
      source_root = "..", source_url = "https://github.com/sluglang/slug-rs/blob/v0.8.0/" },
]
```

When a relative link has no published target, resolve it against the linking
file's physical location. If the target exists under `source_root`, rewrite the
link to `source_url` plus its path, keeping any fragment. Otherwise fail as
today, so typos are still caught.

The other rules:

- SSG only checks that the target exists, with the usual symlink checks. It
  never reads or publishes it, so the promise in `mounts.md` that an excluded
  file cannot enter the output still holds.
- A file that `exclude` removed from a mount is treated like any other
  unpublished file: it is linked at `source_url`.
- Images are not rewritten. A `blob/` URL is an HTML page, so an image with no
  published target still fails.
- The ref in `source_url` changes with every release, so a build must be able to
  set it without editing `site.toml`, for example with
  `--source-url`. The slug-rs release workflow will pass the tag.

Accept when: a link to an existing unpublished file is rewritten, a link to a
missing file fails, and a path outside `source_root` fails.

## Recommended: the site builds but reads poorly

### 3. Collapse navigation outside the current section

`navigation_html` renders the whole tree, and the theme includes it twice
(desktop and mobile). With about 240 decision records, the sidebar is one long
list in front of the language docs, and a short page such as the errors guide is
82 KB of HTML.

Proposal: expand only the sections containing the current page; render the
others as a link or a closed `<details>`.

### 4. `README.md` as a section landing page

Repositories index a directory with `README.md`. SSG publishes it as
`/docs/language/README/` and leaves the section without a landing page.

Proposal: an option, per mount or site-wide, to treat `README.md` as
`index.md`, including for links that point at it. Having both is an error.

### 5. Plain-text titles from headings

A title taken from the first heading keeps its Markdown syntax: the sidebar
shows ``A `nil`-started var takes its first assignment's type`` with literal
backticks. Use the heading's plain text.

## Nice to have

6. **Report every content error in one run.** The trial found one failure per
   run. Also print `SSG-*` diagnostics without the runtime's
   `uncaught throw: struct {...}` wrapper and internal stack.
7. **Section sort order.** A `sort` key in `section.toml` (title or source path,
   ascending or descending) would list dated records newest first.

## Handled in slug-rs, no SSG change

- `configuration.md` links to `clutches.md#repository-index-and-resolution`,
  which does not exist (broken on GitHub too).
- Eight decision records use `---` front matter. SSG reads it as Markdown: a
  rule, then a heading made of the `title:` and `date:` lines, which reaches the
  table of contents and search index. Replace each block with a `#` heading.
- Section names such as `docs` and `decisions`: a local `section.toml` merged
  with the mount sets them.
- The homepage, menus, branding and a copy of the `slug-docs` theme live in
  slug-rs.

## Headroom to watch

The search index is 1.07 MB against a 5 MiB limit, and the browser downloads all
of it on first search. Excluding a section from search would be the cheap
control if it grows.
