# Implementation plan

Last reviewed: 2026-12-13.

The [brief](ssg-brief.md) defines intended behavior. This checklist tracks
delivery against it; it does not make the entire brief part of the current
implementation. Checked items have implementation or recorded verification.
Unchecked items remain work, including acceptance checks.

Current position: milestones 2–4 are complete. The current local gate passes 200 Slug tests and 16 browser-client tests.
The user resumed GitHub Pages publishing as a POC and selected the complete
Slug v0.5.0 release. Verification and deployment passed; the POC is live at
https://sluglang.github.io/ssg/ with HTTPS enforced.
Deployment base-path support from milestone 5 is implemented and verified.
Custom templates, hierarchical navigation, named menus, and nested JSON/TOML
data are implemented and verified. Milestone 4’s public Markdown document API dependency is now verified, and
page rendering uses the typed tree. Source-relative document links and generated
URL validation and referenced local asset publication are implemented. Heading
IDs, page-fragment checking, and nested TOCs are implemented. Whole-document
text/code inspection and opt-in Slug highlighting are also implemented.

Content composition increment:

- [x] Add explicit external content mounts with logical prefixes and exact include/exclude selectors.
- [x] Merge local landing pages and mounted chapters in one namespace, rejecting duplicate files and file/directory/case conflicts.
- [x] Preserve physical origins for diagnostics and content-local asset reads.
- [x] Apply sections, links, navigation, search, and sitemap stages to the merged site.
- [x] Reject publication/staging/backup overlap with mount roots and retain non-writing check/failure-preservation guarantees.
- [x] Watch mounted files, ignore excluded-file changes, recover from collisions, and reconfigure workspace subscriptions after mount changes.
- [x] Dogfood a local website/content/docs/index.md beside 17 mounted public root docs/ guides, with root/subpath artifact checks.

Slug 0.6.0 migration:

- [x] Type the CLI, build plan, template context, theme tooling, and preview callbacks.
- [x] Keep source-aware errors, custom metadata, and deterministic root/subpath builds covered.
- [x] Verify live preview and macOS native watch with the installed 0.6.0 runner.
- [x] Pin the official 0.6.0 Linux archive and verify its published checksum.
- [x] Migrate preview and watch to split channel ends on local Slug revision `7f518013`.
- [x] Reserve the `project.toml` marker from local asset publication.
- [x] Pin the official 0.7.0 Linux archive with split channel ends and verify its published checksum.
- [ ] Verify the 0.7.0 Pages workflow on a hosted runner.

Slug 0.8.0 migration:

- [x] Update run, preview, and verification tooling for the release layout and project entrypoint.
- [x] Pin the official 0.8.0 Linux archive in Pages CI and verify its published checksum.
- [x] Pin SSG's direct clutch dependencies with `slug add` and verify the resolved dependency tree.
- [x] Run the complete website gate, live preview, and native watch on Slug 0.8.0.
- [x] Build and verify the 33-page GitHub Pages artifact at `/ssg` locally.
- [ ] Verify the 0.8.0 Pages workflow on a hosted runner.

SSG 0.1.0 release:

- [x] Document download and use of the standalone clutch in README and the website.
- [x] Prepare the release notes, packaging command, and checksum procedure.
- [x] Verify the packed archive outside the SSG checkout and prepare both release assets.
- [x] Verify download and checksum from a local HTTP URL, first-run dependency fetching, and offline preview.
- [ ] Tag and publish 0.1.0, then verify the public download.

Slug language website:

- [x] Build larger Markdown pages and report file, node, depth, and output limits with the source path.
- [x] Fall back to configurable repository links for existing unpublished files and accept a release URL override.
- [x] Support README landing pages, collapsed sidebar navigation, and plain inferred titles.
- [x] Build the 282-page Slug documentation trial with the known broken upstream anchor corrected in a scratch copy.
- [x] Repack SSG 0.1.0 and verify the packaged CLI against the trial site.
- [x] Aggregate independent content errors and simplify their CLI display.
- [x] Add configurable section sorting and verify the 244 dated decisions in descending source order.

## How to maintain this plan

- Work in small changes with one observable behavior and focused tests.
- Update this checklist, README, and Unreleased changelog when behavior changes.
- Record Slug difficulties and resolutions in [the development log](slug-development-log.md).
- Verify unfamiliar APIs against installed sources; keep the
  [capability audit](library-capabilities.md) current.
