# Slug Site Generator

**Status:** Proposed design  
**Version:** 0.1  
**Project name:** Slug Site Generator  
**Implementation language:** Slug  
**Initial consumer:** Slug programming language website

---

## 1. Executive summary

Slug Site Generator (SSG) is a lightweight, general-purpose static site generator written in the Slug programming language.

It transforms Markdown documents, structured data, templates and static assets into complete websites that can be hosted on any conventional static web server or hosting platform.

The initial consumer will be the Slug programming language website, including its homepage, introductory tutorials, language documentation, library references and performance information.

The project has two complementary objectives:

- Deliver a useful, approachable static site generator.
- Exercise Slug as a general-purpose tooling and automation language, identifying opportunities to improve its reusable libraries through real application requirements.

Slug Site Generator should be a standalone Slug application, not functionality embedded into the Slug VM.

---

## 2. Design philosophy

### 2.1 Guiding principles

**Content is portable.** Markdown documents should remain readable and useful independently of the generator, including within GitHub, IDEs and ordinary Markdown readers.

**Convention over configuration.** A directory containing Markdown documents should be sufficient to generate a basic website.

**Explicit overrides.** Convention-based behaviour should be documented and overridable without requiring changes to the generator.

**Deterministic builds.** Identical inputs, generator versions and build options should produce identical output.

**Separation of concerns.** Content, presentation, configuration, structured data and generated output should remain distinct.

**Library-first architecture.** The command-line application should consume a reusable Slug library that exposes the generator's underlying functionality.

**No additional programming language.** Where programmable behaviour is required, use Slug rather than introducing a configuration DSL, template scripting language or elaborate plugin framework.

**Fail early and clearly.** Invalid configuration, broken internal links, conflicting output paths and missing dependencies should produce actionable diagnostics.

**Safe by default.** Building a website must not implicitly execute source code embedded in content or configuration.

### 2.2 Levels of usage

The generator should support three progressively more capable usage models.

| Level | Description |
|---|---|
| Markdown | A directory of documents using built-in defaults and presentation. |
| Configured website | TOML configuration, templates, navigation, assets and structured data. |
| Programmable website | Explicit Slug build scripts consuming the generator's public library API. |

Each level builds upon the preceding level without replacing its underlying model.

---

## 3. Project scope

### 3.1 Initial capabilities

- Markdown document discovery and rendering.
- TOML site configuration.
- TOML document frontmatter.
- Hierarchical content sections.
- Configuration inheritance.
- Mustache templates and partials.
- Automatic and explicit navigation.
- Clean URL generation.
- Internal link resolution and validation.
- Global and document-local static assets.
- JSON and TOML structured data.
- Deterministic output generation.
- Command-line build and validation commands.
- Built-in default presentation.

### 3.2 Subsequent capabilities

- Syntax highlighting.
- Heading anchors and tables of contents.
- Search index generation.
- Sitemap generation.
- Local HTTP preview.
- Filesystem watching.
- Incremental builds.
- Parallel page rendering.
- Executable documentation.
- Generated reference documentation.
- Programmable build pipelines.

### 3.3 Non-goals

The initial project will not implement:

- A content management system.
- A database-backed content repository.
- A theme marketplace.
- A general-purpose plugin lifecycle.
- A template programming language.
- A JavaScript or CSS bundler.
- Server-side dynamic page rendering.
- User authentication or authorization.
- A proprietary Markdown dialect.
- A graphical website editor.

These exclusions are intended to maintain a small, understandable core.

---

## 4. Project directory structure

A conventional project should resemble the following:

```text
sluglang.org/
├── site.toml
├── content/
│   ├── index.md
│   ├── about.md
│   ├── getting-started/
│   │   ├── section.toml
│   │   ├── index.md
│   │   ├── installation.md
│   │   └── hello-world.md
│   ├── guide/
│   │   ├── section.toml
│   │   ├── index.md
│   │   ├── types.md
│   │   ├── concurrency.md
│   │   └── concurrency-diagram.svg
│   └── reference/
│       └── index.md
├── templates/
│   ├── default.mustache
│   ├── home.mustache
│   ├── documentation.mustache
│   └── partials/
│       ├── header.mustache
│       ├── footer.mustache
│       └── navigation.mustache
├── assets/
│   ├── site.css
│   ├── site.js
│   └── logo.svg
├── data/
│   ├── releases.toml
│   ├── benchmarks.json
│   └── platforms.toml
└── dist/
```

### 4.1 Input categories

| Input | Responsibility |
|---|---|
| `site.toml` | Site metadata and build configuration. |
| `content/` | Markdown documents and local assets. |
| `templates/` | Presentation templates and partials. |
| `assets/` | Site-wide static resources. |
| `data/` | Structured data exposed to templates. |
| `dist/` | Generated website output. |

Only content is required.

When no configuration file or content directory exists, the generator may treat the project root as the content directory, excluding reserved directories and generated output.

A minimal project may therefore consist of:

```text
my-site/
└── index.md
```

The generator must provide a built-in default template and stylesheet sufficient to produce a usable website.

---

## 5. Site configuration

### 5.1 Configuration format

Site configuration uses TOML.

The conventional configuration filename is `site.toml`.

All relative filesystem paths are resolved against the project root, not the process's current working directory.

Example:

