# Installed library audit

The application targets the APIs in Slug 0.8.0. Its `project.toml` pins the
clutches that provide those APIs. The migration uses typed contracts
for filesystem data, Markdown trees, Mustache templates, and HTTP preview
callbacks. The older version and revision references below record earlier audits.

The content-mount increment needs no new library APIs. It combines sorted
filesystem inventories with immutable maps of logical names to physical origins,
then reuses the existing Markdown tree, route validation, and rendering stages.
Native watch uses a shared workspace subscription for content roots, retaining
separate external-theme subscriptions where needed. Relative paths retain the
previously documented cwd/realpath limitations. No library defect was observed.

Audited against the configured release runner at
`$SLUG_HOME/target/release/slug`; source checkout revision
`b2f13fd4f496745cefdee757c5c23389a22becd3`.
The runner reports `slug-vm 0.1.0 (full build)`.
The copied language guide records an older baseline. Source revision alone
does not establish the binary build revision; runnable contract tests verify
the capabilities used here.

| Module | Available contract | Consequence |
|---|---|---|
| slug.text.markdown | Typed Node/Document/Span; parse, transform, render, toText; compatible toHtml | Page rendering uses parse/render. Imported typed rewrites, source/reference spans, text extraction, escaping, unsafe schemes, and budgets verified by application tests. |
| slug.text.markdown.block / inline | Internal parsing helpers used by the renderer | Remain internal; the public typed document API now resolves the milestone-4 API dependency. Use that tree for link inspection and rewriting; do not rewrite rendered HTML with regex. |
| slug.text.mustache | parse, render(template, data, partials); escaped ordinary variables | Used for default presentation. The library still renders missing partials empty and exposes no depth option; SSG now validates reachable dependencies, rejects cycles, and enforces preparation limits before rendering. |
| slug.fmt.toml | parse returns maps; strings, decimal integers, booleans, arrays, inline tables, dotted keys and tables | Used for site configuration and frontmatter with source-aware errors. Floats, dates, multiline strings, nondecimal integers and arrays of tables are unsupported. Menus and data use the documented arrays-of-inline-tables alternative; the brief's [[menus.main]] and [[platforms]] syntax remains unsupported. |
| slug.io.fs | openRead/openWrite, bounded read, write, close; stat/list; makeDirectory, rename, remove/removeAll, temporaryDirectory, join | Sorted discovery, link rejection, asset copying, and staged publication are possible without new native APIs. stat does not follow final links; every ancestor is inspected. No realpath/open-at containment guarantee against concurrent hostile filesystem changes. |
| slug.string / slug.std | Unicode scalar strings, UTF-8 conversion, transformations, iteration; std.hasKey and stable comparator sort | Imported generic contracts verified, including null-valued key presence, stable ties, and unchanged input. URL encoding and general portable path semantics remain future work. |
| slug.test / slug.test.runner | assertions, @test and @testWith discovery | Application harness returns runner status; library contracts tested alongside behavior. |

Reference-theme installation now uses these APIs directly from Slug. The installed
`Stat` shape contains only kind, size, and modifiedMs; it has no link count or
inode/device identity. The installer cannot reproduce Python's hard-link rejection.
It instead hashes existing files read-only and publishes with directory/file
renames, preserving the contents behind other hard-link names. A richer stat API
would permit explicit hard-link detection; this is a documented capability gap,
not evidence of a filesystem-library defect.

Shared-theme resolution uses explicit local paths without copying. The inspected
filesystem API has no cwd/realpath export, so relative parent resolution remains
within the working-directory boundary; absolute --project paths support higher
ancestors. Absolute theme paths require absolute projects to keep overlap checks
comparable. The current installed runtime also removes copy syntax in favor of
record updates with +; application call sites and tests now use that syntax.

Once the pinned clutches are cached, a site build can run offline with
`SLUG_OFFLINE=1`. The build treats Markdown and code snippets as content.

