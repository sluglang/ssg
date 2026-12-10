+++
title = "Getting started"
description = "The runtime, project structure, and commands you need for your first build."
order = 0
+++

# Start with a directory.

SSG turns Markdown into static HTML. Add content, run a check, and build an output directory you can serve with a static host.

## What you need

Use the full Slug checkout runtime with split channel ends, `project.toml` discovery, and the core, filesystem, Markdown tree, and Mustache APIs. Slug v0.7.0 includes these APIs. SSG runs the existing executable at `$SLUG_HOME/target/release/slug`; it does not ship an installer or download a runtime for you.

Work from this SSG checkout. Confirm the configured runner is available:

```sh
test -x "$SLUG_HOME/target/release/slug"
"$SLUG_HOME/target/release/slug" --help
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
"$SLUG_HOME/target/release/slug" src/main.slug check --project my-site
"$SLUG_HOME/target/release/slug" src/main.slug build --project my-site
```

`check` prepares the complete site without writing output. `build` stages and publishes the plan into the project's `dist/` directory. Generated pages need no Slug runtime on the host.

[Build your first site](first-site.md) for the complete walkthrough, or [read the build model](../guides/build-model.md) to understand what those commands do.