- Keep new modules under src/ and introduce them when needed.
- Do not rebuild/install the runtime or stage clutches without explicit user confirmation.
- Keep unsupported options explicit: reject them rather than silently accepting them.
- A milestone is complete only when its acceptance checks pass.

## Milestone 0 — Foundation and library audit

- [x] Read the brief and application language guidance.
- [x] Establish application structure, slug.toml, README, and documented commands.
- [x] Verify the configured release runner starts.
- [x] Audit Markdown, Mustache, TOML, filesystem, string, and test APIs.
- [x] Document library gaps and current platform/resource limits.
- [x] Add the Slug test harness and contract tests.
- [x] Add the ongoing Slug development log.
- [x] Establish the project Git repository; present when configuration work began.

Acceptance evidence: the CLI executes and library contract tests pass.
The project now has its own Git repository. Create commits only when requested.

## Milestone 1 — Minimal static generator

- [x] Discover Markdown in content/ or the project-root fallback.
- [x] Exclude hidden paths and reserved project-root directories.
- [x] Render safe Markdown with the installed library.
- [x] Provide a built-in Mustache template and stylesheet.
- [x] Derive basic titles, clean routes, and output paths.
- [x] Provide deterministic basic page navigation.
- [x] Copy global assets without changing bytes.
- [x] Expose load/discover/plan/write/build stages through ssg.site.
- [x] Add build/check commands and help.
- [x] Reject conflicting output files and file/directory paths before publication.
- [x] Reject symlink paths and refuse replacement of unowned output.
- [x] Stage output, replace owned output, and remove stale generated files.
- [x] Verify validation/render failures preserve the previous output.
- [x] Verify minimal and multi-page examples, repeat-build file hashes, and CLI failure exit codes.

Acceptance evidence: 15 Slug tests passed; both examples built twice with
identical file hashes. CLI checks covered argument errors, non-writing check,
and project/asset/output symlinks. Current limits include root-hosted URLs,
POSIX paths, ASCII URL filenames, no source-relative link rewriting, and no
concurrent-build or crash-recovery guarantee.

## Milestone 2 — Configuration and content model

Deliver the smallest configured website before custom presentation.

- [x] Export and consume a typed SiteConfig contract with validated values.
- [x] Export and consume typed SourceDocument, Page, and SiteModel contracts.
- [x] Define useful typed section, route, and registry contracts.
- [x] Add site.toml loading with source-aware TOML diagnostics.
- [x] Resolve relative configured paths against the project root.
- [x] Validate input/output overlap and extend ownership checks to configurable output.
- [x] Preserve arbitrary site metadata; validate generator-owned keys and value types.
- [x] Implement strict-mode unknown-key errors and explicitly reject unavailable features.
- [x] Add CLI --config, --output, --strict, and --no-strict overrides with documented precedence.
- [x] Add --drafts once frontmatter and draft semantics are implemented.
- [x] Extract optional +++ frontmatter, including BOM and CRLF handling.
- [x] Diagnose malformed or unterminated frontmatter.
- [x] Validate recognized page fields, preserve custom metadata, and protect derived properties.
- [x] Support explicit titles/descriptions, order, tags, draft, and hidden.
- [x] Add section.toml and inherit template through site, ancestor sections, immediate section, and page.
- [x] Document replacement semantics and prevent inheritance of page-specific fields.
- [x] Distinguish logical routes, deployed URL paths, canonical URLs, and output paths for root-hosted sites.
- [x] Add the clean_urls=false mode for non-index .html routes.
- [x] Add explicit page route overrides.
- [x] Reserve aliases and detect page/alias/asset collisions in a complete route registry.
- [x] Validate the complete registry and output paths before Markdown/template rendering.
- [x] Exclude drafts by default, optionally include them, and keep hidden pages out of automatic navigation.
- [x] Replace unsupported-input errors for configuration, frontmatter, and draft inclusion.
- [x] Replace remaining unsupported-input errors as sections, overrides, and aliases become functional.

Acceptance checks:

- [x] Test configuration defaults, file/CLI precedence, site metadata, and invalid types/keys.
- [x] Test page and section defaults across every inheritance layer.
- [x] Test relative paths from a different working directory and unsafe/overlapping configured paths.
- [x] Test malformed frontmatter, BOM/CRLF, and draft/hidden combinations.
- [x] Test index routes, .html routes, overrides, aliases, and collisions before publication.
- [x] Build a configured example and verify deterministic output and failure preservation.

## Milestone 3 — Templates, navigation, and structured data

Dependencies: resolved milestone-2 model and explicit handling of TOML and
Mustache limitations.

- [x] Decide and document how menus/data use arrays of tables: upstream support or a supported alternative.
- [x] Load named Mustache templates with built-in default fallback and errors for explicitly missing templates.
- [x] Keep template/partial resolution contained; diagnose missing partials and bound recursion.
- [x] Document the public template context and lightweight page summaries.
- [x] Expose site/page/section/navigation/breadcrumb/sequence, populated menus/data, and nested heading TOCs.
- [x] Build hierarchical navigation, including sections without landing pages.
- [x] Sort page/section siblings by explicit numeric order, title, and source/path with locale-independent comparisons.
- [x] Add active/ancestor/has_children flags, breadcrumbs, and previous/next within a section.
- [x] Resolve named menus through the registry, require exactly one of page/url, and preserve declaration order.
- [x] Load JSON/TOML data, validate nested key mapping, and reject duplicate keys.
- [x] Preserve escaped template variables and explicit unescaped page HTML.
- [x] Extend the documentation example with distinct home/documentation layouts and partials.
- [x] Extend examples with explicit menus and structured data.

Acceptance checks:

- [x] Test inheritance-driven template selection, missing templates/partials, recursion bounds, and traversal.
- [x] Test ordering, hidden/draft pages, section-only nodes, breadcrumbs, sequences, and hierarchy updates.
- [x] Test invalid menu references once explicit menus are implemented.
- [x] Test JSON/TOML values, nested data keys, and duplicate-key diagnostics.
- [x] Verify generated navigation and custom layouts update when content changes.

## Milestone 4 — Documentation functionality

Dependency gate resolved: installed public parse/transform/render/toText contracts
are verified by application tests. Use the public typed tree for transformations.
Any further upstream library changes require separate scope and the runtime rules.

- [x] Specify the required public Markdown document API and establish an available implementation.
- [x] Classify document, asset, fragment, site-relative, external, and other URI links on parsed structures.
- [x] Resolve source-relative document links through the registry, preserving query/fragment components.
- [x] Validate missing documents and generated global-asset URLs without network requests.
- [x] Validate referenced content-local assets without network requests.
- [x] Publish referenced local assets at content-relative paths and include them in collision checks.
- [x] Define/test the first-release ASCII filename policy; explicitly defer Unicode/encoded filenames while retaining Unicode fragments.
- [x] Specify heading normalization, Unicode handling, and duplicate-ID disambiguation.
- [x] Add deterministic heading anchors, fragment validation, and nested tables of contents.
- [x] Extract plain text and fenced code blocks through verified public APIs.
- [x] Evaluate compiler lexer reuse versus a pure Slug syntax highlighter.
- [x] Highlight Slug examples; safely escape unknown-language code.
- [x] Keep raw HTML disabled by default; only expose an enable option if the renderer supports an explicit trust contract.

Acceptance checks:

- [x] Repository-relative Markdown links resolve to the correct generated pages.
- [x] Broken documents/assets/fragments fail with source-aware diagnostics.
- [x] Duplicate and Unicode headings have specified, deterministic identifiers.
- [x] Local assets cannot escape input/output roots or collide with pages/aliases.
- [x] Test unsafe schemes, encoded URL forms, escaped HTML, and code that must never execute.

## Milestone 5 — Slug Site Generator website