This first slice supports POSIX filesystems and ASCII URL path characters.
Links remain as authored until milestone 4; use deployed routes for now.
Global assets and referenced eligible content-local assets are copied. Symlinks
are rejected, not followed.
Concurrent builds and filesystem mutation during a build are unsupported.
Publication uses two directory renames with rollback on a failed publish;
there is a short interval between renames and no crash recovery protocol.
The previous output remains available after ordinary validation/render errors.

## Configuration increment — 2026-11-25

site.toml now uses the installed TOML API. Configuration is checked through
an exported structural SiteConfig type and explicit runtime shape validation.
Known invalid types and unavailable feature requests fail even in non-strict
mode. Metadata and nested custom site fields are preserved.

Configured paths remain POSIX/project-relative, with ancestor symlink checks,
publication/input overlap validation, and discovery exclusions. No new native
APIs or runtime changes were required. URL support remains a limited
root-hosted metadata contract; full URL parsing/encoding is still future work.
See [configuration](configuration.md) for supported fields and limitations.

## Frontmatter and page metadata increment — 2026-11-25

The same TOML parser now handles document headers. Extraction preserves the
newline before the closing delimiter so CRLF metadata remains valid TOML.
Parser line numbers are translated to document coordinates; the original
error remains available as cause. No parser extensions or runtime changes
were needed.

SourceDocument, Page, and SiteModel use exported structural record types.
Page metadata is explicitly narrowed and validated before draft filtering.
Navigation is prepared once per plan using existing collection operations
and an application-owned insertion sort. General sorting is not required
for this slice; profiling larger sites remains a later milestone.

Heading titles still use the existing simple line scan. Rich heading/plain-text
extraction, source-relative link transformation, section navigation, and full
URL handling continue to depend on the gaps recorded above.

## Sections and route registry increment — 2026-11-25

Filesystem list/stat operations are sufficient to collect both files and
empty directories in one application traversal. io.scan now exposes that
snapshot while io.walk retains its file-list API. Incidental parents of
excluded output/config/input paths are omitted from sections unless real
source content justifies them. No new native operations were needed.

Section TOML uses the same verified parser; only template is inheritable.
Explicit route parsing/normalization remains application-owned and limited
to root-hosted ASCII directory/.html routes. The complete registry validates
page, alias, asset, and built-in destinations before rendering. Output path
comparisons conservatively reject ASCII case-only conflicts across hosts.

Valid custom template names can now be inherited and overridden, but selected
custom templates still fail planning until milestone 3 adds actual loading
and rendering. The earlier Mustache missing-partial/recursion gaps still apply.
See [sections](sections.md) and [routes](routes.md) for current contracts.

## Custom templates and hierarchical navigation — 2026-11-25

Mustache parse returns a map whose mustache node list exposes partial/parent
references, section/block children, and parent block arguments in the inspected
sources. Contract tests verify that representation. SSG uses it to validate
all reachable dependencies before rendering, including inactive references,
with cycle, nesting, file/text, and dependency-visit limits. The library still
has no public bounded-render/missing-partial policy option; the application
supplies these checks. Syntax parsing precedes SSG's parsed-node depth checks.

Recursive structural aliases support the navigation Node/Tree contracts.
Record-typed values cannot gain undeclared fields through merge and cannot
be assumed to be concrete maps; explicit presentation maps avoid that boundary.
The installed record-types reference documents this behavior. No runtime or
native changes were required.

A typed source hierarchy now feeds breadcrumbs, sibling sequences, section
listings, and lightweight summaries. Built-in tree markup uses Mustache's normal
escaping and has_page booleans, because empty strings are truthy in this engine.
Custom layouts can consume either the structured tree or escaped navigation_html.
See [templates](templates.md) and [navigation](navigation.md).


## Menus and structured data — 2026-11-26

