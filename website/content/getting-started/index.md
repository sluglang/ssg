+++
title = "Getting started"
description = "The runtime, project structure, and commands you need for your first build."
order = 0
+++

# Start with a directory.

SSG turns Markdown into static HTML. Add content, run a check, and build an output directory you can serve with a static host.

## What you need

Use a full Slug v0.8.0 release and set `SLUG_HOME` to the absolute path of its unpacked directory. From the SSG checkout, check the runner version and fetch the clutches pinned in `project.toml`:

```sh
"$SLUG_HOME/bin/slug" --version
"$SLUG_HOME/bin/slug" deps fetch
```

The [Slug language repository](https://github.com/sluglang/slug-rs) documents the language and runtime. SSG currently supports POSIX filesystem paths.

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

From the SSG checkout:

```sh
"$SLUG_HOME/bin/slug" . check --project my-site
"$SLUG_HOME/bin/slug" . build --project my-site
```

`check` prepares the complete site without writing output. `build` stages and publishes the plan into the project's `dist/` directory. Generated pages need no Slug runtime on the host.

[Build your first site](first-site.md) for the complete walkthrough, or [read the build model](../guides/build-model.md) to understand what those commands do.
