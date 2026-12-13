# Deployment URLs and filename policy

Set the canonical public site URL to mount the generated site at a subpath:

```toml
[site]
url = "https://example.com/docs/"
```

SSG derives site.base_path as /docs, without a trailing slash. Both /docs and
/docs/ URL spellings are accepted. A host-only URL or its trailing-slash form
has an empty base path. Leaving site.url unset also selects root hosting, with
no canonical links. site.base_path remains generator-owned and cannot be set
independently. Nested prefixes such as /projects/slug/docs/ are supported.

Publish the **contents** of dist at the configured public mount. The generator
does not create a dist/docs directory or configure hosting. No deployment,
publication to a host, network check, or hosting account action occurs in build.

## Logical routes, deployed URLs, and output files

For guide/start.md with the default clean URL mode:

| Value | Root hosting | site.url=https://example.com/docs/ |
|---|---|---|
| page.route | /guide/start/ | /guide/start/ |
| page.url | /guide/start/ | /docs/guide/start/ |
| page.output | guide/start/index.html | guide/start/index.html |
| page.canonical_url | Empty if URL unset | https://example.com/docs/guide/start/ |
| site.base_path | Empty | /docs |

A frontmatter url='/manual/' still sets the logical route /manual/; the deployed
URL becomes /docs/manual/. In .html mode a logical /guide/start.html becomes
/docs/guide/start.html. Source identities, aliases, registry keys, output paths,
collision checks, and plan.analysis source keys remain unchanged by deployment.
Registry bySource routes and byRoute keys remain logical. plan.headings is keyed
by deployed page URL so fragment validation uses the emitted paths.

Canonical URLs join site.url with the logical route exactly once. The built-in
layout and documentation example emit a canonical link only when site.url is
set. Custom templates can use page.has_canonical_url, since empty strings are
truthy in the installed Mustache engine:

```mustache
{{#page.has_canonical_url}}
<link rel="canonical" href="{{page.canonical_url}}">
{{/page.has_canonical_url}}
```

## Authoring portable links and templates

Markdown source-relative links and assets, authored site-relative URLs, and
named-menu page/URL entries retain logical site paths in source:

```markdown
[Guide](guide/start.md#topic)
[Guide by logical URL](/guide/start/#topic)
![Global logo](/assets/logo.svg)
```

Under /docs these become /docs/guide/start/#topic and /docs/assets/logo.svg.
Queries and fragments retain their spelling. Same-page fragments, query-only
links, TOC fragments, absolute URLs, and network-path references are preserved.
Navigation, breadcrumbs, section listings, sequence links, active-menu paths,
and canonical URLs use the deployed page URL. Alias-only targets still fail.

Do not manually add the deployment prefix to logical links. There is no heuristic
that strips an existing-looking prefix: a real logical route /docs/ under a
/docs mount is correctly deployed at /docs/docs/. To intentionally link outside
the mount, author an absolute URL. The logical/deployed distinction is explicit.

SSG does not rewrite literal URLs inside Mustache templates, site custom fields,
copied CSS/SVG/HTML, or other static assets. Use the supplied context in layouts:

```mustache
<link rel="stylesheet" href="{{site.base_path}}/assets/ssg.css">
<a href="{{page.url}}">{{page.title}}</a>
```

The built-in and documentation layouts use this pattern. The existing asset
copy contract remains byte-for-byte with no recursive dependency processing.

## URL and filename policy

site.url accepts an explicit lowercase http/https scheme, the existing limited
ASCII host syntax, and an optional ASCII path. Queries, fragments, user-info,
whitespace, backslashes, percent escapes, empty/repeated path segments, and dot/
parent traversal segments are rejected. A single final slash is accepted and
removed only from derived base_path. The original site.url spelling is retained.
Host handling is a limited character policy, not a full standards URL/authority,
IDNA, port, or IPv6 validator. External destinations are never fetched.

The first release deliberately retains ASCII publishable paths: letters,
digits, dots, hyphens, underscores, and path separators. Published Markdown
source names must satisfy that policy even when an explicit route is supplied.
Referenced local assets, global assets, explicit routes, and deployment prefixes
use the same character boundary. Spaces, Unicode filenames, and encoded filename
forms such as %20 or %2F are unsupported and rejected, not decoded. Unreferenced
content files are not published automatically. Physical project/config/input
root paths are filesystem paths and are not subject to this URL filename rule.

Unicode **heading text and fragments** remain supported under their separately
specified [heading policy](headings.md); this does not enable Unicode filenames.
Broader filename support is explicitly deferred for the first release. It needs
separate rules/tests for UTF-8 encoding, decoding once, reserved separators,
normalization, case/normalization collisions, and portable filesystem behavior.
No general URL encoder/parser is claimed by retaining this boundary.

## Example and API

The same documentation content can be built for either mount:

```sh
"$SLUG_HOME/bin/slug" . build --project examples/documentation
"$SLUG_HOME/bin/slug" . check --project examples/documentation --config site-subpath.toml
"$SLUG_HOME/bin/slug" . build --project examples/documentation --config site-subpath.toml
```

Both configurations use the same owned dist output; the final build selects its
URL presentation. Build with the default config again to restore root URLs.

urls.parse(siteUrl, source) returns Deployment {origin, base_path} with
SSG-CONFIG-001 source/property failures. urls.deploy(logicalPath, basePath) joins
validated paths; urls.canonical(siteUrl, logicalRoute) builds the optional absolute
URL. These helpers do not accept or infer already deployed URLs. links.rewrite
and menus.resolve accept an optional final basePath, defaulting to empty for
existing direct callers. site.plan supplies the configured value. Checks remain
non-writing and failed plans/builds preserve the previous output.