The installed TOML parser accepts ordered arrays of inline tables, including
multiline arrays. That is the explicit alternative for named menu declarations
and TOML record lists; arrays-of-tables syntax remains unsupported. No parser
preprocessing or runtime/library changes were introduced.

slug.fmt.json exports Json and parseStrict(source, options). The latter rejects
duplicate decoded object keys, including nested keys and duplicates after null,
and accepts maxDepth=64. Tests verify malformed input, escaped-key equality,
null/scalar/array roots, and offset/key diagnostics. TOML errors retain line/
column; both formats retain causes when wrapped by data loading.

Recursive aliases work for static Json/Values annotations but are documented
as unavailable for runtime type matching. Data namespace insertion matches map
and relies on the statically checked recursive value contract. Namespace owners
are tracked separately from values, so null/false/zero cannot hide conflicts.

Menu URL handling is an application-owned, limited root-hosted ASCII policy,
not a general URL parser. Generated paths resolve through the complete registry;
alias reservations are excluded because redirects are not generated. External
http(s)/mailto destinations are never requested. See [menus](menus.md) and
[data](data.md) for formats, limits, diagnostics, and public contracts.


## Typed Markdown API verified — 2026-11-26

The updated installed source adds the public tree API at b2f13fd4, following
standard-library additions at 5e607a05. These source revisions do not by
themselves prove binary provenance; all imported APIs execute successfully
through the existing configured release runner. No rebuild or installation
was performed by SSG.

Application contract tests verify parse/render parity on representative Markdown,
reference resolution, immutable typed Link/Heading rewrites, original Unicode/
CRLF occurrence and definition spans, plain text, raw HTML escaping, unsafe-link
filtering, source/output limits, and callback error propagation. The public
API validates constructed trees and uses separate byte/depth/node/output budgets.
Page rendering now uses parse followed by render. All three example builds are
byte-identical to their previous output and deterministic on repetition.

The earlier public-document API gap and map-key-presence suggestion are resolved.
Existing application sorting can be migrated independently; no broad refactor
was needed for this compatibility change. Link resolution, local asset publication,
heading ID policy, fragment checking, and TOC generation remain SSG feature work.


## Source-relative document links — 2026-11-26

The public typed transform is sufficient for document destination rewriting
without parser internals or rendered-HTML editing. It visits links/images in
nested inline/block structures and table cells, while leaving code/raw text
inert. Reference occurrence spans provide original document line/column errors
after adding Page.bodyLine. Rewritten trees remain plan-local immutable values.

SSG now performs application-owned lexical content-relative .md resolution and
exact generated URL lookup. It preserves query/fragment suffixes, excludes alias
reservations and unpublished drafts, and rejects escapes/unsupported local path
characters. No file is opened on behalf of a Markdown link and no network API
is needed. Content-local assets remain an explicit unsupported-input error;
heading/fragment checks and general URL encoding remain later work. URI schemes
continue through the renderer's established filtering policy. See [links](links.md).


## Referenced local assets — 2026-11-26

The existing Markdown tree transform, filesystem stat/read, and registry APIs
are sufficient for referenced content-local asset publication. No new native
API, runtime rebuild, installation, or third-party library was needed.

SiteModel.files now retains the discovered file inventory as eligibility input.
links.assets collects referenced regular files, rejects hidden/excluded/reserved
inputs and .md images, and bounds individual assets to 8 MiB. Shared references
produce one source/destination pair; local/global pairs with exactly the same
source and destination also share one copy. Distinct producers remain collisions.

Planning validates known page/global destinations and ownership, loads data,
prepares templates, parses pages to collect local assets, validates the complete
registry, resolves menus, and rewrites every page before HTML rendering. The
complete public registry includes local assets, so generated links and menus
can refer to them. Only source-relative references in included Markdown pages
opt local files into publication; root URLs/menus do not implicitly publish files.