- [x] Establish the generator's own website content/presentation in website/ (user-directed scope change from the Slug language website).
- [x] Build the SSG homepage, getting-started material, first-site tutorial, authoring guides, and references.
- [x] Complete deployment base-path handling across links, navigation, templates, and assets.
- [x] Generate search JSON from extracted text and add browser-side search presentation.
- [x] Keep search result links visible during pointer activation and cover focus/keyboard dismissal with client regressions.
- [x] Add hover/focus copy icons to website code blocks, touch controls, exact text copying, and client failure/retry regressions.
- [x] Generate sitemap.xml using a validated canonical site URL.
- [x] Exclude drafts and redirect aliases from the appropriate generated indexes.
- [ ] Decide whether to implement alias redirect pages; alias collision protection is required regardless.
- [x] Prepare hosted client CI and manual full verification/Pages workflow.
- [x] Replace the self-hosted requirement with a user-approved pinned Slug source build on a disposable hosted runner.
- [x] Simplify the hosted setup to the complete v0.5.0 release with archive checksum verification and explicit release layout.
- [x] Add and validate the default GitHub project-URL config and metadata-based project/custom-domain mount selection.
- [x] Execute the hosted release verification and full workflow on GitHub after source push.
- [x] Enable Pages Actions publishing and complete the live proof-of-concept deployment.
- [x] Trigger verification/deployment on master pushes affecting website/, including merges; retain manual verification-only dispatch.
- [x] Document local build/serve, supported runtime requirements, deployment preparation, and reproducible verification.

Acceptance checks:

- [x] Generate the 15-page SSG website entirely through SSG without external Markdown/template processors.
- [x] Test both domain-root and subpath deployments, including canonical URLs and assets.
- [x] Verify search and sitemap contents, deterministic output, and absence of invented build timestamps.
- [x] Verify the local CI entrypoint rejects invalid authored documentation and rendered artifact links.
- [x] Confirm hosted workflow execution using the v0.5.0 Linux release.
- [x] Review the uploaded deployment artifact before publication and compare live public files against it.

## Milestone 6 — Developer experience

- [x] Audit installed HTTP and filesystem-watch capabilities before choosing implementations.
- [x] Add local preview serving a published generated snapshot, bound to loopback.
- [x] Prevent preview access outside generated output; requests use the generated manifest without filesystem reads.
- [x] Verify build-once preview remains available after failed external builds and shuts down on SIGINT/SIGTERM.
- [x] Add native macOS watch support with output exclusions, debounce, input reconciliation, and serialized rebuilds.
- [x] Keep the last successful site after rebuild errors and shut down cleanly.
- [ ] Add consistent structured diagnostics with codes, source locations, related sources, and suggestions.
- [ ] Support text/JSON diagnostic formatting and useful build summaries.
- [x] Define a versioned theme package contract: manifest/identity/version, compatibility requirements, layouts/partials, static assets, and optional defaults/data.
- [x] Audit installed archive/checksum APIs before selecting a distributable package format.
- [x] Load explicitly selected local/vendored themes and define project-over-theme override precedence for templates, partials, defaults, and assets.
- [x] Include theme inputs in discovery exclusions, validation, output collision checks, and watch invalidation.
- [ ] Add theme validation and deterministic packaging with bounded, contained file access and useful diagnostics.
- [x] Extract the website's presentation into a reusable reference theme with configurable site identity and navigation.
  - [x] Separate reusable theme sources into themes/slug-docs and keep product homepage/data/branding in website.
  - [x] Render generic documentation without product data and round-trip the package independently of its source directory.
  - [x] Add guarded preparation of generated local installations and an unrelated Field Notes consumer fixture.
  - [x] Implement preparation and its filesystem/package tests in Slug, with a small script entrypoint and no Python theme helper.
  - [x] Verify complete website and Field Notes builds with a working installed Markdown module.
  - [x] Consume shared source paths directly without copied theme directories; keep only additions/overrides in the website.
- [x] Add a standalone `mcp` command: stdio JSON-RPC server with ranked `search_docs`, `read_page`, and `list_pages`, built in memory without writing output.
  - [x] Write the ranking engine in Slug (`searchengine.slug`): BM25 fields, stemming, last-word prefixes, phrases, section filter, excerpts.
  - [x] Accept further mounts (`--mounts`) with lenient links, and preview without writing (`serve --no-write`).
  - [x] Pick up edits without a restart, keeping the last good pages while the site does not build.
  - [x] Verify replies are flushed while stdin is open and stdout carries protocol lines only (`tests/check-mcp.py`).
  - [ ] Return per-section hits with heading anchors (needs heading ids per section from `headings.Prepared`).
  - [ ] Rebuild the served snapshot on source changes (`--watch`) and optionally serve over HTTP once the preview `Request` carries a body.
- [ ] Add init without overwriting existing user files.
- [ ] Integrate theme selection/vendoring with init, retaining a minimal default and preserving existing user files.
- [ ] Add clean restricted to verified generator-owned output.
- [ ] Document interrupted-publication recovery and improve it where supported.

