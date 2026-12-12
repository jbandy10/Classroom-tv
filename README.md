# Classroom TV dashboard

Two files run the whole thing:

- `index.html`: the slideshow. You shouldn't need to touch it.
- `data.json`: everything that changes (leaderboards, album, movie, "What Is Mr. Fuller Reading?" (`currentRead`; add the ISBN so the cover is found reliably), dates, room name, seconds per slide).

The TV checks `data.json` every 10 minutes, so an edit shows up on its own within about 10 minutes of GitHub Pages rebuilding. If `data.json` ever has a typo, the TV keeps showing the last good version instead of going blank.

## Put it online (GitHub Pages)

1. Make a new **public** repository on GitHub, for example `classroom-tv`.
2. Upload `index.html` and `data.json` to the top level of the repo and commit.
3. Settings > Pages > Build and deployment: Branch `main`, folder `/ (root)`, Save.
4. After about a minute it's live at `https://<your-username>.github.io/classroom-tv/`.

Note: a public repo means anyone with the link can see the page, which is one reason the leaderboard uses initials only. Check your school's policy on posting grades, even with initials.

## Testing on a laptop

Open the page and use the arrow keys to move between slides, and the spacebar to pause.

## Art for the album and movie

Cover art and posters are looked up automatically from Apple's iTunes catalogue. If the wrong image shows up, or none, paste a direct image link into `coverUrl` or `posterUrl` in `data.json`. If nothing can be found, the slide shows a clean title card instead of a broken image.

## What to plug into the TV

Any device that can open a web page full screen and stay on will work. In rough order of how little fuss they are:

1. **Raspberry Pi 5 (or 4) running Chromium in kiosk mode.** The most reliable "set it and forget it" option: boots straight into the page full screen, no remote needed. Needs a short one-time setup.
2. **A mini PC / NUC** set to open Chrome full screen on login. More power than you need, but simple if you're comfortable with Windows.
3. **A Fire TV stick or Google TV device with a kiosk browser app.** Cheapest and smallest, but these like to fall asleep or show screensavers, so they need tweaking.
4. **The TV's own built-in browser**, if it has one. Free, but often clunky and may not stay on the page.

Whatever you pick, ask school IT whether the device is allowed on the network, and whether `github.io` and `itunes.apple.com` are reachable from it.

## Weekly update with AI

Paste your gradebook export and agenda under this prompt:

> Update my `data.json` using the gradebook data and weekly agenda below.
> - Leaderboards: top 5 students per class period. Initials only (e.g. "A. M."), scores as percentages.
> - Important dates: the 3 to 5 most important upcoming deadlines, quizzes or events, each with a one-sentence description and a one-word tag (`Quiz`, `Due`, `Exam` or `Event`).
> - Album of the week: [Album] by [Artist]. One-sentence hook for high schoolers, leave `coverUrl` blank.
> - Movie of the week: [Movie] ([Year]). Include the director, one-sentence hook, leave `posterUrl` blank.
> - Output valid JSON only, matching my existing schema.

## Updating the leaderboards from Infinite Campus

1. Export the grades report as CSV (don't commit it: it has full names and student numbers; `.gitignore` blocks `*.csv`).
2. Run `python3 tools/update_leaderboard.py "Grades Report.csv"`.
3. Commit the updated `data.json`.

`tools/leaderboard-config.json` says which course sections belong to each period. The TV shows the top 5 per period by rank only (no grades), with first and last initials. Ties are broken alphabetically by last name. If two students in the same list share initials, extra letters of the last name are added to tell them apart.