```toml
[site]
title = "Slug"
description = "A small language for a new era of programming"
url = "https://sluglang.org"
language = "en"
version = "0.1.0"
tagline = "Small. Safe. Explicit."
repository = "https://github.com/sluglang/slug-rs"

[paths]
content = "content"
templates = "templates"
assets = "assets"
data = "data"
output = "dist"

[build]
strict = true
drafts = false
clean_urls = true

[defaults]
template = "default"

[markdown]
heading_ids = true
highlight = true
allow_html = false

[features]
search = true
sitemap = true
```

### 5.2 Configuration sections

| Section | Responsibility |
|---|---|
| `site` | Public site metadata. |
| `paths` | Input and output locations. |
| `build` | Build behaviour. |
| `defaults` | Default page properties. |
| `markdown` | Markdown processing options. |
| `features` | Optional generated functionality. |
| `menus` | Explicit navigation definitions. |

### 5.3 Site metadata

The `site` section is extensible.

Arbitrary user-defined metadata must be preserved and exposed to templates.

For example:

```toml
[site]
title = "Slug"
version = "0.1.0"

[site.social]
github = "sluglang"

[site.author]
name = "Slug contributors"
```

The generator does not need to interpret arbitrary metadata.

Recognized properties include:

| Property | Meaning | Default |
|---|---|---|
| `title` | Website title | Project directory name |
| `description` | Website description | Empty |
| `url` | Canonical public site URL | Unset |
| `language` | HTML document language | `en` |

Derived values, such as `site.base_path`, are computed by the generator.

A canonical site URL is required for features that depend on absolute URLs, such as sitemap generation.

### 5.4 Configuration validation

Generator-owned configuration sections should reject unknown properties in strict mode.

User-owned metadata sections should permit arbitrary properties.

This distinction allows the generator to catch misspelled configuration options without restricting user-defined content.

Configuration diagnostics should identify the source file and property responsible for the error.

Features not yet implemented must not be silently accepted as functional.

---

## 6. Content documents

### 6.1 Basic documents

Every discovered Markdown document represents a page by default.

```markdown
# Getting started

Slug is a small, safe programming language.

This guide introduces the language.
```

The generator derives the page title from the first level-one heading.

If no such heading exists, the title is derived from the filename.

### 6.2 Frontmatter

Documents may begin with TOML frontmatter delimited by `+++` lines.

```markdown
+++
title = "Getting started"
description = "Write your first Slug program."
template = "documentation"
order = 10
draft = false
tags = ["tutorial", "beginner"]
+++

# Getting started

Slug is a small, safe programming language.
```

Frontmatter is optional.

The frontmatter delimiter must occur at the beginning of the document, allowing an optional UTF-8 byte order mark.

Malformed frontmatter must produce a diagnostic rather than being silently interpreted as Markdown.

### 6.3 Recognized page metadata

| Property | Type | Meaning |
|---|---|---|
| `title` | String | Explicit page title. |
| `description` | String | Page summary. |
| `template` | String | Presentation template. |
| `url` | String | Public route override. |
| `order` | Integer | Navigation ordering. |
| `draft` | Boolean | Exclude from normal builds. |
| `hidden` | Boolean | Exclude from automatic navigation. |
| `tags` | List of strings | Content classification. |
| `aliases` | List of strings | Previous public routes. |

Unrecognized properties are preserved as custom page metadata.

Generator-owned derived properties, such as rendered HTML and source paths, cannot be overridden through frontmatter.

### 6.4 Draft and hidden semantics

Draft and hidden pages are distinct.

A draft page:

- Is excluded from normal production output.
- Is excluded from navigation, search indexes and sitemaps.
- May be included through an explicit build option.

A hidden page:

- Is generated normally.
- Is accessible through its public URL.
- Is excluded from automatically generated navigation.
- May still appear in search indexes and sitemaps.

Neither property constitutes access control.

---

## 7. Sections and inheritance

### 7.1 Content hierarchy

Directories beneath the content root represent content sections.

A section may contain:

- Pages.
- Child sections.
- A section landing page.
- Section metadata.
- Local assets.

The conventional section landing page is `index.md`.

A directory without an index page may still participate in the navigation hierarchy, but does not automatically acquire a public landing page.

### 7.2 Section configuration

A section may contain a `section.toml` file.

```toml
title = "Language guide"
description = "Learn the Slug programming language"
order = 20

[defaults]
template = "documentation"
```

Section-level metadata controls the section's identity and navigation.

The `defaults` table controls inheritable page properties.

### 7.3 Configuration precedence

Configuration is resolved in the following order, from lowest to highest precedence:

```text
Generator defaults
        |
        v
Site defaults
        |
        v
Ancestor section defaults
        |
        v
Immediate section defaults
        |
        v
Page frontmatter
        |
        v
Resolved page configuration
```

Only explicitly designated properties are inherited.

The initial implementation should support inheritance of the `template` property and may extend this to additional properties where justified.

Page-specific properties such as `title`, `url`, `aliases` and `order` should not be inherited.

### 7.4 Merge semantics

The initial implementation should use simple replacement semantics.

- Scalars replace inherited values.
- Lists replace inherited lists.
- Custom metadata is preserved.
- Arbitrary recursive merging is not required.

These rules should be deterministic and documented.

---

## 8. URLs and routing

