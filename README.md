# Project Apostle

<!-- badges:start -->
![Language: C++](https://img.shields.io/badge/language-C%2B%2B-00599C?logo=cplusplus) ![Compiler: MSVC 7.1](https://img.shields.io/badge/compiler-MSVC%207.1%20%2813.10.3077%29-5C2D91) ![Target: PC](https://img.shields.io/badge/target-PC-b31b1b) ![38.8% of the code matched](https://img.shields.io/badge/Deus%20Ex%3A%20Invisible%20War%20decomp-38.8%25%20of%20the%20code-b31b1b)
<!-- badges:end -->

A byte-matching decompilation of Deus Ex: Invisible War. Project Apostle is an independent hobby project to rebuild the source code of Deus Ex: Invisible War (PC, 2003) so that it compiles to the same bytes as the original game.

![Progress: share of the game's own code matched byte for byte](progress.svg)

<!-- figures:start -->
**38.8%** of the game's own code matches the original byte for byte, as of 23 December 2026.

| | |
|---|---|
| Functions matched exactly | 12,952 |
| Bytes matched | 1,516,119 of 3,903,447 |
| Functions reviewed as equivalent that don't match yet (not counted) | 931 |
| Recorded play sessions replayed identically at the last update | 7 (18,359 frames) |
<!-- figures:end -->

Read [how the work is verified](METHOD.md) and the [engineering log](ENGINEERING-LOG.md).

The same figures and documents are on the [project site](https://msuts.github.io/project-apostle/).

**This repository holds progress figures, documents about the method, and the project's site. It contains no game code and no game assets.** It also holds the two small scripts that build the picture, the table and the site's method and log pages. The project's source is private.

## What "matched" means

A function counts only when the code compiled from the rebuilt source is identical to the code in the original game, byte for byte. The only bytes allowed to differ are address fields, which change whenever a program is laid out differently in memory. Address fields are checked to point at the same thing. An outside review in December 2026 found cases this check does not yet fully cover, where a field is encoded identically in both builds; those are being closed, and the [method page](METHOD.md#known-weaknesses) lists the limits that remain.

Functions that have been reviewed as behaving the same, but not verified, and that compile to different bytes are tracked separately as unfinished work. They are never counted as done.

The measure covers the game's own code. Libraries the developers linked in, such as the physics engine and the C runtime, are left out.

## How a function gets counted

1. The function is rewritten in C++ from the original's machine code, and compiled with the same compiler the developers used in 2003.
2. A script compares the result with the original, instruction by instruction and then byte by byte. Nothing is counted on anyone's say-so.
3. About 84% of rebuilt functions (those matched or reviewed as equivalent), as of mid-December 2026, are also swapped into the original game, which must then replay recorded play sessions frame for frame, exactly as the original does. Most of the rest cannot run there safely yet.
4. Only then does the change merge. If a later check finds a problem, the count goes back down.

## How it's made

This is one person's project. Most of the rewriting is done by an AI coding agent working in a loop, under rules and reviews set by its owner. That is why every function counted as matched rests on a mechanical check against the original game and never on what a model reports about its own work.

## How this page updates

`progress.json` holds the figures: totals, dates and the map, nothing else. `build.py` turns it into the picture and the table above. Once a day, a separate small script checks the figures, updates the figures file, the picture and the table, and publishes only those three files.

## Legal

This project is not affiliated with or endorsed by the owners of Deus Ex or of the Unreal Engine. All trademarks belong to their owners. Running anything built from this work would require your own copy of the game.