Existing ancestor checks reject symlinks; read-time checks and per-file limits
remain necessary after stat. These checks do not defend against hostile concurrent
filesystem changes. Final output and aggregate memory remain unbounded. The
ASCII path/encoding policy is unchanged. See [assets](assets.md).


## Heading anchors, fragments, and TOCs — 2026-11-26

The installed public Markdown enum/transform/toText API supplies decoded heading
labels and immutable heading-ID updates with original provenance retained. No
parser internals, HTML rewriting, runtime rebuild, or new native API were needed.
SSG now prepares all heading catalogs before rewriting/validating links, allowing
forward and cross-page references independent of discovery order.

The installed string.lower/isLetter/isDigit/isSpace APIs are explicitly ASCII
operations. Heading policy therefore performs ASCII lowercasing, preserves other
Unicode scalars (except a documented separator set), and does not claim Unicode
normalization or full case folding. Per-page uniqueness accounts for previously
assigned natural suffixes as well as duplicate titles. A hierarchy of at most six
levels supplies structured TOC entries and generator-escaped nested-list HTML.

Verified bytes.toHex/fromHex and UTF-8 conversion are sufficient for fragment
percent encoding and strict one-pass decoding. These helpers are used only for
heading fragments; local source/output filename restrictions remain ASCII.
Invalid percent escapes/UTF-8 and missing page IDs fail with source diagnostics.
Asset/external fragments retain their separate semantics. Empty fragments are
accepted. Markdown and named-menu page fragments are checked when heading IDs
are enabled; markdown.heading_ids=false disables IDs, TOCs, and those checks.

Existing library tree/text/output budgets still apply after heading IDs and link
rewrites add text fields. Aggregate build memory remains unbounded. Whole-document
plain-text/code extraction and highlighting remain separate SSG work. See
[headings](headings.md) for the exact stable policies and API contracts.


## Plain text, code inspection, and Slug highlighting — 2026-11-27

The public Markdown transform/toText operations supply whole-document decoded
text and ordered CodeBlock metadata, including nested blocks and provenance.
The node model does not distinguish fenced and indented blocks, so inspection
exposes both with their parser-normalized text/info. Plan/template contracts now
include plan.analysis and page.text/code_blocks.

The inspected installation exposes no callable Slug compiler lexer/highlighter
API. The compiler lexer is internal Rust at crates/slug-frontend/src/source/
syntax/lexer.rs. Reusing that implementation would require separate upstream
binding/runtime work. SSG instead uses a bounded pure Slug display tokenizer;
it is lossless and tolerant, not a compiler/semantic-validation substitute.
Interpolation and malformed constructs can have approximate colors.

Markdown also exposes no trusted HTML code node or renderer callback. The opt-in
highlighter validates the entire tree through public render, delegates ordinary
leaf blocks to that renderer, and composes current public list/item/quote
containers. Tight paragraphs remove only the fixed public paragraph wrapper.
Parity tests cover those contracts; a future public block-model/policy change
requires adapter review. No arbitrary rendered-HTML regex rewrite, raw-HTML
bypass, parser-internal imports, or runtime/native additions were used.

Unknown languages and unlabelled blocks retain native escaped rendering. Fixed
CSS classes and normally escaped token text keep all code inert. Input and
highlight output limits augment existing Markdown validation. No network,
compiler invocation, source execution, or library installation is part of this
feature. See [inspection/highlighting](highlighting.md) for scope and limits.


## Deployment paths and first-release filename policy — 2026-11-27

Existing string/path operations are sufficient for a bounded application-owned
deployment URL contract. site.url now accepts an optional ASCII directory mount;
site.base_path is derived without a trailing slash. The prior limited ASCII
host-character policy remains, rather than claiming a full URL/authority parser.
No library install, native API, runtime rebuild, or external request was needed.