### 8.1 Clean URLs

Clean URLs are enabled by default.

Public routes are derived from source paths relative to the content root.

| Source | Public route | Output file |
|---|---|---|
| `index.md` | `/` | `index.html` |
| `about.md` | `/about/` | `about/index.html` |
| `guide/index.md` | `/guide/` | `guide/index.html` |
| `guide/types.md` | `/guide/types/` | `guide/types/index.html` |
| `guide/concurrency.md` | `/guide/concurrency/` | `guide/concurrency/index.html` |

When clean URLs are disabled, non-index pages use `.html` routes.

### 8.2 URL stability

Routes must be derived from source filenames, not document titles.

Changing a title must not change the page's URL.

An explicit `url` property may override the inferred route.

```toml
url = "/language/concurrency/"
```

### 8.3 Base paths

The generator must support deployment beneath a URL prefix.

For example:

```toml
[site]
url = "https://example.github.io/slug/"
```

A logical route of `/guide/types/` becomes a deployed URL of:

```text
https://example.github.io/slug/guide/types/
```

The site model should distinguish:

- Logical route.
- Deployed URL path.
- Canonical absolute URL.
- Relative output filesystem path.

These concepts must not be conflated.

### 8.4 Route registry

Before rendering, the generator constructs a complete route registry.

The registry maps source documents to public routes and output paths.

It must detect:

- Duplicate routes.
- Duplicate output paths.
- Page and asset collisions.
- Alias collisions.
- Invalid routes.
- Output paths escaping the configured output directory.

Route validation must complete before output files are modified.

### 8.5 Aliases

Pages may declare previous routes.

```toml
aliases = ["/old-guide/", "/tutorial/"]
```

A subsequent implementation may generate static redirect pages for aliases.

Aliases participate in collision detection.

Because the output is static, generated redirect pages do not guarantee HTTP 301 responses. Server-specific redirect configuration is outside the initial scope.

---

## 9. Internal links

### 9.1 Source-relative links

Markdown documents should link naturally to other Markdown documents.

```markdown
Read about [concurrency](concurrency.md).

See the [installation guide](../getting-started/installation.md).
```

The generator resolves these links against the source document's directory.

It then uses the route registry to rewrite the link to the corresponding deployed URL.

This allows documents to remain navigable outside the generated website.

### 9.2 Link processing

Links should be classified as:

- Internal document links.
- Internal asset links.
- Same-page fragment links.
- Site-relative links.
- External URLs.
- Other supported URI schemes.

External links should not require network access during a normal build.

### 9.3 Fragment validation

When heading anchors are available, internal fragments should be validated.

```markdown
[Cancellation](concurrency.md#cancellation)
```

The generator verifies that both the destination document and heading anchor exist.

### 9.4 Link safety

Unsafe URI schemes must not be emitted into generated links when processing untrusted Markdown.

Link processing must operate on parsed Markdown structures rather than unrestricted regular-expression replacement of rendered HTML.

---

## 10. Navigation

### 10.1 Structural navigation

Structural navigation is derived from the content hierarchy.

It provides:

- Section navigation.
- Documentation sidebars.
- Breadcrumbs.
- Previous and next pages.
- Section page listings.

Example:

```text
Getting started
  Installation
  Hello world

Language guide
  Types
  Functions
  Concurrency

Reference
  Standard library
  Language specification
```

### 10.2 Ordering

Navigation entries with an explicit `order` appear before entries without one.

Explicit orders are sorted numerically.

Entries with identical orders are sorted by title, with source path as a deterministic final tie-breaker.

The ordering comparison must be locale-independent.

Previous and next navigation should initially follow the ordered visible pages within the current section.

### 10.3 Explicit menus

Named menus may be defined in site configuration.

```toml
[[menus.main]]
label = "Home"
page = "index.md"

[[menus.main]]
label = "Get started"
page = "getting-started/index.md"

[[menus.main]]
label = "Documentation"
page = "guide/index.md"

[[menus.main]]
label = "GitHub"
url = "https://github.com/sluglang/slug-rs"

[[menus.footer]]
label = "About"
page = "about.md"
```

Each entry must specify either `page` or `url`, but not both.

Internal page references are resolved through the route registry.

Explicit menus preserve declaration order.

---

## 11. Markdown processing

### 11.1 Library requirements

The generator should use Slug's existing `slug.text.markdown` library.

The required capabilities are:

- Markdown parsing.
- HTML rendering.
- Heading extraction.
- Link and image inspection.
- Code block extraction.
- Plain-text extraction.
- Document transformation.

The implementation should evaluate existing library exports before adding functionality.

### 11.2 Document representation

The generator should retain access to parsed document structures until content transformations are complete.

The preferred processing sequence is:

```text
Markdown source
       |
       v
Parsed document
       |
       v
Heading identification
       |
       v
Link and asset resolution
       |
       v
Code block transformation
       |
       v
HTML rendering
```

The Markdown library should remain independent of the site generator's routing, navigation and configuration model.

### 11.3 Heading anchors

Heading identifiers should be deterministic.

Duplicate heading names must receive unique identifiers.

For example:

```text
Installation     -> installation
Getting started  -> getting-started
Installation     -> installation-2
```

The exact normalization algorithm, including Unicode handling, must be specified and tested before implementation is considered stable.

