+++
title = "Library"
description = "Use the same stages that power the CLI from Slug."
order = 30
+++

# Library first.

For a Slug entrypoint inside the SSG checkout, import the application module and use the same stages as the CLI:

```slug check
val site = import("ssg.site")

val config = site.load("website")
val model = site.discover(config)
val plan = site.plan(model)
site.write(plan)
```

`site.build("website")` is the combined convenience call. Slug type-checks the imported configuration, site model, and `site.Plan` records. Code examples in this documentation are displayed, never invoked by a normal website build.

## Inspect before writing

The plan exposes output entries, the route registry, resolved menus, loaded data, heading catalogs, and content inspection:

```slug check
val site = import("ssg.site")
val config = site.load("website")
val model = site.discover(config)
val plan = site.plan(model)
println(plan.pages)
```

`plan.entries` contains the complete file plan. `plan.registry` uses logical routes; page URLs include the deployment prefix. `plan.analysis` maps source names to decoded text, heading labels, and code-block provenance. `plan.headings` maps deployed URLs to heading IDs.

## Keep validation in the pipeline

Prefer normal discovery/planning when possible. Programmatic model changes must preserve typed fields, route/output consistency, source eligibility, and dependent navigation/index data. Shared extension contracts and executable-documentation validation remain future work.

Read [the build model](../guides/build-model.md) for publication semantics and [project status](status.md) before relying on stronger guarantees.
