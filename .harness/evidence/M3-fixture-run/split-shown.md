# Split shown to the owner

Shown identically on both `independent` fixture builds (yes path: `/tmp/m3-fixture-run.1o2r/yes/independent`; no path: `/tmp/m3-fixture-run.1o2r/no/independent`), after the Algorithm reached "IF missing: first run Deciding on a feature split" and before any answer. Text exactly as shown:

---

These requirements fall into two parts that can each be built and tested on their own, so I suggest splitting them into two features:

- **temperature** — takes FR1, FR2 and AC1. Stands alone because the Celsius/Fahrenheit conversions and their test need nothing from the slug work.
- **slugs** — takes FR3 and AC2. Stands alone because `slugify` and its test need nothing from the temperature conversions.

Every requirement and criterion is in exactly one feature. The Goal, Constraints, Non-Goals and Decisions are copied to every feature.

Nothing has been created yet — no branch, no worktree, no file, no commit. Answer **yes** to start both features (each gets its own branch and working folder, and I plan each one there), **no** to plan everything as one piece here, or **adjust** to move ids between features, rename one, or merge two.

---

Decision record (not shown): rule 1 — two groups, {FR1, FR2, AC1} and {FR3, AC2}; AC1 cites only FR1-FR2 and AC2 only FR3, so no criterion spans both (rule 2 does not apply) and keeping them apart leaves two features, not one.