### 11.4 Tables of contents

The generator derives a table of contents from heading information.

Each entry should expose:

- Heading text.
- Heading level.
- Anchor identifier.
- Fragment URL.
- Child entries, where applicable.

### 11.5 Raw HTML

Raw HTML in Markdown is disabled by default.

Enabling raw HTML is an explicit trust decision made by the site author.

Disabling raw HTML alone does not constitute complete HTML sanitization. URL handling, escaping and any future extension-generated HTML must also be considered.

---

## 12. Templates

### 12.1 Template engine

The generator should use Slug's existing `slug.text.mustache` library.

Templates remain logicless.

Complex data preparation belongs in the generator or an explicit Slug build script.

### 12.2 Template resolution

The resolved page template determines which Mustache file is loaded.

For example:

```toml
template = "documentation"
```

Resolves to:

```text
templates/documentation.mustache
```

The built-in default template is used when no custom default template is provided.

A missing explicitly requested template must produce a diagnostic.

### 12.3 Partials

Partials are reusable presentation fragments.

```text
templates/
  documentation.mustache
  partials/
    header.mustache
    footer.mustache
    navigation.mustache
```

A template references a partial using conventional Mustache syntax:

```html
{{> header}}
```

Partial resolution must remain within the configured template directory or built-in template resources.

Recursive partial expansion must be bounded.

### 12.4 Example template

```html
<!DOCTYPE html>
<html lang="{{site.language}}">
<head>
    <meta charset="utf-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <title>{{page.title}} | {{site.title}}</title>

    <meta name="description"
          content="{{page.description}}">

    <link rel="stylesheet"
          href="{{site.base_path}}/assets/site.css">
</head>
<body>
    {{> header}}

    <main>
        {{{page.html}}}
    </main>

    {{> footer}}
</body>
</html>
```

Ordinary template variables should be HTML escaped.

Rendered page HTML is inserted explicitly using unescaped Mustache syntax.

---

## 13. Template data contract

The template data model is a public interface of the generator.

Its structure should be documented and maintained with compatibility in mind.

| Object | Responsibility |
|---|---|
| `site` | Site metadata and derived public URL information. |
| `page` | Current page metadata and rendered content. |
| `section` | Current section and its page summaries. |
| `navigation` | Structural navigation hierarchy. |
| `menus` | Named explicit menus. |
| `breadcrumbs` | Current page's ancestor navigation. |
| `toc` | Current page's table of contents. |
| `previous` | Previous visible page summary. |
| `next` | Next visible page summary. |
| `data` | User-supplied structured data. |

### 13.1 Page data

The page object should expose:

```text
page
  title
  description
  source
  route
  url
  canonical_url
  template
  html
  tags
  draft
  hidden
  metadata
```

Custom page metadata is available through `page.metadata`.

### 13.2 Page summaries

Navigation, section listings and related page references should use lightweight page summaries.

A page summary contains identifying and navigational information but does not include rendered page HTML or recursive references to the entire site.

This avoids circular data structures and unnecessary memory consumption.

### 13.3 Context-specific navigation

Navigation entries should expose flags such as:

- `active`
- `ancestor`
- `has_children`

These are computed by the generator for the current page.

Templates should not need to calculate navigation state themselves.

---

## 14. Structured data

### 14.1 Data directory

The optional data directory contains JSON and TOML documents.

```text
data/
  releases.toml
  benchmarks.json
  platforms.toml
```

Files are parsed and made available through the template's `data` object.

The filename without its extension becomes the data key.

Nested directories may become nested data objects.

Duplicate data keys must produce a diagnostic.

### 14.2 Example

```toml
[[platforms]]
name = "macOS"
architecture = "ARM64"
supported = true

[[platforms]]
name = "Linux"
architecture = "x86_64"
supported = true
```

A Mustache template can consume this information:

```html
{{#data.platforms.platforms}}
    <div>
        <h3>{{name}}</h3>
        <p>{{architecture}}</p>
    </div>
{{/data.platforms.platforms}}
```

### 14.3 Intended applications

Structured data is particularly useful for:

- Release information.
- Benchmark results.
- Supported platforms.
- Contributor listings.
- Library inventories.
- Download links.
- Compatibility information.

Data may be generated by external CI processes or explicit Slug build scripts.

---

## 15. Static assets

### 15.1 Global assets

Files beneath the configured assets directory are copied to the generated site's `assets/` directory, preserving relative paths.

```text
assets/site.css
    -> dist/assets/site.css

assets/images/logo.svg
    -> dist/assets/images/logo.svg
```

### 15.2 Document-local assets

Documents may reference assets relative to their source location.

```text
content/
  guide/
    concurrency.md
    concurrency-diagram.svg
```

```markdown
![Concurrency architecture](concurrency-diagram.svg)
```

The generator copies referenced local assets and rewrites their links.

The proposed default is to preserve their path relative to the content root.

```text
content/guide/concurrency-diagram.svg
    -> dist/guide/concurrency-diagram.svg
```

Unreferenced content-local assets need not be copied in the initial implementation.

### 15.3 Asset processing

Initial asset processing consists of copying files without modification.

Future capabilities may include content hashing and cache-busting URLs.

Image resizing, JavaScript compilation and CSS bundling are not initial requirements.

---

## 16. Build architecture

