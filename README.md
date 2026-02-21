# RuneScape Archaeology Tracker

## About
This is a simple Python script and SQLite database to orgenize and track a RuneScape Archaeology collection.

> [!CAUTION]
> Disclaimer: This is **terrible code** that I'm using as a personal learn-more-Python project. 'Caveat emptor' and the like.

## Features
Current features
 - Add obtained artefacts based on name or digsite-based prompt list
 - Submit artefacts to collections, tracking both submissions and completions
 - Track/update currently-available materials in storage
 - List all materials needed to restore all currently-owned damaged artefacts

'Planned' features
 - Restore artefacts based on owned damaged artefacts
 - Incorporate owned materials in artefact-restore list
 - Scripted database creation/setup
   - Avoid current problem of `git pull` overwriting user database
 - Per-player database, level filters
 - Generate to-buy list using GE prices
 - List collections nearing completion and what artefacts are needed
 - List collections by digsite/hotspot

## Installation/Usage

### Installing
External dependencies (if there ever are any) are managed with [uv](https://docs.astral.sh/uv/).

To avoid overwriting user databases, the `rs_arch_tmpl.db` database file needs copied to `rs_arch.db`. This will be added as an automatable feature in the future.

```
git clone https://github.com/HashiruYodokaze/rs-arch-tracker.git
cd rs-arch-tracker
cp rs_arch_tmpl.db rs_arch.db
uv sync
```

### Using
The tracker uses simple menu-guided prompts for each function:

![Tracker function selection](images/function-list.png)

Typing in a function number brings up further prompts as needed then loops back to main list:

![An image of the 'add artefact' prompt awaiting user input](images/damaged-artefact-1.png)

![An image of the typed artefact being added and returning to the main menu](images/damaged-artefact-2.png)

Dynamic lists are presented with relevant information:

![An image of the 'submit artefact' prompts showing completed collections and submitted artefacts](images/submit-artefact-1.png)

Shortcuts/loops added where useful:

![An image of the 'submit artefact' function offering to jump back to collection selection](images/submit-artefact-2.png)