ssg.urls validates the mount, prefixes logical public paths, and joins canonical
URLs. Page.route, registry lookups/aliases, and output paths remain logical;
Page.url, navigation, resolved menus, rewritten Markdown, and heading catalogs
use deployed URLs. TOC fragments remain local. Templates receive base_path and
a boolean canonical-presence flag because empty strings are truthy in Mustache.
Custom literal layout URLs and byte-copied asset dependencies are not rewritten.

The first-release published filename policy is explicitly ASCII. Unicode and
percent-encoded filenames remain deferred; Unicode heading fragment encoding
is separately supported. Tests now enforce source-name restrictions even with
an explicit route override, closing an application policy bypass. Physical
project/config/input root paths remain filesystem paths, not URL components.

Root and /docs configurations of the documentation example produce the same
physical output paths and asset bytes. Full HTML URL/fragment/canonical checks
and repeated hash snapshots pass for both mounts. See [deployment](deployment.md)
for authoring semantics, API contracts, limitations, and reproducible commands.


## Static search and sitemaps — 2026-11-27

Verified slug.fmt.json.stringify(value) in the installed core provider: it emits
compact JSON with lexically sorted map keys and no options argument. The module
is supplied by slug.core.clutch/modules/json.slug, not a standalone JSON clutch.
Search rows use ordinary string-keyed maps/JSON values, avoiding record/struct
serialization assumptions. Arrays are explicitly sorted by deployed URL.

The existing Markdown transform/toText APIs supply decoded heading labels and
body text independently of heading-ID generation or syntax colors. Inspection
now retains headings alongside text/code_blocks. The existing compile-time
asset API embeds the application's assets/search.js as bytes, decoded once for
publication; no Node step, native API, or installation is needed to build sites.
Node's installed builtin test runner is used only for client interaction tests.

Generated search JSON/client script/sitemap entries join the route registry
before rendering and remain ordinary owned output entries. Existing URL joining,
Mustache XML escaping, and immutable collections are sufficient. Enabled indexes
omit drafts/hidden pages/aliases, enforce page/source/output limits, and add no
build timestamps. Sitemap requires the existing validated site.url contract.
Browser search uses same-origin fetch and text-only DOM rendering with bounded
input/results, schema/size checks, timeout/retry, and stale-query protection.

Root/subpath JSON/XML agreement, output bytes, custom forms, index rebuilds,
stale removal, and failure preservation were verified. Eight Node DOM-harness
interaction tests passed. Live browser-engine testing was not available: browser
inventory reported the browser access host unavailable. No browser/OS/runtime
configuration was changed to work around that limitation. See
[search and sitemaps](search-sitemaps.md) for public contracts and limits.


## SSG's own website dogfood — 2026-11-27

A normal project in website/ now builds 15 authored pages using the existing
runtime/library contracts unchanged. It exercises custom home/docs layouts,
shared partials, JSON/TOML data, frontmatter/sections/menus, portable source links,
local downloads, highlighting, TOCs, search, and preview sitemap/canonical URLs.
No new generator implementation, external Markdown engine, framework, dependency
installation, native staging, or Slug runtime change was required.

Two ordinary Slug tests now plan the actual site in local and example-host
subpath configurations without writing output. An optional Python-standard-library
artifact checker supplements this with post-render HTML landmark/ID/local-link/
fragment/resource checks and JSON/XML/canonical agreement. This covers layout-
owned URLs/IDs that are outside Markdown-tree validation. No claim is made that
SSG already supplies a general HTML validation API.

The first helper test incorrectly assumed copied CSS entry content was str;
asset content is bytes by design. Explicit str/bytes narrowing and UTF-8 conversion
for that text asset resolved the caller error. No compiler/runtime/library defect
was observed. Live visual QA remains unavailable because browser-host discovery
failed and native Safari access timed out. Root/subpath HTTP responses, hashes,
index contents, and artifact structure were verified instead. See
[website maintenance](website.md) for the local-only scope and remaining review.


