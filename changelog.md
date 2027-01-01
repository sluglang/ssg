# Changelog

## Unreleased

- Built and tested with Slug 0.14.0. The tests run with `slug test`, which also
  compiles the code blocks in the documentation.

## 0.5.3 - 2026-12-26

- `mcp`: `read_page` takes a `heading` and returns only that section, so a long
  page no longer has to be read whole.

## 0.5.2 - 2026-12-25

- Builds are about twice as fast on a site with much navigation: its templates
  are parsed once rather than for every item of every page.
- `mcp` no longer renders page HTML, so it starts and picks up edits sooner. A
  problem found only while rendering is reported by `check` and `build`, not by
  `mcp`.

## 0.5.1 - 2026-12-25

- `--mounts <file>` adds content mounts from another TOML file, without editing
  `site.toml`. Broken links in them are warnings, and their README.md files are
  their indexes.
- `serve --no-write` previews from memory and leaves the output directory alone.
- `mcp` no longer refuses a site whose output directory SSG does not own.

## 0.5.0 - 2026-12-25

- Require Slug v0.11.2, and re-pin its clutches.
- `mcp` picks up edits without a restart, rebuilding before it answers a tool
  call if the site's inputs changed. While the site does not build, it answers
  from the last pages that did and gives the reason.
- `mcp` serves a site's pages to an AI assistant over the Model Context Protocol
  on standard input and output: `search_docs` ranks pages (BM25 over title,
  headings and text, last-word prefixes, quoted phrases, section filter, excerpts
  around the closest matches), `read_page` returns a page's text, and
  `list_pages` lists them. It builds the site in memory like `check`, writes no
  output, and exposes only the pages the search index lists. See `docs/mcp.md`.

## 0.4.0 - 2026-12-20

- Require Slug v0.11.0, and re-pin its clutches. Sources use `Error(type = ...)`,
  `fn(P):R` types, and the closed `Document` record of `slug.text.markdown`.

## 0.3.0 - 2026-12-15

- `[theme] url` and `sha256` take a theme from a published address. The first
  build fetches the bundle with `curl`, checks its hash, which is required, and
  keeps the unpacked theme under `.ssg/themes/<sha256>/`; later builds need no
  network. It needs Slug 0.10.0, whose `slug-net-fetch` clutch SSG now pins.
- Require Slug v0.10.0.
- Each release attaches the `slug-docs` theme as `slug-docs-<version>.ssg-theme`, for
  a site to name in `[theme] url`, with its hash in `SHA256SUMS`.
- SSG is licensed under the MIT license (`LICENSE.md`).

## 0.2.0 - 2026-12-14

- Require Slug v0.9.0, and pin its clutches. SSG now runs on Linux arm64.

- End each page with a "Slug powered" badge linking to sluglang.org, in the
  built-in template and the `slug-docs` theme. Turn it off with
  `powered_by = false` under `[features]`. A custom layout shows it with
  `{{{powered_by_html}}}`.

## 0.1.0 - 2026-12-13

- Focus search with `/`, move through results with the arrow keys, and follow
  one with Enter. Escape cancels.
- Rank search results by whole words, label them with their section, and excerpt
  the text around the match. A section can collect its results apart with
  `search = "secondary"`.
- Stop indexing the site description as the text of every page without its own.

- Add link preview metadata to the `slug-docs` theme, with an optional image.

- List chosen pages first in a section with `first` in `section.toml`.

- In the `slug-docs` theme, scroll the sidebar to the current page, mark the
  section being read in the table of contents, and keep table words whole.

- Report independent content errors together with compact source diagnostics
  in check, build, and preview.
- Configure title or source-path sort order per section for navigation,
  page listings, and previous/next links.

- Accept Markdown files up to 1 MiB and report Markdown limits against the
  source file. Infer page titles from plain heading text.
- Add repository source-link fallback and `--source-url` for unpublished files.
- Add opt-in README landing pages and collapsed sidebar navigation.

- Prepare the runnable SSG clutch release and document download, checksum
  verification, and checkout-free use.

- Migrate SSG and Pages CI to Slug v0.8.0. Pin the project's seven direct
  clutches in `project.toml` and launch the generator with `slug .`.

- Pin the Slug v0.7.0 Linux release for Pages verification and publishing.

- Use split channel ends for preview and watch on the local Slug checkout.
  Reserve `project.toml` from content-local asset publication.

- Require Slug 0.6.0. Migrate generator, theme tooling, and tests to strict
  typing, and pin the 0.6.0 Linux release in the Pages workflow.

- Add content mounts that merge external documents with local landing pages,
  preserving physical origins, relative links/assets, sections, navigation,
  search, and sitemaps. Reject duplicate logical files and unsafe publication
  overlaps; support exact include/exclude selectors and native watch updates.
- Combine the marketing website with 17 public root docs/ guides under /docs/;
  keep internal plans/devlogs unpublished and verify the resulting 33-page site.
