# Static assets

Global files beneath the configured assets directory are always copied to
assets/<path>. Referenced content-local files are copied at their path relative
to the content root. All copying preserves exact bytes; no minification, image
conversion, execution, or recursive CSS/HTML dependency processing occurs.

With [content mounts](mounts.md), these paths are relative to the merged logical
content namespace. A selected docs/diagram.svg can come from a mounted directory;
model.origins identifies its physical source, and publication still uses the
logical docs/diagram.svg destination.

```text
content/guide/index.md
content/guide/diagram.svg     -> dist/guide/diagram.svg
content/shared/example.zip   -> dist/shared/example.zip
assets/logo.svg              -> dist/assets/logo.svg
```

In guide/index.md:

```markdown
![Diagram](diagram.svg)
[Download](../shared/example.zip?download=1)
```

These become /guide/diagram.svg and /shared/example.zip?download=1, regardless
of the referring page's route override or clean/.html mode. Queries/fragments
retain their spelling and normal HTML escaping. Reference links, images, tables,
and nested markup all participate. Code and escaped raw HTML remain inert.

## Eligibility and publication

Only source-relative references in included pages opt local files into
publication. Unreferenced files, including files referenced only by excluded
drafts, are omitted. Multiple pages, links, images, and suffix variants share
one output copy. Root-relative URLs and named menus can use that published path,
but do not themselves opt an unreferenced content file into publication.

SiteModel.files records the discovered content-relative file inventory.
Planning requires an asset to belong to this snapshot and still be a regular
file. Hidden paths, excluded directories/configuration files, directories,
lowercase Markdown documents, and the `section.toml`, `project.toml`,
and `slug.toml` files cannot become local assets. The snapshot is an eligibility list, not a content cache: bytes are read
fresh during planning, with ancestor symlink checks. Rediscover to include new
files. Source-relative .md links resolve as documents; .md images are rejected.

Paths follow the same ASCII and bounded lexical traversal policy as
[Markdown links](links.md). Symlinks and special files are rejected by shared
input discovery and file access. All asset reads are bounded to 8 MiB per file;
local collection also checks stat size and reports SSG-LINK-004. Missing or
ineligible references use SSG-LINK-003 with the referring document location.
Filesystem/symlink/read-time failures can use existing filesystem/validation
errors. The source tree must not be mutated concurrently during a build; these
checks do not provide race-proof filesystem containment.

Local assets enter the same registry as pages, aliases, global assets, built-in
CSS, and the ownership marker. Exact, file/directory-prefix, and ASCII case-only
output collisions fail before rewriting links or rendering HTML. Diagnostics
identify both producers. Identical source/destination pairs shared by multiple
references or a configured global asset root are deduplicated; distinct sources
at the same destination conflict even when their bytes happen to be equal.

check reads and validates assets but does not write output or create parents.
Successful builds refresh bytes and remove stale copies when references vanish.
Missing files, collisions, and other plan failures preserve the previous output.
Final output and aggregate build memory are not bounded by the per-file limits.
