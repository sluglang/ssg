# Local themes and project overrides

Select a theme directory in site.toml:

```toml
[theme]
path = "../themes/slug-docs"
```

The path is relative to the project root. The website points to the shared
themes/slug-docs source in this checkout. Its own templates/, assets/, and data/
contain only additions or overrides; no website/themes copy is needed. A
vendored theme directory remains an option for a self-contained site.

## Themes from an address

A theme can come from a published address instead of a local path:

```toml
[theme]
url = "https://github.com/sluglang/ssg/releases/download/v0.3.0/slug-docs-0.3.0.ssg-theme"
sha256 = "…"
```

`url` is an `https://` address of a `.ssg-theme` bundle, and `sha256` is the
SHA-256 of that file, as `shasum -a 256` gives it. The hash is required, since
a theme supplies the scripts a site's visitors run: a bundle with another hash
is refused, and nothing is kept. `url` cannot be combined with `path`.

The first build, check, or preview that needs the theme fetches it with
`curl` (through the `slug-net-fetch` clutch, so `curl` 7.63 or later must be
installed), checks the hash, and unpacks it as `theme unpack` does. Both the
bundle and the unpacked theme stay under `.ssg/themes/<sha256>/` in the
project, which is hidden from content discovery, and later builds read that
copy with no network. Delete the directory to fetch again. Put `.ssg/` in
`.gitignore`. A fetch has a 2 minute limit and takes at most a 33 MiB bundle.

Everything else is as for a local theme: project templates, assets, and data
override it, and the theme is read as it is kept.

## Resolution

Project layouts and partials win by name, then fall back to the selected theme.
For assets, project files replace matching theme output paths; other collisions
remain errors. Project data replaces whole matching top-level keys, rather than
recursively merging objects. Authored configuration wins over the theme's
defaults, markdown, and features tables. Site identity and menus belong to the
project. Themes cannot set project paths or execute build hooks.

Shared paths and explicit [content-mount inputs](mounts.md) may contain parent
components; standard configured input/output paths retain their containment
rules. Every existing path component is checked
for symbolic links, including components before a `..`. Publication, staging,
and backup directories cannot overlap the theme. Absolute theme paths require
an absolute --project; relative resolution cannot climb above the working
directory. Use an absolute --project when referring to a higher ancestor.

Build/check read the source theme directly. Native --watch monitors external
themes through the workspace or a separate subscription, switching subscriptions when a
valid theme selection changes, and keeps the last successful preview on errors.

## Package contract

A theme contains theme.toml, templates/*.mustache and partials, assets/, optional
JSON/TOML data/, and optional README.md/LICENSE. Its manifest declares format=1,
context=1, a lowercase identifier, and a numeric major.minor.patch version.
Optional defaults.template, markdown.heading_ids/highlight, and features.search
settings are supported. The selected default layout and all its dependencies
must exist. See the [reference manifest](https://github.com/sluglang/ssg/blob/master/themes/slug-docs/theme.toml).

The existing theme check/pack/unpack CLI validates and distributes themes as
deterministic `.ssg-theme` JSON bundles with hex bytes and SHA-256 file checks.
Limits are 256 files, 512 directories, 240-character relative paths, 8 MiB per
file, and 16 MiB total file content; templates/data retain their tighter loader
budgets. Hidden paths, links, traversal, unsupported files, and conflicting names
are rejected. Checksums provide integrity checks, not publisher authentication.
No archive API, network resolver, or theme build script is involved.

The optional scripts/prepare-reference-theme.slug workflow vendors the reference
theme using an ownership receipt and refuses to replace local edits. It is not a
prerequisite for a shared-source build. After vendoring, select that local path
explicitly in site.toml.
