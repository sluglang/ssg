# Slug development friction log

Record difficulties encountered while implementing this project in Slug.
Include the smallest useful example or diagnostic, the practical impact,
the resolution, and any remaining library requirement. Distinguish mistakes
in application code from library gaps and platform behavior. Add future
entries as issues arise, including resolved issues.

Also record library improvement suggestions and observed or suspected defects.
Keep evidence, reproduction status, and workarounds explicit; distinguish
documented limitations from behavior that violates a contract.

## 2026-11-25 — Initial generator (milestones 0–1)

Environment: existing `$SLUG_HOME/target/release/slug`, reporting
`slug-vm 0.1.0 (full build)`. Inspected source checkout:
`8b2cbd83991b4e718050dedd0cdf91570890f410`.
This identifies inspected sources, not necessarily the binary's build revision.

### TOML values require narrowing before nested access

**Encountered:** The first test attempted
`toml.parse("[site]\ntitle = 'Test'").site.title`.
Compilation failed with `operator [] does not accept Toml|nil and str`.

**Cause and impact:** A parsed table's values have the recursive `Toml`
union type, and a key lookup can return nil. Knowing the input string's
shape does not narrow that result automatically. This was a caller error,
not evidence of a runtime defect.

**Resolution:** For the parser contract test, compare the complete parsed
structure with `{site: {title: "Test"}}`. Production configuration code will
need explicit shape/type validation before using nested properties.

### Text search API was assumed instead of verified

**Encountered:** Initial test assertions referred to `slug.string.find`.
Source inspection showed that it is not an exported API; this was corrected
before those assertions were successfully compiled and run.

**Cause and impact:** Familiar convenience names are easy to assume, and
a private `findRaw` declaration is not a public text-search function.

**Resolution:** A small test helper converts both strings with
`slug.string.toBytes` and calls the verified `slug.bytes.find` export.
Its result is a byte offset; these tests only check whether a match exists.
Verify exports before writing calls.

### Temporary directories can contain symbolic-link ancestors on macOS

**Encountered:** Five filesystem tests failed with
`symbolic links are not supported: /var`. The filesystem library returned
temporary paths under `/var/folders`; macOS uses a conventional `/var`
symbolic link. The generator deliberately rejects symbolic-link ancestors.

**Resolution:** A test run with `TMPDIR=/private/tmp` confirmed the cause.
The test-only `temporaryProject` helper now uses the `/private/var/...`
spelling when the expected macOS paths exist. The ordinary documented test
command passes without an environment override. Application input checks
still reject symlinks.

**Remaining requirement:** A public canonical-path API would avoid a
platform-specific spelling in tests. Canonicalization alone would not
provide protection against concurrent hostile filesystem changes.

### Markdown has no public document transformation contract

**Found during audit, not a runtime failure:** The public Markdown module
exports `toHtml`. Internal block/inline parser helpers exist, but there is
no verified public full-document parse/transform/render API.

**Impact:** Source-relative link rewriting, link validation, heading IDs,
tables of contents, and code-block transformations need a stable document
representation. Implementing these against internal details would couple
the generator to the parser.

**Current decision:** Use safe rendering for milestone 1 and leave authored
links unchanged. Record the public document API requirement for milestone 4;
do not rewrite rendered HTML with regular expressions.

### TOML syntax in the brief exceeds the installed parser's subset

**Found during audit and confirmed by a contract test:** The brief uses
`[[menus.main]]` and `[[platforms]]`. The installed TOML parser rejects
arrays of tables with a `toml.parse` error.

**Impact:** Those configuration/data examples cannot be consumed as written.
The parser also documents unsupported floats, dates/times, multiline strings,
and nondecimal integers.

**Current decision:** Configuration remains a later milestone. Before adding
menus/data, either obtain the needed upstream TOML support or document an
explicit alternative using supported arrays and inline tables. No parser or
runtime changes were made.

### Mustache needs additional validation for future custom templates

**Found during audit, not an encountered build failure:** Missing partials
render as empty text, and the public rendering API has no recursion-depth
option.

**Impact:** That behavior does not supply the brief's required diagnostics
for missing partials or bounded recursive expansion.

**Current decision:** The built-in template uses no partials. Milestone 3
must supply validation and recursion bounds before accepting custom partials.

## Verification after resolving initial implementation issues

All 15 Slug tests passed, including parser/rendering contracts, deterministic
rebuilds, binary assets, route collisions, and preservation of previous output
after validation or rendering errors:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Both example sites also built repeatedly with identical file hashes. CLI
checks verified argument failure exit codes and rejection of project, asset,
and output symlinks. See [the capability audit](library-capabilities.md) for
the broader inventory and current limitations.

## 2026-11-25 — Site configuration increment

This increment added typed SiteConfig values, TOML metadata/path validation,
CLI overrides, and the non-clean URL mode. No runtime rebuild or native
library changes were needed. The following issues were encountered while
writing and compiling the Slug implementation.

### Entrypoint arguments require the exact list or map annotation

**Encountered:** I annotated the CLI entrypoint as
`val main = fn(args:list<str>):num { ... }`. Compilation failed with
`invalid_entrypoint`: an entrypoint parameter must be annotated exactly
`list` or `map`.

**Cause and impact:** The more specific collection annotation is valid for
ordinary helper functions, but not for the runner's entrypoint contract.
This was an application mistake against the documented rule.

**Resolution:** Keep main(args:list) and use list<str> on the ordinary
cli.parse helper. The standard CLI and test commands then compiled.

### Appending a concatenated string needs explicit grouping

**Encountered:** The warning accumulator used
`warnings = warnings :+ "$source: ignoring unknown property " + prefix + key`.
The compiler reported `operator + does not accept list<str> and str`.

**Impact:** Combining append and concatenation in one expression did not
group as I intended. The warning text must be constructed before appending it.

**Resolution:** Write
`warnings = warnings :+ ("$source: ignoring unknown property " + prefix + key)`.
This was an expression-grouping mistake, resolved without changing the
language or weakening the type annotation.

### Imported-type diagnostics obscured the source module's compile error

**Encountered:** When site.slug imported the new configuration module and
annotated a return value as configuration.SiteConfig, the CLI reported
`unknown_type`: `type prefix configuration is not a module binding`.
That message initially pointed at the imported type annotation rather than
the warning-expression error inside config.slug.

**Investigation:** Running the source module directly exposed the actionable
`type_mismatch` diagnostic at the append/concatenation expression:

```sh
"$SLUG_HOME/target/release/slug" src/ssg/config.slug
```

**Resolution:** Fix the source expression first. The existing qualified
type annotation then compiled unchanged. The imported structural record
type itself worked.

**Potential upstream improvement:** Preserve the underlying imported-module
compile diagnostic when resolving qualified exported types. This observation
is recorded here; no upstream change or minimal compiler-only reproduction
has been made.

### Verification

All 28 Slug tests pass. They cover defaults, metadata preservation/rendering,
configuration shape/type failures, strict-mode overrides, source-aware TOML
errors, path overlap, custom output ownership, non-clean routes, and failed
build preservation:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured
```

All three examples were built twice with identical SHA-256 file snapshots.
A separate CLI fixture ran from another working directory, selected a nested
TOML file, applied output/strict overrides, and checked warning/error exit
behavior, symlink rejection, non-writing check, and output preservation.
`git diff --check` passed. Frontmatter, page metadata, section inheritance,
and a complete pre-render route registry remain unimplemented.

## Library suggestions and suspected defects

Track these alongside coding difficulties. For each new finding, record
the component and inspected version, expected versus observed behavior,
a reproduction or source evidence, impact on SSG, current workaround,
suggested change, and verification status. Add an upstream issue link only
if one has actually been filed.

A documented limitation or missing feature is a library suggestion, not
automatically a defect. Label suspected defects until a focused reproduction
establishes the mismatch. Proposed API names are suggestions, not available
exports.

### Suggestions identified so far

| Component | Suggestion and concrete need | Evidence/status | Current approach |
|---|---|---|---|
| Markdown | Provide a stable public document parse/transform/render API, including headings, link/image destinations, code blocks, and plain text. This enables routing-aware link rewriting, fragment validation, TOCs, and search. | Inspected public exports expose toHtml; internal parser helpers do not establish a supported complete-document contract. Needed for milestone 4. | Render safely and leave authored links unchanged. |
| TOML | Support arrays of tables so the brief's menus and structured-data examples work directly. | The installed parser documents this limitation; a contract test verifies that [[menus.main]] throws toml.parse. Feature request, not a parser defect. | Defer menus/data; consider supported arrays of inline tables as an explicit alternative. |
| Mustache | Offer explicit missing-partial errors and a configurable recursion bound for custom templates. | Inspected render contract allows missing partials to render empty and exposes no recursion-depth option. These options are suggestions; no recursive-template stress test has been run. | Use a built-in template without partials; plan application validation before enabling custom templates. |
| Filesystem/path utilities | Provide canonical path resolution with clear symlink semantics; consider directory-relative containment operations for stronger guarantees. | Temporary paths through macOS /var required a test-specific physical spelling. Current ancestor stat checks are not a guarantee against concurrent filesystem mutation. This is a capability request. | Reject application symlinks; resolve the known macOS spelling only in test scratch paths. |
| URL utilities | Provide a reusable parse/resolve/component-encoding contract with documented query, fragment, and Unicode behavior. | The current application implements a restricted root-hosted URL metadata check and ASCII route filenames; a general installed URL API has not been established by this audit. Further library discovery is required before proposing a new module. | Restrict supported URLs explicitly; defer base paths and component encoding. |
| String utilities | Consider a public string-search helper with explicit offset semantics. | Initial code mistakenly assumed string.find; inspected exports did not provide it. bytes.find is available. Lower-priority convenience suggestion. | Convert strings to UTF-8 bytes for test-only existence checks; do not confuse byte offsets with Unicode scalar indices. |

### Suspected defect: imported-type errors can hide source compilation failures

**Component:** Module loading / qualified exported-type diagnostics in the
configured release runner. Inspected source revision is recorded above.

**Expected:** When an imported module fails to compile, its underlying
source error remains visible through a qualified type reference.

**Observed:** The site.slug annotation configuration.SiteConfig produced
unknown_type with “type prefix configuration is not a module binding”.
Running config.slug directly instead reported the actual expression
type_mismatch. Fixing that expression made the unchanged qualified type
annotation work. See the configuration increment entry for the expressions
and exact diagnostic command.

**Impact/workaround:** The message directed investigation toward a valid
type import. Compile the imported source directly to find its first error.

**Suggestion:** Preserve and surface the imported compilation failure as
the cause of the qualified-type diagnostic.

**Status:** Observed in this application; suspected diagnostic defect.
A minimal isolated reproduction and comparison against the language's
diagnostic contract remain to be done. No upstream issue has been filed.

## 2026-11-25 — Frontmatter, page metadata, and drafts

Implemented typed SourceDocument/Page/SiteModel contracts, TOML headers,
validated page metadata, draft/hidden semantics, and flat navigation ordering.
The installed runtime and clutches were sufficient; no installation, rebuild,
or native changes were made.

### Nullable search offsets cannot be compared before narrowing

**Encountered:** A navigation-order assertion directly compared two results
from the test find helper. Compilation reported `operator < does not accept
num|nil and num|nil` in tests/content.slug.

**Cause:** The byte-search helper returns nil when a link is absent. A test
expectation does not prove existence to the type checker. This was a caller
mistake, not a compiler or library defect.

**Resolution:** Store both offsets, explicitly check both are non-nil, compare
inside that branch, and fail the test with a useful message otherwise.

### CRLF header extraction dropped a significant terminating newline

**Encountered:** The BOM/CRLF extraction test failed with SSG-CONTENT-002,
`page.md:2:15: expected the end of the line`. The underlying toml.parse
failure was at line 1, column 15 of the extracted header.

**Cause:** Joining the lines before the closing delimiter omitted the final
newline. For CRLF input this left the last header line ending in a bare CR,
rather than CRLF. The application had changed valid source into invalid TOML.
This was an SSG extraction defect, not a TOML parser defect.

**Resolution:** Preserve the newline before the closing delimiter. Both LF
and CRLF headers now parse, and the Markdown body retains its original line
endings. Regression tests cover BOM/CRLF, empty headers/bodies, malformed
TOML, and document-relative error coordinates.

### Library suggestion: reusable stable sorting for records

**Component/evidence:** Installed slug.core sources export
slug.string.sort(list<str>). Searching exported sort declarations under the
core module sources did not establish a generic comparator-based sort in
slug.std. This observation is scoped to the inspected core modules, not an
exhaustive claim about all possible clutches.

**Need:** Navigation sorts Page records by optional numeric order, then title,
then source path. Sorting strings alone does not directly express that contract.

**Proposed capability:** A pure stable sort over arbitrary list elements with
a caller-supplied comparator, documented comparison/tie semantics, and no
mutation of the input. This is a suggested API contract, not an installed export.

**Current workaround/status:** An application-owned insertion sort prepares
visible navigation once per output plan. Focused tests verify order, ties,
hidden exclusion, and active links. This is a library improvement suggestion,
not a defect or a measured performance bottleneck. Larger-site profiling
remains a later milestone. No upstream issue has been filed.

The existing public Markdown document/heading API suggestion remains relevant
for replacing the simple title scan. No new library or runtime defect was
confirmed during this increment.

### Verification

All 42 Slug tests passed:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

The following example commands also passed. Each example was built twice
with identical SHA-256 file snapshots; check left output unchanged:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/configured --drafts
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured --drafts
```

The configured example produces three normal pages and four when drafts are
included. A subsequent normal build restored the original production snapshot
and removed draft output. Hidden pages remained accessible without navigation
links. A separate CLI fixture from another working directory verified
BOM/CRLF metadata, build.drafts configuration, source line diagnostics,
failure exit codes, and preservation of the previous output.

