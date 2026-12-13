+++
title = "Getting started"
description = "The runtime, project structure, and commands you need for your first build."
order = 0
+++

# Start with a directory.

SSG turns Markdown into static HTML. Add content, run a check, and build an output directory you can serve with a static host.

## What you need

Use the full [Slug v0.8.0 release](https://github.com/sluglang/slug-rs/releases/tag/v0.8.0) and set `SLUG_HOME` to the absolute path of its unpacked directory. SSG currently supports POSIX filesystem paths.

## Download SSG

Choose an archive from the [SSG releases](https://github.com/sluglang/ssg/releases). These commands use the 0.1.0 download URL once the release is published. Run them from a directory where you want to keep the archive and create your site:

```sh
version=0.1.0
SSG_ARCHIVE="./ssg-$version.clutch"
curl --fail --location --output "$SSG_ARCHIVE" \
  "https://github.com/sluglang/ssg/releases/download/v$version/ssg-$version.clutch"
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" --help
```

Keep the archive's filename. Slug can fetch the dependencies pinned in the archive on first run. Once cached, the archive can run with `SLUG_OFFLINE=1`.

If you're developing SSG from a checkout, run `"$SLUG_HOME/bin/slug" deps fetch` from its root and use `.` in place of `"$SSG_ARCHIVE"` in the commands below.

## A project at a glance

```text
my-site/
  site.toml
  content/
    index.md
    guide.md
  assets/
  templates/
  data/
```

Only `content/` and your Markdown are needed for the simplest convention-based project. Configuration, custom layouts, data, and global assets are optional.

## Check, then build

Create `my-site` with `init` or supply the path to an existing site. Keep using the shell where you set `SSG_ARCHIVE`:

```sh
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" init --project my-site
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" check --project my-site
"$SLUG_HOME/bin/slug" "$SSG_ARCHIVE" build --project my-site
```

`check` prepares the complete site without writing output. `build` stages and publishes the plan into the project's `dist/` directory. Generated pages need no Slug runtime on the host.

[Build your first site](first-site.md) for the complete walkthrough, or [read the build model](../guides/build-model.md) to understand what those commands do.
