# Application instructions

This project is written in Slug. Before writing Slug, read
`slug-lang/README.md`, `slug-lang/getting-started.md`, and
`slug-lang/language.md`. Consult `slug-lang/clutches.md` for the standard
clutches. Verify unfamiliar APIs against the pinned clutches' documentation and
module sources.
Use `slug-lang/troubleshooting.md` to diagnose setup, source, runtime, and test
failures before changing the environment.

## Project details

- Purpose: generate deterministic static HTML from Markdown; see docs/ssg-brief.md.
- Runtime: existing Slug 0.11.2 release at `$SLUG_HOME/bin/slug`. Set
  `SLUG_HOME` to the absolute path of the release directory containing `bin/`,
  `lib/`, and `catalogue.toml`.
- `project.toml` pins the clutches SSG imports. Use `slug add <name>` to
  update pins and `slug deps fetch` to populate the cache before offline runs.
  Current filesystem support is POSIX.
- Source: src/main.slug handles CLI input/output; src/ssg/paths.slug validates
  paths/routes, io.slug handles files/discovery, render.slug prepares HTML,
  site.slug exposes load/discover/plan/write/build; config.slug validates TOML and
  paths, cli.slug parses options, diagnostics.slug creates source-aware errors.
  frontmatter.slug extracts typed source documents, content.slug resolves page
  metadata, and navigation.slug builds contextual hierarchy/breadcrumbs/sequences.
  sections.slug resolves metadata/defaults, routes.slug normalizes routes,
  registry.slug validates destinations before rendering, templates.slug prepares
  contained layouts/partials, menus.slug validates/resolves explicit menus,
  data.slug loads nested JSON/TOML values, links.slug rewrites/validates parsed
  Markdown destinations, headings.slug prepares anchors/TOCs/fragment checks,
  inspection.slug extracts text/code, highlight.slug tokenizes/renders inert Slug
  snippets, urls.slug validates deployment mounts/joins public URLs, and
  indexes.slug generates search/sitemaps/reservations, and resources.slug holds
  built-in HTML/styles plus the embedded browser search script. mcp.slug is the
  pure MCP JSON-RPC dispatcher, mcptools.slug its search/read/list tools,
  searchengine.slug the BM25 ranking, pagesection.slug the section a heading names, and mcpserver.slug the stdin/stdout loop
  and reload. inputs.slug is what a build reads, shared with watch.
- Run: "$SLUG_HOME/bin/slug" . build --project website
- MCP search server: "$SLUG_HOME/bin/slug" . mcp --project website (stdout carries
  protocol lines only; see docs/mcp.md; check with python3 tests/check-mcp.py)
- Validate: "$SLUG_HOME/bin/slug" . check --project website
- Tests: "$SLUG_HOME/bin/slug" tests/all.slug
  Browser client tests: node --test tests/search-client.test.js tests/code-copy.test.js tests/theme-nav.test.js
  Live preview checks: python3 tests/check-preview.py (existing HTTP/TCP native
  support and Python without optimization; ephemeral loopback ports).
  Native watch checks: python3 tests/check-watch.py (macOS watch support required;
  FSEvents needs approved execution outside this development sandbox).
  Complete website verification: python3 scripts/verify-website.py (existing
  absolute SLUG_HOME required; no installs/fallback; see docs/website-ci.md).
- Configuration: optional site.toml; see docs/configuration.md and examples/configured.
  --project defaults to "."; --config/--output are project-relative overrides.
  --strict/--no-strict override build.strict; --drafts enables draft inclusion.
  TOML frontmatter/page metadata are supported; see docs/content.md.
  Section configuration/template inheritance and route overrides are supported.
  Aliases reserve routes/outputs; redirect generation is deferred. Custom layouts
  and partials are supported; see docs/templates.md and docs/navigation.md.
  Cyclic partial graphs are rejected; use navigation_html for complete tree markup.
  Named menus use arrays of inline TOML tables; see docs/menus.md. JSON/TOML
  data is loaded from paths.data with namespace collision checks; see docs/data.md.
  Prefer content/ when present, otherwise discover Markdown from the project root.
  Markdown rendering uses the public parse/render tree API; tests/markdown.slug
  verifies transform/provenance/text and updated std.hasKey/stable sort contracts.
  Source-relative .md links and generated paths resolve through the registry;
  referenced local assets join the same registry and preserve content-relative
  paths. SiteModel.files is the discovery eligibility snapshot; see docs/links.md
  and docs/assets.md. Heading IDs, TOCs, and page-fragment checks default on;
  [markdown].heading_ids=false disables them. See docs/headings.md.
  [markdown].highlight=true opts into Slug highlighting; default false. page.text/
  code_blocks and plan.analysis expose inspection; see docs/highlighting.md.
  site.url may include a deployment prefix; derived site.base_path has no trailing
  slash. Routes/registry/outputs remain logical, page.url is deployed, and custom
  layouts prepend site.base_path to static URLs. See docs/deployment.md.
  Published source filenames remain ASCII even with explicit routes; Unicode/
  encoded filename support is explicitly deferred for the first release.
  features.search/features.sitemap default false; sitemap requires site.url. Both
  discovery indexes omit hidden/draft pages and aliases, even with --drafts. See
  docs/search-sitemaps.md. assets/search.js is an embedded application asset,
  not an input installed into user projects; Node is only needed for client tests.
  Global assets/ is optional; output defaults to dist/ and requires SSG ownership.