`git diff --check` passed. Section inheritance, route overrides, aliases, and
complete registry validation before rendering remain the next work.

## 2026-11-25 — Sections, inheritance, and the route registry

Milestone 2 is complete. Added typed Section/Defaults/Route/Registry contracts,
section.toml parsing, template provenance/inheritance, explicit routes, alias
reservations, and registry validation before rendering. Existing native APIs
were sufficient; no runtime or clutch changes were made.

### Template inheritance needed separate selection and rendering checks

**Difficulty:** Rejecting every custom template name during configuration or
page parsing prevented useful inheritance tests and prevented a page from
overriding an ancestor's custom template back to the built-in default.

**Resolution:** Validate declaration names, resolve defaults from site through
root/ancestor/immediate sections and the page, and retain the supplying source.
After registry validation, fail planning only for included pages whose selected
template cannot currently render. Valid unused/custom names do not pretend to
render; check/build reports SSG-TEMPLATE-002 with the supplying file.

**Status:** Application architecture adjustment, not a Slug or Mustache defect.
All precedence layers and overrides are covered by focused tests. The earlier
missing-partial and recursion-validation suggestions remain relevant to milestone 3.

### Application pipeline defect: collision checks happened after rendering

**Evidence:** The previous site.plan rendered Markdown before validating output
collisions. Publication was protected, but a rendering-limit failure could hide
an actionable duplicate-route error. Aliases also needed namespace reservation
without having generated file contents.

**Resolution:** Discover asset destinations, build/validate all page/alias/asset/
built-in reservations, then validate template support and read/render contents.
The plan exposes the complete registry independently of actual generated files.
A regression combines a duplicate route with an over-depth Markdown document
and verifies SSG-ROUTE-002 is reported first and previous output is unchanged.

**Status:** Confirmed application ordering issue from code inspection, now fixed.
No library defect or destructive publication was involved.

### Section discovery needed directories as well as files

**Difficulty:** The application's file-only walker could not represent genuine
empty sections. Adding directory records also risked treating newly created
parents of nested output paths as source sections on the next build.

**Resolution:** io.scan returns files and directories from one traversal;
io.walk preserves its existing file-list interface. Section discovery skips
incidental parents of excluded output/config/input paths unless retained
source files or directories justify them. A regression compares complete
section models before and after nested-output publication, then confirms real
source siblings and empty sections still participate.

**Status:** Application discovery issue identified during implementation review
and fixed before completion. Not a filesystem-library defect.

**Library suggestion:** Consider a pure Slug recursive filesystem traversal
helper returning both files and directories, with deterministic ordering,
a caller-supplied pruning policy, and explicit symlink behavior. Installed
fs.list/stat already provide the required primitives; no native extension is
needed for this basic contract. Keep SSG's reserved-directory rules outside
such a reusable helper. This is a proposed capability, not an installed API;
no upstream implementation or issue has been created.

### Potential application portability defect: case-only output conflicts

**Evidence:** Previous exact-string output comparisons did not account for
case-insensitive destination filesystems. Different logical routes could
therefore address the same physical destination on some hosts. No prior
accidental overwrite was reproduced.

**Resolution:** Conservatively reject ASCII case-only output conflicts, including
file/directory prefixes, while preserving public route spelling. Tests cover
page routes and synthetic asset manifests without relying on the test host's
case sensitivity. Collision diagnostics retain both producing sources.

**Status:** Portability risk found through code inspection and addressed in the
application. No claim of a Slug string/filesystem defect.

No new Slug syntax, type-checking, or runtime defect was encountered in this
increment. Existing tests that expected unsupported sections, route metadata,
or custom-name selection were updated to the new supported stage contracts;
unsupported rendering and malformed values retain focused failure coverage.

### Verification

All 61 Slug tests passed:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

