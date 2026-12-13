# Field Notes: an unrelated theme consumer

This example uses the reference docs theme without website branding, product
metadata, a homepage layout, custom assets, or custom template data. It is the
portability fixture for the theme's generic defaults.

From the repository root, with the configured existing Slug installation:

```sh
"$SLUG_HOME/bin/slug" . check --project examples/themed
"$SLUG_HOME/bin/slug" . build --project examples/themed
"$SLUG_HOME/bin/slug" . build --project examples/themed --config site-subpath.toml
```

site.toml selects ../../themes/slug-docs directly. No local theme copy or
preparation step is required; only dist is generated. The complete website
verifier checks this unrelated consumer at both root and /handbook mounts.