Acceptance checks:

- [x] Exercise edit/rebuild/failure/recovery and shutdown in a real native-watch preview session.
- [x] Test burst events, generated-file events, cancellation, and serialized builds without overlapping publication.
- [x] Verify preview cannot expose the project root, ownership markers, traversal paths, or out-of-manifest disk files.
- [ ] Verify clean refuses unowned output.
- [ ] Validate CLI exit statuses and machine-readable diagnostics for representative failures.
- [ ] Initialize a fresh site with the packaged reference theme, then check/build/serve it without the theme author's checkout or machine paths.
- [x] Verify theme assets, search, code-copy controls, and project overrides under both root and subpath mounts.
- [ ] Test invalid/incompatible manifests, missing files, traversal/symlink entries, collisions, and failure preservation before installation/publication.
- [ ] Verify repeated theme packages are deterministic and a vendored/pinned theme builds without network access or build-time theme scripts.
- [ ] Verify watch rebuilds for selected theme changes and init refuses to overwrite existing content/configuration.

Shared-theme loading, project overrides, package round-trips, and the complete
website/Field Notes root/subpath builds are verified locally. The existing
installation now compiles Markdown after updating the application's removed
copy syntax to record updates with +. Packaging uses deterministic `.ssg-theme`
JSON with SHA-256 and byte encoding; no archive API is assumed. Initialization
and the remaining negative package/CLI acceptance checks still need completion.
Project overrides win over theme-provided files/defaults, and the resolved build
continues through the ordinary registry/validation/publication stages. Client-side
JS/CSS are static theme assets; themes do not execute code during builds.

## Milestone 7 — Programmable documentation

The initial stage API exists; stable extension contracts and executable
documentation remain future work.

- [ ] Refine/version public stage contracts without hiding validation inside an opaque build function.
- [ ] Accept explicitly generated pages/data through standard model and validation stages.
- [ ] Define invalidation/recomputation requirements for custom transformations.
- [ ] Provide an explicitly invoked Slug build-script example.
- [ ] Define compile-only, executable, expected-output, and expected-error documentation examples.
- [ ] Verify capability isolation and resource limits before enabling executable examples.
- [ ] Add opt-in executable-documentation validation with source-linked failures.
- [ ] Generate library-reference content from verified module metadata.

Acceptance checks:

- [ ] Synthetic and authored pages share routing, navigation, and collision behavior.
- [ ] Explicit custom builds work while ordinary builds never discover/execute scripts or content code.
- [ ] Executable examples respect resource limits and cannot inherit unrestricted host capabilities.

## Milestone 8 — Performance

Dependency: a correct sequential build and representative production content.

- [ ] Measure sequential build time, memory, and stage costs on representative fixtures.
- [ ] Address measured bottlenecks and aggregate resource limits first.
- [ ] Add bounded parallel rendering only where verified Slug transfer/resource rules permit it.
- [ ] Track content/template/data/navigation/asset/config/version dependencies.
- [ ] Add content hashes, cache invalidation, and incremental rebuilds.
- [ ] Retain the sequential full build as the correctness reference.

Acceptance checks:

- [ ] Record repeatable before/after measurements that justify added complexity.
- [ ] Verify byte-identical sequential/parallel and full/incremental output.
- [ ] Verify bounded concurrency, memory behavior, cancellation, and cache invalidation.

## Next implementation session

Milestones 3 and 4 are complete. All 169 Slug tests, 16 client tests, and CLI/HTML
fixtures pass. The four-page documentation example uses custom layouts, navigation, ordered main/
footer menus, nested TOML release data, and a JSON platform list. Repeated builds
produce identical hashes; checks do not write; validation failures preserve output.

Source-relative Markdown links now use the public tree and complete registry,
with preserved query/fragment suffixes, source-aware errors, and generated-path
validation. The documentation example exercises forward, sibling, and parent
references, plus a shared local diagram used as an image and download. Local
assets are validated, deduplicated, copied byte for byte, and removed when stale.

Heading IDs, nested TOCs, and cross-page/menu fragment validation are now
implemented with explicit Unicode and duplicate policies. Whole-document text/
code inspection and opt-in Slug highlighting now use public APIs and a bounded
application-owned tokenizer/renderer adapter. All snippets remain inert and
unknown languages retain escaped plain output.