- Read shared theme directories directly from theme.path, including sibling
  paths, and keep only project additions/overrides in website/. Remove copied
  website/example themes and their automatic preparation step. Watch external
  theme edits and theme-selection changes. Update record-update syntax for the
  installed runtime and verify complete root/subpath builds locally.
- Replace Python reference-theme preparation and its mocked tests with an
  importable Slug installer, a Slug script, and real filesystem/package tests.
  Preserve ownership receipts, local-edit protection, staged replacement, and
  rollback; theme preparation no longer depends on Markdown compilation.
- Separate the reusable docs theme source into themes/slug-docs; keep the product
  homepage, data, stylesheet, and logo in website/. Add an unrelated Field Notes
  example and a guarded package/install preparation step. Theme integration
  remains a draft pending full Slug verification.
- Add versioned theme packaging, a reusable website theme, and theme-aware init
  to the DevX implementation plan; these remain planned features.
- Add hover/focus copy icons to website code snippets, with touch visibility,
  exact text copying, accessible feedback, and clipboard failure handling.
- Automatically verify and deploy Pages when pushes or merges to master change
  website/; retain manual dispatch with verification-only runs by default.
- Follow the repository transfer to sluglang/ssg: update the Pages project URL,
  workflow target guard, tests, repository links, and DNS setup guidance.
- Use the complete Slug v0.5.0 Linux release with a pinned SHA-256 for Pages;
  remove CI Rust compilation/native staging and support its explicit bin/slug layout.
- Publish the verified Pages POC at https://sluglang.github.io/ssg/ with HTTPS;
  compare all public files against the reviewed workflow artifact.
- Prepare the Pages POC on a GitHub-hosted Linux runner, replacing the
  self-hosted-runner requirement.
- Add the default GitHub project-URL config, guarded Pages metadata mount
  selection, and config/output regressions for project and custom-domain hosting.

- Keep search results visible through link activation when clicking blurs the
  input; preserve native navigation and dismiss with outside interaction or Escape.
- Add regression coverage for pointer/focus ordering and keyboard dismissal.

- Add `serve --watch` using native macOS filesystem events, debounced serial full
  rebuilds, input reconciliation, and last-successful-preview recovery on errors.
- Exclude generated/staging/backup output, handle config output/mount changes,
  retain changes arriving during builds, and stop cleanly on signals or watch loss.
- Verify live native events, burst coalescing, recovery, output isolation, and
  cancellation; document macOS-only support and manual browser refresh.

- Add build-once `serve` with loopback binding, `--port` selection, deployment
  prefixes, GET/HEAD, binary assets, and clean SIGINT/SIGTERM shutdown.
- Serve only the successful generated snapshot; reject traversal/private paths
  and keep source files, ownership markers, and out-of-manifest disk files private.
- Add preview handler/CLI tests and real HTTP/signal/failure-preservation checks;
  document restart-after-edit behavior and the pending filesystem-watch capability.

- Add a complete existing-runtime website verification gate, deterministic
  root/subpath checks, and expected-failure checks before preparing the artifact.
- Prepare SHA-pinned hosted client CI and a manual existing-runtime website/Pages
  workflow with deployment off by default and separate packaging/deployment jobs.
- Document runner/runtime activation requirements; no CI runtime installation,
  runner registration, remote execution, or hosting settings are performed.

- Target the proposed ssg.sluglang.org canonical hostname, enable its sitemap,
  and document GitHub Pages eligibility, DNS, artifact, and runtime requirements.

- Dogfood SSG with its own 15-page website: homepage, getting-started tutorial,
  authoring guides, CLI/configuration/library references, and project status.
- Add custom responsive home/docs layouts, shared navigation/search/TOC partials,
  original styling/favicon, structured homepage data, and a local starter download.
- Add local and example-host subpath configurations, two real-site Slug tests,
  a Python-standard-library artifact checker, and reproducible website guidance.
- Redirect the website milestone from the Slug language to Slug Site Generator;
  keep generated output ignored and hosting configuration separate from builds.

- Add optional static search JSON/client UI and canonical sitemap.xml generation,
  with deterministic deployed URL ordering and hidden/draft/alias exclusion.
- Reserve generated resources in the route registry and enforce index limits,
  sitemap configuration dependencies, and normal failure/stale-output guarantees.
- Add accessible search controls, local matching, safe text-only result rendering,
  loading/error/retry handling, and root/subpath example integration.
- Extend inspection with decoded headings and add nine Slug/eight client tests,
  a discovery guide, and updated configuration/template/library documentation.

- Derive deployment base paths from site.url and prefix page/menu/navigation/
  asset URLs while retaining logical routes, registry keys, and output paths.
- Emit conditional canonical links and make built-in/example CSS URLs portable
  across root and subpath hosting; add a subpath documentation configuration.
- Document and test the first-release ASCII filename policy, including source
  names with explicit routes; defer broader Unicode/encoded filename support.
- Add a deployment guide and nine regression tests covering URL validation,
  prefixes, fragments, canonical links, rebasing, and failure preservation.

