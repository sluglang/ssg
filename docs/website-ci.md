# Website verification and Pages proof of concept

The hosted workflow uses the complete [Slug v0.7.0 release](https://github.com/sluglang/slug-rs/releases/tag/v0.7.0).
It downloads the Linux archive, verifies its pinned SHA-256, and unpacks the runner,
modules, and native libraries together. This release includes split channel ends
and `project.toml` discovery.

## Local verification

```sh
python3 scripts/verify-website.py
```

This requires the existing full Slug checkout runtime with split channel ends,
absolute SLUG_HOME, Node, and Python 3 without optimization. The verified checkout
revision is `7f518013`, whose runner reports Slug 0.6.0. It invokes only $SLUG_HOME/target/release/slug;
there are no local downloads, runtime builds, staging, or PATH fallbacks.
The gate runs shared-theme and installation-file protection tests in Slug,
then Slug/client/Pages-target tests and deterministic root/subpath checks. Both
the website and Field Notes consume themes/slug-docs directly; no preparation
or copied theme is required. Public root docs/ guides are mounted directly beside
the website's local documentation landing page. The gate checks
artifacts and expected link failures, then rebuilds website/dist for the proposed
ssg.sluglang.org canonical root. Run one verifier/build writer at a time.

To review the project-URL proof of concept afterward:

```sh
"$SLUG_HOME/target/release/slug" src/main.slug check --project website --config site-github.toml
"$SLUG_HOME/target/release/slug" src/main.slug build --project website --config site-github.toml
python3 tests/check-website.py website/dist --base-path /ssg --canonical https://sluglang.github.io/ssg/
```

## Hosted workflow

client.yml runs browser tests on pushes and PRs. website.yml deploys automatically
when a push to master changes website/**, docs/**, themes/**, or the reference-theme
preparation helper. Merging a PR with these changes
produces that push and runs the same pipeline once. Other branches and changes
outside these paths do not trigger this workflow. Changes to src/ssg/theme_install.slug
also trigger verification/deployment. Manual dispatch remains available
on master and defaults deploy to false. It no longer requires a self-hosted
runner or repository SLUG_HOME variable.

The first [automatic push run](https://github.com/sluglang/ssg/actions/runs/46173075997)
passed verification, packaging, and deployment without a manual dispatch. All
22 public HTTPS files matched its reviewed artifact after publication.

The build job uses ubuntu-24.04 and Node 22. It downloads
slug-0.7.0-linux-x86_64.tar.gz from the versioned official release URL and verifies
SHA-256 00dd07755cd30ffc4a2fd789f399761624c602284389c58f84e38eee6d622560
before extraction. This value matches both release asset metadata and SHA256SUMS.
The full archive includes the core/filesystem/TCP native libraries and the
Markdown/Mustache modules. Its layout is bin/slug, lib/, and clutch/.

The verifier explicitly selects --runtime-layout release for this installation.
Without that flag, local verification still requires target/release/slug. Neither
mode falls back to PATH or the other layout; archive files are never copied into
a fake checkout layout. Publishing does not require a native watch session;
native watch remains macOS-only.

For deploy=false, the final review artifact targets https://sluglang.github.io/ssg/
without accessing Pages settings. For deploy=true, configure-pages reads the
existing settings and scripts/pages-target.py selects a known mount:

| Pages metadata | Authored config | Public prefix |
| --- | --- | --- |
| sluglang.github.io/ssg/ | site-github.toml | /ssg |
| ssg.sluglang.org/ | site.toml | root |

Canonical URLs use HTTPS. Unexpected hosts, prefixes, credentials, queries, or
fragments fail before upload. The selected config builds/checks website/dist;
verified-website contains only that artifact, including its ownership marker.
A Slug regression guards the GitHub config against drifting from production
except its mount.

On a matching push or manual deploy=true, a separate Linux job downloads this run's verified artifact
with digest mismatch set to error, rechecks links/canonicals for the selected
mount, and packages it for Pages. Only the final deploy job receives Pages-write
and OIDC permissions. It uses the github-pages environment and depends on
successful packaging. Website runs are serialized; direct actions are SHA-pinned.
See [GitHub's Pages workflow contract](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

## Publishing again

The POC is live at https://sluglang.github.io/ssg/. Pages uses GitHub Actions with
HTTPS enforced, and the repository remains public with default branch master.
No visibility or DNS change was made. The connected GitHub app does not expose
Pages setup/dispatch. GitHub CLI authentication is now
available; if setting this up on another machine, authenticate interactively
in its terminal rather than pasting tokens into chat:

```sh
gh auth login --scopes workflow
```

1. Commit/push reviewed changes to master. Changes under website/ automatically
   verify and deploy; for staged publication, use a branch and merge when ready.
   The search navigation fix is included
   in the published POC. Generated dist stays ignored.
2. Run verification, wait for completion, and inspect the uploaded artifact:

   ```sh
   gh workflow run website.yml --repo sluglang/ssg --ref master -f deploy=false
   gh run list --repo sluglang/ssg --workflow website.yml
   gh run view RUN_ID --repo sluglang/ssg
   gh run download RUN_ID --repo sluglang/ssg -n verified-website --dir /path/to/review
   ```

3. Pages is already configured for GitHub Actions at the default project URL.
   Review github-pages environment rules if publication policy changes.
4. To publish manually without another website change:

   ```sh
   gh workflow run website.yml --repo sluglang/ssg --ref master -f deploy=true
   ```

5. Wait for deployment success and check its live URL, navigation, search,
   resources, and sitemap. A passing local build does not prove a hosted run.

Commands follow the official [workflow dispatch CLI](https://cli.github.com/manual/gh_workflow_run).
The first [release verification](https://github.com/sluglang/ssg/actions/runs/46165042024)
passed, including 169 Slug tests, ten client tests, and six Python checks. Its build
job took 20 seconds. The [deployment](https://github.com/sluglang/ssg/actions/runs/46165147091)
also passed. The downloaded 15-page artifact passed link/index validation; all
22 public files subsequently matched live HTTPS responses byte-for-byte.
Direct browser interaction remains unverified because computer-use access is
unavailable. actionlint is not installed; GitHub validation and execution passed.

## Later domain and release upgrades

Configure ssg.sluglang.org and its certificate/DNS using [hosting setup](github-pages.md),
then rerun deploy=true. Metadata selects the root config without rewriting source.
For future Slug upgrades, update the versioned archive URL, installation directory,
and pinned SHA-256 together, then run deploy=false before publishing.


## Organization repository transfer

The repository is now sluglang/ssg and origin uses that URL. After the transfer,
[verification run 46170713437](https://github.com/sluglang/ssg/actions/runs/46170713437)
and [deployment run 46170781090](https://github.com/sluglang/ssg/actions/runs/46170781090)
both passed. The new live project URL is https://sluglang.github.io/ssg/.
All 22 public files match the reviewed organization artifact byte-for-byte,
including the updated canonical URLs and sitemap. Existing HTTPS/Pages settings
were retained; no DNS or custom-domain changes were needed.
