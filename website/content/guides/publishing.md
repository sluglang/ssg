+++
title = "Publishing a site"
description = "Portable URLs, discovery indexes, and static hosting."
order = 60
+++

# Publish the output, keep the source.

Generated pages and assets can be served by a static HTTP host. The deployed site needs no Slug runtime; search uses a small browser script and a static JSON file.

## Choose the public mount

```toml
[site]
url = "https://example.com/docs/"
```

SSG derives `site.base_path` as `/docs`. A logical route `/guide/` becomes the deployed URL `/docs/guide/`, while its file remains `dist/guide/index.html`.

Publish the contents of `dist/` at that mount. The generator does not configure hosting or create a `dist/docs` wrapper. Keep authored site-relative links logical; do not manually prefix them.

## Enable discovery

```toml
[features]
search = true
sitemap = true
```

Search emits `search.json` and a local browser client. The built-in layout includes controls; custom layouts can insert `search_html` or use the supplied resource URLs.

Sitemap requires `site.url` and uses canonical page URLs. Both indexes exclude drafts, hidden pages, and aliases, even when draft HTML is included for preview. Sitemap adds no fabricated timestamps and does not submit itself to search engines.

## Validate and rebuild

Run `check` before `build`. Index files and the client script participate in the same collision validation as pages and assets. Successful rebuilds refresh generated resources and remove stale output; validation failures preserve the previous successful site.

Only replace an SSG-owned output directory. Keep authored files outside it, and use one build process at a time.

## Make checks repeatable

The SSG checkout provides a verification gate using your existing approved Slug installation:

```sh
python3 scripts/verify-website.py
```

It runs source/client tests, validates normal and subpath artifacts, checks repeated hashes, and confirms broken links fail. It builds the review artifact only after those checks pass. Node and Python are development tools here; the generation pipeline remains Slug.

This website's workflow verifies and deploys automatically when a push to `master` changes files under `website/`, including a pull request merged into `master`. It downloads the complete Slug v0.6.0 Linux release, verifies its pinned SHA-256 checksum, and uses the bundled runner, standard library, and native clutches on a disposable GitHub-hosted runner. No compiler build or native staging is needed. Manual runs remain available, with deployment off by default for a verification-only run.

## This site's hosting configurations

From the SSG checkout, build this website locally:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
"$SLUG_HOME/target/release/slug" src/main.slug build --project website
```

The default configuration targets the proposed `https://ssg.sluglang.org/` address and enables sitemap generation. This sets generated URLs, not DNS or hosting. `website/site-preview.toml` uses the reserved example host `https://example.com/ssg/` to exercise canonical URLs, subpaths, and sitemap generation. It is a verification configuration, not a claimed production address.

`website/site-github.toml` targets the proof-of-concept project URL `https://sluglang.github.io/ssg/`. The workflow selects it for that mount, or the default root config once Pages is configured for the custom domain. Both use the same content and presentation. Pages settings, authentication, and a successful workflow run are required before the site is live.

```sh
"$SLUG_HOME/target/release/slug" src/main.slug build --project website --config site-preview.toml
```

Review the canonical URL and generated artifact before deployment. [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) can serve the static output once its repository and custom-domain settings are configured. These commands only write local output; they do not publish to an external host.
