# Guard tests

Tests that pin an exact list, shape or registry — every registered route, the
exact public methods of a module, a full-object match on a shared type. A task
that changes an area one of these covers runs it before hand-back.

The harness keeps this file at `.harness/guard-tests.md` in the project: it seeds it by
scanning the project's tests, and adds a test when a review finds the milestone broke
it. It is a plain file — the owner may edit, add or remove entries at any time.

One entry per test:

- `<test file or test id>` — covers: <area, files or directories> — reason: <why it is a guard, or the review finding that added it>

## Tests

- None. (Seeded 2027-01-01 at M1: the project has no tests yet.)
