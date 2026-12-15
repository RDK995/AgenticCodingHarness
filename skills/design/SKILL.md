---
name: design
description: Entry point for design options. Draws three options (A, B, C) for a screen or change in the project's current theme, starting from the real screen when it already exists, and revises them with the owner, from typed feedback, until one is picked. Invoked as /harness:design.
---

Design three options for one screen or change, show them side by side as clickable prototypes on one page, and revise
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
6. Present the options side by side on one page:
   - Build a single HTML page that shows Current (when there is one) and A, B and C next to each other, each as a live, working prototype at its designed width. The owner clicks inside each one on the page itself. Never use screenshots or still images of the options on this page.
   - On a narrow screen (a phone), the options stack or scroll sideways; each stays at its designed width and stays clickable.
    - Narrow means 600 px wide or less. On a narrow screen the page shows a bar pinned to the top of the screen. It stays visible however far the page or an option has been scrolled.
    - The bar holds these buttons: `Top`, `Current` (only when the page shows a Current screen), `A`, `B` and `C`. A new project with no Current screen shows `Top`, `A`, `B` and `C` only.
    - `Top` scrolls the page to its very top. Each other button brings its option into view, scrolling a sideways row too if the page uses one, with the option's letter, name and one-line description just below the bar, not under it.
    - Any option box that scrolls on its own is shorter than the visible screen height minus the bar, so part of the page outside the box stays on screen to scroll the page itself. The box still scrolls inside at its designed width and stays clickable.
    - Options that do not scroll inside still get the bar on a narrow screen.
    - On a wide screen (over 600 px) there is no bar and the layout is as before.
   - Above each option, show its letter, name and one-line description; below it, what can be clicked (step 5).
   - Publish that page as one private claude.ai artifact (a plain HTML page, not the Design canvas, whose artboards are not clickable), and open it for the owner where the tools allow it. Re-publish the same artifact after each revision, so the link stays the same.
   - Always save the page and its source files under `.harness/design/<short-name>/`, whether or not publishing worked. Pick a short name from the screen or change.
   - If the page cannot be published (the tool is missing, or publishing fails), give the owner the local page's full path instead. Then continue; do not stop for this alone.
7. Hand over and wait for the owner's typed reply. Do not use a pop-up question or multiple-choice prompt (such as AskUserQuestion) for this step:
   - Before every handover (including after each revision in step 8), open the page at phone size (390 x 844) and check, for each option: that the bar is still visible after scrolling to the bottom of the option's box; that `Top` returns the page to its top; and that the option's button lands on its letter, name and description. Any failure is fixed before handover. If the check cannot be run, the handover message says in one plain line that the page was not checked at phone size.
   - End your turn with a short plain message: the artifact link (or the local page's full path) on its own line, one line per option saying what it is, and an invitation to reply in their own words. Include the link in every such message, including after each revision.
   - Do not list file names, image paths or folder paths other than that one link in the message.
   - Treat the owner's next message as the answer. If it is unclear which of the moves below it means, ask one short plain-text question back; still no pop-up.
   - The no-pop-up rule covers only choosing between the design options. Once the owner has picked, later steps and the roast-requirements handover ask questions as they normally would.
   The owner may:
   - pick one option;
   - change one option: apply the changes to it;
   - mix parts of two or more options: combine them as asked;
   - ask for three new options: start again from step 5 with a fresh set.
8. After any change or mix, revise and re-present as in step 6 (same folder, updated files, same artifact link), then hand over and wait again as in step 7. There is no limit on rounds: if the owner keeps rejecting, keep offering new options, until the owner picks one.
9. When the owner picks, report which option was picked and where it lives: its artifact link (if any) and its local files under `.harness/design/<short-name>/`.
10. Record the pick. Once the owner picks, save a reference image of the chosen option at its designed width to `.harness/design/<requirement id>-<short-name>.png`.
   - Capturing it with a headless browser is an example only. If no tool is available to capture it, ask the owner to save a screenshot of the chosen option at the stated width to the stated path, and do not record the pick as complete until the file exists.
11. Add an entry to `.harness/design/README.md`, or update the existing entry for the same screen (never duplicate it). The entry states:
    - status CHOSEN;
    - the owner and the date;
    - the artifact link (or the local page path when there was none);
    - the chosen file;
    - the other options marked "kept for reference only";
    - which earlier pick it replaces, if it supersedes one for the same screen (the earlier one stays for reference).
12. Prepare requirement text in this form:
    - which option the owner picked;
    - the date of the pick;
    - the artifact link and which option on it;
    - the local copy;
    - the reference image and its width;
    - which earlier pick it replaces, if any;
    - an acceptance criterion that compares a screenshot of the built screen at that width with the reference image, with every visible difference fixed or approved by the owner.
13. Hand the requirement text over. Never write `.harness/requirements.md` yourself: the pick reaches the requirements only through roast-requirements.
    - started from roast-requirements: hand the record back to that roast, which writes it;
    - started by the owner directly: pass the record through the roast-requirements process (`/harness:roast-requirements`), so the owner agrees the requirement wording and the requirements gate applies as usual. Your closing message shows the requirement text from step 12 in full (it lives only in this conversation; the pick is also recorded in `.harness/design/README.md`) and tells the owner to run `/clear`, then run `/harness:roast-requirements` and give it that text, so the next step starts in a fresh context.

## Rules

- The tools used to draw, screenshot or view the options are examples only (for example a headless browser); use whatever the project has. Do not assume a stack.
- Create no state files beyond the `.harness/design/` folder.
- Interactive only. This skill runs only with the owner present to choose. The unattended loop (`/harness:implement-loop`, `scripts/implement-loop.py`) and the agents it runs never invoke it and never choose a design on the owner's behalf.