### 16.1 Build pipeline

```text
Configuration    Markdown    Templates    Data    Assets
      |              |           |          |        |
      +--------------+-----------+----------+--------+
                             |
                             v
                   Load and validate inputs
                             |
                             v
                    Discover content files
                             |
                             v
                   Parse documents and data
                             |
                             v
                    Construct site model
                             |
                             v
                   Build the route registry
                             |
                             v
                 Validate and resolve links
                             |
                             v
                  Transform and render pages
                             |
                             v
                    Construct output plan
                             |
                             v
                     Write static website
```

### 16.2 Architectural boundaries

The generator should distinguish four primary layers.

**Input layer**

Responsible for filesystem discovery, configuration parsing and loading source documents.

**Model layer**

Responsible for constructing pages, sections, routes, navigation and metadata.

**Rendering layer**

Responsible for Markdown transformations, template contexts and output generation.

**Output layer**

Responsible for validating output paths, copying assets and writing generated files.

### 16.3 Site model

The resolved site model should be immutable.

Conceptual model types include:

```text
SiteConfig
SourceDocument
Section
Page
PageSummary
Route
RouteRegistry
Asset
NavigationEntry
Menu
SiteModel
RenderedPage
OutputPlan
Diagnostic
BuildResult
```

The exact Slug type definitions should be established during implementation.

### 16.4 Output planning

Rendering should produce an output plan before writing files.

An output plan identifies:

- Destination path.
- Generated content or source asset.
- Producing page or build stage.
- Optional content hash.

The complete output plan must be checked for collisions and unsafe paths.

This separation also creates a foundation for incremental builds, dry-run diagnostics and deterministic testing.

### 16.5 Output ownership

The generator must not assume that an arbitrary configured output directory can safely be deleted.

The output directory must not overlap the content, template, data or asset directories.

Cleaning should operate only on a recognized generator-owned output directory or files recorded in a generated ownership manifest.

A failed build should preserve the previous successful output wherever practical.

A staged build followed by publication is preferable to deleting the previous website before rendering begins.

---

## 17. Library-first architecture

The command-line application should be a consumer of the generator library.

```text
+-------------------+    +----------------------+
| Standard SSG CLI  |    | Custom Slug build    |
+---------+---------+    +----------+-----------+
          |                         |
          +------------+------------+
                       |
                       v
             +-------------------+
             | SSG public API    |
             +---------+---------+
                       |
          +------------+------------+
          |            |            |
          v            v            v
      Site model    Rendering    Output
          |            |            |
          +------------+------------+
                       |
                       v
             Slug reusable libraries
```

A conceptual public API might resemble:

```slug ignore
val ssg = import("slug.site")

val config = ssg.load("site.toml")
val model = ssg.discover(config)
val rendered = ssg.render(model)

ssg.write(rendered)
```

This API is illustrative and must be refined against the current Slug language and library contracts.

The generator should expose meaningful build stages rather than requiring all consumers to use a single opaque build function.

A convenience build function may compose the standard stages.

---

## 18. Programmable builds

Custom Slug build scripts may eventually:

- Generate additional pages.
- Transform structured data.
- Generate API references.
- Validate executable examples.
- Add specialized content transformations.
- Inspect build diagnostics.
- Customize output publication.

A conceptual pipeline is:

```text
Load configuration
        |
        v
Discover content
        |
        v
Custom Slug transformations
        |
        v
Resolve and validate site model
        |
        v
Render
        |
        v
Write output
```

Custom transformations must occur before dependent validation and rendering stages, or explicitly trigger their recomputation.

The standard generator must not automatically discover and execute arbitrary build scripts.

Programmable builds require explicit invocation.

No plugin lifecycle or hook-registration framework is required initially.

---

## 19. Command-line interface

The working command name is `ssg`.

The final executable or invocation mechanism may depend on Slug's application packaging facilities.

| Command | Responsibility |
|---|---|
| `ssg init` | Initialize a minimal project. |
| `ssg build` | Generate a website. |
| `ssg check` | Validate inputs without publishing output. |
| `ssg serve` | Build and serve the generated website locally. |
| `ssg serve --watch` | Rebuild when inputs change. |
| `ssg clean` | Remove recognized generated output. |

Proposed common options:

```text
--project <directory>
--config <file>
--output <directory>
--drafts
--strict
--diagnostic-format <text|json>
```

Explicit command-line options override corresponding configuration values.

The command-line interface should provide:

- Meaningful exit codes.
- Human-readable diagnostics.
- Machine-readable diagnostics.
- A concise build summary.
- Help information.

A failed build must return a nonzero exit code.

---

## 20. Diagnostics

Diagnostics should be structured values rather than exclusively formatted strings.

A diagnostic should contain, where applicable:

```text
severity
code
message
source
line
column
related_source
suggestion
```

Example:

```text
ERROR SSG-LINK-001
content/guide/types.md:42

Internal link references a missing document:
    ../getting-started/setup.md

Did you mean:
    ../getting-started/installation.md
```

Required validation includes:

- Invalid TOML.
- Malformed frontmatter.
- Unknown generator configuration.
- Missing templates.
- Missing partials.
- Invalid internal links.
- Missing local assets.
- Duplicate public routes.
- Conflicting output paths.
- Unsafe filesystem paths.
- Invalid menu references.
- Invalid structured data.

