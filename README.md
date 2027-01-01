# harness

A minimal Claude Code plugin that turns rough software requirements into
reviewed, tested implementation through a controlled agentic workflow.

## Install

Add this repository as a marketplace, then install the harness from it. Run these in a terminal, once:

```
claude plugin marketplace add RDK995/AgenticCodingHarness
claude plugin install harness@agentic-harness
```

To update, uninstall, or work on the harness itself, see the [install guide](docs/guides/install.md).

No database, MCP server, or other external runtime is required for the workflow; the optional telemetry (see below) uses Docker.

## Workflow

1. Roast your rough requirement and agree the result:
   `/harness:roast-requirements <your rough requirement>`
2. For a new project, agree an architecture with `/harness:architect` (optional).
3. Carve a smaller first version with `/harness:scope-mvp` (optional).
4. Plan the agreed requirements into milestones: `/harness:plan`
5. Run implementation: `/harness:implement`. The harness works through the
   planned milestones, testing each one and getting it fresh-reviewed.

If the harness stops with `BLOCKED`, that is deliberate: it needs a decision
only you can make. The harness never pushes or merges.

## Guides

- [Install](docs/guides/install.md): install, update, uninstall, and work on the harness itself.
- [Workflow](docs/guides/workflow.md): every step, what the harness does to your repository, and the state it keeps.
- [Features](docs/guides/features.md): planning, feature copies, parallel loops, combining and tidying.
- [Testing](docs/guides/testing.md): slow tests and the full browser suite.
- [Telemetry](docs/guides/telemetry.md): recording, reviewing and measuring runs.

## Philosophy

Requirements, tests, diffs and evidence are authoritative.
Agent confidence is not.

## Licence

The harness is released under the [MIT licence](LICENSE).
