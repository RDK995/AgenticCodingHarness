---
name: design
description: Entry point for design options. Draws three options (A, B, C) for a screen or change in the project's current theme, starting from the real screen when it already exists, and revises them with the owner until one is picked. Invoked as /harness:design.
---

Design three options for one screen or change, show them side by side, and revise
them with the owner until the owner picks one. Write no code for the screen itself.

## Steps

1. Get what to design. Take the screen or change from the argument to `/harness:design`. If none was given, ask the owner for it.
2. Read the theme from `.harness/design/README.md`, section `## Theme`: colours, fonts, logo, shared rules (for example touch-target size, or "never colour alone"), and the main width. All three options use this theme.
3. If no theme is recorded:
   - The project has UI: derive the theme from the project's existing styles, write it to `.harness/design/README.md` under `## Theme` (creating the file if it is missing), and ask the owner to confirm it before drawing any option. Change it as the owner asks. Draw nothing until it is confirmed.
   - The project has no UI yet: skip to step 5. The three options are three distinct overall themes, not three layouts in one theme. Once the owner picks one, write the chosen one to `## Theme` (creating the file if it is missing).
4. Check whether the screen already exists in the project. If the request improves or changes a screen that is already built:
   - Look at the real screen, not just the theme: run the app (or open the code that renders it) and capture it as it is now, at the main width, to `.harness/design/<short-name>/current.png`. If you cannot run or capture it, ask the owner for a screenshot of it, and draw nothing until you have one.
   - Start every option from a faithful copy of the existing screen: its real layout, components, styles and content, at the same fidelity as the live screen. Build it from the screen's own markup and styles where you can.
   - Change only what the enhancement asks for; everything else stays as it is. The options differ only in how they make the change.
   - Never redraw an existing screen as a wireframe or low-fidelity sketch.
   - Show the current screen, labelled Current, next to the three options, so the owner can see what moved. Current is not an option and cannot be picked as one.
   - Each option's one-line description says what it changes from the current screen.
   - Use the screen's real content where it exists; only invented content is marked as sample.
   If the screen is new, skip this step.
5. Design exactly three options, named A, B and C.
   - Each is a materially different approach, named and described in one line.
   - Each honours the theme's shared rules (unless the options are themes themselves, step 3).
   - Use realistic sample content, and mark it as sample on the drawing.
   - Make one drawing per option, at the theme's main width, or 390 px (phone width) when none is recorded.
   - Make each option clickable, not a still picture: its buttons, links, tabs, menus and inputs respond when the owner clicks or types, showing what happens next (the next screen, the opened panel, the changed state). Fake the data with the sample content; build no real back end.
   - Show the states that matter to how it works (for example empty, loading, error, selected), reachable by clicking.
   - Under each option, list in one or two lines what can be clicked and what it does, so the owner knows what to try.
6. Present the options side by side:
   - Publish them side by side on a private claude.ai design canvas (the Design artifact type).
   - Also always save the source files under `.harness/design/<short-name>/`, whether or not the canvas worked. Pick a short name from the screen or change.
   - If the canvas cannot be published (the tool is missing, or publishing fails), write a single local HTML page in that same folder showing the three options side by side, and give the owner its path. Then continue; do not stop for this alone.
   - Tell the owner the canvas link (when there is one) and the folder.
7. Ask the owner to choose. The owner may see only the question itself, not your earlier messages, so the question must carry the link:
   - Put the canvas link (or, with no canvas, the local page's full path) in the text of the question itself, every time you ask, including after each revision. Never rely on a link given in an earlier message.
   - Open the canvas for the owner before asking, where the tools allow it.
   The owner may:
   - pick one option;
   - change one option: apply the changes to it;
   - mix parts of two or more options: combine them as asked;
   - ask for three new options: start again from step 5 with a fresh set.
8. After any change or mix, revise and re-present as in step 6 (same folder, updated files and canvas), then ask again. There is no limit on rounds: if the owner keeps rejecting, keep offering new options, until the owner picks one.
9. When the owner picks, report which option was picked and where it lives: its canvas link (if any) and its local files under `.harness/design/<short-name>/`.
10. Record the pick. Once the owner picks, save a reference image of the chosen option at its designed width to `.harness/design/<requirement id>-<short-name>.png`.
   - Capturing it with a headless browser is an example only. If no tool is available to capture it, ask the owner to save a screenshot of the chosen option at the stated width to the stated path, and do not record the pick as complete until the file exists.
11. Add an entry to `.harness/design/README.md`, or update the existing entry for the same screen (never duplicate it). The entry states:
    - status CHOSEN;
    - the owner and the date;
    - the canvas link (or the local page path when there was no canvas);
    - the chosen file;
    - the other options marked "kept for reference only";
    - which earlier pick it replaces, if it supersedes one for the same screen (the earlier one stays for reference).
12. Prepare requirement text in this form:
    - which option the owner picked;
    - the date of the pick;
    - the canvas link and artboard;
    - the local copy;
    - the reference image and its width;
    - which earlier pick it replaces, if any;
    - an acceptance criterion that compares a screenshot of the built screen at that width with the reference image, with every visible difference fixed or approved by the owner.
13. Hand the requirement text over. Never write `.harness/requirements.md` yourself: the pick reaches the requirements only through roast-requirements.
    - started from roast-requirements: hand the record back to that roast, which writes it;
    - started by the owner directly: pass the record through the roast-requirements process (`/harness:roast-requirements`), so the owner agrees the requirement wording and the requirements gate applies as usual.

## Rules

- The tools used to draw, screenshot or view the options are examples only (for example a headless browser); use whatever the project has. Do not assume a stack.
- Create no state files beyond the `.harness/design/` folder.
- Interactive only. This skill runs only with the owner present to choose. The unattended loop (`/harness:implement-loop`, `scripts/implement-loop.py`) and the agents it runs never invoke it and never choose a design on the owner's behalf.