Strict mode may promote designated warnings to errors.

Fundamental safety and output-integrity errors must remain errors regardless of strict mode.

---

## 21. Reusable Slug libraries

### 21.1 Existing library inventory

The following modules have been identified in the Slug repository's clutch manifest:

| Module | Intended use |
|---|---|
| `slug.text.markdown` | Markdown parsing and rendering. |
| `slug.text.markdown.block` | Block-level Markdown functionality. |
| `slug.text.markdown.inline` | Inline Markdown functionality. |
| `slug.text.markdown.data` | Markdown data representation. |
| `slug.text.mustache` | Template rendering. |
| `slug.io.fs` | Filesystem access. |
| `slug.net.http` | Local preview server. |
| `slug.fmt.toml` | Configuration and frontmatter. |
| `slug.fmt.json` | Structured data and search indexes. |
| `slug.crypto.hash` | Content hashing and build fingerprints. |
| `slug.string` | Text processing. |
| `slug.time` | Build timing and future watch debouncing. |

The presence of these modules has been established, but their complete API coverage requires verification.

### 21.2 Candidate library additions

**`slug.path`**

Pure filesystem path manipulation:

- Join.
- Normalize.
- Basename and dirname.
- Extension inspection and replacement.
- Relative path calculation.
- Absolute path detection.

POSIX and Windows semantics should be explicitly defined.

Lexical normalization must not be mistaken for filesystem-level containment validation.

**`slug.net.url`**

URL manipulation independent of HTTP:

- Parse.
- Resolve relative URLs.
- Encode and decode URL components.
- Construct URLs.
- Inspect paths, queries and fragments.

**`slug.text.html`**

Reusable HTML utilities:

- Escape.
- Decode entities.
- Extract plain text.
- Potential future sanitization.

**`slug.text.highlight`**

Language-aware source code highlighting:

- Tokenization.
- Token categories.
- Source positions.
- HTML presentation.
- Potential terminal presentation.

The initial implementation may focus exclusively on Slug.

**Filesystem extensions**

Potential additions to `slug.io.fs`:

- Recursive discovery.
- File metadata.
- File copying.
- Filesystem watching.
- Safe directory traversal.

**Glob matching**

A reusable pattern-matching library may be justified when exclusion patterns or selective discovery become necessary.

### 21.3 Upstream development policy

The generator should drive library development through concrete requirements.

Before adding a library:

1. Identify the application requirement.
2. Inspect existing Slug functionality.
3. Determine whether the functionality is application-specific or generally reusable.
4. Define the smallest useful library contract.
5. Implement and test it independently.
6. Consume it from the generator.

Prefer pure Slug implementations where practical.

Use native clutches when platform integration, existing robust implementations or measurable performance requirements justify them.

No new language syntax or VM functionality should be introduced solely for this project without separate justification.

---

## 22. Syntax highlighting

Syntax highlighting is a subsequent feature.

The Markdown processor identifies fenced code blocks and their declared languages.

````markdown
```slug
val numbers = [1, 2, 3]
```
````

A highlighter produces categorized tokens.

The renderer converts tokens into escaped HTML with CSS classes.

```text
Source code
     |
     v
Language tokenizer
     |
     v
Categorized tokens
     |
     +----------+
     |          |
     v          v
HTML output   Terminal output
```

For Slug source code, reusing compiler lexer functionality should be evaluated against implementing a portable highlighter in Slug.

Highlighting must not execute code.

Unknown languages should fall back to safely escaped plain code.

---

## 23. Executable documentation

Executable documentation is a particularly valuable extension for the Slug language website.

Documents may explicitly mark examples as testable.

````markdown
```slug test
val numbers = [1, 2, 3]
assert(len(numbers) == 3)
```
````

An explicitly enabled documentation validation stage may:

1. Extract marked code blocks.
2. Compile the examples.
3. Execute them in isolated environments.
4. Apply resource limits.
5. Validate results.
6. Associate failures with source document locations.

Potential example categories include:

- Compile-only examples.
- Executable examples.
- Expected-output examples.
- Expected-error examples.

Executable examples must be opt-in.

They must not inherit unrestricted filesystem, network or host capabilities.

A normal website build must never execute code merely because it appears in a Markdown document.

---

## 24. Generated reference documentation

The Slug website should eventually support generated library reference pages.

A custom build stage could consume module metadata or compiler-provided descriptions and produce synthetic content documents.

```text
Module descriptions
        |
        v
Reference page generator
        |
        v
Generated content documents
        |
        v
Standard SSG pipeline
```

Generated pages should participate in the same routing, navigation, validation and rendering processes as authored pages.

Generated reference documentation must not require special-case rendering logic throughout the generator.

---

## 25. Search and discovery

### 25.1 Search index

A static search index may be generated as JSON.

Example conceptual entry:

```json
{
  "title": "Structured concurrency",
  "url": "/guide/concurrency/",
  "description": "Managing concurrent tasks in Slug",
  "headings": ["Spawning tasks", "Cancellation"],
  "text": "Structured concurrency ensures..."
}
```

The index should contain extracted text rather than rendered HTML.

Draft pages are excluded from production indexes.

Search should operate without requiring a backend service.

The browser-side search implementation belongs to the presentation layer.

### 25.2 Sitemap

