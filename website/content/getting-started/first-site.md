+++
title = "Your first site"
description = "Create a two-page project, link it, and publish a local build."
order = 10
+++

# Your first site

Download the archive and set `SSG_ARCHIVE` as shown in [Getting started](index.md#download-ssg). Run these commands from the same directory and shell. If you already created `my-site` with `init`, update its files with the examples below.

## Create the content

Create `my-site/content/index.md` with:

```markdown
# Field notes

A small home for useful documentation.

[Read the guide](guide.md#first-steps)
```

Create `my-site/content/guide.md` with:

```markdown
# Guide

## First steps

Write something useful. Then link back [home](index.md).
```

## Add configuration

Create `my-site/site.toml`:

```toml
[site]
title = "Field notes"
description = "Useful things, written down"

[markdown]
highlight = true

[features]
search = true
```

A canonical site URL is optional. Leave it unset until you know the public location. Sitemap generation will require one.

## Validate the project

```sh
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" check --project my-site
```

The source link `guide.md#first-steps` resolves to `/guide/#first-steps`. A misspelled document or heading makes the check fail with a source location.

## Build the output

```sh
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" build --project my-site
```

The output includes `index.html`, `guide/index.html`, built-in styling, `search.json`, and the browser search script. Treat `dist/` as generated output: successful rebuilds replace it and remove stale files.

## View it locally

Build and preview the site with the existing Slug HTTP/TCP installation:

```sh
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" serve --project my-site --port 8000
```

Open the printed `http://127.0.0.1:8000/` URL. Search uses a same-origin HTTP request; opening HTML directly through `file://` is not its supported transport. Ctrl-C stops preview. Use `--port 0` to choose a free port automatically.

On macOS with the installed native filesystem watch library, add `--watch` to rebuild after saves:

```sh
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" serve --project my-site --watch
```

Refresh the browser after a successful rebuild. Build errors keep the last successful preview available; fix the source and save again. Without `--watch`, stop and restart preview after edits.

Next, [write richer content](../guides/content.md), [customize the layout](../guides/presentation.md), or [prepare for deployment](../guides/publishing.md).