- Expose decoded page.text, ordered code_blocks with provenance, and plan.analysis.
- Add opt-in markdown.highlight Slug syntax colors using a lossless inert display
  tokenizer and bounded public-tree adapter; preserve escaped unknown languages.
- Add inspection/highlighting guides, example code/CSS, protected derived fields,
  and eight regression tests for safety, parity, limits, metadata, and rebuilding.

- Generate deterministic heading IDs and nested TOCs by default, with documented
  Unicode/duplicate policies, escaped toc_html, and markdown.heading_ids=false.
- Validate same/cross-page and menu page fragments against complete heading
  indexes, including UTF-8 percent escapes and source-aware diagnostics.
- Add the heading guide, documentation TOC/fragment examples, and twelve focused
  tests; update prior fixtures for generated IDs and real fragment targets.

- Publish referenced content-local assets at content-relative paths, preserving
  bytes and query/fragment suffixes; deduplicate shared references and refresh
  or remove copies on rebuild.
- Check local asset eligibility, size, symlinks, and full-registry collisions
  before rendering/publication. Add the discovery file snapshot to SiteModel,
  an asset guide, a shared example diagram, and eight focused tests.

- Rewrite source-relative Markdown document links through published routes,
  preserving query/fragment suffixes, reference links, and source provenance.
- Validate generated link/image paths; report missing/excluded targets, root
  escapes, unsupported path forms, and unpublished content-local assets before
  rendering. Add a link guide, example links, and eight regression tests.

- Render pages through the installed public typed Markdown tree API. Verify
  immutable rewrites, reference/source spans, plain text, safety, and budgets,
  plus std.hasKey and stable sort; clear the milestone-4 API dependency gate.

- Add ordered named menus with published-page resolution, generated/external URL
  validation, per-page active flags, strict entry validation, and main/footer markup.
- Load nested JSON/TOML template data with strict JSON duplicate detection,
  namespace collision checks, bounded input, and source-aware diagnostics.
- Validate menus/data before rendering or publication; retain previous output on
  errors and reload data on every plan.
- Extend the documentation example and guides with menus, release/platform data,
  and the supported inline-table TOML alternative; complete milestone 3 with 100 tests.

- Load custom Mustache layouts/partials with built-in default fallback, escaping,
  parent/block support, source-aware failures, and contained dependency loading.
- Reject missing partials, cyclic includes, and template depth/size/expansion
  limits before page rendering; cache prepared dependencies per build.
- Add hierarchical navigation, active/ancestor flags, breadcrumbs, section page
  listings, section-scoped previous/next, and escaped navigation_html.
- Add typed lightweight/recursive navigation records and prevent hidden/draft-only
  or empty branches from creating automatic links.
- Update built-in presentation and the documentation example with separate home/
  documentation layouts, shared partials, and a section without a landing page.

- Add section.toml metadata, empty/no-index sections, template inheritance with
  provenance, and section warnings/diagnostics without inheriting page-specific fields.
- Add explicit page routes and alias reservations with typed registry lookups.
  Redirect generation remains deferred.
- Validate all page/alias/asset/built-in routes and outputs before rendering,
  including file/directory and ASCII case-only conflicts with producer diagnostics.
- Separate template selection from rendering; valid custom names may be inherited
  and overridden, while included custom selections fail explicitly during planning.
- Extend directory discovery to preserve real empty sections while excluding
  incidental parents of nested output/config/input paths from the source model.
- Add section/route guides, example configurations, and regression coverage.

- Parse optional TOML frontmatter with BOM/CRLF handling, original body locations,
  source-aware failures, validated page metadata, and protected generated fields.
- Add typed source documents/pages/site models, custom page metadata, root-hosted
  canonical URL values, and escaped page titles/descriptions.
- Add --drafts/build.drafts, draft cleanup, hidden-page navigation rules, and
  deterministic flat navigation ordering by order, title, and source.
- Extend the configured example with frontmatter, a hidden page, and a draft;
  add a content guide and regression tests for parsing and publication behavior.

- Extend the Slug development log with library suggestions, suspected defects,
  evidence, workarounds, and verification status.

- Add optional site.toml with typed configuration, preserved site metadata,
  source-aware errors, strict validation, and warnings for ignored unknown keys.
- Add --config/--output/--strict/--no-strict overrides and optional .html routes.
- Validate custom input/output/staging paths, prune generated paths during root
  discovery, and preserve ownership and previous-output guarantees.
- Add a configured example, configuration guide, and focused configuration/CLI tests.

- Add a milestone implementation checklist with verified progress, dependencies,
  acceptance checks, and the next configuration/content-model tasks.

- Add an ongoing Slug development friction log with initial issues and resolutions.

- Start the Slug Site Generator with a reusable load/discover/plan/write/build API.
- Add build and check commands, recursive Markdown discovery, clean routes, safe Markdown rendering, built-in Mustache presentation, and global asset copying.
- Validate output collisions and filesystem paths; stage publication and require an ownership marker before replacing previous output.
- Add Slug tests, runnable examples, and a library capability audit.
