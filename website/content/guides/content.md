+++
title = "Writing content"
description = "Markdown, frontmatter, source links, local assets, and heading IDs."
order = 20
+++

# Write content, keep it connected.

Lowercase `.md` files become pages. When `content/` exists, it is the content root; otherwise the project root is used with reserved directories excluded.

## Page metadata

Add optional TOML between exact `+++` delimiter lines at the beginning of a document:

```toml
+++
title = "A useful guide"
description = "A short summary"
order = 10
tags = ["guide", "example"]
+++
```

Use `draft = true` to exclude a page from normal builds. `hidden = true` publishes the page while excluding it from automatic navigation and discovery indexes. Neither setting provides access control.

## Link to source files

Use source-relative links such as `../index.md` or `guide.md#installation`. They follow the published route, including overrides and deployment prefixes. Missing documents and heading fragments fail the build.

Root-relative links refer to logical site paths, before any deployment prefix. Absolute URLs and network-path references remain unchanged.

## Keep assets near the content

Images and downloads can use source-relative filenames. Referenced local files preserve their path relative to the content root in output and are copied byte for byte. Shared references produce one copy. Unreferenced files are omitted. Links to reserved files such as `project.toml` fail validation.

Global `assets/` files publish beneath `/assets/`. Accessed symlinks and special files are rejected. Keep publishable filenames ASCII, including when a page has an explicit route.

## Headings and code

Headings receive deterministic IDs and nested tables of contents by default. Duplicates get a unique suffix such as `installation-2`. IDs lowercase ASCII, preserve other Unicode scalars except the documented separators, and do not perform Unicode normalization.

Slugs of accented headings can be linked with literal Unicode or UTF-8 percent escapes in the fragment. This is separate from filename support: Unicode and encoded filenames remain deferred.

Enable `markdown.highlight = true` to color Slug code blocks. Unknown languages stay escaped. Raw HTML remains escaped, and code in documents is never executed by a normal build.

On this website, hover over a code block to reveal its copy icon. Keyboard focus reveals the same button; touch devices keep it visible. Copying preserves the snippet's indentation and line breaks, with a short confirmation when it succeeds. If clipboard access is unavailable, select and copy the text normally.

Read [configuration](../reference/configuration.md) for the switches and limits.