The generator may produce `sitemap.xml` using canonical absolute URLs.

Draft pages and redirect aliases should be excluded.

Modification timestamps should not be invented or derived from build time by default.

### 25.3 Additional generated resources

Future extensions may include:

- RSS or Atom feeds.
- Tag indexes.
- Download manifests.
- Machine-readable documentation indexes.
- Agent-oriented documentation summaries.

These should be implemented only when concrete consumers justify them.

---

## 26. Local preview and watching

The local preview server should use Slug's existing HTTP functionality.

It serves generated output rather than implementing a second dynamic rendering system.

The server should bind to the loopback interface by default.

A later watch mode may use filesystem events:

```text
Filesystem watcher
        |
        v
Change notification channel
        |
        v
Debounce and coalesce events
        |
        v
Build coordinator
        |
        v
Publish successful output
        |
        v
Local HTTP preview server
```

The watcher and HTTP server may run concurrently using Slug's structured concurrency facilities.

Requirements include:

- Ignore generated output changes.
- Coalesce bursts of filesystem events.
- Prevent overlapping builds.
- Preserve the last successful output after failed rebuilds.
- Handle cancellation and shutdown cleanly.
- Report build diagnostics without terminating the preview server.

Browser live reload may be added later.

---

## 27. Parallel and incremental builds

### 27.1 Parallel rendering

Once the site model and route registry are complete, individual pages can generally be rendered independently.

```text
          Immutable site model
                    |
       +------------+------------+
       |            |            |
       v            v            v
   Render A     Render B     Render C
       |            |            |
       +------------+------------+
                    |
                    v
          Validated output plan
                    |
                    v
              Publish output
```

Slug's parallel execution facilities may be used where their transfer and resource semantics permit.

Parallelism must be bounded.

The final output must not depend on worker scheduling or completion order.

Parallel rendering should be introduced only after a correct sequential implementation exists.

### 27.2 Incremental builds

A future incremental build implementation may track dependencies and content hashes.

Potential dependencies include:

- Source documents.
- Templates.
- Partials.
- Site configuration.
- Section configuration.
- Structured data.
- Navigation.
- Referenced assets.
- Generator and library versions.

A changed document may invalidate more than its own output because navigation, search indexes or related pages may depend upon it.

A full rebuild remains the reference implementation against which incremental correctness is tested.

---

## 28. Security and resource management

The generator must treat input content and configuration as potentially untrusted.

Required safeguards include:

- Prevent input and output path traversal.
- Validate filesystem containment, including symbolic links.
- Reject conflicting output locations.
- Avoid implicit network access.
- Avoid implicit code execution.
- Escape ordinary template variables.
- Disable raw Markdown HTML by default.
- Reject unsafe generated link schemes.
- Bound template recursion.
- Bound parallel work.
- Handle excessively large inputs predictably.
- Never expose the project root through the preview server.

Custom templates, explicitly enabled raw HTML and programmable build scripts are trusted author inputs unless additional isolation is introduced.

The generator is not intended to be a complete sandbox for arbitrary third-party websites.

---

## 29. Testing strategy

### 29.1 Unit tests

Individual components should be tested independently.

Required coverage includes:

- Configuration parsing and defaults.
- Frontmatter extraction.
- Inheritance precedence.
- Path normalization.
- Route generation.
- Route collision detection.
- Navigation ordering.
- Link rewriting.
- Heading identifiers.
- Asset mapping.
- Template context construction.
- Diagnostic generation.

### 29.2 Integration tests

Small fixture websites should exercise complete builds.

Suggested fixtures:

```text
tests/
  fixtures/
    minimal/
    configured/
    nested-sections/
    custom-templates/
    structured-data/
    local-assets/
    broken-links/
    duplicate-routes/
    draft-pages/
    base-path/
    unsafe-paths/
```

Each fixture should define expected output or expected diagnostics.

### 29.3 Golden output tests

Representative websites should be compared against known expected generated files.

Golden tests should verify HTML, navigation, rewritten URLs and output structure.

### 29.4 Determinism tests

Build the same fixture repeatedly and compare output paths and file contents.

When parallel builds are introduced, sequential and parallel output must be equivalent.

When incremental builds are introduced, incremental and full-build output must be equivalent.

### 29.5 Real-world acceptance testing

The Slug programming language website is the primary real-world acceptance project.

The generator should evolve through requirements discovered while building and maintaining that website.

---

## 30. Implementation milestones

### Milestone 0 — Repository and library audit

Establish the project repository and verify existing Slug library capabilities.

Deliverables:

- Project README.
- This design brief.
- Initial project structure.
- Library capability matrix.
- Minimal Slug application.
- Test harness.

Acceptance criteria:

- The application executes successfully.
- Existing Markdown, Mustache, TOML and filesystem APIs are understood.
- Missing capabilities are documented as concrete requirements.

### Milestone 1 — Minimal static generator

Implement a complete vertical slice from Markdown input to HTML output.

Deliverables:

- Content discovery.
- Markdown rendering.
- Built-in default template.
- Output path generation.
- Asset copying.
- Basic build command.

Acceptance criteria:

- A directory containing only `index.md` builds successfully.
- Multiple Markdown documents generate distinct pages.
- The resulting website works without a Slug runtime on the hosting server.
- Repeated builds produce identical output.

