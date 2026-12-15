# Page tests

A map from each page of the app to the browser (end-to-end) test files that cover it.
Used together with import search to decide which browser tests a change runs: pages
whose own files changed, pages that use a changed shared part, and pages that show
data from changed server, engine or rules code.

The harness keeps this file at `.harness/page-tests.md` in the project. It seeds it by
scanning the browser tests for the pages they visit, and updates it whenever a task
adds or changes a browser test. It is a plain file — the owner may edit it at any time.

One entry per page:

- <page: route or screen name> — files: <the page's own files or directories> — tests: <browser test files>

## Pages

- design options sample page — files: .harness-dev/fixtures/design-options-page/ — tests: .harness-dev/test-design-options-page.py