## Proposed ssg.sluglang.org deployment — 2026-11-27

The normal website build now uses the proposed canonical root URL
https://ssg.sluglang.org/ with sitemap enabled. Existing URL/index/template
contracts handled the update without runtime/library changes. The 160-test
suite and 15-page canonical/search/sitemap artifact validation pass. GitHub Pages
can serve the static output, but account eligibility, Pages/custom-domain/DNS
setup, and a CI source for the approved full Slug runtime remain separate from
local generation. See [hosting preparation](github-pages.md).

## Existing-runtime website CI preparation — 2026-11-27

The complete website gate now exercises the existing runtime contracts through
160 Slug tests, eight browser-client tests, root/subpath artifact validation,
repeat-build byte comparisons, non-writing checks, and broken-link failure cases.
All passed locally. No Slug application or installed library change was needed.

No published upstream release asset was available to pin during preparation;
runtime distribution remains an explicit CI setup choice. The prepared manual
workflow uses a trusted runner's existing full installation without installing or
building Slug. This packaging availability gap is not a compiler/library defect.
Hosted workflow execution, runner activation, and Pages publication remain open;
see [website CI](website-ci.md). No new library suggestion or defect was observed.

## Local preview HTTP/watch audit — 2026-11-27

The configured release runner and existing native TCP library successfully support
slug.net.tcp listen/localPort/close on 127.0.0.1 with port 0. Installed
slug.net.http serve/mediaType, typed Request, str/bytes responses, automatic HEAD
body suppression, connection/header deadlines, and maximum connections work in
real preview sessions. Core slug.os.signal notify(["int", "term"]) and structured
spawn/select/nursery support close the listener and finish normally on either
signal, including a partially sent request bounded by the header deadline.

Preview serves only the immutable generated manifest, so request handling needs
no additional filesystem containment API. Root/subpath URLs, clean/.html routes,
binary bytes, no-store headers, encoded-path rejection, and source/ownership-marker
privacy pass handler and live HTTP tests. It is a build-once snapshot; memory use
is not given a new aggregate bound. See [preview](preview.md).

The installed slug.io.fs exports no filesystem watch/event subscription API.
stat supplies kind/size/modifiedMs but does not itself provide reliable event
notifications. Native events versus explicit polling remains an implementation
choice before --watch. This is an observed capability gap/library suggestion,
not a runtime defect. No new native library or runtime was installed. Nilable
map lookup and a mistaken test assumption about the build summary were resolved
in application/tests without changing library signatures; see the development log.

## Native watch API consumed — 2026-11-28

The installed fs module now exports watch(directory:str, recursive:bool = false,
exclude:list<str> = []):Watcher, ready(Watcher):chan<bool>,
drain(Watcher):WatchBatch|nil, and close(File|Watcher). WatchBatch contains paths
and rescan. Installed source revision 7901e9a963ad951f89890fe036c5d5d758ec3eaf and
its filesystem-watch reference/tests were audited. Existing native macOS support
works without rebuilding/staging. Other hosts explicitly report unsupported.
This resolves the previous missing-watch-API observation for macOS.

SSG uses one readiness/drain consumer, installs monitoring before scanning, and
excludes output/staging/backup paths before writes. Native invalidations accumulate
during serial full rebuilds; input reconciliation handles broad ancestor and
rescan hints without assuming an ordered operation log. New output configuration
replaces the subscription before publication. The preview handler changes only
after successful publication, and signal cancellation closes the subscription.

Live macOS checks pass edit/burst/rebuild/failure/recovery, new descendants,
template/data/binary assets, during-build edits, output/mount changes, exclusions,
SIGINT/SIGTERM, and terminal watch_lost handling. Ordinary Slug tests additionally
verify byte-based input reconciliation and no generated-output feedback. Native
overflow was not forced; rescan uses the full comparison path unconditionally.
No cross-platform watch or browser reload capability is claimed.