### Milestone 2 — Configuration and content model

Deliverables:

- `site.toml`.
- Frontmatter.
- Page metadata.
- Section configuration.
- Inheritance.
- Immutable resolved site model.
- Route registry.

Acceptance criteria:

- Site and page configuration overrides work predictably.
- Invalid configuration produces actionable diagnostics.
- Duplicate routes fail before output publication.
- Draft and hidden semantics are respected.

### Milestone 3 — Templates and navigation

Deliverables:

- Custom Mustache templates.
- Partials.
- Template data contract.
- Structural navigation.
- Explicit menus.
- Breadcrumbs.
- Previous and next pages.
- Structured data loading.

Acceptance criteria:

- The Slug website can use distinct homepage and documentation layouts.
- Navigation updates automatically when content changes.
- Templates can consume JSON and TOML data.
- Missing templates and invalid menu references are reported.

### Milestone 4 — Documentation functionality

Deliverables:

- Internal link rewriting.
- Link validation.
- Document-local assets.
- Heading identifiers.
- Tables of contents.
- Syntax highlighting.

Acceptance criteria:

- Source-relative Markdown links work both in the repository and generated website.
- Broken internal links fail validation.
- Duplicate headings receive deterministic anchors.
- Slug examples are presented with syntax highlighting.

### Milestone 5 — Production website

Deliverables:

- Slug homepage.
- Getting-started documentation.
- Introductory tutorial.
- Language guide.
- Search index.
- Sitemap.
- Deployment base-path support.
- CI build integration.

Acceptance criteria:

- The Slug website is generated entirely by SSG.
- Generated output can be deployed to static hosting.
- Website builds require no external template or Markdown processing tools.
- CI rejects invalid documentation.

### Milestone 6 — Developer experience

Deliverables:

- Local preview server.
- Filesystem watching.
- Structured diagnostics.
- Safe cleaning.
- Improved build summaries.

Acceptance criteria:

- Content changes trigger automatic rebuilds.
- Failed builds preserve the last successful website.
- Preview server shutdown is clean.
- Diagnostics are consumable by humans and agents.

### Milestone 7 — Programmable documentation

Deliverables:

- Public build-stage API.
- Explicit custom build scripts.
- Executable documentation validation.
- Generated library references.

Acceptance criteria:

- Custom Slug code can generate additional pages.
- Generated pages use the standard build pipeline.
- Marked examples can be validated under resource limits.
- Ordinary builds do not execute documentation examples.

### Milestone 8 — Performance

Deliverables:

- Build performance measurements.
- Bounded parallel rendering.
- Dependency tracking.
- Incremental builds.

Acceptance criteria:

- Optimizations demonstrate measurable improvements.
- Sequential and parallel output are equivalent.
- Incremental and full-build output are equivalent.
- Resource consumption remains predictable.

---

## 31. Suggested implementation organization

The following is a proposed logical organization, subject to Slug's current module and packaging conventions.

```text
slug-site-generator/
├── README.md
├── docs/
│   ├── design.md
│   ├── configuration.md
│   ├── content.md
│   ├── templates.md
│   └── architecture.md
├── src/
│   ├── main.slug
│   ├── config.slug
│   ├── discovery.slug
│   ├── frontmatter.slug
│   ├── model.slug
│   ├── sections.slug
│   ├── routes.slug
│   ├── navigation.slug
│   ├── links.slug
│   ├── assets.slug
│   ├── data.slug
│   ├── templates.slug
│   ├── render.slug
│   ├── output.slug
│   └── diagnostics.slug
├── resources/
│   ├── templates/
│   └── assets/
├── tests/
│   └── fixtures/
└── examples/
    ├── minimal/
    └── documentation/
```

Modules should be introduced as implementation requires them rather than creating empty architectural scaffolding in advance.

---

## 32. Open design decisions

The following decisions require confirmation during implementation.

| Decision | Proposed direction |
|---|---|
| Public library namespace | `slug.site`, subject to packaging conventions. |
| CLI invocation | `ssg`, subject to application packaging. |
| Frontmatter | TOML delimited by `+++`. |
| Section metadata | `section.toml`. |
| Heading normalization | Deterministic algorithm with documented Unicode handling. |
| Local asset publication | Preserve content-relative paths. |
| Output publication | Staged build with explicit output ownership. |
| Syntax highlighting | Evaluate compiler lexer reuse versus pure Slug implementation. |
| Executable examples | Explicit opt-in with isolated capabilities. |
| Parallel rendering | Introduce only after profiling sequential builds. |
| Incremental caching | Defer until dependency relationships are understood. |

---

## 33. Definition of success

Slug Site Generator succeeds when it provides a straightforward path from Markdown documents to a complete, maintainable static website.

The project should demonstrate that:

- Slug is capable of implementing useful developer tooling.
- A small set of reusable libraries can support substantial applications.
- Configuration can remain simple without sacrificing extensibility.
- Documentation can remain portable and independently useful.
- Website generation can be deterministic, safe and testable.
- Language documentation can become part of the language's validation infrastructure.

The initial implementation should prioritize correctness, simplicity and completeness of the smallest useful build pipeline.

Additional functionality should be driven by real requirements rather than speculative generalization.

**Simple websites require documents. Configured websites require data. Programmable websites require Slug.**