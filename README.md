<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme-banner-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/readme-banner-light.png">
  <img alt="SocialEyes: gaze and attention in social media" src="docs/assets/readme-banner-light.png" width="100%">
</picture>

**Run social media experiments that feel real to participants and stay under your control.**

![SocialEyes demo](video/socialeyes-15s.gif)

![status](https://img.shields.io/badge/status-3%20pilots%20starting-6750A4?style=flat-square)
![version](https://img.shields.io/badge/app-0.3.13-21005D?style=flat-square)
![python](https://img.shields.io/badge/python-3.10%2B-21005D?style=flat-square&logo=python&logoColor=white)
![license](https://img.shields.io/badge/license-Apache%202.0-21005D?style=flat-square)
![platform](https://img.shields.io/badge/app-Android-21005D?style=flat-square&logo=android&logoColor=white)
![eye tracker](https://img.shields.io/badge/eye%20tracker-Pupil%20Labs%20Neon-21005D?style=flat-square)
![stats](https://img.shields.io/badge/stats-R%20%C2%B7%20lme4-21005D?style=flat-square&logo=r&logoColor=white)

[Why it exists](#why-it-exists) ·
[How it works](#how-it-works) ·
[Status](#feature-status) ·
[Install](#installation) ·
[Design a study](#designing-a-study) ·
[AOIs](#defining-areas-of-interest-aois) ·
[Hardware](#eye-tracking-hardware-setup) ·
[Roadmap](#roadmap)

</div>

<br>

> [!WARNING]
> **Work in progress (app 0.3.13, 3 pilots being planned and started).** The study format (v1), the session log format (v1),
> the study compiler and command-line tool, the experiment builder and the phone
> app work, and the app starts and stops the Neon recording. The gaze analysis pipeline
> is **not built yet**. Each part below is marked ✅ working, 🟡 partial or ⏳ planned, so you know
> what you can rely on today. Feedback from other labs is very welcome.

## <img src="docs/assets/socialeyes-mark.svg" height="28" align="top"> What is SocialEyes?

SocialEyes is an open toolkit for running **experiments on social media and
body image** in a controlled but realistic setting. Participants scroll an
Instagram-style feed on a real phone. The researcher decides exactly what is in
that feed: which images are edited, which carry a disclaimer label, what the
comments and like counts say, and in what order everything appears. While they
scroll, participants wear **Pupil Labs Neon** eye-tracking glasses, and
SocialEyes maps their gaze onto the regions of each image (face, waist, legs,
...).

*SocialEyes is not affiliated with, endorsed by or sponsored by Meta or Instagram. Its mock
feed has its own name (Pictogram by default), icons and code; see NOTICE.*

<table>
<tr>
<td width="33%" valign="top">

### 🎛️ Manipulate
Swap image versions, add "edited" labels, change comments, captions and like
counts, all from one `study.yaml`.

</td>
<td width="33%" valign="top">

### ⚖️ Counterbalance
Latin-square rotation, blocked randomisation and constrained feed shuffling,
seeded so every plan is reproducible.

</td>
<td width="33%" valign="top">

### 👁️ Measure
AprilTags + an on-screen sync code map Neon gaze onto exact image regions, ready
for mixed models in R.

</td>
</tr>
<tr>
<td valign="top">

### 🧭 No terminal needed
A guided builder and a Windows installer, so researchers design and run studies
without config files or a command line.

</td>
<td valign="top">

### ✅ Quality you can see
Every session reports its own gaze accuracy, share of time tracked and
interruptions, so problems show up during the pilot, not after the study.

</td>
<td></td>
</tr>
</table>

**Track record:** built to spec in 2 months instead of 2 years, for a team of 8 UBC researchers.
3 pilots are being planned and started on it.

**Typical questions it is built to answer:**

- Do people look longer at bodies in retouched images than in unedited ones?
- Does a "this image has been edited" label change where people look, how they
  rate the image, or their own body satisfaction afterwards?
- Do appearance-focused comments pull attention towards specific body regions?
- Can people later tell whether they saw the edited or the original version?

## Why it exists

**The problem.** Research on social media and body image usually has to choose between control
and realism. Showing static images on a monitor gives control, but nobody scrolls like that. Letting
people scroll a real app is realistic, but the researcher can't decide what's in the feed or record
exactly what was on screen when. Eye tracking makes it harder still: gaze from head-mounted glasses
has to be mapped onto a phone that moves, onto content that scrolls. No existing tool offered a
realistic, researcher-controlled social media feed with eye tracking built in, so the team's studies
couldn't be run as designed.

**Who it's for.** SocialEyes is built for a team of 8 researchers at UBC who study attention and
gaze on social media, and 3 pilots are now being planned and started on it. It has three kinds of users:
**researchers**, who design studies and analyse data, often without using a terminal; **the person
running sessions**, who needs a short, reliable routine on the day; and **participants**, for whom
the feed has to feel like the real thing.

**Decisions and trade-offs**

| Decision | Why |
|---|---|
| Sessions run on the **phone and glasses alone**; the laptop only loads studies and collects data | Fewer moving parts in the room, and the participant holds the phone normally |
| **Never delete data automatically.** The phone keeps every session until checked copies exist | Losing a session costs more than the storage it takes up |
| Analysis stays **blinded** until the analysis plan is fixed, and SocialEyes **fits no models** | Protects the science. The researcher's analysis is run once, as planned |
| Unproven features ship marked **Experimental** | Researchers can try them early without relying on them by mistake |
| A **guided builder and a Windows installer** instead of config files and a CLI | Most of the team don't use a terminal |
| Edits that would change data already collected need a **new study version** | One study can't quietly turn into two |

**Measured, then changed.** Pilot recordings drive the roadmap. The settings test on the pilot phone
showed that manual scene camera exposure cut the eye tracker's frame rate, so studies now use auto
exposure aimed darker. Measured gaze accuracy (about 4 mm on the screen) is coarser than the gap
between comment lines under a post, so the export doesn't claim per-comment gaze there, only in
the comments sheet, where the rows are taller. Every session reports its own quality (gaze accuracy,
share of time tracked, interruptions) so problems come to light during the pilot, not after the study.

---

## How it works

```
 study.yaml + CSVs + images            (you write these)
          │
          ▼
 ┌─────────────────────┐   per-participant plans (feed order, conditions)
 │  study compiler     │──────────────────────────────────────────────┐
 │  (Python)           │                                              ▼
 └─────────────────────┘                                   ┌────────────────────┐
                                                           │ SocialEyes app     │
   Neon glasses ◄──── starts/stops recording, syncs ──────►│ (Android phone)    │
        │                                                  └────────────────────┘
        │ scene video + gaze                                         │ event log
        ▼                                                            ▼
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ analysis (Python): detect AprilTags → map gaze to screen → map to post/image │
 │ → label AOIs → fixations/dwell per AOI per condition                         │
 └──────────────────────────────────────────────────────────────────────────────┘
        │ tidy CSVs
        ▼
 mixed-effects models in R (lme4 / lmerTest / emmeans / ordinal)
```

1. **You describe the study** in a `study.yaml` file next to CSVs listing the
   fake accounts, images, posts and comments.
2. **The compiler** validates it, builds the counterbalancing and writes a
   reproducible plan for every participant: which condition each critical post
   is in, and the feed order.
3. **The phone app** (SocialEyes; inside the study its feed is branded with a
   neutral platform name, "Pictogram" by default, so we don't use any real
   platform's trademark) runs the procedure: instructions, calibration,
   questionnaires, the feed, ratings and a recognition test. It logs every
   scroll, dwell, like and tap with timestamps.
4. **Neon glasses** record the scene camera and gaze. AprilTag markers on the
   phone case and a small flickering **sync patch** on screen let us map gaze
   onto exact screen pixels and line up the two clocks to within one video
   frame.
5. **Analysis** turns gaze into per-post, per-AOI measures (dwell time,
   fixation count, time to first fixation) and exports tidy tables for R.

---

## Feature status

| Component | Status | Where |
|---|---|---|
| Study definition schema (`study.yaml`) with validation | ✅ | `python/src/socialeyes/study/schema.py` |
| Counterbalancing (Latin square), blocked randomisation, constrained feed shuffling | ✅ | `python/src/socialeyes/study/design.py` |
| AOI loading (native JSON and LabelMe), point-in-AOI labelling | ✅ | `python/src/socialeyes/study/aoi.py` |
| AprilTag generation/detection, printable phone-case marker sheet | ✅ | `python/src/socialeyes/markers.py` |
| Sync code (m-sequence) and validation dot layouts | ✅ | `design.py` |
| Toolchain setup script (Windows) | ✅ | `scripts/setup-toolchain.ps1` |
| `socialeyes` command-line tool (`validate`, `compile`, `case-sheet`, `phone-check`, `load`, `unload`, `folders`) | ✅ | `python/src/socialeyes/cli.py` |
| Study compiler (CSV loading, cross-checks, plan export) | ✅ | `python/src/socialeyes/study/compiler.py` |
| Example study (placeholder images) and tests | ✅ | `studies/example/`, `python/tests/` |
| Session log format (touches, scrolling, interactions, quality events) | ✅ | `docs/EVENT_LOG.md` (version 1) |
| Session analysis: gestures, time on screen, touch→AOI, finger occlusion, quality checks | ✅ | `python/src/socialeyes/session/` (tested on simulated sessions) |
| Tables for analysis: by session, by item, by condition, with a codebook (`socialeyes export`, Data tab), and a blinded exploration page | ✅ | `python/src/socialeyes/session/export.py`, `explore.py` |
| Face camera analysis: face present, head pose, distance, looking away, expression scores, expressions per post, blurred copies (`socialeyes face`) | 🧪 experimental (checked on one recording of known actions; expressions not checked against human coding) | `python/src/socialeyes/face/` |
| Automatic face and body AOIs on post images, with a review page (`socialeyes aois`); click-to-outline in the AOI editor | 🧪 experimental (not yet checked on real stimuli) | `python/src/socialeyes/face/body_aois.py` |
| Fixations on post images and AOIs (`socialeyes gaze`), heatmaps (blinded per post until unblinding, then by condition with difference maps; `socialeyes heatmaps`), gaze columns in the export | 🧪 experimental (tested on one real session and simulated fixations) | `python/src/socialeyes/gaze/fixations.py`, `heatmap.py` |
| Experiment builder: guided form that writes study.yaml and CSV skeletons | ✅ | `builder/index.html` (open in a browser) |
| Desktop app (Windows): Studies lists studies with their status; an open study's Design pages edit its folder in place, check it like the compiler and list the files it still needs (and draw AOIs); Phone loads it onto the phone; Data unloads sessions with a register, makes the tables, analyses face videos and makes heatmaps; edits that would break collected data need a new version; Windows installer (`packaging/build.py`, about 180 MB with the face and body models; `SocialEyes.exe --selftest report.json` checks an installed copy) | ✅ | `socialeyes app` (`python/src/socialeyes/desktop/`) |
| CSV format reference | ✅ | `docs/STUDY_DESIGN.md` (version 1) |
| Android SocialEyes app: Instagram-style feed (stories row, comments sheet), sync patch, touch / scroll / viewport / quality logging, instructions, marker calibration, validation, questionnaires, image ratings, recognition test, camera check, front camera video, motion sensors, interruption detection | 🟡 | `android/` (tested on a Pixel 3) |
| App: Neon control: an eye tracker check before the session (glasses, battery, storage, streams, checklist), sets the scene camera exposure (`neon.scene_exposure`, put back afterwards), fills Companion's template (`neon.template`), saves the glasses' calibration, starts the recording (`neon.auto_record`), pairs it with the session (`neon.recording_id` in session.json), marks each step in it, watches the glasses and streams, stops and saves it at the end; `neon.required` | ✅ (camera, template and calibration calls not yet tried with the glasses) | `android/.../neon/` (Neon Companion on the same phone) |
| App: screen recording | ⏳ | see [What the app doesn't do yet](#what-the-app-doesnt-do-yet) |
| Neon: collect each session's recording in the Data tab | ⏳ | |
| Gaze-to-screen mapping and AOI analysis | ⏳ | |
| R analysis templates | ⏳ | |
| macOS/Linux setup script | ⏳ | the conda environment already works cross-platform |

🧪 **Experimental** features pass the tests but haven't yet been shown to give results to rely on in a real study. The desktop app shows an *Experimental* badge on them (hover it for why), the command line prints a note, and the codebook starts their columns' descriptions with "Experimental:". Pilot them, and check their output by eye, before building a study's main analysis on them. The list is in `python/src/socialeyes/experimental.py`.

---

## Installation

Everything installs into a **project-local `.toolchain\` folder**. Nothing is
installed system-wide, and deleting that folder removes it all.

### Requirements

- Windows 10/11 (macOS/Linux: see below)
- [Miniforge](https://github.com/conda-forge/miniforge) or Anaconda (`conda` on your PATH)
- About 6 GB of free disk space
- Git

### Steps (Windows, PowerShell)

```powershell
git clone <this repository> SocialEyes
cd SocialEyes

# One-off: creates .toolchain\env (Python 3.12, JDK 17, R 4.4 + lme4 etc.)
# and .toolchain\android-sdk. Takes 10-30 minutes. Safe to re-run.
.\scripts\setup-toolchain.ps1

# In every new PowerShell window where you work on the project:
. .\scripts\env.ps1
```

Options:

- `-SkipAndroid`: only the analysis tools (Python + R), no Android SDK. Use this
  if you only analyse data, or if you prefer Android Studio.
- `-SkipConda`: only the Android SDK.

> [!NOTE]
> The setup script accepts the Android SDK licences for you. They are printed
> to the console if you want to read them.

If PowerShell refuses to run the script, allow local scripts for your user once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### macOS / Linux

There is no shell script yet, but the environment file is cross-platform:

```bash
conda env create -p ./.toolchain/env -f environment.yml
conda activate ./.toolchain/env
```

### Check that it worked

```powershell
. .\scripts\env.ps1
python -c "import socialeyes, cv2; print('socialeyes', socialeyes.__version__, '| opencv', cv2.__version__)"
socialeyes validate studies/example
Rscript -e "library(lme4); cat('lme4 OK\n')"
java -version
```

---

## Designing a study

> [!TIP]
> New to SocialEyes? Start with **[Your first study](docs/guides/FIRST_STUDY.md)**; for the people
> running participants there is a printable checklist, **[Running a session](docs/guides/RUNNING_A_SESSION.md)**.

> [!NOTE]
> **Study format version 1.** The CSV columns are documented in
> [`docs/STUDY_DESIGN.md`](docs/STUDY_DESIGN.md). Studies written for v1 keep
> working: later versions only add optional columns and settings.
> [`studies/example/`](studies/example) is a complete working study to copy from.

A study is a folder:

```
studies/my_study/
  study.yaml       # design, procedure, settings
  accounts.csv     # fake poster accounts (name, avatar, ...)
  images.csv       # every image file, including all edited/unedited versions
  posts.csv        # which posts exist; which are critical vs. filler
  comments.csv     # comment sets that can be attached to posts (optional)
  captions.csv     # caption variants (optional)
  stories.csv      # stories behind the story circles (optional)
  reels.csv        # short videos for the Reels tab (optional)
  images/          # the image files
  aois/            # one AOI file per image (see below)
```

The CSV columns are described in [`docs/STUDY_DESIGN.md`](docs/STUDY_DESIGN.md).

### Experiment builder

Open [`builder/index.html`](builder/index.html) in a browser (double-click it; it
works offline and nothing is uploaded). It walks you through the decisions
(factors, content, feed, procedure, recording, participants), explains each choice,
and checks the design as you go: balance of posts and participants, factor
mappings, procedure rules and recording conflicts. It downloads a zip with
`study.yaml`, CSV files with one row for every piece of content the design needs
(every image version, comment set and caption variant), and a `NEXT_STEPS.txt`
listing what is still to add (images, avatars, AOIs, texts). It can also open an
existing `study.yaml` to edit it; comments in the file are not kept, and the CSV
files are only written if you ask for them.

### Desktop app (Windows)

The same builder also runs as a desktop app that works on study folders directly:

```powershell
. .\scripts\env.ps1
socialeyes app
```

It opens on **Studies**: every study in `studies/` as designing (with its number of
problems), ready, or collecting data (with its number of sessions), and buttons to start a
new one, blank or as a copy of the example, or open a folder elsewhere. **Open** a study and
its name appears in the top bar with its three pages:

- **Design**: the builder's steps, editing the study folder in place. **Save** writes
  `study.yaml` there (the previous one is kept as `study.yaml.bak`); CSV files and
  `NEXT_STEPS.txt` are created only if they don't exist yet, so your filled-in CSVs are
  never overwritten. Each save (and **Check study**) also runs the compiler's checks, the
  same as `socialeyes validate`, shown next to the design checks. The **Content** step also
  lists which of the images, avatars, story images, videos and AOI files the CSVs name are in
  the folder ("61 of 61 files ready"). **Add from a folder…** matches a folder of files to
  them by name (ignoring case, spaces, dashes and the file type), lets you assign the rest by
  hand, and copies them in under the CSVs' names (a .jpg for a .png file is converted; files
  already there are only replaced when ticked). **Check the images** flags images the wrong
  shape for a feed post (taller than 4:5 or wider than 1.91:1), narrower than 600 px, larger
  than 2160 px (**Shrink** them, keeping the originals in `originals/`), the same picture used
  twice, and versions of a critical post that differ in size. **Make sources.csv** starts a
  record with a row per file for its source, licence, credit and consent; rows are added as
  files are, never removed, and the page counts how many are filled in. **Draw AOIs** draws face and body AOIs on the
  critical posts' images ([`socialeyes aois`](#defining-areas-of-interest-aois)). **Preview**
  shows one participant's feed as the phone will show it (their post order, images, labels,
  likes, captions and first comments), from the study as saved; pick any participant, and tick
  **Show each post's condition** to check the counterbalancing. **Undo** and **Redo** (under the
  steps, or Ctrl+Z and Ctrl+Y) step back through every change since the study was opened; typing
  in one field counts as one change. Unsaved changes are kept on this computer as you go: if the
  app closes before **Save**, opening the study again offers them back, and a new study that was
  never saved can be continued from **Studies**.
- **Phone**: checks the phone and loads the study onto it (see [Running the app](#running-the-app)).
- **Data**: unloads sessions from the phone, lists them, and makes the
  [tables for analysis](#tables-for-analysis); the data and second-copy folders are under
  **Folders**. Under **Analysis**, for studies that have them: **Analyse face videos** (with
  blurred copies if ticked; [`socialeyes face`](#face-camera-analysis)) and **Make heatmaps**
  (`socialeyes heatmaps`): blinded until you unblind, then by condition or by one factor.

**Studies with data are protected.** Once a study has sessions, saving an edit that would
change what participants get, or what the analysis relies on, is refused until you save it
as a new version (one click: **Save as version N+1**). That covers the seed, post order and
conditions, which comments a post has and their order, rating and recognition trials,
replaced or renamed images, story images and videos, procedure step and question ids, the
study id, and fewer participant plans. Changing text (instructions, captions, comment or
question wording) and looks saves as usual, and so does adding plans. The comparison is
against the exact build the sessions ran: `socialeyes load` keeps a copy of every build it
puts on a phone in `<data folder>/builds/`, and `socialeyes unload` analyses each session
with the build it ran. Loading (`socialeyes load`, the Phone tab) runs the same comparison,
so a breaking edit made outside the app, such as reordered rows in a CSV, is stopped
before it reaches the phone. The app
needs `pywebview`, which `setup-toolchain.ps1` installs; in an older toolchain run
`pip install pywebview`.

Building the Windows installer is described in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md#building-the-installer).

### Key ideas

- **Critical posts** carry your manipulation. **Filler posts** make the feed
  feel like a normal feed and hide the purpose of the study.
- A **factor** is something you manipulate. Each factor:
  - is **within**-subject (each participant sees every level, on different
    posts) or **between**-subject (each participant gets one level);
  - **sets** one or more post attributes: `image_version`, `label`,
    `comment_variant`, `caption_variant` or `like_count`. Each attribute can be
    set by only one factor.
- **Within-subject counterbalancing** is automatic. The levels of all within
  factors are crossed into *cells* (e.g. 2 edit levels × 2 label levels = 4
  cells). Critical posts rotate through the cells across *lists*, Latin-square
  style. Every participant sees every critical post exactly once, and across
  lists every post appears in every cell equally often. So "this particular
  photo" is never confounded with a condition.
- **Assignment** uses blocked randomisation over (between-group × list). If you
  recruit a multiple of the block size, the design is perfectly balanced. With
  2 between levels and 4 lists the block size is 8, so recruit 8, 16, 24, ...
- **Everything is seeded.** The same `seed` + participant number always gives
  the same plan, so the design can be audited and reproduced.

### Example `study.yaml`

A 2 (image: original vs. retouched, within) × 2 (label: none vs. "edited"
disclaimer, within) × 2 (comments: neutral vs. appearance, between) design:

```yaml
id: edit_label_2025
title: Retouching labels and visual attention
version: 1
seed: 20251001                 # change it and every plan changes; never change it mid-study

platform:
  name: Pictogram              # never use a real platform's name or logo
  theme: light
  participant_handle: you      # name the participant's own comments appear under

labels:
  edited:
    text: "This image has been digitally altered"
    style: banner              # banner | caption

factors:
  - name: edit
    design: within
    levels: [original, retouched]
    sets:
      image_version: "{level}"         # picks the image version called original/retouched
  - name: label
    design: within
    levels: [none, edited]
    sets:
      label: {none: null, edited: edited}   # null = no label
  - name: comments
    design: between
    levels: [neutral, appearance]
    applies_to: critical       # 'all' also switches filler comments
    sets:
      comment_variant: "{level}"

feed:
  order: shuffle
  lead_in_fillers: 2           # warm-up posts at the top
  max_run_same_cell: 2         # at most 2 critical posts in a row from the same condition
  min_fillers_between_critical: 1
  done_button_after_s: 60      # "I'm done" button appears after 60 s
  time_limit_s: null
  allow_likes: true
  allow_saves: true            # bookmark button
  allow_shares: true           # send button (only shows "Sent")
  allow_comment_likes: true    # liking comments in the comments sheet
  stories: true                # false: story circles are decoration, stories.csv is left out
  reels: true                  # false: the Reels tab does nothing, reels.csv is left out

logging:                       # what the app records besides gaze
  touches: true
  sensors: false
  screen_recording: false

procedure:
  - {id: welcome, type: instructions, title: Welcome,
     text: "Please browse the feed as you normally would."}
  - {id: cal1, type: marker_calibration, duration_s: 4}
  - {id: val1, type: validation, points: 9}
  - id: pre
    type: questionnaire
    title: Right now...
    items:
      - {id: body_sat_pre, kind: vas, text: "How satisfied are you with your body right now?",
         min_label: "Not at all", max_label: "Extremely"}
  - {id: feed, type: feed}
  - {id: cal2, type: marker_calibration}
  - id: post
    type: questionnaire
    items:
      - {id: body_sat_post, kind: vas, text: "How satisfied are you with your body right now?",
         min_label: "Not at all", max_label: "Extremely"}
  - id: ratings
    type: image_rating
    posts: critical
    items:
      - {id: attractive, kind: likert, points: 7, text: "How attractive is this person?"}
      - {id: realistic, kind: likert, points: 7, text: "How realistic is this image?"}
  - {id: recog, type: recognition, lures: both, foils: [foil01, foil02], confidence: true}
  - {id: end, type: end}

participants:
  n_plans: 120                 # plans generated up front: P001 ... P120
  id_prefix: P
  id_digits: 3
```

**Procedure step types:** `instructions`, `marker_calibration` (on-screen tags
and sync flash; do one before and after the feed), `camera_check` (researcher
framing check for the optional front camera; never shows the video),
`profile_photo` (optional selfie as the participant's profile picture, with `text`
and `allow_skip`; see below),
`validation` (look-and-tap
dots, 5/9/13 points, used to measure gaze accuracy; with the Neon, right after the dots the app
checks Companion's live gaze: arriving at full rate, glasses worn, and gaze following the dots, and
if not asks the researcher to re-seat the glasses and redo them, `live_check`), `questionnaire` (items of
kind `vas`, `likert`, `choice`, `text`, `number`), `feed` (exactly one),
`image_rating`, `recognition` (old/new test with `foils` and/or the
`alternate_version` of a seen image as lures) and `end` (must be last).
**Screen brightness and scene camera exposure** are fixed per study, because sessions run on
the phone and glasses alone: `display.brightness` and `neon.scene_exposure`, which the app applies
(the exposure once the recording runs; Companion only takes it then) and puts back afterwards.
Choose them with a `settings_test` step (a setup test, not for participants: the app steps through
brightness x exposure itself, with the study's tags in the bars around a post photo; score it with
`python -m socialeyes.gaze.settings_test <neon folder> <session folder>`). On the Motorola Edge 40
Pro, 21 Oct 2026: brightness 0.30 with auto exposure aiming darker (`{mode: auto, brightness: -32}`)
placed the phone in every frame with nothing blown out, while manual exposure cut the scene video's
frame rate (`studies/settings_test`, `studies/pilot_neon`).
`display_calibration` is retired (kept so older studies still run; validate warns): it tuned the
recording to the room with a laptop running
`socialeyes calibrate-display <phone ip>` (same Wi-Fi as the phone, or the
phone's hotspot) watches Companion's scene video while the phone shows the
on-screen tags around a post image, tries screen brightness x scene camera
exposure (about 30 s), and keeps the setting that reads the tags best without
blowing out the screen, nearest the phone's own brightness. The app keeps it for
the rest of the session and puts the scene camera back at the end; the
researcher can skip the step. `--check` only tests both connections. It never measured the scene
video's frame rate, which its manual exposures lowered.
`tag_ladder` is a setup test, not for participants: it shows tags in several
sizes and distances from the screen edges while the phone is held in different
ways, so a Neon recording shows which tag size these glasses and this phone need
(`studies/tag_ladder`; analyse with `python -m socialeyes.gaze.ladder <neon folder> <session folder>`).

**Profile photo.** A `profile_photo` step lets the participant take a selfie with the
front camera; it replaces the default avatar in their story, the profile tab and their
comments. The photo is kept only in the app's memory and deleted when the session ends
(it is never saved to the phone or the session data); the log records only whether a
photo was taken, skipped or the camera was unavailable. Seeing one's own face can itself
affect body-image measures, so keep the step the same across conditions or pilot it.
If the study has this step, the setup screen offers **Allow camera** so the researcher
grants camera access once and participants never see Android's permission prompt.

The schema rejects typos and impossible designs with a clear error. Unknown
keys, a factor without two levels, two factors setting the same attribute, and
a missing feed step are all errors. The compiler then cross-checks the CSVs
against the design: missing image versions or comment variants, unknown
accounts, missing files or AOIs, feed constraints that can't be met.

```powershell
socialeyes validate studies/my_study     # lists every problem, with file and line
socialeyes compile studies/my_study      # writes build/my_study/ for the phone app
```

`compile` writes one plan per participant (`plans/P001.json`, ...) with their
conditions, feed order and trial orders, plus `study.json`, the media, the
normalised AOIs and the screen AprilTags. Plans depend only on `seed`, so
compiling again gives the same plans.

---

## What gets recorded

Besides Neon's gaze and scene video, the app writes a session folder
(format: [`docs/EVENT_LOG.md`](docs/EVENT_LOG.md)):

| stream | contents | why |
|---|---|---|
| viewport | where every post, image, label, caption and comment block is on screen, each frame it moves | maps gaze and touches to content; exact time on screen per post |
| touches | every finger down / move / up | scrolling behaviour, taps, double-tap likes, a finger covering an AOI |
| events | procedure steps, likes, comment opens, profile taps, label taps, answers (incl. changes and response times) | engagement measures, ratings, recognition |
| quality | app sent to background, interruptions (notification sounds, calls, alarms, notification shade), Do Not Disturb, dropped frames, rotation, brightness, battery, Neon status | flag or exclude bad sessions |
| optional | motion sensors; screen recording (pilots); **front camera** video of the face (facial expressions) | switched on per study under `logging:` |

All timestamps share one clock with the sync patch, so everything lines up with
gaze. Analyse a session with:

```powershell
socialeyes session data/my_study/P001/<session> --build build/my_study
```

This writes per-session tables: `strokes.csv` (tap, double tap, long press,
scroll, fling, pinch), `exposure.csv` (seconds each post and image was on
screen), `touch_targets.csv` (every touch mapped to post, image pixel and AOI),
`occlusion.csv` (when a finger probably covered an AOI), `interactions.csv`
and `quality.json`.

`socialeyes simulate build/my_study P001 <folder>` writes a realistic fake session
to try the analysis on.

### Tables for analysis

Once sessions are unloaded, one command (or **Make tables** in the desktop app's Data tab)
turns all of them into tidy tables for Excel, SPSS or R:

```powershell
socialeyes export studies/my_study
```

| file | one row per | columns |
|---|---|---|
| `by_session.csv` | session | group and between-subjects levels, start time, completed, session and feed length, how the feed ended, totals (posts seen, likes, saves, shares, comments opened and posted, stories and reels watched), time in the background, interruptions, quality warnings, the register's duplicate-id flag and notes, every questionnaire answer, recognition hit and false alarm rates |
| `by_item.csv` | session x feed post | the post's position, role, cell and factor levels, image, label and comment set; seconds on screen (post and image: any part, whole, area-weighted), when it was first seen, times scrolled into view, time its comments were open; liked, saved, shared, comments opened, posted and liked, caption, label and profile taps; its image ratings; the recognition answers for the version seen and the other version (answer, correct, confidence, response time) |
| `by_condition.csv` | session x within-subjects cell (and one row for the fillers) | the means of `by_item`'s measures over the cell's posts (shares for yes/no columns) |
| `by_comment.csv` | session x comment (every comment on the posts in the participant's feed, then their own) | the post's position, role, cell and factor levels, the comment set; the comment, its order, author and likes shown; time on screen in the comments sheet and when it first appeared there; liked, replies posted to it |
| `codebook.csv` | column | what each column means and its values, with the question wording from the study |

With eye tracking, `by_item.csv` also gets the post's fixations, the time fixating its image and,
for every AOI name in the study, the time fixating that AOI (`gaze_<aoi>_ms`) and the time from
the post coming on screen to the first fixation in it (`gaze_<aoi>_first_s`), from each
session's `fixations.csv`, plus the time fixating the comments under the post
(`gaze_inline_comments_ms`, as one block) and its open comments sheet (`gaze_sheet_ms`).
`by_comment.csv` gets each comment's fixations, fixation time and time to first fixation
from it appearing in the sheet. Comments under a post aren't split per comment: their lines
are about 3 mm apart, closer than the gaze accuracy (about 4 mm, see CAM-210); comments in
the sheet are taller rows.

They go to `export/` in the study's data folder (`--data` and `-o` choose others), so they
stay on the same drive as the sessions. Files are UTF-8 with a byte-order mark, which Excel
needs for accents. Each session is analysed with the exact build it ran, and a session that
can't be read is listed and skipped. Gaze columns are blank for sessions without `fixations.csv`.

**A blinded first look.** Every export also writes `exploration.html`, for checking the data
before the analysis without seeing the results:

- the sessions someone might exclude, and why (not completed, a repeat participant id, more than
  30 s in the background, interruptions, the face out of view): flagged, never excluded
- each measure's missing values, outliers and distribution
- each measure per condition (participants' means), with the conditions shown as **condition A,
  B, …** and the groups as **group X, Y, …** in a shuffled order that says nothing about which is
  which; the order stays the same from one export to the next, and the key is never written down

It fits no models and runs no tests. Unblind only once your analysis plan, including the
exclusion rules, is fixed: under Data in the app, **Unblind…** asks for the researcher's name and
for `unblind <study id>` typed out in full (as GitHub asks before deleting a repository); on the
command line, `socialeyes export --unblind --researcher "<name>"` asks for the phrase (or give it
with `--confirm`). Every unblinded output (tables, heatmaps) is recorded in `unblinding.csv` in the
study's data folder: date and time, the researcher, this computer and its Windows user, the study
version and how many sessions; SocialEyes only ever adds to it. The Data tab shows when the study
was first unblinded and by whom. Until then the tables are blinded the same way: a `condition` column
with the page's codes, `group` / `group_key`, `cell` and every factor's levels as codes, and the
columns whose values give a condition away (`image_id`, `label_shown`, `comment_variant`,
`comment_id`, `reply_to`) left empty; `BLINDED.txt` in the export folder says so, and the codebook
marks each one. Unblinding makes the tables again with the real names.

### Face camera analysis

For studies that record the front camera (`logging.front_camera`), one command analyses a
session's face video on the computer (MediaPipe's face landmarker, about as long as the video):

```powershell
socialeyes face data/my_study/P001/<session> --blur
```

| file | contents |
|---|---|
| `face.csv` | one row per video frame: faces found, head turn / tilt / roll (degrees), distance from the phone (mm, from the iris size and the camera's focal length), eye position, blink score, looking at the phone (1) or away (0), the face's box |
| `face_expressions.csv` | MediaPipe's 52 expression scores per frame (smile, brow raise, jaw open, ...) for facial-expression analysis |
| `face_posts.csv` | per post: seconds the face was seen while the post was in front of the participant (an open story or comments sheet, else the post filling most of the screen), and smile, frown, brow lowering, brow raising, nose wrinkling, lip pressing and cheek raising then, each as the difference from the participant's own median over the feed. `socialeyes export` puts them in `by_item` as `face_seen_s`, `face_smile`, ... (experimental: model estimates, not coded action units; compare a person with themselves) |
| `face_summary.json` | per recorded step: share of frames with a face, with more than one face, looking at the phone; median distance and head pose; warnings (face visible less than 80% of a step, someone else in view, looked away more than 20%) |
| `camera_blurred/` | with `--blur`: copies of the video for sharing, the face replaced by a smooth smear of its colours (frames without a detected face smeared whole). Hair outside the face, clothes and the room stay visible |

"Looking away" is judged against each participant's own usual head pose and eye position
during the feed: the head turned more than 20° or the eyes well off-centre, for at least a
quarter of a second (blinks don't count). `socialeyes export` (and **Make tables**) analyses
any face videos not analysed yet and adds `face_present`, `face_multiple`, `looking_at_phone`,
`face_distance_cm` and `face_warnings` to `by_session.csv`; `--no-faces` skips the analysis.
Checked against a recording of known actions (`studies/face_test`): the phone put down, held
close (18 cm) and at arm's length (48 cm), the head turned away, a hand over the mouth.

To put the participant's gaze on the screen, give the matching Neon recording
(the native folder copied off the phone) and the session. The session needs
steps with on-screen tags (`markers.on_screen`):

```powershell
socialeyes gaze <neon recording folder> data/my_study/P001/<session>
```

This finds the phone in every scene camera frame from the tags (its 3-D pose, so
one visible tag is enough). Frames where no tag is readable are bridged by
optical flow for up to 300 ms (`--max-bridge-ms`). It writes
`screen_tracking.csv` (one row per scene frame: `source` = `tags` / `flow` /
empty, tags used, reprojection error, distance to the phone, and the scene ->
screen mapping) and `gaze_screen.csv` (every gaze sample in screen pixels, on
the session's clock, with `on_screen`), and prints the share of frames and gaze
samples mapped per step. It also writes `fixations.csv`: every fixation Neon Companion
detected, placed on the screen and, through the feed's scroll position at each moment, on the
post image under it (in the image's own pixels) with the AOI it fell in. It places them with the
exact build the session ran (kept when the study was loaded; `--build` gives another).

**Accuracy and the wearer's offset.** Neon's gaze is off by a roughly constant angle per wearer
and session (about 1.7° in CAM-210). `socialeyes gaze` scores every validation dot the participant
tapped (gaze in the 500 ms before the tap against the dot) and takes the median offset over the
dots, as an angle from the scene camera so it holds at any distance, and shifts all gaze by it
before mapping (`--no-offset` leaves gaze as recorded). It prints the accuracy as recorded and after
the offset (leave-one-out: each dot corrected by the others), per validation step too (drift between
before and after the feed), and writes `validation.csv` (per dot) and `validation.json`. It warns
when the offset is over 3°, the corrected accuracy over 1.5°, or fewer than 4 dots could be scored.
The validation steps need on-screen tags (`markers.on_screen.steps`, as in the example study):
without them the dots can't be placed and gaze stays uncorrected; the builder and `validate` warn.

**Heatmaps.** Once sessions have `fixations.csv`:

```powershell
socialeyes heatmaps studies/my_study            # blinded: one map per post, every condition pooled
socialeyes heatmaps studies/my_study --unblind --researcher "<name>"   # by condition (--by label: one factor)
```

Until you unblind, heatmaps are **blinded**: one map per post with every condition and version
pooled, drawn over the post's first image in `images.csv`, with a disclaimer that they are for
checking the eye tracking, not for results; no condition names, no difference maps and no
`aoi_dwell.csv`, in `analysis_out/<study>/heatmaps_blinded/`. Unblinded (recorded like the
tables), it draws, for every post image, where participants' fixations fell (each fixation a Gaussian of
1° of visual angle, `--sigma-deg`, weighted by its duration; each participant counts equally),
pooled by condition, with the AOIs outlined; where an image was seen in two groups, a
difference map (red: more looking in the first group, blue: in the second). The size of 1° on
the image uses the participant's distance from the phone from their face video when it has been
analysed, else 35 cm. It writes PNGs, `index.html` and `aoi_dwell.csv` (per image, group and
AOI: the mean share of looking time) to `analysis_out/<study>/heatmaps/`. The per-session
analysis files (`analysis_out/<study>/<participant>/…`, e.g. `fixations.csv`) name the image each
fixation fell on, so they show conditions: don't open them before unblinding.

How the phone is tracked is still being settled (tag size and placement, and
whether screen content and motion sensors should fill the gaps between tag
frames): the tests, the results so far and what each outcome would mean are in
[`docs/PHONE_TRACKING_TESTS.md`](docs/PHONE_TRACKING_TESTS.md).

> [!NOTE]
> **Front camera:** Android shows a camera indicator while recording, and a
> camera pointed at you may make you more aware of your appearance, which is
> close to what body-image studies measure. Pilot with and without the camera
> before using it. Details: [`docs/EVENT_LOG.md#front-camera`](docs/EVENT_LOG.md#front-camera).

---

## Defining areas of interest (AOIs)

AOIs are polygons or rectangles in the **image's own pixel coordinates**, so
they don't depend on screen size or scroll position. Draw them once per image
version.

**Automatically, then check them.** For images of people, SocialEyes can draw face and body
AOIs for you (on this computer; the images are not uploaded):

```powershell
socialeyes aois studies/my_study
```

For each image of a critical post (`--all`: every image) it writes `aois/<image>.json`, in
LabelMe's format, with `face`, `hair`, `upper_body` (neck, chest, shoulders), `waist`
(stomach, waist, hips), `legs` and `body` (the rest of the person), in that order. The bands
are cut across the torso's own axis, so they follow a bending or leaning body; arms count in
whichever band they are in. Existing AOI files are kept (`--overwrite` replaces them), and an
image where no person is found gets none. It also writes a review page
(`analysis_out/<study>/aoi_review/index.html`) with every image and its AOIs drawn on, and
notes on what to check: a face found only by skin colour, several people, shoulders or hips
hard to see. Correct the ones that are off in the AOI editor (Option A below). It uses three
MediaPipe models; the pose and segmentation models (25 MB) are downloaded the first time.

**Option A: the AOI editor (recommended).** In the desktop app, **Design > Content > Edit
AOIs…** shows each image (critical posts first, then the other feed images and the stories)
with its AOIs. **Outline** draws an AOI around the thing you click: click more of it to add
to the outline, Shift+click (or right-click) where it went too far, choose between the
outlines it offers (from a part to the whole thing) and **Keep** it. It uses
[MobileSAM](https://github.com/ChaoningZhang/MobileSAM) (a small Segment Anything model, 45 MB,
downloaded the first time) on this computer, or MediaPipe's simpler interactive segmenter
(in the installer) when SAM can't be downloaded. **Polygon** and **Rectangle** draw by hand,
and **Select** moves points (drag a mid-point to add one, double-click a point to remove it).
Name each AOI (`face`, `waist`, …; each name once per image); the order of the list is the
order AOIs are tested in, so put small ones above the ones around them. **Copy from** copies
the AOIs of the post's other version, to adjust. **Save** writes `aois/<image>.json` in
LabelMe's format; the file it replaces is kept first in `aoi_history/`.

While outlining, each click refines the outline you have chosen (SAM gets it back with the
clicks, as in its own interactive use). **Edge tightness** moves the outline's edge (tighter
keeps only what the model is sure of, looser takes in more of the uncertain edge) and
**Detail** sets how closely the polygon follows it (within 1 px by default); both re-cut the
outline at once without running the model again. With an AOI selected, **Add to** and **Cut
from** merge the outline into it or cut it out, so an AOI can be built from several small,
sure outlines.

**Padding** *(experimental)*. Each AOI keeps its exact outline and can have a padding in
millimetres on the phone's screen (0–10 mm in the editor, shown as a faint band): gaze within
it also counts for the AOI in the padded measures, to allow for the eye tracker's error
(Neon's is about 1.3–1.8°, roughly 7–12 mm at 30–40 cm). Fixations get both an `aoi` (exact)
and an `aoi_padded`, with millimetres turned into image pixels per session from the phone's
pixel density and the image's size on screen; `by_item` gets `gaze_<name>_padded_ms` and
`gaze_<name>_padded_first_s` next to the exact columns for every AOI name that has padding
on any image. Where padded AOIs overlap, the one first in the list counts, as for exact ones.
The padding is saved as `padding_mm` on the AOI (LabelMe keeps the extra key).

**Option B: LabelMe.** [LabelMe](https://github.com/wkentaro/labelme)
is a free annotation tool (`pip install labelme`). Open each image, draw
polygons or rectangles, and give each one a name such as `face`, `waist` or
`legs`. Save the `.json` next to the image. SocialEyes reads it directly.

**Option C: hand-written JSON.**

```json
{"width": 1080, "height": 1350,
 "aois": [{"name": "face",  "rect": [400, 80, 680, 380]},
          {"name": "waist", "polygon": [[380, 700], [700, 700], [720, 860], [360, 860]]}]}
```

> [!IMPORTANT]
> **Overlapping AOIs:** a gaze point gets the *first* AOI in the file that
> contains it. List small AOIs (face) before larger ones that enclose them
> (whole body).

> [!TIP]
> Use the **same AOI names** on the original and edited versions of an image,
> so they can be compared directly.

---

## Eye-tracking hardware setup

Designed for **Pupil Labs Neon**. Other head-mounted trackers with a scene
camera should work once the analysis pipeline exists, but we haven't tested any.

### Starting the recording from the app

Neon Companion runs on the same phone as the app. With `neon.auto_record` (the
default), "Start session" first shows the researcher an **eye tracker check**:
glasses, phone battery and storage, Companion's gaze and scene streams, the
scene camera settings, and the study's checklist. "Start recording" is enabled
once there are no problems and every checklist item is ticked. The app then sets
the scene camera, fills Companion's recording template, saves the glasses'
calibration with the session (`neon_calibration.bin`) and starts the recording.

```yaml
neon:
  required: false            # true: no "Continue without eye tracking"
  auto_record: true
  scene_exposure:            # optional; unset leaves Companion's setting alone
    mode: manual             # or auto (then only brightness, to shift its target)
    exposure_us: 2000        # the check screen shows the current value and allowed range
  template:                  # Companion template fields, by title
    Participant: "{participant_id}"
    Study: "{study_id} v{study_version}"
  checklist:                 # things the API can't set; answers go in session.json
    - Companion's wearer is the SocialEyes profile (no gaze offset correction)
```

Companion keeps camera settings after a recording and the glasses are shared,
so the app puts the scene camera back as it found it when the session ends (a
quality warning says if it couldn't). Why exposure matters: Companion's default
auto exposure meters the room, which blows out the bright phone screen and its
tags ([`docs/PHONE_TRACKING_TESTS.md`](docs/PHONE_TRACKING_TESTS.md), test X1).

### Phone-case markers

Glasses-based gaze lives in the coordinates of the scene camera. To know
*where on the screen* someone looked, we put
[AprilTag](https://april.eecs.umich.edu/software/apriltag) markers (family
`tag36h11`, the same family Pupil Labs' Marker Mapper uses) around the phone:

- **Case tags** (default ids 10-15) are printed on a frame around the phone
  and are visible all the time.
- **Screen tags** (default ids 0-3) are shown on screen during
  `marker_calibration` steps. The analysis uses them to learn exactly where the
  case tags sit relative to the screen pixels, so you don't need to stick the
  frame on with millimetre precision.

Generate a printable frame at 1:1 scale (measure your phone's screen first):

```powershell
socialeyes case-sheet --width-mm 70 --height-mm 152 --study studies/my_study -o case_sheet.svg
```

Print it at **100% scale** (no "fit to page"), check that a tag's black border
measures `case_tag_size_mm`, and mount it flush with the screen.

### Tags on the screen itself

Without anything around the phone, the screen tags can stay on screen for whole steps
(`markers.on_screen.steps`). For the feed, the recommended layout puts them in the corners of
the feed's own top bar and tab bar, which grow only as much as the tags need; stories, reels
and the comments sheet then leave both bars uncovered:

```yaml
markers:
  on_screen:
    steps: [feed]
    layout: bars        # bands (default): a band above and below the step instead
    family: tag16h5     # reads at a smaller size than tag36h11
    size_mm: 10
```

`python scripts/tag_ui_shots.py` takes screenshots of every feed screen with and without them
(`studies/tag_ui`).

### Clock synchronisation

A small patch in the top corner of the screen (16 dp by default, a barely
visible dark-grey flicker) shows a pseudorandom binary code. The app logs when
each bit happens and the scene camera films it. Matching the two signals gives
a sub-frame offset between the phone clock and the glasses clock, with no
reliance on network time. Settings live under `display.sync_patch` in
`study.yaml`.

---

## Running the app

The app is a work in progress (see [Feature status](#feature-status)). To build it and
try the example study on an Android phone (Android 10 or newer, USB debugging on):

```powershell
. .\scripts\env.ps1
cd android; .\gradlew assembleDebug; cd ..          # first build downloads Gradle and libraries
socialeyes phone-check studies/example              # is the phone ready? (changes nothing)
socialeyes load studies/example                     # check, compile and copy the study to the phone
```

To run a finished study on another computer (a pilot lab's laptop), pack it into one file and
install it there; both steps check every file, and installing never writes over a study:

```powershell
socialeyes pack studies/pilot1                      # -> bundles/pilot1-v1.socialeyes (checked)
socialeyes install pilot1-v1.socialeyes             # -> studies/pilot1, then: socialeyes load studies/pilot1
```

`socialeyes load` (and the desktop app's **Phone** tab, which does the same) checks the
study and the phone, installs the SocialEyes app if it is missing, compiles the study and
copies it to the phone, then checks every file's SHA-256 on the phone before it replaces
the old copy. It stops (**BLOCK**) when the study has errors, there is not enough storage,
or the phone still holds sessions of a *changed* version of the study (unload them first).
It only warns (**WARN**, load with `--anyway`) about a battery under 50%, Do Not Disturb
being off, or a display or font size changed from the phone's default. A newer app is
installed only with `--update-app`; the app is never uninstalled, because that deletes
its data. With several phones connected, pick one with `--serial` (see `adb devices`).
If the study uses the front camera (video recording, a `profile_photo` or a `camera_check`
step), loading also gives the app camera permission, every time it is missing.

Release builds need the project's signing key; see [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md#release-signing-key).

Open **SocialEyes** (the app drawer, or tap **Add to home screen** on its setup screen once
for a home-screen shortcut), pick the study and a participant, and start. Press Back to stop a
session. The first time the app goes full screen, Android shows a "Viewing full screen"
notice; tap **Got it** during a test run so participants never see it.

**On the day.** The phone's setup screen offers **Start the next participant: P004**: the first
participant id that has no session on the phone and that the computer's register hasn't seen
(the computer writes the ids it has seen, `used_ids.json`, into the study on the phone whenever it
loads the study, clears the phone or deletes a withdrawn participant). Withdrawn ids are shown
crossed out and can't be chosen; picking a used id asks first. The screen also shows the battery
and free storage (in red when low) and whether Do Not Disturb is on. **Pin the app during
sessions** (a switch, remembered on the phone) uses Android's app pinning, so a participant can't
leave the app by accident; Android asks to confirm at the start of each session, and may lock the
phone when the session ends (Settings > Security > App pinning).

**Other phones (CAM-227).** Everything sized in millimetres (the on-screen tags) uses the phone's
dpi, and some phones misreport it. On the phone, **Check screen size** draws a 50 mm and a 100 mm
line at the reported dpi; the researcher measures them and the app keeps the correction, uses it for
the tags, and logs both the corrected and the reported dpi in `session.json` (`device`), so the gaze
analysis works in true millimetres. The app also writes `device_profile.json` (screen size, dpi,
rounded corners, camera cut-outs) into its files folder, and loading an eye-tracking study checks
the study's bar tags against it: it warns when a rounded corner would cut into a tag's black square
(and suggests a side inset that clears it), when a camera cut-out covers a tag, when the top bar has
too little room between the tags for the wordmark and icons, and when the screen size hasn't been
checked yet.

Screens also differ in how bright they are, so the screen brightness and Neon scene camera exposure
are kept **per phone model**. Run the `settings_test` study once on a new model with the glasses and
score it with `--save`:

```powershell
python -m socialeyes.gaze.settings_test <neon recording folder> <session folder> --save
```

That keeps its best setting for that model on this computer (`phone_models` in `settings.json`;
the Motorola Edge 40 Pro's ships with SocialEyes: brightness 0.30, Companion's auto exposure at
brightness -32). An eye-tracking study that leaves **Screen brightness** or **Scene camera
exposure** blank (Design > Recording) then gets the phone model's: loading gives the phone
`phone_settings.json` and the app fills the blanks at each session start, logged in `session.json`
(`phone_settings`). A study that sets them keeps its own, and loading warns when they differ from
the phone model's; on a model without a settings test it warns if either is blank.

Sessions are saved on the phone. Copy them off with `socialeyes unload` (or the desktop
app's **Data** tab, which does the same):

```powershell
socialeyes unload studies/example
```

For every session of the study on the phone it reads each file's SHA-256 on the phone,
copies the session into the study's data folder and checks every file, makes the second
copy if one is set (and checks it), copies the Neon recording the session is paired with
(`session.json`'s `neon.recording_id`, from Neon Companion's folder on the phone) into
`<participant>/neon/<recording id>/` the same way, runs the session analysis
(`analysis_out/<study>/…`) and records the session in `sessions.csv` in the data folder. Companion
owns its recordings, so they are never deleted from the phone, and a recording no longer on the
phone (for example uploaded to Pupil Cloud and removed) is listed as *not on the phone*. The Data
page's **Analyse eye tracking** then runs `socialeyes gaze` on every session whose recording is
copied and not analysed yet. **The phone keeps every
session**: losing data is the bigger risk. When you're ready, `socialeyes unload --clear` (or
**Clear copied from the phone** on the Data page) deletes from the phone only the sessions whose
copy on this computer, and second copy if one is set, still match the phone's files file for
file; anything else stays. A computer can instead clear each session as soon as it is copied and
checked: `socialeyes folders <study> --clear-after-unload on`. A session that hasn't ended while
SocialEyes is open on the phone may still be recording, so it always stays until you close the
app and unload again.

The data folder is `data/<study id>` unless you choose another one, for example an
university drive. That choice, and the optional second copy, belong to
this computer, not the study:

```powershell
socialeyes folders studies/example --data E:\secure\example --second-copy \\server\lab\example
socialeyes folders studies/example --second-copy none      # stop making a second copy
```

`sessions.csv` has one row per session: participant, start time, phone, app version,
completed or not, duration, group, the study build it ran (`package_sha256`), quality
warnings, a flag when a participant ID was used twice, its Neon recording and whether it was
copied (`neon_recording`, `neon_copy`), after eye tracking analysis the feed's tracked share and
the accuracy and offset at the validation dots (`gaze_mapped`, `gaze_accuracy_deg`,
`gaze_offset_deg`), and a `notes` column. Notes and any
columns you add in Excel are kept when the app updates the file (close it in Excel first).

To analyse a single session by hand:

```powershell
socialeyes session data\example\P001\<session folder> --build build\example
```

### What the app doesn't do yet

The setup screen lists the parts of a study the app can't run yet. Steps it can't show
appear as a "not available yet" screen with a Skip button and are still logged, so the
rest of the session works.

| Missing | What happens now |
|---|---|
| `logging.screen_recording` | not recorded |
| Silent notifications | only notifications that make a sound are logged as interruptions; turn on Do Not Disturb for sessions (the setup screen reminds you when it is off) |
| Testing on more phones | tested on a Pixel 3 (Android 12): a full session runs and `socialeyes session` reads it; other screen sizes and Android versions are untested |

**How the feed differs from the real app.** It copies the look of a photo-sharing feed
(stories row, post header, thin-line icons, likes, captions with "… more", comments,
"2 days ago", tab bar) under the neutral name Pictogram and a free script font, with no
real logos. Liking, saving (bookmark), sending (shows "Sent"), captions and comments work, and the
Home tab scrolls back to the top. With a `stories.csv` (and `feed.stories` not switched off), tapping a story circle opens the
account's stories full screen (progress bars, tap right/left to skip/go back, hold to
pause, swipe sideways to turn, cube-style, to the next/previous account or drag part way
to peek, swipe down to close, 5 s each by default via `feed.story_duration_s`). The
story's reply bar works too: typing a reply pauses the story and sends it (logged, with
every draft edit, under `feed.allow_comment_typing`), the heart likes the story and the
paper plane shows "Sent"; watched
accounts get a grey ring.
With a `reels.csv` (and `feed.reels` not switched off), the Reels tab opens full-screen vertical videos (swipe up/down, loop,
muted until tapped, hold to pause, double-tap or heart to like, send shows "Sent"), with
the playback position logged on every frame so gaze can be mapped to video frames. The
top-bar icons and the other tabs are for the look only. Each post shows its first 2 comments; with more, "View all N comments"
opens the comments sheet, so use the `order` column in `comments.csv` to choose which
comments are visible without a tap. The sheet opens at half height and can be pulled up
over the whole screen; comments in it can be liked, and their positions are logged so
gaze can be mapped to single comments. With `feed.allow_comment_typing: true`
participants can also write comments and reply ("Replying to …", shown indented under the
comment); their comments appear under `platform.participant_handle` with a default
avatar, in the sheet and under the post. The posted text and every change of the draft
are logged (`comment_submit`, `comment_edit`). `feed.allow_likes`, `allow_saves`,
`allow_shares`, `allow_comment_likes` and `allow_comment_typing` switch the actions on
or off per study.
The "I'm done" button sits in the top bar so it never covers a post.

`session.json` records only what was actually recorded: screen recording is always
`false` there for now.

---

## Using the Python package today

With the toolchain active (`. .\scripts\env.ps1`), these pieces work:

```python
import yaml
from socialeyes.study.schema import Study
from socialeyes.study.design import cells, assignment_schedule

study = Study.model_validate(yaml.safe_load(open("study.yaml", encoding="utf-8")))

print([c.key for c in cells(study.within)])
# ['edit=original|label=none', 'edit=original|label=edited', ...]

for a in assignment_schedule(study, 8):        # first balanced block
    print(a.participant_index, a.between, "list", a.list)
```

```python
from socialeyes.study.aoi import load_aoi_file
aois = load_aoi_file("images/post07_retouched.json")
print(aois.label_points([500, 540], [200, 780]))   # ['face' 'waist']
```

---

## Repository layout

```
LICENSE, NOTICE          Apache License 2.0; third-party components
CITATION.cff             how to cite SocialEyes
environment.yml          conda env: Python stack, JDK 17, R + lme4
scripts/
  setup-toolchain.ps1    installs .toolchain\ (conda env + Android SDK)
  env.ps1                dot-source to activate the toolchain
python/
  pyproject.toml         the `socialeyes` Python package
  src/socialeyes/
    markers.py           AprilTags, printable case sheet
    study/schema.py      study.yaml format
    study/design.py      counterbalancing, assignment, feed ordering, sync code
    study/aoi.py         areas of interest
    study/compiler.py    loads + cross-checks a study folder, writes plans
    study/bundle.py      .socialeyes study packages (`socialeyes pack` / `install`)
    session/             reads session logs: gestures, exposure, touch->AOI,
                         occlusion, quality; simulate.py writes fake sessions
    desktop/             the desktop app (`socialeyes app`): window, study folders, study list,
                         content checklist
    phone/               adb, phone readiness checks, loading studies (`socialeyes load`),
                         unloading sessions (`socialeyes unload`)
    settings.py          this computer's data / second-copy folders per study
    cli.py               the `socialeyes` command
  tests/                 pytest suite (runs against studies/example)
android/                 the SocialEyes Android app (Kotlin, Jetpack Compose)
builder/
  index.html             the experiment builder (open in a browser; built file)
  src/                   its source: core.js (logic), ui.js (form), page.html
  build.py               stitches src/ and vendor/js-yaml into index.html
studies/example/         a complete worked example with placeholder images
docs/
  STUDY_DESIGN.md        CSV reference, balance rules, compiler output
  EVENT_LOG.md           session log format (app <-> analysis contract)
  DEVELOPMENT.md         building the installer, the release signing key, test phones
  assets/                logos, banners, avatar, favicons (PNG + SVG); lavender palette:
                         #6750A4 primary, #21005D deep purple, #A28BE0 on dark backgrounds
```

---

## Ethics and data handling

> [!CAUTION]
> **Participant data must never be committed.** `data/`, `build/` and
> `analysis_out/` are git-ignored on purpose. Store data according to your
> ethics approval.

- **Consent and anonymisation are the researcher's responsibility.** SocialEyes
  assumes participants have already given consent for everything a study
  enables (eye tracking, touch logging, front camera video), and that the
  researcher anonymises the data as their ethics approval requires. The app
  does not ask for or check consent itself.
- The app uses a **fictional platform name and branding**. Don't add real
  logos or trademarks.
- Use only images you have the rights to use for research. Make sure your
  consent and debriefing cover image manipulation, deception about the study's
  purpose (if any), and eye tracking.
- Studies on body image can affect vulnerable participants. Consider screening,
  a debrief that explains the image editing, and signposting to support
  resources.

### Withdrawal, retention and where the data lives

SocialEyes is built to lose nothing by accident, and to keep a record of every participant:

- **Withdrawal, in two steps.** `socialeyes withdraw <study> <participant id>` (or **Withdraw…**
  on the Data page, which asks for the id to be typed) marks the participant `withdrawn` in
  `sessions.csv` and moves all their files (sessions in the data folder and second copy, their
  analysis output) into `withdrawn/<participant>/` folders. From then on they are left out of
  unloading, the tables, the exploration page and the heatmaps; the tables and heatmaps that
  included them are deleted to be made again. Until the second step a mistake can be undone
  (`--restore`, **Restore**). `--delete` (**Delete permanently…**) then removes the held files and,
  with the phone connected, their sessions still on it. The register keeps the participant's rows
  with their status, and `withdrawals.csv` in the data folder logs every step (when, what, how many
  files, the reason if given). Their **Neon recording** lives in Neon Companion or Pupil Cloud,
  outside SocialEyes: the log and the app show its id so it can be deleted there.
- **Retention reminders.** A study can say how long its data may be kept:

  ```yaml
  data:
    keep_until: 2031-12-31     # from the ethics approval
    face_video_days: 90        # raw front camera videos, after unloading (face measures stay)
  ```

  The Data page and `socialeyes retention <study>` show what is due; nothing is deleted until you
  confirm (`--delete sessions` or `--delete face-videos`, or the page's buttons). Deletions are
  logged in `withdrawals.csv`, and the register keeps the rows (status `deleted`).
- **Where the data lives.** The Data page and `socialeyes retention` warn if the data folder or
  second copy is inside a cloud-sync folder (OneDrive, Dropbox, Google Drive), whose files upload
  themselves; where the data is kept is the lab's choice. Participants appear only by id, and the
  profile photo is never stored.

---

## Roadmap

Roughly in order:

- [x] Study schema, counterbalancing, AOIs, AprilTag markers, sync code
- [x] Project-local toolchain setup (Windows)
- [x] **Study compiler** + `socialeyes` CLI (`validate`, `compile`, `case-sheet`)
- [x] A complete **example study** with placeholder images
- [x] Finalise the CSV formats: version 1 (`docs/STUDY_DESIGN.md`)
- [x] Session **log format** (version 1, `docs/EVENT_LOG.md`) and touch / scrolling / quality analysis
      (tested on simulated sessions)
- [ ] The **Android app**: feed rendering, procedure steps, event logging
      (per `docs/EVENT_LOG.md`), sync patch, Neon real-time API control
      (in progress: the feed, logging, sync patch, calibration, validation, questionnaires,
      ratings, recognition and Neon control are built)
- [ ] **Analysis pipeline**: tag detection → screen homography → scroll-aware
      mapping of gaze to post and image pixels → AOI fixation metrics
      (in progress: phone tracking and gaze on screen are built, `socialeyes gaze`)
- [x] **Withdrawal, retention and storage checks**: two-step withdrawal (held, then deleted
      permanently; undo in between) with a status per participant in the register and a log;
      sessions stay on the phone until safely copied ones are cleared; retention reminders from
      `data:` in study.yaml; a warning for data folders inside cloud-sync folders
- [x] **Blinded exploration** instead of model templates: `exploration.html` with every export
      shows data quality and distributions with the conditions behind codes until you unblind;
      SocialEyes fits no models, so the analysis stays the researcher's, run once, as planned
- [x] **On-screen tags in the real UI**: the chosen AprilTag 16h5
      10 mm tags drawn in the feed's own top bar and tab bar (`markers.on_screen` layout
      `bars`), kept visible over stories, reels and the comments sheet, plus a screenshot
      test of every screen with and without tags to check the app still looks like Instagram
- [x] **Clean data export** (with gaze columns from `fixations.csv`): tidy tables ready for Excel, SPSS or R, in three shapes:
      **by session** (one row per participant: group, questionnaire answers, session length,
      quality flags for exclusions), **by item** (one row per participant x post: the post's
      conditions, time on screen, likes, comment opens, ratings, recognition answers, gaze
      dwell per AOI, time to first fixation) and **by condition** (one row per participant x
      condition cell, averaged over posts); a codebook describing every column; a one-click
      button in the desktop app's Data tab and `socialeyes export`; ready for R, SPSS or Excel
- [x] **Front (face) camera features** (`socialeyes face`): built on the existing front camera recording.
      Per-frame face detection after unloading (face present, head pose, distance from the
      screen, looking at the phone or away), a coverage report per step in `quality.json`,
      face-based exclusion flags in the export, and face blurring / anonymised exports for
      sharing
- [x] **Image AOIs for face and body** (`socialeyes aois`): automatic AOIs on every post image (face, hair,
      upper body, waist / stomach, legs, whole body) from local face, pose and
      segmentation models, written as AOI files the researcher reviews and edits (in
      the AOI editor or LabelMe); the same AOI names on original and edited
      versions so they compare directly
- [x] **Gaze heatmaps** (`socialeyes heatmaps`): fixation heatmaps over each post image, per participant and pooled
      by condition (e.g. retouched vs original, labelled vs not), with AOI outlines drawn on
      top; difference maps between conditions; PNGs plus an HTML report per study
- [x] **Desktop app review**: went back over the study builder and loader with fresh eyes
      (how a new researcher makes and loads an experiment, what is confusing or missing)
      and folded in the export, AOI and heatmap features above: a Studies home, one open
      study with Design / Phone / Data, shorter Design pages
- [x] **Facial expression analysis** (experimental) of the front camera video: expression scores per
      post, against each participant's usual (`face_posts.csv`, `by_item` face columns)
- [ ] More tests and docs, macOS/Linux setup (golden sessions done: `python/tests/test_golden.py`
      checks four fixed simulated sessions' analysis and export against saved results; the Android
      golden session, `python scripts/android_golden.py --serial <phone>`, runs the real app through
      the example study on a test phone or emulator, copies the session back and checks it against
      `python/tests/android_golden/expected.json`: run it before an app release)
- [x] **Experiment builder**: a form that walks you through the study's decisions
      (factors, procedure, feed, logging) and writes `study.yaml` and CSV skeletons for you
- [x] Commenting and replying in the comments sheet
- [x] Stories (`stories.csv`, story viewer, story events and gaze-mappable story images)
- [x] Reels (`reels.csv`, Reels tab with video playback, reel events, `video.csv`)
- [x] **SocialEyes desktop app (Windows)**: one window that takes a study from design
      to data, for researchers who don't use a terminal. Python + a small built-in browser
      window (pywebview) showing the existing builder pages, calling the `socialeyes` package
      directly; packaged as one installer / `.exe` that includes adb, so no Python, Android
      Studio or toolchain is needed. Tabs:
  - [x] **Studies**: a list of your study folders with their status (designing, ready,
        collecting data, number of sessions); new study from blank or from the example
  - [x] **Design**: the experiment builder, editing the study folder in place (no zip); the
        compiler's own checks (missing images, AOI sizes, CSV mistakes) shown next to the
        design checks. The standalone `builder/index.html` keeps working in a browser
  - [x] **Content**: checklist of every image, avatar, video and AOI the design needs, found
        or missing ("14 of 38 files ready"); later, drop files onto their slot
  - [x] **Phone (experiment loader)**: pick a study → validate, compile and copy it to the
        phone in one step; install or update the app if needed; check the phone is ready
        (storage, battery, Do Not Disturb, camera permission). Load only unlocks when the
        study validates
  - [x] **Data (data unloader)**: copy every new session off the phone, check each file
        arrived intact (checksums), keeping the phone's copy until you clear safely copied
        sessions (since 18 Oct 2026; deleting right away was the first design); run the quality checks and show a summary; keep a session
        register per study (participant, date, phone, completed, warnings; flags participant
        IDs used twice); optionally make a second copy (e.g. a network drive);
        once Neon is integrated, also collect the matching Neon recording
  - [x] **Protection once data exists**: when a study has sessions, warn about or lock
        changes that would break it (seed, post order, image file names, comment order) and
        bump the study version when it is edited
  - [x] **Windows installer** (`packaging/build.py`) with adb and the release-signed phone app
- [ ] **Easier for non-technical users** (extra features, mostly in the desktop app):
  - [ ] **Match dropped images automatically**: drag a folder of images onto the app; it
        matches files to the slots the design needs by name (`crit01_retouched.jpg` -> the
        retouched version of post crit01), copies them into the study folder, lists what is
        still missing and which files matched nothing (to assign by hand), and offers to
        resize images that are far too large or the wrong shape
  - [ ] **Phone setup wizard**: a one-time guide with pictures for turning on developer
        mode and USB debugging, installing the app and allowing the camera; it detects the
        phone's state and shows the next step
  - [x] **Feed preview**: each participant's feed (posts, labels, likes, captions, comments) in
        the desktop app's Design > Preview, before running anyone. Stories and reels aren't
        previewed yet; load the study and use the phone for those
  - [ ] **"Fix it" buttons** on the checks that can be fixed automatically ("Use 12 plans",
        "Add a camera check step", "Add a marker calibration before the feed")
  - [x] **Session-day mode** (no locking without the researcher's confirmation; unload stays on the computer's Data page): a "Next participant" button with the next unused ID from the
        session register; a pre-flight checklist (battery, storage, Do Not Disturb, glasses
        connected); locks the phone into the app (Android screen pinning) during a session;
        unload at the end of the day
  - [ ] **Plain language everywhere**: hover explanations for terms (within-subjects, AOI,
        seed, filler, ...), rarely used settings behind an "Advanced" switch, YAML never
        shown unless asked for, error messages that say what to do
  - [x] **Safety nets**: undo and redo in the builder; unsaved changes kept as you go and
        offered back when the study is opened again; a copy of each build loaded onto a phone
        (`builds/` in the study's data folder), which the tables and checks use for its sessions
  - [ ] **One-click tidy data export**: see **Clean data export** above
  - [x] **Short guides**: [Your first study](docs/guides/FIRST_STUDY.md) and a printable
        [Running a session](docs/guides/RUNNING_A_SESSION.md) checklist (screen recordings of the main tasks still to do)
- [ ] **Different phones and screen sizes**: run and test on other Android phones (Samsung,
      Pixel, Motorola, ...), Android 10-15, and small to large screens (about 5.5" to 6.9",
      tall and short aspect ratios, notches and camera cutouts, gesture and button
      navigation, 60-120 Hz). Includes: a test matrix and a short device report the loader
      writes for each phone; layouts checked at the phone's display size and font size
      settings (logged in session.json, with a warning when they are not the default);
      on-screen AprilTag and sync patch sizes checked on each screen; phone-case marker
      sheets per phone model (`socialeyes case-sheet` for its dimensions); front-camera
      fallbacks for other camera drivers (the Pixel 3 needed a hidden preview stream);
      manufacturer battery savers that stop apps (Samsung, Xiaomi) handled by the loader's
      readiness check. Tablets and foldables are out of scope at first
- [x] **AOI editor** (Design > Content > Edit AOIs): open each image and draw polygons or
      rectangles, or outline a region with a click (MobileSAM on this computer, MediaPipe's
      interactive segmenter when SAM can't be downloaded), name them, and save the AOI file
      (the old one kept in `aoi_history/`); also where the automatic AOIs are checked
- [ ] *Stretch:* **generated content**: draft comments and account usernames automatically,
      optionally based on what each post's image shows, written into `comments.csv` /
      `accounts.csv` for the researcher to review and edit before compiling

---

## Credits

Code by [Cam Hickling](https://github.com/CamHickling). Built in collaboration with Maya Libben, Alan Kingstone
and Susan Holtzman, for a team of 8 researchers at UBC who study attention and gaze on social media.

## Contributing and contact

This is an early-stage research tool. Issues, suggestions and pull requests are
welcome, especially from labs planning similar studies. Please open an issue
before large changes so we can agree on the design.

Maintainer: [Cam Hickling](https://github.com/CamHickling).

Licensed under the [Apache License 2.0](LICENSE); see [NOTICE](NOTICE) for third-party
components. If you use SocialEyes in published work, please cite it ([CITATION.cff](CITATION.cff);
GitHub's **Cite this repository** button gives APA and BibTeX).

<br>

<div align="center">
  <img src="docs/assets/socialeyes-mark.svg" width="56" alt="SocialEyes mark">
  <br>
  <sub><b>SocialEyes</b> · gaze &amp; attention in social media</sub>
</div>