The sandbox denied native monitoring with native.io/io errno=5; approved execution
outside it succeeded. This is recorded as a host restriction and possible
diagnostic-hint improvement, not a confirmed watcher defect. See the
[development log](slug-development-log.md) and [preview guide](preview.md).

## Search activation regression — 2026-11-28

The website search dropdown now uses explicit client visibility state instead of
focus-only CSS, preserving result anchors through pointer activation. This is an
application presentation fix; existing Slug/Markdown/index/asset contracts are
unchanged. Ten client tests cover the added pointer/focus and keyboard cases.
Direct browser click verification is blocked by unavailable browser-host access
and missing computer-use permissions; see the development log for evidence and
the inferred focus-loss mechanism. No upstream library defect was observed.

## Approved hosted source-build bootstrap — 2026-11-28

The user approved a pinned Slug checkout/full build and core/fs/TCP staging on a
disposable GitHub-hosted runner for the Pages POC. The workflow uses the audited
7901e9a963ad951f89890fe036c5d5d758ec3eaf source and its Rust 1.96.1 toolchain.
The first Linux hosted build remains unexecuted; local verification used only the
existing approved installation. No runtime/library behavior change was needed.

The public stage/config contracts already support the GitHub project mount and
custom-domain root. A new real-site regression guards config equivalence, and
local POC artifact/determinism checks pass alongside 169 Slug, ten client, and
three Pages-target tests. Official full runtime releases with matching clutches,
revision metadata, and checksums would replace this bootstrap. That is a
distribution availability suggestion, not a compiler/library defect. See
[workflow activation](website-ci.md) for authentication and remaining remote checks.


## Complete release packaging available — 2026-11-28

The official v0.5.0 Linux archive provides the runner, lib/, clutch/, and matching
native libraries together. Its SHA-256 was verified against the release metadata
and published checksum file before inspecting contents. CI now uses bin/slug
from that installation rather than compiling/staging Slug. The verifier explicitly
selects the release layout; local commands retain the existing checkout runner.
This resolves the earlier release-distribution gap for the published platforms;
the differing executable layout is a documented packaging contract, not a defect.


The complete v0.5.0 Linux package now passes real hosted execution: verification
run 46165042024 and publication run 46165147091 succeeded. All 169 Slug tests,
ten client tests, and six Python tests passed; all 22 public HTTPS files match
the reviewed artifact. The release-layout integration requires no Rust build or
native staging. See [CI execution evidence](website-ci.md).


## Repository ownership configuration — 2026-11-28

The repository moved to sluglang/ssg. Existing configuration/stage contracts
support https://sluglang.github.io/ssg/ without runtime/library changes. Updated
Pages selection rejects the former owner's host. Local Slug/client/Python tests
and the organization-project artifact checks pass. This is an application URL
configuration update, not a library defect; historical release evidence above
remains attributable to the earlier repository name.


Hosted transfer verification (46170713437) and deployment (46170781090) pass in
sluglang/ssg. All 22 public files at https://sluglang.github.io/ssg/ match the
reviewed artifact. The existing release and URL contracts required configuration
changes only; no library defect was observed.


## Website copy controls — 2026-11-28

The existing global-asset and shared-template contracts publish the website's
code-copy.js without Slug/runtime changes. Browser enhancement reads code text,
uses Clipboard.writeText on explicit button activation, and preserves normal
selection when unsupported. Six new clipboard/DOM regressions bring browser
coverage to 16 tests; artifact checks verify the deferred script at root/subpath
mounts. Native browser/clipboard interaction remains unverified due to unavailable
browser access and missing computer-use permissions. No Slug library defect or
new server-side capability was needed.


Push run 46174463766 publishes the website copy controls successfully using the
existing v0.5.0 release. Artifact checks pass and all 23 public HTTPS files match.
Native browser hover/clipboard verification remains unavailable; no runtime or
library change was needed.