The first-release path policy is now explicit: publishable filenames remain
ASCII, including Markdown sources with explicit route overrides. Unicode/encoded
filenames are deferred; Unicode heading fragments remain supported.

Deployment prefixes derived from site.url now apply to generated URLs, menus,
navigation, assets, and canonical links. Logical routes/outputs remain unchanged.
The documentation example has root and site-subpath.toml configurations.

Search JSON/browser presentation and sitemap.xml are implemented with validated
deployed/canonical URLs, explicit hidden/draft/alias exclusion, collision checks,
and resource limits. Both root/subpath examples exercise them.

The user redirected the website milestone to Slug Site Generator itself. The
15-page site is authored in website/ with home/docs layouts, navigation/search,
data, highlighted code, and a local configuration download. Normal and example-
host /ssg builds are verified by real-site Slug tests and an artifact checker.
The proposed canonical hostname is https://ssg.sluglang.org/; the default build
enables sitemap generation for it. The custom domain/DNS remains to be configured.
The repository is now public; Pages Actions publishing is enabled with HTTPS.
Browser-host and native Safari access are unavailable, so live visual QA remains unverified.

CI definitions and a reusable verifier are prepared and locally checked.
The user resumed deployment as a proof of concept and supplied Slug v0.5.0. The
workflow now installs its checksum-pinned complete Linux archive without compiling
Rust or staging native libraries. The workflow targets the default
sluglang.github.io/ssg/ mount or the configured
custom root using Pages metadata. Local checks and hosted release verification
pass. Run 46170713437 verified the source/artifact; its uploaded artifact was
reviewed before successful deployment run 46170781090. All 22 public files match
the artifact over HTTPS at sluglang.github.io/ssg/. The custom-domain/DNS switch
and browser visual/interaction review remain open. Alias redirect generation remains a
separate decision. Do not publish without an explicit request and concrete
artifact review. See docs/website.md and website/README.md.

Milestone 6 now has `serve` and native macOS `serve --watch`, port selection,
prefix-aware snapshot handlers, and clean signal shutdown. Real sessions verify
HTTP/HEAD, binary files, private/malformed paths, bursts, failed rebuild/recovery,
template/data/asset edits, new descendants, changes during builds, and output/mount
reconfiguration. Input reconciliation prevents generated-output feedback, and a
single coordinator serializes full rebuilds. Native root loss exits nonzero;
unsupported watch platforms fail explicitly. Browser refresh is manual.
The reference theme scrolls its sidebar to the current page, marks the section
being read in the table of contents, and keeps table words whole. It emits link
preview metadata. A section can list chosen pages first with `first`.
Search ranks whole words, excerpts matches, and groups results from secondary
sections; the index no longer repeats the site description. `/`, the arrow keys,
Enter, and Escape drive it from the keyboard.
Shared-theme resolution and the extracted reference theme now pass the complete
local gate, including root/subpath consumers and native external-theme watch.
Next finish negative package/CLI cases and package-aware init acceptance so a
fresh themed site can check, build, and serve independently. Ownership-checked
clean, consistent diagnostics, and browser live reload follow; incremental
caching remains separate.

Keep registry-before-render validation, contained source loading, deterministic
output, failure preservation, and non-writing check guarantees. Continue logging
Slug struggles, library suggestions, and observed/suspected defects.

## Verification commands

Run focused tests for changed behavior, followed by the application suite:

```sh
"$SLUG_HOME/bin/slug" tests/all.slug
node --test tests/search-client.test.js tests/code-copy.test.js tests/theme-nav.test.js
python3 tests/check-preview.py
python3 tests/check-watch.py
python3 tests/check-mcp.py
"$SLUG_HOME/bin/slug" . check --project examples/minimal
"$SLUG_HOME/bin/slug" . check --project examples/documentation
"$SLUG_HOME/bin/slug" . check --project examples/configured
"$SLUG_HOME/bin/slug" . build --project examples/minimal
"$SLUG_HOME/bin/slug" . build --project examples/documentation
"$SLUG_HOME/bin/slug" . build --project examples/configured
```

For build changes, compare repeated output and verify failed builds preserve
the previous successful site. Report exact commands and checks that could not
run. Documentation-only plan updates do not require rerunning application tests.
