# Content mounts

Content mounts bring documents from other local directories into one logical
site. The normal content root remains the primary source. Mounted files are
read directly; no copy or symlink is required.

```toml
[content]
mounts = [
    { path = "../docs", prefix = "docs", include = ["configuration.md", "templates.md"] },
]
```

`path` resolves from the project root, including when --config selects a nested
TOML file. `prefix` is a nonempty relative logical directory, without a leading
slash. A mount can use parent components or an absolute path under the same
rules as [shared themes](themes.md). All other input/output paths retain their
existing containment rules. At most 16 mounts are allowed.

## Add mounts from the command line

`--mounts <file>` reads further mounts from a TOML file, so a tool can add
documents to a site without editing its `site.toml`:

```toml
mounts = [
    { path = "../.slug/docs", prefix = "deps" },
]
```

The file takes the same entries as `[content] mounts`, at most 64, and their
paths resolve from the project root, not from the file. The path given to
`--mounts` does too. The site's author may not have written these documents, so:

- a broken link, asset, or heading fragment in them is a warning, and the link
  is left as written;
- their `README.md` files are section indexes, whatever `readme_index` says.

Every other error in them fails the build as usual.

## Merge a local landing page with mounted chapters

```text
website/content/docs/index.md  -> /docs/
docs/configuration.md          -> /docs/configuration/
docs/templates.md              -> /docs/templates/
```

The website's site.toml selects ../docs with prefix docs. Directories merge;
files do not replace one another. If both sources provide docs/index.md or
docs/section.toml, discovery fails with SSG-CONTENT-003 before publication.
Case-only names and file/directory conflicts also fail. Mount order never grants
override precedence. Explicit page routes still use the existing global
[collision checks](routes.md).

## Select what is public

`include` and `exclude` accept normalized relative file or directory names.
Directory selectors include their descendants. Empty or absent include means
all eligible files; exclude always wins. These are exact selectors, not glob
patterns. Hidden entries are never discovered, but a mount's `path` may itself
be in a hidden directory, such as `../.slug/docs`. Referenced local assets and
section.toml files must be selected too. A configured mount explicitly authorizes
reading that directory; symlinks and unsupported file kinds are rejected during
the scan, even when a file would not match the include list. Excluded directories
are pruned before scanning their descendants.

The website uses a public-guide allowlist, keeping implementation plans,
development logs, and capability audit notes out of the site. An excluded file
cannot enter the output through a Markdown link or image reference.

## Links, sections, and presentation

Relative document and asset links resolve in the merged logical namespace.
configuration.md beside a mounted docs/templates.md resolves to
docs/configuration.md, even if the destination belongs to the local content
tree. Use ../index.md to reach the site's primary landing page from docs/.
Links referring to physical checkout paths are not rewritten into unrelated
mounts; use their logical names or an external repository URL.

### Link to unpublished repository files

Configure `source_root` and `source_url` on a mount to let ordinary relative
Markdown links fall back to the repository when they have no published target.
The primary content tree accepts the same fields directly under `[content]`.

```toml
[content]
readme_index = true
mounts = [
    { path = "../docs/language", prefix = "docs/language", source_root = "..", source_url = "https://github.com/sluglang/slug-rs/blob/v0.8.0/" },
]
```

`source_root` resolves from the project directory and must contain the selected
content directory. SSG resolves fallback targets from the linking file's physical
location. It checks that the target is a regular file under the root, then appends
its root-relative path to the HTTP(S) URL, preserving the query and fragment.
Excluded files can be linked this way. They stay out of the generated site.
Missing files, paths outside the root, and symlink targets still fail. Images and
site-root links use the published namespace only. SSG does not fetch the URL.

Use `--source-url <url>` to override the URL for every configured source root.
You can omit `source_url` for roots whose URL is supplied by the CLI. This lets
a release build provide a tag without editing the site configuration.

`[content].readme_index = true` gives `README.md` the directory route and
navigation behavior of `index.md` across the site, including mounted pages.
Keep links and menu entries pointing to `README.md`. A directory with both
landing files fails, including when they come from different sources.

Frontmatter, section metadata/defaults, menus, navigation, TOCs, search, and
sitemaps use the same pipeline for local and mounted pages. Physical filenames
remain available as diagnostic origins. Content-local assets are read from
their real source and published at their logical mounted path. They retain the
existing size, type, and collision limits.

## Watch and publication

Native --watch subscribes to the common workspace ancestor of the project and
its content mounts, with generated output/staging/backup paths excluded.
Input reconciliation considers selected mounted files, so edits to excluded
documents do not trigger publication. Separate external-theme subscriptions
remain available when needed. Watch refuses to subscribe to the entire
filesystem solely to span unrelated mount roots; use a shared workspace below
the filesystem root. Ordinary check/build can still use those roots.

Mounted roots cannot overlap publication, staging, or backup directories.
Non-writing check and failure-preservation guarantees apply to the complete
merged site. No file outside the discovered selected inventory can become a
content-local asset.