All standard example checks/builds passed, with two builds per example producing
identical SHA-256 file snapshots and check leaving output unchanged:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured --drafts
```

The configured about page now publishes at /project/about/ and reserves its
old /about.html and /about-us/ paths without emitting redirects. A normal
build after the draft build restored the original production snapshot.
A separate CLI fixture from another working directory exercised all inheritance
overrides, a nested output directory, warnings/strict errors, section syntax
locations, unsupported-template provenance, section-file symlink rejection,
and duplicate-route priority ahead of rendering, preserving previous output.

`git diff --check` passed. Custom template rendering, partial validation,
hierarchical navigation, explicit menus, and structured data are next.

## 2026-11-25 — Custom templates and hierarchical navigation

Added selected layout/partial loading, strict dependency validation, custom
home/documentation layouts, and hierarchical navigation with breadcrumbs,
section listings, and section-scoped previous/next. The installed Mustache
and filesystem APIs were sufficient; no runtime/native changes were needed.

### Record-typed values are not extensible maps

**Encountered:** Extending a typed Summary with `summary + {children: ...}`
failed with type_mismatch: a record merge sets only fields listed by the
record type. Trying a `val fields:map = summary` binding also failed; an
explicit map<str, any|nil> annotation did not convert a record into a map.
An intermediate open-map implementation additionally failed when assigning
an any|nil order lookup to num|nil: annotations do not narrow values.

**Cause:** The installed record-types reference explains that record values
may be maps or structs. A record type does not conform to a concrete map
annotation, and record merges cannot introduce unspecified fields. This is
intended language behavior, not a compiler defect. Nullable order/sequence
fields also require accurate types and explicit narrowing.

**Resolution:** Use dedicated recursive Node, Summary, SectionInfo,
SectionContext, Breadcrumb, Context, and Tree contracts. Construct node and
presentation values explicitly, and use copy only to update declared flags
and children. Navigation Node contains list<Node>; that recursive structural
alias compiles and works in the installed runtime. Presentation maps are
created as literals, with any|nil values where the root context contains
missing previous/next summaries.

**Documentation suggestion:** Add an application example showing the record/
map boundary and explicit construction of a presentation map from a typed
record. The relevant installed source is
$SLUG_HOME/docs/language/record-types.md (Conformance and Merging). No new
conversion API or language change is assumed or requested by the application.

### Optional chaining was an unsupported syntax assumption

**Encountered:** A test used `context.previous?.source` and failed to compile
with `expected ?? or ???`. This was a caller mistake: optional chaining is
not part of the verified Slug syntax used by this application.

**Resolution:** A small test helper explicitly matches nil versus Summary
before accessing source. Production sequence code already uses nilable
Summary values and guarded access. No runtime change was made.

### Imported-type diagnostic weakness reappeared

While navigation.slug had its record/map compile error, importing render.slug
reported `type prefix navigation is not a module binding` at a qualified Tree
annotation. Running navigation.slug directly exposed the actual type mismatch.
This matches the previously recorded suspected diagnostic defect. The valid
qualified type references worked after fixing the source module. A standalone
compiler-only reproduction/upstream issue still has not been created; retain
the suspected status rather than treating type imports as unsupported.

### Mustache's empty strings are truthy

**Found during API inspection:** Both empty strings and empty maps are truthy
in the installed Mustache contract. Testing `{{#url}}` would not distinguish a
section without a landing page from a real link.

**Resolution:** Navigation nodes and breadcrumbs carry explicit has_page flags.
Built-in and example templates use those booleans for link generation. HTML
checks confirm there are no empty href attributes or fabricated landing-page
links. This is documented template behavior, not a Mustache defect.

### Missing-partial and recursion gaps now have an application solution

**Evidence:** The installed parser exposes partial/parent references, nested
section/block nodes, and parent block arguments. Contract tests cover those
shapes. The renderer itself still ignores missing partials and has no public
recursion-depth policy option.

**Resolution:** Prepare one catalog per build and validate all reachable
references, including inactive branches and unused parent block arguments,
before Markdown/template rendering. Reject cycles; cap files, text size,
parsed nesting/nodes, dependency depth, and repeated graph visits. Validate
layout/partial names, regular files, and ancestor symlinks. Syntax errors retain
source/parser line/cause. Unused templates are not loaded, and dependencies
are reread on the next build rather than cached across builds.

**Tradeoff/limit:** Data-terminating recursive partials are also rejected.
The generator supplies escaped navigation_html for complete menus, plus a
structured navigation tree for custom finite-depth markup. Syntax parsing
occurs before the application's parsed-node nesting checks, so these limits
are not a complete sandbox for hostile author templates. Final output and
aggregate site memory remain unbounded.

**Library suggestion:** Document/standardize the parsed node/dependency schema
or expose a public reference-inspection API, ideally with reference source
positions. SSG currently verifies and tests the installed representation;
future representation drift should fail contract tests rather than silently
weaken dependency validation. Existing suggestions for a strict missing-partial
policy and bounded parse/render options remain useful. These are proposed
capabilities, not installed exports, and no upstream issue was filed.

### Verification

All 83 Slug tests passed:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Coverage includes layout fallback/override, empty layouts, nested partials,
parent blocks, delimiter changes, escaping, malformed/missing dependencies,
cycles, repeated expansions, file/nesting/depth limits, partial reloads,
source diagnostics, hierarchy ordering, active/ancestor flags, breadcrumbs,
hidden/draft landing rules, lightweight summaries, sequences, and rebuilds
that remove empty branches. Registry-before-render and failure-preservation
regressions remain green.

All example checks/builds passed, with repeated SHA-256 snapshots identical
and check leaving output unchanged:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured --drafts
```

The documentation example now has four pages with distinct home/documentation
layouts, nested partials, and a Reference section without an index page.
HTML inspection verified one H1 per page, balanced nested lists, nonempty
link targets, active links, section-scoped sequence links, and no fabricated
Reference landing URL. A separate CLI fixture from another working directory
verified custom template roots, inheritance, symlink rejection for both layouts
and partials, missing/syntax/cycle diagnostics, non-writing check, deterministic
rebuilds, and preservation of previous output after failures.

`git diff --check` passed. Explicit menus and structured data remain the next
milestone-3 work; their context fields are currently empty placeholders.


## Menus and structured data — 2026-11-26

Implemented named ordered menus and nested JSON/TOML template data. Menus resolve
published page sources through the registry, validate generated/external URLs,
retain declaration order, and expose per-page active flags. Data is loaded once
per plan, with independent namespace reservations, strict parsing, resource limits,
and source-aware failures before template preparation or Markdown rendering.
The documentation example now exercises main/footer menus, TOML release data,
and a JSON platform array. No runtime, native clutch, or environment changes
were required.

### TOML arrays of tables remain a documented limitation

**Component/evidence:** slug.fmt.toml accepts arrays of inline tables but rejects
[[menus.main]] and [[platforms]]. Regression tests retain the rejection and
parser source location. This was already established in the capability audit;
it is not a newly observed parser defect.

**Impact/resolution:** Use [menus] with main = [{label = "Home", page =
"index.md"}] and inline-table arrays for TOML record lists. JSON also supports
a top-level array without a wrapper. The guides document the different data
lookup paths. Do not partially emulate unsupported TOML syntax.

**Library suggestion/status:** Upstream arrays-of-tables support would allow the
brief's original syntax and improve authoring large record lists. Proposed,
not implemented or filed upstream; the supported alternative completes this task.

### Recursive aliases cannot be runtime match constraints yet

**Component/evidence:** A match arm values:Values in nested data insertion raised
invalid_match. Values is map<str, json.Json>, whose Json alias is recursive.
The installed nominal-types reference explicitly says recursive types are not
yet runtime-checkable; static recursive annotations remain supported.

**Impact/resolution:** Match values:map, retain typed Json/Values function
boundaries, and validate namespace ownership separately before insertion.
The full suite verifies nested structures and scalar/null preservation. This
is a documented language limitation, not a confirmed defect. A future runtime
recursive-type constraint capability could remove this narrowing workaround.

### Optional map lookups require explicit narrowing

**Component/evidence:** Tests indexing config.menus["main"][0] failed semantic
checking because the first lookup is list<Declaration>|nil. Matching menus
and indexing a list are separate narrowing steps.

**Resolution:** Retain the lookup result with ?? [] before indexing and assert
its contents. No casts, invented APIs, or runtime changes were needed. This
is expected nilability checking, not a compiler defect.

**Library suggestion/status:** In the inspected slug.std/core surface, contains
is list-oriented. A documented map-key-presence helper would make it easier
to distinguish an absent key from a present null value. keys plus list contains
works today. Namespace ownership still needs separate tracking because file
payloads must not merge with directory namespaces. Proposed only; no claim is
made about unrelated clutches and no upstream issue was filed.

### Strict JSON behavior and a test escape mistake

**Component/evidence:** parseStrict correctly detects duplicate decoded keys,
including "body" versus a JSON Unicode escape for its first letter. The initial
raw Slug test literal accidentally used two backslashes, creating a literal
backslash in a different JSON key; that fixture correctly did not collide.

**Resolution/status:** Correct the fixture to one JSON escape in the raw literal.
The escaped-key duplicate test now passes. This was a caller/test mistake;
no JSON parser defect was observed. Separate malformed/nested/null-first duplicate
fixtures also pass. The exported Json union represents parsed TOML values
without a serialization roundtrip.

### Application validation and remaining gaps

Menu parsing reports one-based entry properties, rejects unknown fields in
strict mode, and warns in non-strict mode. Missing/excluded draft targets and
alias-only paths fail before publication; explicit hidden-page targets work.
URL validation intentionally uses a limited ASCII host/path policy rather than
claiming full standards compliance. A public URL parser/encoder remains a useful
library suggestion from the earlier audit; no external library was installed.

Data namespace reservations precede parsing and do not depend on truthiness:
JSON/TOML duplicates and file/directory prefixes conflict even after null,
false, zero, empty strings, or object payloads. JSON has a parser depth guard;
TOML depth is checked after parsing because no parser depth option is exposed.
A TOML bounded-parse option remains a proposed library improvement, not an
installed API or a newly confirmed defect. Final rendered output and aggregate
site memory are still not bounded by the input catalog limits.

### Verification

All 100 Slug tests passed (17 new menu/data tests):

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

All example checks/builds passed, followed by repeated SHA-256 comparisons:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/minimal
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/configured
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/configured
```

HTML inspection verified declaration-order menus, active links, main/footer
regions, nested release/platform values, and no empty hrefs. A temporary CLI
fixture run from another working directory verified nested configuration/custom
input roots, page route overrides, escaped data, strict/non-strict unknown menu
fields, unsafe URLs, missing targets, malformed TOML, namespace collisions,
file/ancestor data symlinks, deterministic rebuilds, and previous-output
preservation on each failure. Check did not create output parents. Milestone 3
is complete; Markdown document API availability gates milestone 4.

Final whitespace and changed-document link checks passed. A broader repository
link scan also found pre-existing unresolved references in the supplied brief
(concurrency.md, ../getting-started/installation.md, and concurrency-diagram.svg);
the brief was left unchanged.


## Updated standard library and Markdown tree — 2026-11-26

**Installed source:** b2f13fd4 (typed Markdown documents), following 5e607a05
(std key checks and stable sorting). Verified installed module signatures,
public documentation, upstream contract tests, and the local implementation
support matrix. Used the existing release runner throughout; did not build,
install, substitute a binary, or stage native libraries. Source revision is
recorded separately from binary provenance.

**Resolved gaps:** slug.text.markdown now exports typed Document/Node/Span,
parse, transform, render, and toText. The public API supplies the document
contract previously blocking milestone 4. Source/reference spans survive
Unicode/CRLF input, and typed copies retain original provenance. std.hasKey
now distinguishes absent keys from present nulls; std.sort is a stable generic
comparator sort. The previous suggestions for these capabilities are resolved
in this installation. Application namespace ownership still remains independent
of payload values. No general sorting refactor was needed for this update.

**Implementation:** Page HTML now comes from render(parse(source)), using only
the public module. Four application contract tests cover representative parity
with toHtml, typed link/heading transforms, input immutability, reference
provenance, plain-text extraction, constructed-tree safety, byte/output limits,
callback errors, null-valued keys, stable sort ties, and unchanged sort inputs.
Link rewriting, heading ID generation, and TOC policy remain the next SSG work.

**Struggle/diagnostic:** The first expected HTML fixture used a raw single-quoted
Slug string with literal backslash-n sequences. The rendered HTML correctly had
newlines, so assertEqual failed. Changed the expectation to concatenate actual
newlines. This was a test-authoring mistake, not a library defect. No new
confirmed or suspected library defect was observed in this audit.

**Verification:** All 104 tests passed with:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Ran check and build for examples/minimal, examples/documentation, and
examples/configured using the documented CLI commands. SHA-256 comparisons
verified that checks leave output untouched, tree rendering produces exactly
the previous example bytes, and repeated builds are deterministic. No checks
required an environment change. The capability audit and implementation plan
now mark the public document API dependency resolved.


## Source-relative Markdown links — 2026-11-26

**Implementation:** Added ssg.links classification and immutable typed rewrites
for source-relative .md links. Resolve paths lexically against the source parent,
allowing dot/parent components within content, and use the complete registry for
published route overrides and clean/.html mode. Preserve query/fragment suffixes.
Generated root paths must identify real pages, global assets, or built-ins;
alias reservations and excluded drafts are rejected. Other relative assets fail
explicitly pending content-local asset publication. External/other URI schemes
remain under the existing safe renderer policy; no network requests occur.

**Diagnostics:** ssg.link / SSG-LINK-001..003 retain origin, decoded URL, body span,
and frontmatter-adjusted line/column. Reference links point at their occurrence.
The plan prepares every included page tree before rendering any page template.
Standalone render calls accept an optional prepared tree and otherwise retain
their plain parse/render behavior. No runtime/library changes were needed.

**Slug experience:** The verified typed enum matching, payload copy, nilable map
narrowing, and transform callback APIs worked on the first implementation pass.
No new compiler/runtime/library defect or workaround was encountered. Keeping
source-path normalization separate from filesystem configuration normalization
was necessary: configuration deliberately rejects all parent components, whereas
Markdown sibling/parent references must permit bounded traversal. A pure lexical
resolver avoids filesystem reads outside the already validated discovered model.

**Remaining library suggestions/gaps:** General URL component parsing/encoding
is still a separate capability; this increment deliberately retains the tested
ASCII local-path policy and does not decode percent escapes. No library was
installed or API invented. Heading policy, fragment existence, and content-local
asset publication remain application work rather than parser defects.

**Verification:** All 112 tests passed with the configured release runner:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Eight new tests cover classification, route overrides, .html mode, self/parent/
sibling references, hidden/draft/alias targets, nested formatting/tables/references,
inert code, CRLF/Unicode provenance with frontmatter, root escapes/encoded paths,
generated image/global-asset validation, renderer scheme safety, non-writing
planning, target removal, and preservation of previous output without staging.
The documentation example now contains source-relative forward/sibling/parent
links. Content-local assets and fragment validation are explicitly unfinished
checklist items, rather than being marked complete with this slice.

CLI checks/builds passed for all three examples with unchanged output after
check and identical SHA-256 snapshots after repeated builds. HTML inspection
confirmed the new documentation links. A temporary nested-config fixture run
from another working directory verified route overrides, preserved suffixes,
non-writing check, source-location failure exit, and unchanged published output
after removing a target. Whitespace and changed-document prose link checks
passed. The first link-check script also scanned fenced example Markdown as
repository links; excluding fenced code corrected that verification script.


## Referenced content-local assets — 2026-11-26

**Implementation:** Referenced local images/downloads now preserve their path
relative to content in output and rewrite to root-hosted URLs, including exact
query/fragment suffixes. Shared references are deduplicated across pages and
images/links. Included pages opt files into publication; root URLs and menus
can use those outputs but do not publish files by themselves. Unreferenced
files and draft-only references are omitted. Rebuilds refresh bytes and remove
stale copies through the existing owned/staged output mechanism.

**Containment/model:** SiteModel.files retains io.scan's discovered file list.
Asset eligibility requires membership in that snapshot, a regular-file stat,
ancestor symlink validation, and the existing local ASCII/traversal policy.
Hidden/excluded paths, section.toml, slug.toml, and Markdown sources cannot be
copied through relative image/asset references. New files require rediscovery;
existing files are read fresh. stat checks the 8 MiB asset cap, and bounded
io.read checks again when loading bytes. Missing/ineligible assets use
SSG-LINK-003 and oversized assets SSG-LINK-004 with the referring source span.
Filesystem/symlink/read-time errors retain existing diagnostics.

**Planning adjustment:** Page/global collisions are checked before parsing.
Data and template preparation retain their early checks. Parsed pages then
supply the local asset catalog, the complete registry validates every output,
and menus resolve before link rewriting/HTML rendering. This is necessary so
root links and menu URLs can see local assets regardless of page order. Local
collisions cannot be checked until references are parsed. Identical source/
destination pairs share a copy even when configured global assets overlap
content; distinct sources still collide. Documentation records this order.

**Struggles/test corrections:** The Slug implementation compiled and existing
112 tests passed on the first pass. During CLI verification, an assertion
expected the root page's missing-file location, but deterministic discovery
visited guide/index.md first; the actual frontmatter-adjusted line 6 was correct.
The fixture was corrected. A collision fixture used url='/guide/file.bin',
which the established route policy rejects before registry collision checks.
Changed it to a valid trailing-slash route that conflicts physically with the
asset file. Three focused unit cases were similarly corrected to valid .html
routes, and all collision cases now assert SSG-ROUTE-002 specifically to prevent
an unrelated validation failure from satisfying the test. These were fixture
mistakes, not compiler/library defects.

**Library suggestions/status:** No new confirmed or suspected library defect
was found. Existing fs.stat/ancestor checks and bounded reads were sufficient.
Race-resistant filesystem containment and general URL encoding remain previously
recorded capabilities for future consideration; neither was invented or installed
for this slice. Individual asset bounds do not imply aggregate build memory
bounds. Heading policies and fragment validation remain application work.

**Verification:** All 120 tests passed (eight new asset tests):

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Coverage includes byte-identical binary copies, route overrides, preserved
suffixes, references/shared copies, root URLs/menus, draft/code-only exclusion,
page/alias/global/built-in/prefix/case-only collisions, hidden/config/reserved
files, traversal, size limits, stale discovery, missing files, refresh/removal,
and previous-output preservation without staging. The documentation example
uses one shared SVG as a local image and download.

All three example check/build commands passed; checks left output unchanged
and repeated builds had identical SHA-256 snapshots. The example diagram's
published bytes match its source. A temporary nested-config fixture from
another working directory verified binary bytes, suffixes, non-writing check,
frontmatter source locations, final-file and ancestor symlink rejection,
collision failure preservation, and stale asset removal. All commands used the
existing configured release runner; no runtime/environment changes were made.

Whitespace checks passed for staged and unstaged changes. Changed-document
prose links passed after the checker stripped URL query/fragment suffixes before
filesystem lookup. The SiteModel.files addition and custom-model migration are
documented in the content and asset guides.


## Heading anchors, fragment checks, and TOCs — 2026-11-26

**Implementation:** Added ssg.headings to prepare typed heading IDs, nested TOCs,
and per-page ID catalogs before any cross-page fragment validation. The public
Markdown transform and toText APIs extract decoded labels and preserve spans.
IDs default on, use the brief's -2 duplicate suffix convention, and avoid all
previously assigned IDs, including natural suffix names. TOCs include all levels,
nest under the nearest preceding lower level, and expose title/level/id/url/
children plus has_toc and escaped toc_html. Built-in and documentation layouts
render the generated TOC. markdown.heading_ids=false disables IDs/TOCs/page
fragment checks; known document/asset target validation still runs.

**Unicode/API discovery:** Installed string.lower/isLetter/isDigit/isSpace are
explicitly ASCII-only, so using their names as evidence of Unicode case folding
or categorization would be incorrect. The documented policy lowercases ASCII,
collapses ASCII punctuation/controls and a fixed Unicode separator set, preserves
other non-ASCII scalars, and does no normalization/transliteration/case folding.
Tests distinguish precomposed and decomposed spellings and preserve non-ASCII
uppercase characters. bytes.toHex/fromHex plus UTF-8 conversion implement
fragment encoding and strict one-pass decoding without inventing URL APIs.

**Validation:** Markdown same-page, query/fragment, source-relative, and root-page
links resolve against every included page's headings after route rewriting.
Nonempty fragments match decoded exact IDs case-sensitively; malformed escapes,
invalid UTF-8, and missing IDs use SSG-LINK-005 with original occurrence spans
and frontmatter-adjusted line/column. Named-menu page URL fragments use the same
rules with SSG-MENU-003 and one-based configuration properties. Asset/external
fragments are not heading fragments. Empty fragments are valid. IDs supplied
only by templates/raw HTML and browser text-fragment directives are outside
this heading index. No network requests or code execution were introduced.

**Struggles/diagnostics:** Initial regression failures were expected behavior
changes: exact <h1> output now has an id attribute, an old context test expected
toc=[], a configuration test expected heading_ids=true to be unsupported, and
several existing successful-link fixtures used nonexistent #intro/#later/#top
placeholders. Updated output/context/feature expectations and added real target
headings to those fixtures. Did not weaken fragment checking to preserve the
placeholders. After those updates all existing tests passed. No new compiler,
runtime, Markdown, or byte-library defect was observed, and no environment
change or runtime/clutch installation was needed.

**Library suggestions/status:** Reusable UTF-8 URL component encode/decode helpers
would reduce application duplication. Full Unicode normalization/case folding
could support a different future ID policy, but the inspected core APIs do not
provide that contract and the current policy deliberately does not imply it.
These are suggestions, not defects or installed exports; no upstream changes
or issues were created. A future ID-policy change needs migration consideration
because published fragment URLs are part of the site contract.

**Verification:** All 132 tests passed (12 new heading/fragment/TOC tests):

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

New coverage includes Unicode scalars/separators/encoded URLs, decomposed text,
fallback/duplicate/natural-suffix IDs, setext and quoted headings, inline label
extraction/escaping, nested/skipped-level TOCs, inert code, cross-page final
routes, hidden pages, malformed UTF-8/percent fragments, menu errors, original
CRLF/reference/frontmatter locations, disabled/invalid configuration, custom
TOC templates, no-heading pages, and rebuild failure preservation.

All three example check/build commands passed. SHA-256 snapshots confirmed that
check leaves output unchanged and repeated builds are deterministic. HTMLParser
inspection found unique IDs and valid generated internal fragment links. The
documentation example exercises TOC nesting, source-relative fragments, a menu
fragment, and its shared local diagram. A temporary nested-config fixture run
from another working directory verified Unicode IDs, duplicate suffixes, encoded
TOC links, non-writing check, fragment error source/exit status, previous-output
preservation after heading removal, and heading_ids=false behavior. All commands
used the configured release runner.


## Plain-text/code inspection and Slug highlighting — 2026-11-27

**Implementation:** Added ssg.inspection for decoded whole-document text and
ordered code-block text/info/language/span/line/column. Both fenced and indented
blocks participate because the public tree uses the same CodeBlock variant;
inline code does not. Plan.analysis is keyed by included content-relative page
source, and templates receive page.text/code_blocks. These new derived names
are protected frontmatter fields. Values refresh each plan and remain separate
from any highlighting HTML.

**Lexer evaluation/alternative:** Inspected installed clutch sources/manifests
and the compiler's internal Rust lexer. No installed callable Slug lexer export
is available. Compiler reuse would need separate upstream runtime/binding scope,
so implemented a bounded pure Slug display tokenizer. It preserves every scalar
and span offset while categorizing keywords, strings, comments, numeric runs,
identifiers, punctuation, and whitespace. It tolerates incomplete snippets and
never compiles/executes them. Interpolation remains string text rather than a
recursive expression parse; Unicode identifier classification and malformed
numeric/string colors are intentionally approximate display behavior.

**Renderer gap/alternative:** The public Markdown API has no code-render callback
or trusted HTML node; RawHtml must remain escaped. The highlighter uses a narrow
public-tree adapter after whole-tree native render validation: ordinary leaves
retain native URL/HTML handling, while validated list/item/quote containers are
composed around escaped code token spans. Tight-list paragraph handling removes
only the native renderer's fixed wrapper. Tests compare output to public render
after removing fixed highlighting spans across quotes, nested/tight/ordered
lists, headings, tables, unsafe URLs, raw HTML, and thematic breaks. There is no
regex rewrite of arbitrary HTML or weakening of raw-HTML safety. Default
highlight=false retains native rendering; unknown languages remain native even
when true. Added built-in token CSS and enabled the documentation example.

**Struggles/diagnostics:** The emit helper declared :nil but ended with a
conditional assignment; Slug correctly inferred bool|nil and rejected it with
expected nil, got bool|nil. Added an explicit final nil. The first test fixture
included $name in a double-quoted outer Slug string, causing an unknown-name
compile diagnostic instead of representing code literally. Escaped the dollar
for the outer string; lossless tokenizer tests now cover that literal snippet.
A documentation-edit Python helper also had an unmatched parenthesis; it failed
before any of that helper's edits and was corrected. These were application/
fixture-authoring mistakes, not library defects. No new confirmed or suspected
runtime/compiler/Markdown defect was found.

**Suggestions/status:** A supported compiler tokenization API could avoid
maintaining the display lexer separately, while still requiring an explicit
policy for incomplete/invalid examples. A public Markdown code-render callback
with a bounded trusted-fragment contract would avoid the structural adapter.
These are proposed capabilities, not existing APIs; no upstream issue, runtime
build, native staging, installation, or environment change was performed.

**Limits:** Token input is capped at 64 KiB UTF-8, snippet and whole highlighted
Markdown output at 1 MiB each. SSG-HIGHLIGHT-001 failures occur before publication
and retain previous output. Native tree/byte/depth/output validation still runs
first. Final template output and aggregate site memory remain unbounded. No
language/info value causes code evaluation or subprocess invocation.

**Verification:** All 140 tests passed (eight new inspection/highlighting tests):

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Coverage includes lossless tokens/positions, comments/raw/triple/byte strings,
incomplete snippets, escaped tokens, public renderer/container parity, unknown
languages/hostile info/inline code, CRLF/frontmatter provenance, ordered nested/
indented code extraction, text without markup, input immutability, custom
contexts, enabled/disabled/invalid config, protected fields, limits, and failure
preservation. Snippets containing throw remain inert and build successfully.

All three example check/build commands passed with non-writing checks and
identical repeated SHA-256 output snapshots. HTMLParser inspection recovered
exact code text after token-span decoding, including Unicode and unsafe-looking
HTML, and verified the documentation example's highlighted Slug/plain HTML blocks.
A temporary nested-config fixture from another working directory verified both
config modes, exact code text, inert throw, escaping, output-budget exit/diagnostic,
and preservation of previous output. Whitespace and documentation links were
checked separately after documentation updates.


## Deployment base paths and filename policy — 2026-11-27

**Implementation:** Added ssg.urls for the supported http(s) deployment mount
contract, logical-to-deployed path joining, and optional canonical URLs. Derive
site.base_path from site.url, retaining its generator-owned status. Both a single
trailing slash and no trailing slash are accepted. Reject empty/traversal path
segments, percent escapes, queries/fragments, Unicode/space/backslash paths,
unsupported schemes, and unsupported host characters with SSG-CONFIG-001 source/
site.url context. The existing host policy remains deliberately limited; this
is not a general URL, IDNA, authority/port, or IPv6 validation library.

**Model/stages:** Logical Page.route, aliases, registry keys, and output paths
stay unchanged. Page.url, canonical URLs, navigation/breadcrumb/sequence fields,
resolved menu URLs/active paths, and rewritten Markdown assets/pages get the
prefix. Heading catalogs already use deployed Page.url, so same/cross-page/menu
fragment validation works after rewriting. TOC/query-only/fragment-only links
stay local; external/network URLs stay unchanged. Source root-relative URLs are
always logical, with no heuristic stripping of prefix-like route names.

**Template contract:** Built-in and example CSS URLs prepend site.base_path.
Canonical links use page.has_canonical_url to avoid empty-string truthiness in
Mustache. Custom layout literals and copied CSS/SVG/HTML dependencies are not
rewritten. The new documentation site-subpath.toml demonstrates /docs using the
same content and output layout. No host deployment or publication was attempted.

**Confirmed application policy gap, fixed:** Component ssg.content. Evidence:
content/café.md with frontmatter url='/safe/' previously bypassed the inferred
filename's ASCII check and could publish. Expected first-release policy: source
names remain ASCII regardless of explicit routes. Actual: only the explicit
route was checked. Resolution: validate the discovered source path independently
before route inference/override selection. Tests cover Unicode, spaces, and
encoded-looking source names with explicit routes. Workaround for existing
content: rename the source to an allowed ASCII path. Status: fixed in this
increment; not an upstream Slug/library defect. Broader Unicode/encoded filenames
are explicitly deferred, while Unicode heading fragments remain supported.

**Slug struggle/diagnostic:** A test accessed related.next.url without narrowing
its Summary|nil union. Slug correctly rejected operator [] on record|nil and str.
Changed the test to match nil versus Summary before field access. Implementation
APIs otherwise compiled on the first pass and the original 140 tests stayed
green. No new compiler/runtime/library defect or environment issue was observed.

**Suggestions/status:** A standards-aware public URL/component API remains a
useful prior suggestion, especially before relaxing host/path limits. Existing
string primitives are sufficient for this explicit first-release policy; no
API was invented, no external library installed, and no runtime/clutch changes
or upstream issues were made. Future broader filename support needs UTF-8
encoding/one-pass decoding, reserved-separator, normalization, and portable
collision policies rather than silently extending this ASCII contract.

**Verification:** All 149 tests passed (nine new deployment/policy tests):

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
```

Coverage includes root/trailing/nested mounts, invalid site URLs/source errors,
logical/deployed/output separation, canonical URLs, source-relative/root/asset
links, suffixes, same-page/external links, navigation/menu active state and
breadcrumbs/sequences, .html mode, logical routes resembling the mount prefix,
custom templates and canonical-presence flags, non-writing plans, rebasing,
failed-config/fragment preservation, and explicit-route source filename policy.

All three default example check/build commands passed with unchanged output
after check and deterministic repeated hashes. The documentation subpath config
also passed check/build/rebuild. HTMLParser inspection verified every generated
local link/resource resolves inside its mount, heading fragments exist, IDs are
unique, and canonical links equal the configured mount plus logical route.
Root/subpath builds have identical output path sets and non-HTML asset hashes;
restoring the root configuration reproduces its prior snapshot.

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/documentation --config site-subpath.toml
"$SLUG_HOME/target/release/slug" src/main.slug build --project examples/documentation --config site-subpath.toml
```

A temporary nested-config fixture from another working directory verified
/nested/docs/ URLs, binary assets, menu fragments, non-writing check, source
errors, and preservation of output after menu-fragment/configuration failures.
All checks used the existing configured release runner. Milestone 4 is complete
with the explicit first-release filename deferral; search/sitemap and production
site work remain open milestone-5 items.


## Search indexes, browser search, and sitemaps — 2026-11-27

**Implementation:** Added opt-in features.search/features.sitemap booleans, with
site.url required for sitemap generation. indexes.slug reserves generated public
paths, selects eligible pages, sorts by deployed URL, serializes versioned JSON,
and writes canonical XML locations. Browser search is embedded from the owning
application's assets/search.js using the installed asset API. No source/runtime
execution, backend, third-party service, build-time network call, generated time,
or host deployment was introduced.

**Inclusion policy:** Both discovery indexes omit all drafts even when their
HTML is included by --drafts/build.drafts. Hidden pages are also omitted from
automatic discovery indexes while remaining published/linkable. Aliases, assets,
and section-only labels never become entries. This extends hidden's discovery
semantics, not access control. Default flags remain false and independently
configurable. The documentation example enables both flags at root and /docs.

**Contracts:** Search JSON is version 1 with ordered title/url/description/
headings/text rows. Text/headings are public-tree plain extraction, not token
HTML, and headings remain available with heading IDs disabled. Inspection now
has headings:list<str>. Template contexts expose search_enabled/search_url/
search_script_url/search_html, and built-in/example layouts render an accessible
labelled form with live status, results list, and a deferred external script.
Custom configuration/Inspection record builders need the new fields. Canonical
sitemap entries contain only escaped loc values, with no invented lastmod or
priority. Resource reservations participate in both initial and complete route
validation before publication, including page/alias/global/local/prefix/case
collisions. Disabling features removes stale generated files through normal
owned-output replacement.

**Browser behavior:** A lazy same-origin fetch loads and caches the index during
the page session; failures can retry. Case-insensitive AND substring matching
weights title/headings/description/body and sorts ties by URL. Queries, terms,
result count, excerpts, index schema/count/bytes, and request time are bounded.
Stale requests cannot overwrite newer input. Every label/snippet uses created
nodes/textContent, never innerHTML; unsafe result URLs and external index URLs
are rejected. Unknown/unavailable/malformed/no-match states have explicit status
text. These are basic static-search semantics, not a stemming/fuzzy service.

**API discovery/friction:** The first JSON source lookup assumed a standalone
slug.fmt.json clutch path and failed. Located the provider in the installed core
clutch and verified stringify's exact one-argument signature, canonical map-key
ordering, and accepted map/list/string values before use. The compile-time asset
API likewise matched the installed reference and successfully embedded the client
when modules were loaded from the application's source. No new Slug compilation
or runtime defect was observed; the existing 149 tests stayed green after the
initial feature wiring. Existing tests that expected search=true to be unsupported
now use the incomplete sitemap=true configuration without site.url, and dedicated
new tests cover the actual dependency/property diagnostic.

**Browser check limitation:** Computer-use inventory reported no browser targets
because the browser access host is unavailable. A live browser-engine check was
therefore not performed. Completed the availability-check workflow without
changing browser permissions, installing software, or altering OS settings.
Fallback verification uses eight Node builtin-runner DOM/event interaction tests
plus generated HTML/JSON/XML/embedded-byte integration checks. This is an
integration-test coverage limitation, not a confirmed browser/client defect.

**Limits and suggestions:** Indexes allow at most 10,000 eligible pages, 4 MiB
aggregate search source strings, and 5 MiB serialized JSON/XML. The client checks
content length and actual body bytes; the latter check is after reading, not a
claim of streaming network containment. Existing page/Markdown limits still apply,
and final template/site memory remain unbounded. A bounded streaming JSON writer
could reduce peak serialization memory for much larger future sites; the inspected
stringify contract has no such option. This is a library suggestion only, not an
invented API or a filed upstream defect. No new library/runtime installation or
clutch staging was needed.

**Verification:** All 158 Slug tests and 8 browser-client interaction tests passed:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
node --test tests/search-client.test.js
```

Nine new Slug tests cover defaults/independent flags, required canonical URL and
types, extracted heading/text values with IDs disabled, canonical deterministic
JSON/XML, hidden/draft/alias exclusion including preview HTML, subpath/.html form
and script URLs, generated route collisions, empty indexes, refresh/removal,
page/source limits, missing extraction, custom templates, and failed-build
preservation. Client tests exercise lazy/empty queries, ranking/multiword/case/
Unicode matching, capped/tied results, safe HTML-like text, retries, loading,
stale responses, debounce/clearing, URL/schema/version/byte validation, and no
HTML insertion. Oversized response tests assert that the body is not read.

All default example check/build commands passed with non-writing checks and
identical repeat SHA-256 snapshots. Root and /docs documentation builds have
exact JSON/sitemap URL agreement, the expected four pages, no fabricated metadata,
accessible form/status/script attributes, and script bytes identical to the
embedded source. Repeated subpath builds were deterministic and restoring the
root config reproduced its previous snapshot.

A temporary nested-config fixture run from another working directory verified
preview-draft HTML with draft/hidden index exclusion, route collisions, missing
site.url failures, unchanged previous output, non-writing check, and stale
JSON/XML/client removal when features were disabled. All Slug commands used the
existing configured release runner. The remaining milestone-5 work is production
content/location, alias redirect decisions, approved-runtime CI, and deployment
instructions; no publication was requested or performed.


## Dogfooding the Slug Site Generator website — 2026-11-27

**User-directed scope:** Replaced the roadmap's Slug-language website goal with
SSG's own website. Authored a normal project in website/, with 15 pages spanning
the homepage, getting-started material, a first-site tutorial, authoring guides,
CLI/configuration/library references, and current support status. It documents
existing capabilities without inventing installer/serve/watch/redirect features,
release versions, repository URLs, customers, or a production hostname.

**Implementation:** Added distinct home/docs Mustache layouts, contained shared
partials, custom responsive CSS, a small original SVG favicon, and inert homepage/
project data. Navigation and TOCs are generated from real content. A custom
labelled search form uses the existing client contract and deployed resource
URLs. The starter TOML download is a referenced content-local asset. Code examples
are highlighted but never executed. The website uses SSG directly with no
external Markdown/template renderer, frontend framework, build bundler, or
application-generator code change.

**Domain/publication:** The canonical hostname was left unset in the normal
config while awaiting a domain choice; sitemap is correspondingly disabled.
site-preview.toml explicitly uses https://example.com/ssg/ for canonical/subpath/
sitemap verification. This is a reserved example address, not a production claim.
Both configurations use the same authored content. No external hosting registration,
source synchronization, Git commit, publication, or permission change occurred.
The Sites skill's local implementation/design/preview guidance was used while
preserving the user's requested builder and repository working rules.

**Slug struggle/diagnostic:** A new real-site test's textFile helper accepted
only str plan entries and threw test.failure for assets/site.css. Expected by
that helper: text. Actual public file plan: copied assets correctly carry bytes.
Added explicit str/bytes match narrowing and strings.fromBytes for this UTF-8
asset. This was a caller assumption, not a filesystem, serialization, or type-
checker defect. Both real-site tests then passed. The two tests plan the actual
project rather than duplicate generator implementation, and default tests now
exercise source links/templates/data from the site on every run.

**Dogfood limitations and suggestions:** Markdown/menu validation does not inspect
arbitrary layout/data-owned hrefs or detect layout IDs colliding with generated
headings. This is documented scope, not a newly confirmed defect. The new
Python artifact checker validates all rendered local links/resources/fragments,
unique IDs, one H1/main per page, search resource URLs, and sitemap/canonical
agreement. A future application-level post-render audit could make this native;
its HTML parser contracts should be audited before implementation. Extra derived
context URLs could also reduce repeated base_path composition in custom layouts.
These are suggestions, not invented exports or upstream changes. User-facing
website guides are curated separately from technical docs; AGENTS now requires
updating both when generator behavior changes to reduce drift.

**Visual verification limit:** Browser discovery returned no targets with
"browser access host is unavailable". Attempting the supported native Safari
fallback also timed out and reset its computer-use kernel. No live screenshot,
mobile layout review, or browser-driven search check could be completed. The
computer-use availability workflow was closed; no alternate browser tooling,
OS settings, browser install, or security bypass was used. The loopback static
server did serve successful root and mounted subpath HTTP responses and was
stopped during teardown. Client behavior remains covered by the existing eight
Node DOM/event tests. Live visual review is explicitly still pending.

**Verification:** All 160 Slug tests (two new real-site tests) and eight client
tests passed:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
node --test tests/search-client.test.js
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
"$SLUG_HOME/target/release/slug" src/main.slug build --project website
python3 tests/check-website.py website/dist
```

The normal artifact contains 15 HTML pages and 15 search entries. Its links,
resources, fragments, landmarks/IDs, local download, title/language, ownership
marker, and no-canonical/no-sitemap policy passed artifact verification. Repeated
builds had identical SHA-256 snapshots and check left output unchanged.

For mounted HTTP validation the preview was temporarily built under dist/ssg,
served at /ssg, checked, then removed by restoring the root build:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project website --config site-preview.toml --output dist/ssg
"$SLUG_HOME/target/release/slug" src/main.slug build --project website --config site-preview.toml --output dist/ssg
python3 tests/check-website.py website/dist/ssg --base-path /ssg --canonical https://example.com/ssg/
"$SLUG_HOME/target/release/slug" src/main.slug build --project website
```

The preview's 15 canonical URLs matched search/sitemap paths exactly, every
local fragment/resource resolved within the mount, all selected HTTP requests
returned 200, repeated hashes matched, and the default build reproduced its
prior snapshot with no nested preview output or stale sitemap. Existing minimal,
documentation, and configured examples still pass check. All Slug commands used
the configured release executable. Generated website/dist remains ignored;
website/README.md documents reproducible local serving and verification. CI,
real-domain/hosting selection, alias redirect decisions, and live visual QA remain
open work, rather than being marked complete with this local website task.


## Proposed canonical domain and GitHub Pages preparation — 2026-11-27

The user proposed ssg.sluglang.org with GitHub Pages hosting. Updated the website's
canonical site.url to https://ssg.sluglang.org/ and enabled its sitemap. The default
mount stays root; example-host /ssg verification remains separate. Updated the
artifact commands, authored publishing guide, repository guidance, and real-site
regression expectation. This changes generated metadata/indexes, not DNS or remote
hosting state.

Read-only repository metadata confirmed origin babyman/ssg, private visibility,
master as the default branch, and has_pages=false. Account billing/Pages eligibility
was not available in that read and was not assumed. Verified current official
GitHub guidance: static generator output is supported; private-repository Pages
needs an eligible plan; custom subdomain DNS targets the publishing owner's
.github.io host without the repository path. The current owner's target is
babyman.github.io. Pages settings and DNS must be configured separately. With
an Actions publishing source, CNAME files are ignored, so no ineffective source
CNAME file was added. A CNAME-only dig query returned no record; that alone does
not establish the absence of other DNS records.

Added docs/github-pages.md with concrete artifact commands, plan eligibility,
custom-domain/DNS steps, and the remaining approved-runtime CI requirement.
No workflow was fabricated that downloads/builds/substitutes Slug or assumes an
unconfigured runner. No repository settings, visibility, DNS, commits, or deployment
were changed. Existing runtime rules remain in force. No new Slug syntax/API
struggle or library defect occurred in this configuration-only change.

Verification passed:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
"$SLUG_HOME/target/release/slug" src/main.slug build --project website
python3 tests/check-website.py website/dist --canonical https://ssg.sluglang.org/
```

All 160 Slug tests passed. The 15-page artifact has 15 matching search/sitemap
URLs, valid canonical links, resources, IDs/fragments, and non-writing check
behavior. The browser client source was unchanged; its prior eight passing
interaction tests did not require repetition. Hosting remains preparation only,
with Pages/private-plan eligibility and the CI build environment to resolve.

## Website verification and CI preparation — 2026-11-27

Added scripts/verify-website.py and prepared browser-client and manual website
workflows. The complete gate uses only the existing configured full Slug runtime;
it runs 160 Slug tests and eight client tests, verifies production/subpath output,
compares repeated build hashes, and proves check does not write output. Broken
Markdown and rendered HTML links fail as expected. A separate temporary source
copy with a broken website link also made the complete entrypoint fail before
producing its final artifact. Missing SLUG_HOME and optimized Python are rejected;
the latter matters because the artifact checker uses assertions. All local checks
passed, including the rebuilt 15-page website/dist artifact.

The runtime-distribution choice remains pending. The upstream release API returned
no published releases, so there is no verified release asset to pin. This is a
distribution availability gap, not evidence of a compiler/library defect. No
runtime download, build, installation, substitution, or native staging occurred.
The reviewable workflow instead describes an existing-installation runner route;
it neither registers nor activates that runner. Hosted client checks are separate
from manual full-site checks, and deployment defaults off.

Upstream Pages packaging requires GNU tar on macOS. Packaging on hosted Linux
avoids adding a dependency to the existing runtime machine; this is a documented
action requirement, not a Slug defect. Direct action references are pinned, the
downloaded artifact is rechecked, and the Pages mount must match ssg.sluglang.org
at the root. Only the final deployment job receives publication permissions.

YAML parsing and workflow trigger/dependency/permission/pin guards passed locally,
as did positive and negative executions of the Pages mount guard. actionlint is
not installed, and GitHub workflow execution remains unverified. No new Slug
syntax/API struggle or library defect occurred: application modules were unchanged.
No commit, push, runner registration, repository settings/DNS change, or deployment
was performed. See [CI activation guide](website-ci.md) for the remaining steps.

## Developer experience: build-once preview — 2026-11-27

Deployment/runner activation is parked at the user's request. Started milestone
6 by auditing the installed HTTP/TCP, filesystem, signals, and concurrency sources
and the installed language support matrix. The existing release runtime imported
HTTP successfully and opened/closed an ephemeral loopback TCP listener. The
matching macos-aarch64 TCP native library is already installed. No runtime build,
installation, download, or native staging was required or performed.

Added ssg.preview and `serve`, using the ordinary load/discover/plan/write stages
before opening preview. Requests resolve only against a fixed manifest of generated
strings/bytes, excluding hidden paths and the ownership marker; no request opens
a filesystem path. Deployment prefixes, GET/HEAD, binary files, media types,
no-store headers, safely encoded directory redirects, port selection, and
SIGINT/SIGTERM shutdown are verified. Edits require a stop/restart. External failed
builds leave the current snapshot available. This does not claim watch mode or
automatic snapshot replacement.

### Slug implementation struggles and resolutions

- The first redirect implementation passed `query[key]` directly to a str
  parameter. Compilation reported `expected str, got str|nil` in preview.slug.
  Even iterating keys does not narrow map lookup results. Added `?? ""` for the
  lookup while retaining the HTTP request's map<str, str> contract. This is an
  ordinary nilability rule, not a defect.
- A test incorrectly treated site.build's `{pages, output}` summary as an output
  plan, producing an annotation_mismatch for nil entries. Read the public stage
  implementation and changed the test to plan/discover/load followed by write.
  No application contract change was needed.
- Initial fixture expectations assumed a charset suffix on application/json and
  placed search/sitemap under [build]. Installed HTTP mediaType returns
  application/json; SSG declares these toggles under [features]. Corrected the
  fixtures to those existing contracts. No library/runtime defect was observed.

### Library suggestion: filesystem event subscriptions

Component: installed slug.io.fs. Evidence: inspected all exported declarations
in clutch/slug.io.fs.clutch/modules/fs.slug; there is stat (kind, size, modifiedMs)
and directory/file I/O, but no watcher/subscription API. Desired capability: a
channel-backed watch subscription with close/cancellation, explicit recursive and
overflow/error semantics, and documented rename behavior. Actual behavior: no
such public callable exists. Workaround: defer `--watch`; explicit polling with
coalescing is a possible future application alternative. Status: observed
capability gap/library suggestion, not a defect or a promise that native events
are already supported. No upstream change or issue filing was performed.

Verification passed:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug --help
"$SLUG_HOME/target/release/slug" tests/all.slug
python3 tests/check-preview.py
python3 scripts/verify-website.py
git diff --check
```

All 165 Slug tests and eight client tests pass. Live CLI sessions on temporary
root and /ssg/ projects cover clean and .html routes, draft/output/port options,
HTTP/HEAD and binary bytes, malformed/encoded/private paths, directory query
redirects, occupied-port nonzero failure, initial invalid-build failure, output
preservation after a failed external rebuild, stable snapshots after disk edits,
and both signals with a partial HTTP request open. The complete verifier also
passes root/subpath artifact checks, deterministic rebuilds, non-writing checks,
and broken-link failures; website/dist is rebuilt with the updated user guides.
Live browser visual review remains unavailable/unverified. No remote workflow,
deployment, DNS/settings change, installation, commit, or push was performed.

## Native filesystem watch integration — 2026-11-28

The user added watch support to the filesystem library. Audited the installed
source checkout 7901e9a963ad951f89890fe036c5d5d758ec3eaf: fs.watch(directory,
recursive, exclude), ready, drain, and close are available. Read the installed
filesystem-watch contract, its tests, and the language support matrix. The API
uses native macOS events, bounded/coalesced invalidation hints, retained rescan
flags and terminal errors, and explicit cancellation. Other platforms report
unsupported. The previous watch API suggestion is now fulfilled for macOS;
there is no polling fallback or claim of cross-platform event support.

Added ssg.watch and `serve --watch`. Establish monitoring before discovery and
publication; exclude output/stage/backup/.git; debounce with 150 ms quiet and a
one-second ceiling; serialize full rebuilds in one coordinator. Native collection
continues during rebuilds. Every meaningful batch/rescan reconciles input bytes
and directory state, avoiding feedback from broad ancestor events caused by
publication. Configuration and optional input directories reload; output changes
replace the watch subscription with new exclusions before publication. Old output
is retained. Only a successful published plan replaces the HTTP handler snapshot.
Failed rebuilds retain the active snapshot and report the original error, then
recover after a corrected save. Browser refresh remains manual.

### Struggles and resolutions

- Native FSEvents startup inside the development sandbox threw native.io with
  data.code=io, errno=5, and `cannot monitor the directory`. The same isolated
  probe succeeded with approved execution outside the sandbox. This is a host
  access restriction, not evidence of a watcher defect. Native integration checks
  were run outside the sandbox with approval; application and artifact checks
  remained inside it. No runtime/library rebuild or staging was performed.
- The snapshot replacement callback was annotated nil but ended with assignment
  to a function value. Compilation correctly reported `expected nil, got fn` at
  preview.slug. Added an explicit nil result. Assignment is an expression; this
  was an application typing error, not a library signature defect.
- Final review caught an application-state edge case: restoring invalid config
  bytes to the already published state can skip rebuilding, but must clear old
  error suppression. Track the published input state separately from the last
  attempted state. A live regression now breaks/restores the same configuration
  twice and verifies both errors are reported while preview stays available.
- Checked default-select syntax in the installed grammar and examples: `_ />`
  provides a nonblocking cancellation check without a competing zero-delay timer.
  Closing a channel is documented as idempotent, allowing signal, coordinator,
  and normal cleanup paths to converge safely.

Library suggestion: component slug.io.fs native-watch diagnostics. Evidence is
the sandbox-only startup failure above. Desired behavior is an actionable hint
about host/sandbox watch permissions when the backend can identify that condition;
actual behavior is a general I/O failure. Workaround: an approved unsandboxed
native-watch check, without modifying the installation. Status: diagnostic
improvement suggestion, not a confirmed implementation defect; errno=5 alone
does not prove every such failure is caused by sandboxing. No upstream issue filed.

Verification passed with the existing release runtime:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
"$SLUG_HOME/target/release/slug" src/main.slug serve --watch --help
python3 tests/check-preview.py
python3 tests/check-watch.py
python3 scripts/verify-website.py
git diff --check
```

All 168 Slug tests and eight client tests pass. Native live checks verify save
bursts coalesce, validation failures preserve output and preview, corrected saves
recover, new descendants are watched, template/data/binary assets update, changes
arriving during builds reach preview, output and mount changes take effect, and
generated/staging/backup/.git events do not rebuild or expose new files. SIGINT
during pending work and SIGTERM during a rebuild exit cleanly; terminal root loss
exits nonzero with watch_lost and leaves the last published directory intact.
Existing root/subpath HTTP checks still pass. The complete website verifier
passes deterministic/non-writing/root/subpath and negative-link checks and rebuilds
the 15-page website with updated guides. Native overflow was not forced in a live
test; rescan always takes the same full reconciliation path. Browser visual review
remains unverified. Deployment stays parked; no installation, remote workflow,
settings/DNS change, commit, push, or publication was performed. The user's
existing slug-lang/api-desktop.md update was preserved.

## Search result navigation fix — 2026-11-28

Component: SSG website search presentation (application CSS/JavaScript), not a
Slug library. The user reported that results appeared but clicking did not
navigate. Expected: a result's ordinary anchor activates its generated URL.
Evidence: anchors already have href values and no click cancellation, while the
website dropdown was displayed only by `.search-box:focus-within`. Inferred
failure mechanism: focus leaving the input can hide the pressed link before its
native activation completes. Direct browser reproduction was blocked: browser
access host is unavailable and Safari computer-use permissions are not granted.

Replaced focus-only visibility with explicit data-search-open state. Pointer
activation inside search keeps that state through the native click, including
intermediate outside-focus events; click completion clears the pointer guard
without hiding/removing the link. Outside interaction/focus and Escape dismiss
the panel, and typing/submitting reopens it. No link activation is intercepted,
and stale asynchronous search responses cannot reopen a dismissed panel.

Added two Node regression cases for pointerdown/blur/focus/click ordering, native
anchor URLs, keyboard focus, Escape, outside dismissal, and pending-result state.
All ten client tests pass. This corrects an application UI defect; no new Slug
syntax/API struggle, runtime change, or upstream library defect was encountered.
The browser-specific mechanism remains inferred until direct UI verification is
available. Existing preview processes must restart to pick up the embedded
search.js change; reload the page afterward. No user preview process was stopped.

The complete verifier passed: 168 Slug tests, ten client tests, deterministic
root/subpath builds, artifact link/index checks, and expected broken-link failures.
website/dist was rebuilt with the corrected script and stylesheet.

Verification commands:

```sh
node --test tests/search-client.test.js
python3 scripts/verify-website.py
git diff --check
```

## Hosted Pages source-build proof of concept — 2026-11-28

The user resumed deployment and explicitly approved checking out/building Slug
on GitHub-hosted runners while official releases are being prepared. Updated
website.yml from the unconfigured self-hosted route to ubuntu-24.04, pinned Slug
7901e9a963ad951f89890fe036c5d5d758ec3eaf, Rust 1.96.1, default full runtime
features, and upstream core/fs/TCP native staging. All direct action references
are full SHAs. This approval applies to the disposable hosted runtime setup;
the existing local runtime was used unchanged for all local commands.

Read-only GitHub metadata now reports babyman/ssg public, master, has_pages=false.
No visibility change was performed by this task. The source revision exists
upstream and no published Slug releases were returned. The connected GitHub app
cannot configure Pages or dispatch workflows, and gh commands exited 4 asking
for authentication. Requested interactive gh auth login in the user's terminal;
no credentials were requested in chat or copied from another tool/session.

Added website/site-github.toml for https://babyman.github.io/ssg/ and a tested
Pages-target selector. A verification-only run uses the project URL without
requiring Pages activation. A publication run reads existing Pages metadata and
selects the project or ssg.sluglang.org root config; unexpected mounts fail.
Canonical URLs use HTTPS. A Slug regression compares the GitHub config with
production apart from its mount. Separate artifact download/revalidation,
packaging, and deployment dependencies/permissions remain intact; deploy defaults
off. No token is persisted by either checkout.

No new Slug syntax/API struggle or library defect occurred. A Python fixture
initially compared GitHub output-file ordering with sorted JSON ordering; made
output serialization deterministic and the three target tests pass. Distribution
suggestion: publish a versioned full Linux runtime with matching native clutches,
revision metadata, and checksums so this source-build bootstrap can be replaced.
Status: release availability gap/suggestion, not a compiler defect; the user is
working on releases separately.

Verification passed:

```sh
python3 tests/pages-target.test.py
"$SLUG_HOME/target/release/slug" tests/all.slug
python3 scripts/verify-website.py
"$SLUG_HOME/target/release/slug" src/main.slug check --project website --config site-github.toml
"$SLUG_HOME/target/release/slug" src/main.slug build --project website --config site-github.toml
python3 tests/check-website.py website/dist --base-path /ssg --canonical https://babyman.github.io/ssg/
git diff --check
```

All 169 Slug tests, ten client tests, and three Python target tests pass. The
complete verifier still passes production/example-subpath determinism, non-writing
checks, and expected source/rendered-link failures. The final 23-file POC artifact
has 15 HTML pages and 15 matching search/sitemap entries; two target builds have
identical hashes. YAML parsing and trigger/runner/dependency/permission/pin guards
pass. actionlint is unavailable; no tool was installed just for linting. Local
documentation links pass. The Linux source build, uploaded artifact review, Pages
activation, and live-site checks remain unexecuted pending authentication and
reviewed source push. No runtime checkout/build/staging was executed locally;
no commit, push, workflow dispatch, repository settings/DNS change, or deployment
was performed. Existing search-fix working changes remain included for review.


## Complete Slug v0.5.0 release for Pages — 2026-11-28

The user supplied the official v0.5.0 release to simplify the hosted setup.
Read the release metadata/instructions, downloaded the Linux archive into memory
for inspection, and verified SHA-256
2feef61d9e72282ce0bf37b67b2ca6d6c05e582b5dd8c1f8a8426aa17938b476
against both asset metadata and SHA256SUMS. The complete archive contains
bin/slug, lib/, clutch/, core/fs/TCP native libraries, Markdown, and Mustache.
No local runtime was installed or substituted.

Replaced source checkout, Rust setup/build, and native staging in the hosted
workflow with a versioned download, pinned checksum verification before extraction,
and use of the archive's real bin/slug layout. Added explicit --runtime-layout
release to the verifier; checkout stays the default and neither layout silently
falls back to the other or PATH. Three Python tests cover absolute home paths,
explicit selection/no fallback, and missing/nonexecutable runners without
executing any fixture files. Local full verification passes 169 Slug tests,
ten client tests, three Pages-target tests, and three runtime-layout tests.

The packaging difference (bin/slug versus target/release/slug) is intentional,
not a defect; no compatibility symlink or fake checkout was created. The earlier
full-release availability suggestion is now resolved for the published platforms.
No Slug syntax/API struggle or library defect occurred in this setup change.
GitHub CLI authentication is now available, and existing SSH access can push
workflow files without expanding the CLI OAuth token's scopes. Hosted release
verification and Pages activation are the next checks; results will be recorded
once the workflow executes.


GitHub validation caught a workflow-context error before dispatch: runner.temp
is not allowed in jobs.build.env (HTTP 422, line 29). Local YAML parsing does
not validate expression context availability. Moved release path construction
into the install step using RUNNER_TEMP and exported SLUG_HOME through GITHUB_ENV.
This is a GitHub Actions configuration error, not a Slug/release defect. The first
invalid-workflow check was run 46164933883; no runtime or deployment executed.


### Hosted release verification and publication completed

Pushed the search fix (d0a1cd5), release-based Pages implementation (8e143bd),
and workflow context correction (f72476b) to master. Existing SSH access avoided
requesting any additional OAuth scopes. Verification-only run 46165042024 passed:
its build job took 20 seconds and logs confirm 169 Slug tests, ten client tests,
and two three-test Python suites. Downloaded verified-website into temporary
review storage and ran the artifact checker: 15 HTML/search/sitemap entries,
23 files, no symbolic/hard links, correct /ssg links/canonicals.

Enabled Pages with build_type=workflow. GitHub reports HTTPS enforced and no
custom domain. Deployment run 46165147091 passed build (22s), artifact download/
revalidation/packaging (10s), and deploy (9s). The POC is live at
https://babyman.github.io/ssg/. Fetched all 22 public files over HTTPS and compared
SHA-256 values with the reviewed verification artifact: every HTML page, script,
stylesheet, search JSON, sitemap XML, favicon, and local download matches exactly.
The ownership marker was retained for artifact checks but excluded from public
HTTP comparisons. No DNS/custom-domain/visibility changes were made.

GitHub emitted nonblocking Node 20 deprecation annotations for the currently
pinned official Pages actions and the uploader's nested action; it ran them on
Node 24 successfully. This is upstream action maintenance, not a Slug defect.
Direct browser click/visual verification remains unavailable because browser-host
access/computer-use permissions are unavailable. HTTP/artifact verification does
not substitute for those UI interactions. The custom-domain switch remains open.


## Repository transfer to sluglang/ssg — 2026-11-28

The user transferred the repository to sluglang/ssg. Read-only repository/Pages
metadata confirms the same public repository, master branch, retained workflow
publishing, HTTPS enforced, no custom domain, and the new project URL
https://sluglang.github.io/ssg/. Updated the local origin to the new repository.

Updated the workflow's verification target, site-github.toml, Pages-target guard,
real-site/selector tests, active repository/run links, and DNS guidance. The
custom-domain CNAME target is now sluglang.github.io. Old historical log entries
retain their original owner for provenance; the former project URL is explicitly
rejected by the selector regression. The proposed ssg.sluglang.org config remains
a separate root mount. No DNS or Pages settings needed changing.

Local verification passes all 169 Slug tests, ten client tests, six Python checks,
and root/example-subpath determinism and failure cases. The organization-project
artifact also passes the 15-page HTML/search/sitemap checker with /ssg and the
new canonical host. No new Slug syntax/API struggle or library defect occurred;
this is an application ownership/URL configuration change. Hosted execution and
live checks will confirm the transferred workflow after pushing the update.


Transfer verification run 46170713437 passed in sluglang/ssg. Downloaded its
verified-website artifact and checked all 15 HTML/search/sitemap entries and
23 files, with no symbolic/hard links. Deployment run 46170781090 then passed:
build 24s, packaging 7s, deployment 10s. Fetched all 22 public files from
https://sluglang.github.io/ssg/ over HTTPS and compared SHA-256 values with the
reviewed artifact; every file matches. The canonical/sitemap host is corrected.
The workflow's existing upstream Node deprecation annotations remain nonblocking.
The source/config transfer commit is 5c7c3bb. Local origin and active docs now
use sluglang/ssg; former-owner strings remain only in historical evidence and the
explicit rejection test. No runtime/library changes, DNS writes, Pages setting
changes, or new Slug defects were involved. Browser interaction/visual review
remains unavailable as previously recorded.


## Automatic publication for website changes — 2026-11-28

The user requested deployment whenever website files change in a push or merge
to master. Added a master-only push trigger with website/** path filtering. A PR
merge produces that push, so no separate pull_request/closed trigger is needed
and the same merge is not scheduled twice. Manual dispatch stays available with
deploy=false by default. Pages metadata lookup, mount selection, packaging, and
deployment now allow a matching push or manual deploy=true; all master guards,
verification gates, permissions, and serialized deployment behavior remain.

Local YAML guards verify branch/path filters, absence of duplicate PR triggers,
manual default, and consistent push/manual deployment gates. The complete local
verifier passes 169 Slug tests, ten client tests, and six Python checks. The
updated 15-page GitHub-mounted website passes artifact validation. No new Slug
syntax/API struggle or library defect occurred; this is workflow configuration.
The publishing guide change under website/ provides a meaningful first automatic
push test; its remote execution will be recorded after pushing.


The first automatic push test succeeded: commit b145a92 changed the workflow
and the website publishing guide. Run 46173075997 reports event=push, not
workflow_dispatch, and passed build/verification (19s), packaging (5s), and
Pages deployment (9s). Downloaded its artifact and verified 15 HTML/search/sitemap
entries, then fetched all 22 public files over HTTPS; every SHA-256 matches.
No manual dispatch was used. This verifies the master/website push path used by
merges; no artificial pull request was created solely to test a merge.


## Hover copy controls for website code snippets — 2026-11-28

Added website/assets/code-copy.js, loaded once with defer by the shared head
partial for homepage/docs layouts. Progressive enhancement wraps nonempty
pre/code snippets and adds a copy SVG button outside code, with no renderer or
Markdown-tree changes. Exact code.textContent preserves highlighted text,
indentation, Unicode, entities, and trailing newlines. Controls appear on hover
or keyboard focus, remain visible on touch/coarse-pointer devices, and are hidden
when printing. The wrapper keeps controls outside the horizontal scroll area.

Clipboard writes start synchronously within the click gesture. Success changes
the icon to a check and announces Copied; denied/synchronous failures announce
manual-copy guidance and allow retry. Pending writes ignore duplicate presses;
feedback resets after 2.5 seconds. Unsupported clipboard APIs and empty blocks
retain original markup. Code DOM is never replaced or inserted via innerHTML,
and no deprecated clipboard fallback or automatic clipboard read/write is used.

Six new Node DOM/clipboard tests pass, alongside the ten search tests. Client CI
and the complete verifier run both suites. Artifact validation now requires the
correct deferred copy-script URL exactly once on every page, covering both root
and subpath configurations. The full gate passes 169 Slug tests, 16 client tests,
six Python checks, deterministic builds, non-writing checks, and link-failure cases.

No new Slug syntax/API struggle or library defect occurred; this is a website
presentation enhancement using the existing asset/template contracts. Browser
inventory still reports the access host unavailable, and Safari access reports
Computer Use permissions are not granted. Actual hover/touch/system-clipboard
interaction is therefore unverified; tests use clipboard doubles, not the user's
clipboard. The browser source contract was checked against the Clipboard API
writeText documentation (secure context and permission failures). No runtime or
native library was changed. The automatic website deployment will be checked
after pushing the verified change.

Commands: node --test tests/search-client.test.js tests/code-copy.test.js;
python3 scripts/verify-website.py; git diff --check. All passed locally.


The copy-controls feature was committed as 0fef03e and automatically published
by push-triggered run 46174463766. Build verification, packaging, and deployment
all passed. Downloaded its artifact and validated all 15 pages, search/sitemap
entries, and exactly one correctly mounted deferred copy script per page. All
23 public files match live HTTPS bytes, including assets/code-copy.js and its
hover/focus/touch stylesheet. This verifies publication, not actual browser
clipboard permission/hover interaction; the UI limitation above remains open.


## Theme packaging added to the DevX scope — 2026-11-28

The user requested theme packaging alongside initialization, cleanup, and
diagnostics. Reviewed the existing template catalog, path/configuration rules,
asset publication, and implementation plan. Added planned work for a versioned
manifest, local/vendored theme resolution, project overrides, deterministic
packaging/validation, watch integration, and package-aware initialization. The
website presentation will be the reference theme, exercising search and copy
controls as ordinary theme assets under root/subpath mounts.

This is a roadmap update, not an implemented theme/CLI/config contract. Audit
archive/checksum capabilities before choosing a distribution format; no archive
API, compatibility parser, or package-manager behavior was assumed. Themes will
remain reproducible local inputs and will not execute build-time code. No new
Slug syntax/API struggle or observed library defect occurred because no Slug
implementation changed. Application tests were not rerun for this documentation-
only update; git diff --check passes. Theme-specific acceptance checks remain
unchecked until implementation and verification.

## Theme implementation draft and installed Markdown blocker — 2026-11-28

Drafted `ssg.themes`, theme-aware configuration/template/data/asset resolution,
theme check/pack/unpack commands, and fresh-directory initialization. Extracted
the website presentation into `website/themes/slug-docs`; project data overrides
retain the website's identity. These changes remain unverified and unpublished.

Library suggestion: the installed library exposes JSON, byte hex encoding, and
SHA-256, but no archive API was found. The explicit alternative is a versioned,
deterministically sorted JSON bundle with hex file contents and per-file SHA-256.
This provides integrity checking, not publisher authentication. A bounded archive
reader/writer would reduce distribution size. Status: application format drafted;
no library change requested or installed.

Observed installation incompatibility (classification unresolved): the configured
release runner rejects the installed Markdown module's `transform` implementation.
The smallest reproduction, independent of SSG imports, is:

```sh
"$SLUG_HOME/target/release/slug" "$SLUG_HOME/clutch/slug.text.markdown.clutch/modules/markdown.slug"
```

Exit status 1, diagnostic `type_mismatch`, at line 792:34:
`operator + does not accept Node.Emphasis and {children: list<Node>}`.
Expected: the installed module compiles with its matching runtime. Actual: the
tagged-node update in the installed source is rejected before SSG can run. This
may be a runtime/library version mismatch or an upstream typing regression;
the evidence does not yet distinguish them. The failing source is outside this
project, under `/Users/evan/projects/rust/slug/clutch/slug.text.markdown.clutch/`.

The normal `"$SLUG_HOME/target/release/slug" tests/all.slug` check exits 1 with
three tests passing and 19 module-discovery errors caused by this same failure.
The theme-check CLI also exits 1 at import time. No application workaround or
runtime/clutch modification was applied; project instructions require explicit
confirmation before changing the installation. Status: blocked pending a matching
working installation or permission to repair it.

Independent verification: `node --test tests/search-client.test.js
tests/code-copy.test.js` passes all 16 tests after relocating the copy script.
The source draft also corrects the watch fingerprint byte limit from 1 MiB to
the asset reader's 8 MiB; its regression check remains pending. Inline match
cases initially needed explicit semicolon separators, corrected using the
documented syntax; this is an authoring issue, not a compiler defect.

## Separate reusable theme sources from their consumers — 2026-11-28

Following the user's design agreement, moved the reference theme source to
themes/slug-docs. The website retains its product homepage layout and data,
homepage-specific stylesheet, product metadata, and Slug favicon. The shared
theme supplies a generic documentation favicon and branding defaults and uses
site/page/menu/navigation context. Optional notes/status/extra stylesheets use
empty lists so their markup disappears without product data. A small title
partial permits the website's homepage title convention without putting its
custom frontmatter convention into the theme. Added examples/themed (Field Notes)
as an unrelated consumer with no custom data or presentation overrides.

Added scripts/prepare-reference-theme.py as repository tooling: it invokes the
Slug pack/unpack commands and installs a generated, ignored project-local copy.
The helper refuses unowned or edited installations, records installed hashes,
stages extraction before replacing files, and restores the old tree if receipt
publication fails. No package/resolution logic was duplicated in Python. The
website verifier prepares the theme before planning the real site, and workflow
path filters now include themes/** and the preparation helper. This prevents a
theme-only source change from missing the website publication gate. No remote
workflow was dispatched and nothing was published.

Four focused Slug tests pass using the existing runner without importing
Markdown: generic defaults contain no product inputs; the docs layout renders
without product data at root/subpath mounts; repeated packages match byte for
byte and an unpacked theme resolves templates after deleting its source copy;
the website's home layout resolves theme partials and its own title/style data.
These tests validate templates and packaging, not full Markdown site builds.
Six Python tests pass for fresh installation, refresh, local-edit/unowned-path
protection, extraction failure, symlink refusal, and publication rollback. All
16 browser-client tests and the existing six Python checks pass.

Authoring struggles: hyphens are not valid in imported Slug module names;
renamed the new test module to theme_structure. The data loader exposes a JSON
union, so tests must narrow the theme settings value to map before field access.
Both issues were corrected using existing language/API contracts, without
changing the environment or treating them as library defects.

Commands: "$SLUG_HOME/target/release/slug" tests/themes-only.slug;
node --test tests/search-client.test.js tests/code-copy.test.js;
python3 -B tests/theme-install.test.py; python3 -B tests/pages-target.test.py;
python3 -B tests/runtime-layout.test.py; git diff --check.
Full preparation via python3 -B scripts/prepare-reference-theme.py still exits 1
because src/main.slug imports the installed Markdown module, which fails at
markdown.slug:792 as recorded above. The website and Field Notes end-to-end
check/build/serve gates remain pending; the installation was not changed.
The complete website verifier now also prepares the unrelated consumer and
includes its root and /handbook check/build checks, with product-identity and
mounted-asset assertions. Those steps have been added but cannot yet run past
the preparation blocker. A stylesheet comparison against HEAD confirms every
original rule/declaration and media condition was preserved across the split;
one scoped padding rule keeps homepage copy controls clear of snippet text.

## Replace Python theme preparation with Slug — 2026-11-28

The user requested Slug implementations of the theme helpers. Removed
scripts/prepare-reference-theme.py and tests/theme-install.test.py. Added
src/ssg/theme_install.slug with importable prepare(project, source), a small
scripts/prepare-reference-theme.slug argument/output entrypoint, and six Slug
installation tests registered in both test entries. Updated documentation,
the website verifier, and workflow path filters to use the new script/module.
Python remains in unrelated website artifact/CI verification tooling; theme
preparation itself invokes no subprocess or Python code.

The Slug installer calls themes.pack/unpack directly. It hashes all installed
files, including hidden additions, checks the existing format-1 receipt, refuses
unowned/edited/incomplete installations, stages a bundle round-trip, rechecks
ownership before replacing files, and restores the previous tree if publication
fails. Receipt JSON is compared by parsed value, retaining compatibility with
the previous Python helper. Reads are bounded; receipt reads allow up to 128 KiB
to accommodate 256 long package paths. A fixed sibling workspace keeps rename
operations on the same filesystem and refuses stale workspaces rather than
deleting recovery data. If rollback itself fails, its backup is preserved.

Verification: all ten focused Slug tests pass (four theme structure/package tests
plus six installer tests), using real packages and filesystem operations rather
than the old subprocess mocks. Fresh installation and refresh both succeed for
website and examples/themed through the new Slug entrypoint. Native CLI probes
also reject symbolic links at the themes directory, installed theme root,
receipt, and asset positions, preserving the external sentinel file. A hard-link
probe verifies that refreshing replaces the installed file while leaving the
other link's original contents unchanged. Rollback remains implemented, but the
old Python mock's receipt-publication fault injection was not reproduced as a
Slug test; the installed filesystem API has no fault-injection facility. Real
invalid-source/local-edit failures and stale-workspace preservation are covered.

Library suggestion / documented limitation: slug.io.fs.Stat exposes only kind,
size, and modifiedMs, with no hard-link count or inode/device identity. Evidence:
the installed modules/fs.slug declaration. Python previously rejected st_nlink
other than 1; the Slug alternative hashes existing files read-only and publishes
through rename, with no in-place write to installed files or receipts. It cannot
identify/reject hard links. Expected future capability: link count metadata for
explicit detection. Actual behavior is the documented smaller Stat contract,
not a suspected library defect. Status: recorded; no runtime/native changes.

Authoring struggles: the script entrypoint requires exactly list rather than
list<str>; corrected after invalid_entrypoint. An assignment at the end of a
nil-returning publication closure evaluates to bool; added an explicit nil after
the committed flag assignment. Both diagnostics were actionable language-rule
errors, not library defects.

Commands verified:

```sh
"$SLUG_HOME/target/release/slug" tests/themes-only.slug
"$SLUG_HOME/target/release/slug" scripts/prepare-reference-theme.slug --help
"$SLUG_HOME/target/release/slug" scripts/prepare-reference-theme.slug
"$SLUG_HOME/target/release/slug" scripts/prepare-reference-theme.slug --project examples/themed
```

python3 -B scripts/verify-website.py now passes both preparation steps and all ten
theme tests, then exits 1 in the full Slug suite: 13 tests pass with 19 discovery
errors from the same installed Markdown type_mismatch at markdown.slug:792.
This separates working theme preparation from the unchanged installation
blocker. No replacement runtime, staging, commit, or deployment was performed.

## Consume shared themes directly, keeping only project overrides — 2026-11-28

The user clarified that site.toml should select the shared source directly and
the website should retain only its additions/overrides. Replaced website theme
paths with ../themes/slug-docs and Field Notes paths with ../../themes/slug-docs.
Removed the generated theme trees and receipts after checking their hashes
against their installation receipts; no edited or unowned files were removed.
The verifier no longer runs preparation. The Slug installer remains available
as an optional vendoring/distribution workflow, independent of ordinary builds.

Configuration now allows explicit sibling/absolute theme inputs while retaining
the existing restrictions on content/assets/templates/data/output/config paths.
Theme paths resolve from the project root, including nested --config files.
Existing path components are inspected before collapsing parent components, so
link/../theme cannot bypass link rejection. Theme/output/staging/backup overlaps
and overlaps with other authored inputs/configuration are rejected. In-project
themes are excluded from root discovery. Project layouts, partials, data, and
matching asset paths continue to take precedence.

Library suggestion / documented limitation: slug.io.fs has no working-directory
or realpath function among the inspected exports. Relative project/theme path
resolution is lexical and cannot climb above its working-directory boundary;
an absolute --project permits references to higher ancestors. Absolute theme
paths require an absolute --project for comparable overlap checks. Expected
future capability: a current-directory path API to canonicalize both roots
without reading a potentially stale PWD environment variable. Actual behavior
is an intentionally explicit alternative using the installed APIs. Status:
documented in configuration/themes guides; no invented API or runtime change.

Native watch now maintains a separate subscription for external themes instead
of watching their potentially broad common ancestor. It switches subscriptions
when the valid theme selection changes, debounces both streams, fingerprints
theme bytes, and retains the last successful snapshot on validation errors.
The live macOS checks verify external template/asset edits, invalid-template
recovery, changing the selected theme, further edits to the new theme, and clean
SIGTERM. Existing burst/recovery/output-exclusion/shutdown/root-loss checks pass.
The initial sandboxed watch run failed with native.io errno 5 (cannot monitor
directory); the approved run outside the sandbox passed. This is a host access
constraint, not evidence of a library defect.

An installation change surfaced during validation: the configured runner now
rejects the copy operator with the diagnostic that record updates use +. Updated
the existing source/test record-update sites to the specified syntax.
The earlier installed Markdown compilation blocker no longer reproduces with
this installation. No compiler, module, or native library was downloaded,
modified, rebuilt, or substituted by this work. The copied slug-lang guide's
copy examples now differ from the installed runtime; the upstream package was
left unchanged as required. Status: application compatibility fixed and verified.

Also found an application fixture defect: Field Notes' subpath config set
site.base_path even though that field is generator-owned. Reproduction: its
check command failed with SSG-CONFIG-001. Replaced it with site.url set to
https://example.com/handbook/, which correctly derives /handbook. Root/subpath
checks now pass. This was previously hidden behind the installation blocker.

Five new Slug tests cover copy-free sibling builds and source edits, project
overrides, theme-only parent resolution, overlap validation, and >1 MiB asset
fingerprints/external-watch selection. A native CLI probe confirms symlink
components fail before parent collapse and create no output. The complete gate
passes 184 Slug tests, 16 client tests, six Python checks, Field Notes root/subpath
builds, deterministic 15-page website builds, and negative link checks. No
website/themes or examples/themed/themes directory is recreated. Hosted release
compatibility/deployment was not rerun; CI still pins its existing v0.5.0 release.

Commands:

```sh
"$SLUG_HOME/target/release/slug" tests/themes-only.slug
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
"$SLUG_HOME/target/release/slug" src/main.slug check --project examples/themed
python3 -B scripts/verify-website.py
python3 -B tests/check-watch.py
git diff --check
```

All final checks pass; native watch requires the approved host execution noted
above. No commit, push, or deployment was performed.

## Mix local landing pages with mounted project documents — 2026-11-28

Implemented the agreed directory-merge model. Optional [content].mounts is a list
of inline tables with path, prefix, include, and exclude. The usual content root
remains primary. Explicit external input resolution reuses the shared-theme
path rules, with per-property diagnostics; other paths retain their restrictions.
Up to 16 mounts are supported. Include/exclude selectors are exact normalized
file/directory names, with directory descendants and exclusion taking precedence.
Publication, staging, and backup locations cannot overlap mounted roots.

Added ssg.sources to merge a sorted logical file/directory namespace and retain
each file's physical origin. Directories merge; duplicate files, case-only names,
and file/directory conflicts fail with SSG-CONTENT-003 before publication. Local
docs/index.md and mounted chapters therefore share a section without copying.
Section metadata can come from either source, but duplicate section.toml files
are also errors. SiteModel now exposes origins alongside files. Link and asset
resolution uses the merged logical namespace; physical paths remain available
for source diagnostics and referenced-asset reads. Existing sections/navigation/
menus/heading checks/search/sitemaps operate on the unified model.

The website now supplies content/docs/index.md and section.toml locally, while
all three configs mount 17 public root docs/ guides at docs/. The explicit
allowlist omits plans, briefs, devlogs, capability notes, and deployment history.
Links from public guides to unmounted internal notes/example source files now
use explicit repository URLs instead of implicitly publishing those files.
Added Documentation to the main menu and checks for the real merged source
origins, cross-source links, exclusions, and search at all three site mounts.
The combined site has 33 pages and 33 search/sitemap entries. No documents were
copied into website/content/docs beyond the authored landing page/section data.
Workflow source filters include docs/** so documentation pushes can rebuild it;
no remote workflow or deployment was run during this work.

Native watch computes the common workspace ancestor of project/content roots,
updates output/stage/backup/.git exclusions relative to it, and compares only
selected mounted inputs. Themes outside that workspace retain their independent
subscription. Watch refuses to monitor the filesystem root solely to span
unrelated mount roots; ordinary check/build remain available. This is an explicit
scope limit, not an invented dynamic-select API or a library defect. The native
integration verifies mounted edits, excluded-file suppression, duplicate-file
failure preservation/recovery, switching mounts while expanding the workspace
subscription, output isolation, and shutdown. It exercises a relative project
path and a transition to a '.' watch root. All previous native-watch scenarios
also pass under the existing approved host execution.

Nine focused Slug tests exercise merged landing/chapters/assets at root/subpath
mounts, selection and mounted section metadata, invalid configuration, local and
cross-mount duplicate files, existing input/publication overlap, physical origins
on route failures, excluded linked targets, and watch fingerprints. One additional
real-website test plans all three configs and confirms internal documents are
not present. Native CLI probes reject linked mount roots and linked descendants,
including a descendant outside an include list; explicitly excluded entries are
pruned before inspecting them. Those checks write no output and preserve an
external sentinel. The implementation intentionally scans the explicitly selected
root before include filtering, as documented; include is a publication selector,
not a symlink traversal exception.

Slug authoring struggles: a nil-returning inventory-registration closure initially
ended with a map assignment; corrected by returning nil. Reading an origin from
a map yields str|nil, so it needs explicit narrowing before file reads. An each
callback over typed Section records must accept sections.Section rather than
map in the current runtime. These were corrected using actionable type diagnostics.
An older watch test assumed the website always needed a separate theme watcher;
updated it to reflect the shared workspace subscription now covering docs and
theme together. No runtime, native module, or environment modification was made.

The complete local gate passes 194 Slug tests, 16 client tests, six Python checks,
unrelated themed-consumer builds, deterministic root/subpath website artifacts,
and expected link failures. Full native-watch integration also passes. Commands:

```sh
"$SLUG_HOME/target/release/slug" tests/mounts-only.slug
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
python3 -B scripts/verify-website.py
python3 -B tests/check-watch.py
git diff --check
```

No commit, push, or deployment was performed; hosted compatibility with the
workflow's existing pinned release has not been reverified.

## Slug 0.6.0 strict typing migration — 2026-12-06

The configured full runner reported `slug-vm 0.6.0`. The local Slug source
checkout was `0ca362aaf7f105ca64a7c4d8423fc8cb901492c7`. The application CLI
initially failed with `type_mismatch` because a bare `list` exposed arguments as
`any|nil`. Imported modules also reported missing types when a dependency
failed to check. Compiling the individual modules isolated the source errors.
Typed records now carry build plans and rendering contexts. The CLI uses
`list<str>`, and the preview and watch layers declare their callback signatures.

Parsed TOML/JSON and thrown values need narrowing at the point of use. A
parameterized map pattern such as `values:map<str, json.Json>` was rejected
as an uncheckable match constraint. The application matches the map shape and
uses a checked conversion where the parser guarantees string keys. Diagnostic
tests match nested cause records structurally because `cause:map` missed
standard `Error` struct values. The Mustache walker uses the installed
`mustache.Template` and narrows its node variants by tag. These changes use
the current library contracts and require no upstream changes.

The native watch integration initially reported `native.io` with errno 5
inside the sandbox. The approved run outside the sandbox passed the macOS
FSEvents scenarios. The complete website verifier and live preview checks
also passed. The Pages workflow now pins the official v0.6.0 archive digest
from both GitHub release metadata and `SHA256SUMS`. Hosted execution of that
pin is pending.

## Local Slug checkout migration — 2026-12-08

The configured runner still reports `slug-vm 0.6.0`, while the installed
checkout is `7f518013172fe79a70c4a623620646c940df5b3a`. The first website
check failed with `unknown_type` for `watch.Event`. The nested diagnostic
identified `chan<str>` in the watch module. The local Slug compiler accepts
`chan<T>()` to construct a sink/source pair and rejects `chan<T>` as a
type. As a result, the test runner initially skipped four modules that
imported preview or watch and recorded four discovery errors.

Preview and watch now accept receive-only sources for signal delivery,
shutdown, and watch readiness. The owners retain the corresponding sinks and
close them to broadcast cancellation. The documented builtin can also close
the signal source returned by `signal.notify`, which leaves the CLI cleanup
valid. The live preview and native watch checks passed with the installed
runtime and clutches. The asset regression covers the new `project.toml`
marker alongside the still-reserved `slug.toml` configuration file.

The published v0.6.0 tag still declares the combined channel type. The Pages
archive pin therefore needs a future compatible release. This is a version
boundary; no upstream defect was found.

## Slug 0.8.0 project tooling migration

The configured `SLUG_HOME` points to a release installation. The previously
documented `"$SLUG_HOME/target/release/slug" --version` exits 127 because the
checkout executable is missing. The existing installation has `bin/slug` and
a catalogue whose checksum matches the v0.8.0 release asset. The difference
is the published installation layout. After confirmation, the existing
`bin/slug` reported `slug-vm 0.8.0 (fa712ec, build 13)`. The release runner
added the seven direct clutches with `slug add`. `deps fetch` populated an
isolated `SLUG_ROOT`, and `deps tree` confirmed the pinned providers and their
transitive dependencies. The repository's `slug.toml` was a placeholder and
was removed. `project.toml` remains the project marker and pins the clutches.

The release metadata and its published SHA256SUMS agree on the Linux archive
checksum used by Pages CI. With `SLUG_OFFLINE=1`, `python3 scripts/verify-website.py`
passed 195 Slug tests, 16 browser tests, six Python checks, and deterministic
root and subpath builds. `python3 tests/check-preview.py` passed both mounts.
`python3 tests/check-watch.py` passed outside the sandbox, where macOS FSEvents
can deliver events. A separate `site-github.toml` check and build passed
artifact verification for 33 pages under `/ssg`. Hosted CI remains unverified.

## SSG 0.1.0 packaging

`slug pack .` produces a runnable `ssg-0.1.0.clutch` without a separate clutch
manifest. The Slug 0.8.0 launcher opens the archive by local path, so the
user instructions download it before invoking Slug. No runtime change was
needed. The first packaging smoke run looked for the embedded search script
under its source filename. Comparing against `dist/assets/ssg-search.js`,
the generated filename recorded by the registry, resolved the test failure.

`SLUG_OFFLINE=1 sh scripts/prepare-release.sh` verified byte-identical packs,
then initialized, checked, and built a site outside the SSG checkout. A local
HTTP download of both release assets passed `shasum -a 256 -c SHA256SUMS`.
The downloaded archive fetched all seven clutches into an empty cache, then
checked and served the site with `SLUG_OFFLINE=1`. The full website gate
passed with the updated docs. GitHub publication has not run.

## Slug language website trial

The installed Slug 0.8.0 Markdown clutch's public operations each apply
their own default budgets. `ssg.markup` now supplies shared application limits
to every call. The Slug compiler rejected extending a typed `DocumentOptions`
record with `maxOutputBytes`. A single structural `RenderOptions` record
supplies the shared fields required by both APIs. The original 64 KiB file
regression now checks the 1 MiB boundary. Focused checks cover larger highlighted
pages and source-aware node, depth, and HTML output limits.

The Slug checkout at `7f982e77` still references the missing
`#repository-index-and-resolution` fragment in `docs/language/configuration.md`.
SSG reported the source location with `SSG-LINK-005`. Updating that fragment to
`#clutch-folders-and-resolution` in an exported scratch copy allowed all 282
pages to build. The errors guide was 16,513 bytes with collapsed navigation and
the search index was 1,069,603 bytes. The source-link smoke check accepted a
regular file and rejected a symlink to it.

With the existing release runner and cached clutches, `python3 scripts/verify-website.py`,
`python3 tests/check-preview.py`, `python3 tests/check-watch.py`, and
`sh scripts/prepare-release.sh` passed with `SLUG_OFFLINE=1`. Native watch ran
outside the sandbox. The rebuilt clutch checked the same 282-page trial with
`--source-url`; its checksum verified. The Slug checkout and hosted site were
left untouched.

## Aggregate diagnostics and section sorting

Slug 0.8.0 did not infer an unannotated error callback parameter through
the reporter type alias, and a nil check in a `defer onerror` handler did
not narrow an optional list for `each`. Explicit `any|nil` annotations
and a `match` on `list<str>` resolved the compiler errors. Section sort
defaults use an explicit literal union where the compiler would infer `str`.
The installed runner exposes `println` for application output. The CLI emits
compact expected diagnostics and returns 1. Unexpected failures still use the
runner's own diagnostic output.

The complete gate (`python3 scripts/verify-website.py`) passed 200 Slug tests,
16 browser tests, and the combined CLI regression for malformed metadata,
broken links, missing images, and heading fragments. `python3 tests/check-preview.py`
and `python3 tests/check-watch.py` passed, with native watch outside the sandbox.
`sh scripts/prepare-release.sh` rebuilt the clutch offline. The packed CLI built
282 pages from the corrected scratch copy of the Slug docs and sorted 244 dated
decisions in descending source order. Injecting broken links in separate
chapters produced two compact diagnostics and preserved all 291 output files
byte-for-byte. The release checksum verified with `shasum -a 256 -c SHA256SUMS`.

## Section reading order (2026-12-13)

- A `defer onerror` handler whose last expression is an assignment of a `bool`,
  in a function returning `nil`, fails to compile with `expected nil, got bool`
  at the handler. Workaround: end the handler with `nil`.
- `slug.test.runner` runs only exported functions. A `@test` or `@testWith`
  binding without `export` is skipped with no warning, so the suite passes with
  the test never run. Impact: two new tests looked green. Resolution: export
  them. Suggestion for Slug: warn about tagged bindings that are not exported.

## Migration to Slug 0.11.0 (2026-12-20)

- Removed syntax: `Error {type: ..., msg: ...}` and `fn<R, P>` types. The
  diagnostics (`removed_syntax`, "is written `fn(P):R` now") name the rewrite,
  but there is no `slug` command that applies it. Impact: about 160 `Error`
  sites and 12 function types across `src/`, `tests/` and `scripts/`.
  Resolution: a scratch script rewrote them, string- and bracket-aware.
  Suggestion for Slug: a `slug fix` that applies diagnostics' stated fixes.
- `slug.text.markdown` no longer exports `Document`, `Position` or `Span`
  constructors; they are closed record types, so `md.Document {children: ...}`
  became a map literal (`span` may be omitted). A blanket rewrite also hit
  `):md.Document {` return annotations and had to be repaired by hand.
- Generic calls whose type parameter only appears in a lambda's result,
  `capture(report, fn() { ... })` and `map(range(n), fn(_:num) { page })`, no
  longer infer `T`. Resolution: explicit type arguments, `capture<Prepared>`.
- Verified: `tests/all.slug` 212 passed; website check/build; Node client tests
  (23); `check-preview.py`; `check-watch.py`; `scripts/verify-website.py`.

## MCP search server (2026-12-22)

- Verified: `println` flushes each line, so a stdio server answers while stdin is
  open; `slug.io.stdin.readLines` delivers lines as they arrive. The runtime has
  no standard-error API (`print`/`println` only), so `mcp` cannot log: a site that
  fails to build is reported through tool results instead. Suggestion for Slug:
  an `eprintln`, or a stderr sink in `slug.io`.
- `slug.math` has no logarithm; BM25's idf uses a small halving plus atanh-series
  `ln` in `searchengine.slug`. Suggestion: add `log`/`exp`/`pow` to `slug.math`.
- `value as T` is needed on `map` matches: a `record:map` arm has type
  `map<any, any|nil>`, which is not assignable to `map<str, any|nil>` without
  `as`. Caller error, not a defect.
- Tokenizing costs about 5 microseconds per token (slice, `fromBytes`, stem);
  appending to a list with `:+` was cheap in that loop (260k appends: 0.1 s).
  The website (34 pages) starts in about 2.8 s, mostly the site build.
- Not independently checked against the MCP specification pages in this session:
  the protocol versions and message shapes come from memory of the 2025-06-18,
  2025-03-26 and 2024-11-05 revisions. Verify against a real client before release.

## Build and MCP startup time (2026-12-25)

- `slug profile` on the Slug website (335 pages) put 62% of a build in the
  navigation: `mustache.render` given a string parses it on every call, and the
  item template was rendered per node per page. Parsing it once took the build
  from 12.6 s to 6.6 s. Suggestion for `slug.text.mustache`: say this in the
  documentation of `render`, or cache parsed strings.
