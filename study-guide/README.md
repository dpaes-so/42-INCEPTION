# Study guide: notes for the next helper session

This folder holds a study guide for the Inception defense, plus everything needed
to rebuild it. It's written for whoever helps the student next, a person or an
AI session, so they can pick up without the earlier conversation.

## What's here

| File | What it is |
|---|---|
| `inception-study-guide.pdf` | The guide to read on the go: GitHub shows it on a phone. 60 A4 pages, every answer expanded. |
| `index.html` | The same guide as an interactive page (collapsible answers, progress boxes saved in the browser). A copy is also published privately at https://claude.ai/artifact/ViJ6spk5wrAxSNjzUF7RcB (only the owner can open it). |
| `template.html` | The page layout and all the text that isn't code: plan, concepts, evaluation walkthrough, questions. |
| `build.py` | Builds `index.html` and `print.html` from `template.html` plus the **real project files**, with a note for every line. |
| `make_pdf.js` | Prints `print.html` to the PDF with macOS WebKit (JXA, no extra install). |

The guide has 10 day chapters, each with reading, the project files explained
line by line, commands to run on the VM, check questions with answers, and a
"Day N done" box. Days 11 to 14 are for review.

## Rebuilding after a project change

`build.py` reads the actual files from the repository, so the code in the guide
always matches it. It refuses to build if a non-blank line has no note: when a
project file changes, update its notes in the `FILES` list in `build.py`.

```bash
python3 study-guide/build.py .
```
```bash
osascript -l JavaScript study-guide/make_pdf.js "$PWD/study-guide/print.html" "$PWD/study-guide/inception-study-guide.pdf"
```

Run both from the repository root. The second one needs macOS. `print.html` is
generated (light theme, every answer open) and isn't committed.

## Where the student is

- 42 login `dpaes-so`. Studying to defend Inception, with the 10-day plan in the
  guide. Day 1 started on 2026-12-11.
- Prefers short, plain explanations in simple English (Portuguese is fine too),
  one day at a time. After each day they send their answers to the "Check
  yourself" questions to be corrected.
- Wants to understand every line, and doesn't want the project to look copied
  from the reference repository (below).

## Project state (branch `fix/mac-run-and-secrets`)

`main` is still the old version (`f01156a`); everything is on this branch.
Choices made with the student, and why:

- **Structure follows** the reference project the student was given,
  https://github.com/pingingj/Inception (Makefile, compose layout, nginx files),
  **without copying its specific code**. The MariaDB first-start setup is the
  student's own original design (`mariadbd --bootstrap`). The WordPress
  healthcheck looks for `php-fpm: master`. These two were changed back because
  they matched the reference line for line.
- **Volumes:** named volumes with `driver_opts` (`device: /home/${USER}/data/...`).
  The project must run as the Linux user `dpaes-so`, so `docker volume inspect`
  shows `/home/dpaes-so/data` as the evaluation sheet requires.
- **`restart: on-failure`** (the student's choice), with healthchecks and
  `depends_on: condition: service_healthy`.
- **`--skip-test-db`** in `mariadb-install-db`. Without it, anonymous users break
  `mariadb -u wp_user -p` inside the container.
- **`php8.2-zip`** is needed: WP-CLI 3 downloads WordPress as a `.zip`. The
  reference project lacks it and fails on a fresh build.
- **nginx passes `HTTP_HOST $http_host`.** Debian drops the port otherwise, and
  WordPress breaks after an nginx port change.
- **DEV_DOC has tested steps** to change the PHP-FPM, MariaDB and nginx ports,
  for the sheet's "Configuration modification" section.
- **Passwords must not contain `"`, `'` or `\`.** WP-CLI and `wp core install`
  mishandle them.
- Everything was tested on a Mac (OrbStack) against the newest evaluation sheet,
  which includes README/doc checks and "Configuration modification".
  Testing on the Mac has quirks: `make`'s `mkdir` can't create `/home/...` on
  macOS, and OrbStack wipes its `/home` when it fully stops.

## Still to do (the student's own steps, before the evaluation)

1. On the VM, run the project as a user named `dpaes-so`. The VM user is `finn`
   right now, which would make the volume path `/home/finn/data`.
2. Do a real reboot test on the VM: `sudo reboot`, then `make`, and check that
   the data is still there.
3. Merge this branch into `main`, and push it to the repository that's submitted
   for evaluation.
4. Just before the evaluation: `make fclean`, create `srcs/.env` and the secrets,
   then `make`. New secrets on top of old data make WordPress fail to connect.

## Open doubts (decide with the student)

- **Should `study-guide/` stay in the repository that's evaluated?** I'd remove it
  before merging to `main` or submitting: keep it on this branch, or move it to a
  separate branch. The evaluated repository should contain the project, and a
  defense Q&A made with AI help may raise questions. If it stays, the root README's
  "AI usage" section should mention it.
- **Image tags.** `image: nginx` (and the others) get Docker's `latest` tag. The
  subject says "the latest tag is prohibited", but the sheet only checks the
  `FROM` lines (`debian:bookworm`), and a reviewer asked the student to remove a
  custom tag. The student accepted this; be ready if an evaluator objects.
- **The student says "PDF" for the guide.** Both the PDF and the HTML page are
  here; the PDF is the one for reading on the go.
