+++
title = "CLI"
description = "Commands and options for the existing Slug runner."
order = 20
+++

# Command line

Set `SSG_ARCHIVE` to the downloaded clutch as shown in [Getting started](../getting-started/index.md#download-ssg). Use `.` as the entrypoint when working from the SSG checkout.

```sh
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" <build|check|serve|mcp> [options]
```

## Commands

`check` loads and plans the complete project without publishing output. `build` performs the same validation, stages files, and replaces an owned output directory. `--help` prints usage.

Validation reports independent content problems together, including multiple broken links on a page. SSG prints the diagnostic code and available source location on each line and exits with status 1. Configuration and registry errors can stop checks that depend on them.

`init --project <new-directory>` creates a starter site. Use `--theme` with a local theme directory or bundle to initialize with that theme. `theme check`, `theme pack`, and `theme unpack` validate, package, and extract themes.

`serve` builds and publishes, then previews generated snapshots on `127.0.0.1`. Open the printed URL, which includes any configured deployment prefix. Ctrl-C stops the server. Without `--watch`, stop and restart after edits; a separate build does not update the active snapshot. Preview requires the installed HTTP/TCP clutches and matching native TCP library.

`serve --watch` uses native filesystem events on macOS to rebuild automatically. Save bursts are debounced and builds run serially. A rebuild error keeps the last successful preview; fixing and saving the source triggers recovery. Refresh the browser after successful rebuilds. Output, staging, and backup directories are excluded. A lost/replaced watched root requires restarting preview; unsupported platforms fail explicitly.

`mcp` builds the site in memory like `check`, without rendering page HTML, never writes output, and answers Model Context Protocol requests on standard input and output, so an AI assistant can search and read the site's published pages. It prints nothing else to standard output. It picks up edits before answering, so it needs no restart. A site that fails to build is reported through the tools' replies. See the [MCP search server guide](../docs/mcp.md).

## Options

| Option | Meaning |
|---|---|
| --project directory | Project root; defaults to the working directory |
| --config file | Project-relative TOML file; defaults to site.toml |
| --mounts file | TOML file of further content mounts; their broken links are warnings and their README.md is their index |
| --no-write | Preview from memory without touching the output directory (serve only) |
| --output directory | Project-relative output override |
| --source-url URL | Override the repository URL for configured content source roots |
| --drafts | Include draft HTML for this build |
| --strict | Reject unknown generator properties |
| --no-strict | Warn about unknown properties |
| --port number | Preview port for serve only; defaults to 8000; 0 chooses a free port |
| --watch | Native automatic rebuilds for serve only; currently macOS |
| --help | Show usage |

Values use separate arguments, not `--name=value`. Duplicate options and conflicting strict flags fail. Invalid input produces a nonzero runner exit with source diagnostics where available.

## Useful checks

```sh
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" check --project my-site
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" build --project my-site --drafts
```

Draft inclusion does not add drafts to search or sitemap indexes. Preview serves only generated files; source files, ownership markers, directory listings, and files subsequently added to output remain unavailable. Try preview in the [tutorial](../getting-started/first-site.md#view-it-locally).
