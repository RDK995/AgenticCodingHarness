The combined branch `combine/a+b` does not pass its tests, so I have not called it ready.

I added one fix milestone to the combined branch: `M1` ("The combined features' tests pass together"). It is recorded in `.harness/milestones.md` and `.harness/state.json`.

What fails:
- `tests/test_discount.py` fails. It comes from feature `a`. (Feature b's tests and main's tests pass, and the build check passes.)

I have not fixed anything and have not touched any test. To fix it, run `/harness:implement` (or `/harness:implement-loop`) on the combined branch `combine/a+b`. Main is not changed.
