# Install the harness

Run the commands below in a terminal, once. After that, the harness is there in every Claude Code session.

Restart Claude Code after an install or an update. A running background loop keeps its old copy until it is stopped and started again.

## Install

Add this repository as a marketplace, then install the harness from it:

```
claude plugin marketplace add RDK995/AgenticCodingHarness
claude plugin install harness@agentic-harness
```

## Update

Every change merged to main is available as an update; there is no version number to wait for. An installed copy has no git history, so run `/harness:review-runs` from a git checkout of the harness if you want the list of harness changes between two versions.

Refresh the marketplace, then update the harness:

```
claude plugin marketplace update agentic-harness
claude plugin update harness@agentic-harness
```

Then restart Claude Code.

## Uninstall

Remove the harness:

```
claude plugin uninstall harness@agentic-harness
```

`claude plugin marketplace remove agentic-harness` also removes the marketplace. Run it only if you no longer want the marketplace at all.

## Develop the harness from a folder

Use this to work on the harness itself. Point Claude Code at your checkout of this repository:

```
claude --plugin-dir /path/to/this/repo
```

Inside a session that is already running, load your changes with:

```
/reload-plugins
```

A folder copy wins over an installed one silently, with no message. If you load a folder and also have the harness installed, the folder copy is the one that runs.
