# Contributing

Issues and pull requests are welcome. Open an issue first for anything large, so we can agree the approach before you write it.

## Set up

You need [uv](https://docs.astral.sh/uv/), [just](https://github.com/casey/just) and [podman](https://podman.io/). Then:

```bash
just deps      # pinned Python tools and the collections
just lint      # yamllint, ansible-lint (production profile), ruff, zizmor
just test default rhel9
just test options rhel9
```

`just` on its own lists every recipe.

## Rules

- Every variable is in `defaults/main.yml`, `meta/argument_specs.yml` and the README variables table, with the same default and description in all three.
- Internal variables start with `__vagrant_box_linux_` and are set or registered in tasks.
- **Only what Vagrant needs.** A new change to the image needs a Vagrant feature that does not work without it, and a variable that turns it off.
- Each switch has a check in the `options` scenario that turning it off leaves the image as it was.
- Docs and comments are in British English.

## Commits and releases

Write commit subjects in the imperative, wrapped at 72 characters. Add an entry under Unreleased in `CHANGELOG.md`.

Maintainers release with `just release 1.2.3`, which tags and pushes. The Release workflow then creates the GitHub release and imports the tag into Galaxy.
