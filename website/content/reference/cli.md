+++
title = "CLI"
description = "Commands and options for the existing Slug runner."
order = 20
+++

# Command line

Run the entrypoint from the SSG checkout with the configured release executable:

```sh
"$SLUG_HOME/bin/slug" . <build|check|serve> [options]
```

## Commands

`check` loads and plans the complete project without publishing output. `build` performs the same validation, stages files, and replaces an owned output directory. `--help` prints usage.

`serve` builds and publishes, then previews generated snapshots on `127.0.0.1`. Open the printed URL, which includes any configured deployment prefix. Ctrl-C stops the server. Without `--watch`, stop and restart after edits; a separate build does not update the active snapshot. Preview requires the installed HTTP/TCP clutches and matching native TCP library.

`serve --watch` uses native filesystem events on macOS to rebuild automatically. Save bursts are debounced and builds run serially. A rebuild error keeps the last successful preview; fixing and saving the source triggers recovery. Refresh the browser after successful rebuilds. Output, staging, and backup directories are excluded. A lost/replaced watched root requires restarting preview; unsupported platforms fail explicitly.

## Options

| Option | Meaning |
|---|---|
| --project directory | Project root; defaults to the working directory |
| --config file | Project-relative TOML file; defaults to site.toml |
| --output directory | Project-relative output override |
| --drafts | Include draft HTML for this build |
| --strict | Reject unknown generator properties |
| --no-strict | Warn about unknown properties |
| --port number | Preview port for serve only; defaults to 8000; 0 chooses a free port |
| --watch | Native automatic rebuilds for serve only; currently macOS |
| --help | Show usage |

Values use separate arguments, not `--name=value`. Duplicate options and conflicting strict flags fail. Invalid input produces a nonzero runner exit with source diagnostics where available.

## Useful checks

```sh
"$SLUG_HOME/bin/slug" . check --project website
"$SLUG_HOME/bin/slug" . check --project website --config site-preview.toml
"$SLUG_HOME/bin/slug" . build --project my-site --drafts
```

Draft inclusion does not add drafts to search or sitemap indexes. Preview serves only generated files; source files, ownership markers, directory listings, and files subsequently added to output remain unavailable. There is no browser live reload, init, or clean command yet. Try preview in the [tutorial](../getting-started/first-site.md#view-it-locally).
