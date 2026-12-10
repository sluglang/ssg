# Proposed GitHub Pages hosting

The intended public address is https://ssg.sluglang.org/. website/site.toml now
generates canonical URLs and sitemap locations for that root mount. No /ssg
prefix is needed on the custom hostname. A temporary build for the default
https://sluglang.github.io/ssg/ project URL would need that full URL in site.url
instead, so links receive /ssg until the custom domain is configured. This setting does not configure hosting.

## Build the artifact

From the repository root, using the existing approved installation:

```sh
"$SLUG_HOME/target/release/slug" tests/all.slug
node --test tests/search-client.test.js
"$SLUG_HOME/target/release/slug" src/main.slug check --project website
"$SLUG_HOME/target/release/slug" src/main.slug build --project website
python3 tests/check-website.py website/dist --canonical https://ssg.sluglang.org/
```

The deployment artifact is website/dist, with index.html at its root. It contains
static files and requires no Slug runtime on GitHub Pages. The hosted workflow now
uses the checksum-pinned Slug v0.7.0 release on a disposable GitHub-hosted runner;
see [CI setup](website-ci.md). Keep generated output out of source commits.

## Repository eligibility and setup

Checked on 2026-11-28: origin points to sluglang/ssg; the repository is now public,
its default branch is master. Pages was initially disabled and is now configured
for Actions with HTTPS enforced. No visibility change was made by this task.
The proof of concept is live at https://sluglang.github.io/ssg/
using website/site-github.toml; site.toml retains the custom-domain root for later.

GitHub Pages is available for public repositories on Free, and private repositories
on applicable paid plans. The current public repository can use the public-repo
Pages path. See [GitHub eligibility
and workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

For an Actions deployment, configure Pages to use GitHub Actions. The build job
uploads website/dist as a Pages artifact; a deployment job uses the github-pages
environment and Pages/OIDC write permissions. The hosted release-package workflow
passed verification and deployment; see [execution evidence](website-ci.md).
Website changes pushed or merged to master deploy automatically. Manual dispatch
defaults to verification only. See [the official publishing
workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Custom domain and DNS

Set the Pages custom domain to ssg.sluglang.org before adding the DNS record.
For the current sluglang-owned repository, create this DNS record:

```text
Type:   CNAME
Name:   ssg
Target: sluglang.github.io
```

The target excludes the repository path. If the publishing owner changes, use
that owner's default github.io hostname instead. After domain setup and certificate
availability, enable Enforce HTTPS. With an Actions deployment, a repository
CNAME file is ignored; the custom domain is configured in Pages settings. See
[GitHub's custom-domain instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

Pages Actions publishing was enabled and the reviewed artifact deployed for the
POC. DNS, custom-domain settings, and repository visibility were not changed.
The custom-domain switch remains a separate step. Review each artifact before
publishing another version.

The complete local verification gate is `python3 scripts/verify-website.py`.
See [workflow activation](website-ci.md) before enabling automated hosting.
