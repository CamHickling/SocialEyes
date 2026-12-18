# Your first study

From nothing to the first exported tables, with the desktop app (Windows). Every step can also be
done on the command line (`socialeyes --help`); the README has the details.

## 1. Install

1. Run `SocialEyes-Setup-<version>.exe`. It includes everything: Python, the phone app and adb.
2. Set up the phone (Android 10 or newer) with **Phone setup** on any study's **Phone** tab: it reads
   the phone and shows the next step, and does the ones it can for you (installing the app, Do Not
   Disturb). In short: **Settings > About phone**, tap **Build number** seven times, then
   **Settings > System > Developer options > USB debugging** on; plug the phone in and tap **Allow**
   when it asks about USB debugging.
3. Eye tracking only, once per phone: open SocialEyes on the phone, tap **Check screen size**, measure
   the two lines with a ruler and type the lengths.
   Some phones misreport their screen's size; this keeps the eye-tracking tags and gaze in true
   millimetres. **Load onto phone** also warns if the phone's rounded corners or camera cut-out would
   get in the tags' way.

## 2. Make the study

1. Open **SocialEyes**. On **Studies**, either **New study**, or **Copy** the example under a new
   study id (the example is a complete 2 x 2 x 2 study with placeholder images: the quickest way to
   see everything working).
2. Work through the **Design** steps on the left: **Basics**, **Design** (your factors: what changes
   between conditions), **Content** (how many posts and accounts), **Feed**, **Procedure** (the
   screens participants go through: tick **Pre-test survey**, **Post-test survey**, **Image ratings**,
   **Recognition test**, **Stories** and **Reels** under *Parts of the session*, then open each step
   to write its questions), **Recording**, **Participants**. The panel on the right lists
   problems as you go; each one links to the step it's about, and many have a button that fixes
   them ("Use 16 plans", "Add a camera check"; Undo takes a fix back).
3. **Save**. This creates the study folder with CSV files to fill in and a `NEXT_STEPS.txt`.
4. Fill in the CSV files (posts, captions, comments) and add your images, avatars and videos:
   **Add from a folder…** in the **Content** step copies them in, matched by name, and shows which
   are still missing ("54 of 61 files ready"). **Check the images** flags any the wrong shape or
   size for the feed. Write where each came from in `sources.csv` (source, licence, credit,
   consent) for the ethics record.
5. AOIs (areas of interest) for the critical posts' images: **Edit AOIs…** in the **Content**
   step opens each image to draw and name them. **Outline** draws around whatever you click (a
   face, a shirt, a person); **Polygon** and **Rectangle** draw by hand. **Draw AOIs
   automatically** draws face, hair, upper body, waist, legs and body on every critical image at
   once, to check and correct in the editor. Use the same AOI names on both versions of a post
   (**Copy from** copies them across).
6. **Check study** until it says everything checks out.

## 3. Try it yourself

1. **Phone**, then **Load onto phone**. It installs the app if needed and checks every file arrived.
2. On the phone, open **SocialEyes**, tap your study and **Start the next participant**. Go through
   the whole session as a participant would. Note what's unclear.
3. Change what needs changing in **Design**, **Save**, and load again. Before anyone takes part,
   edits are free; once sessions exist, changes that would break them ask for a new version.

### Running it on another computer (a pilot lab)

On **Studies**, **Package** next to the study writes one file, `bundles/<study id>-v<version>.socialeyes`,
and checks it: unpacked and compiled, it gives the same phone package as your study folder. Copy
that file to the other lab's laptop. There, on **Studies**, **Install a study package…** checks every
file against the package and puts the study in the studies folder, ready for **Load onto phone**.
Installing never writes over a study: a different study with the same id is only replaced when you
say so, and then moved to `studies_replaced/`, not deleted. Each install is noted in
`study_installs.csv`. From the command line: `socialeyes pack STUDY_DIR` and
`socialeyes install FILE.socialeyes`.

A package holds everything in the study folder (except backups and hidden files). If the folder
holds files the study doesn't use, packing lists them: check none is private before sending it.

## 4. Collect data

Follow [Running a session](RUNNING_A_SESSION.md). At the end of each day: **Data**, **Copy from the
phone**.

## 5. Look at the data, without looking at the results

1. **Data**, then **Make tables**. This writes, in the `export` folder of the study's data folder:
   - `by_session.csv`, `by_item.csv`, `by_condition.csv`, `by_comment.csv`: one row per session, per
     post seen, per condition and per comment, ready for Excel, SPSS or R. Until you unblind, they
     show the conditions as codes too (`BLINDED.txt` says which columns)
   - `codebook.csv`: what every column means
   - `exploration.html`: data quality and each measure's distribution, with the conditions shown
     as **condition A, B, …** so you can check the data without seeing the results
2. Write your analysis plan, including which sessions you will exclude and why (the exploration
   page lists the sessions with problems, but never excludes any).
3. Only then: **Unblind…**, type your name and the phrase it shows (`unblind <study id>`), and
   choose **I understand, unblind**. It makes the tables again with the real condition names, and
   heatmaps you make from then on are by condition. Unblinding can't be taken back, so it is
   recorded: `unblinding.csv` in the data folder keeps the date, your name and this computer's user,
   and the Data page shows when the study was first unblinded. Then run your planned analysis on
   the tables. SocialEyes fits no models: the analysis is yours, run once, as planned.
4. Before unblinding, don't open the `analysis` folder's per-session files (such as
   `fixations.csv`): they name the image each participant saw, which gives the conditions away.

## 6. Eye tracking and the face camera (optional)

- **Copy from the phone** also copies each session's Neon recording from Neon Companion (it stays
  in Companion too). Then **Analyse eye tracking**: it finds the phone in the scene video, scores
  the validation dots (accuracy, and each wearer's offset, which it corrects) and places every
  fixation on the screen and the post images: a few minutes per session. Afterwards **Make tables**
  adds gaze columns (time on each AOI, time to the first fixation) and **Make heatmaps** draws where
  people looked: before unblinding one map per post with every condition pooled (for checking the
  eye tracking, not for results), after unblinding by condition. The register shows each session's accuracy and how much of its feed
  was tracked.
- Studies that record the front camera: **Analyse face videos** (face in view, looking at the phone
  or away, distance); **Make tables** then adds those columns.