- Own website: website/ is a normal SSG project documenting this generator.
  Its shared head loads assets/nav.js for sidebar scrolling and section
  highlighting, and assets/code-copy.js to add progressive hover/focus/touch
  copy controls to pre/code snippets; client regressions cover clipboard outcomes.
  See website/README.md and docs/website.md. site.toml targets the proposed
  https://ssg.sluglang.org/ canonical URL; site-preview.toml uses an example /ssg
  mount for verification. Hosting/DNS setup is documented in docs/github-pages.md.
  tests/all.slug plans both configs. After build, run
  python3 tests/check-website.py website/dist --canonical https://ssg.sluglang.org/
  (use --base-path /ssg --canonical https://example.com/ssg/ for preview output).
- CI: client.yml runs hosted client checks on push/PR. website.yml automatically
  verifies/deploys pushes to master that change website/**, including PR merges.
  Manual dispatch on master remains available with deploy=false by default.
  It uses ubuntu-24.04 and the complete Slug v0.11.2 Linux release. Verify archive
  SHA-256 e8c0ae90b9958fe1f950ef15cb234e30dd537f0879a40e40781c6ac3d5bfdaeb
  before unpacking. CI runs `deps fetch` with the release runner before verification.
  Pages metadata selects site-github.toml (/ssg) or site.toml (custom root).
  GitHub CLI authentication is available. The original v0.5.0 verification run 46170713437 and
  deployment run 46170781090 passed; POC live at https://sluglang.github.io/ssg/.
  See docs/website-ci.md for repeating the remote checks.
- Scope and known gaps: README.md and docs/library-capabilities.md.
- Preview: serve builds/publishes once, then serves an immutable generated
  snapshot on 127.0.0.1, including site.base_path. --port defaults to 8000;
  0 selects an ephemeral port. SIGINT/SIGTERM shut down. --watch opts into native
  macOS events with debounced serial full rebuilds and snapshot replacement after
  successful publication; refresh the browser manually. Without it, restart after edits.
  Optional slug.net.http/slug.net.tcp and matching native TCP support are required;
  watch needs the installed fs.watch/ready/drain/close native API. One coordinator
  owns readiness/drain; reconcile inputs to avoid broad ancestor-event feedback.
  See docs/preview.md, src/ssg/preview.slug, and src/ssg/watch.slug.
- Current priority: the user explicitly resumed GitHub Pages publishing as a POC.
  Use the default project URL first; custom domain/DNS remains a later step.

## Working rules

- Use docs/implementation-plan.md to track milestone tasks and acceptance checks;
  update checklist status as work is implemented and verified.

- Record struggles encountered while writing Slug in docs/slug-development-log.md,
  including diagnostics, impact, resolutions, and remaining library gaps.
  Also log library suggestions and observed/suspected defects with component,
  evidence or reproduction, expected/actual behavior, workaround, and status;
  distinguish documented limitations from defects.

- Use `$SLUG_HOME/bin/slug` for all Slug commands. Obtain confirmation
  before adding or fetching dependencies that require network access. Do not download,
  clone, install, build, rebuild, or substitute a Slug runtime or stage native
  clutches without explicit user confirmation. If the configured installation
  is missing or unusable, report the issue and ask how to proceed; do not fall
  back to `PATH` or a debug build.
- Inspect existing modules and tests before making changes.
- Use supported Slug syntax and verified library signatures. Check the
  implementation support matrix linked from `slug-lang/README.md` before
  depending on an unfamiliar language feature.
- Keep application logic in importable modules under `src/`. Export the
  intended public surface and keep entrypoint input/output small.
- Prefer `val`; use `var` for deliberate reassignment. Collection operations
  produce new values, so retain their results.
- Use `each`, collection transformations, or tail-position `recur` for
  repetition. Use `defer` for resource cleanup and rethrow errors that a
  handler only observes.
- Give public functions useful type annotations; narrow nilable or union
  values before using them. An annotation does not convert a value.
- Add focused tests for changed behavior and run the project's documented
  checks. Use `@test` for ordinary zero-argument test functions and
  `@testWith(...)` for input/result examples beside functions; ensure the
  test entry uses the installed `slug.test.runner` and returns its status.
  Report the exact commands and any checks
  you could not run.
- If a required capability is unavailable, explain the gap and choose an
  explicit alternative within the task's scope. Do not invent APIs.
- Keep project-specific guidance here or in project docs outside `slug-lang/`.
  Update `slug-lang/` as an upstream package.

## Working agreement

- Inspect existing code and tests before choosing an implementation.
- Keep commits scoped to one coherent prompt when a commit is requested.
- Commit messages MUST use Semantic Commit Messages with one of these types:
  `feat`, `refactor`, `fix`, or `chore`.
- Use the 50/72 commit-message format:

  ```text
  <semantic commit type>(<scope>): <subject>

  <body>
  ```
- Append user-visible repository changes to `changelog.md` under `Unreleased`.
- Update user-facing website guides alongside technical docs when generator
  behavior changes. Keep website/dist generated and out of commits.
- Do not commit secrets, build artifacts, or local editor state.
