# How Project Apostle works

This document describes how the project decides that a piece of Deus Ex: Invisible War has been rebuilt correctly. It contains no game code. Figures in it are as of 19 December 2026.

## The goal

The goal is source code that compiles to the same bytes as the original game. Not code that behaves the same, and not code that looks plausible: the same bytes.

That standard was chosen because it can be checked by a machine. A claim of "this works the same" needs someone's judgment. A claim of "these bytes are identical" needs a comparison.

## What is measured

The headline figure is the share of the game's own code, measured in bytes, that matches exactly.

"The game's own code" means the code its developers wrote or compiled into the program themselves, including the engine it was built on. Libraries that were linked in ready-made are left out and are not being rebuilt: the physics engine and its helpers, the graphics helper library, the C runtime, and the audio and compression libraries. Where it was unclear which side of the line a region fell on, the decision and its evidence were written down.

## The three states of a function

**Exact.** The compiled bytes are identical to the original's, outside address fields. Address fields are the parts of an instruction that hold the location of another function or variable. They legitimately differ whenever a program is laid out differently in memory, so they are masked for the byte comparison, and address fields are then checked separately to point at the same thing. Only exact functions count toward the headline.

**Equivalent.** The function has been rewritten and a reviewer judged that it behaves the same, but the compiler produced different bytes, usually a different choice of registers or instruction order. These are tracked as unfinished work and are not counted. The label means reviewed. It does not mean verified.

**Folded at link.** The function's body is exact, but the original's linker merged it with an identical function elsewhere, so the surrounding tables point at a different copy. These are listed separately and are not counted as exact.

## How a change gets in

Every batch of work goes through an automated gate of more than twenty steps before it is merged. The ones that matter most:

1. **Build with the original compiler.** The source is compiled with the same compiler version the developers used in 2003, with the same settings.
2. **Compare instructions.** An open-source comparison tool from the LEGO Island decompilation project, reccmp, pairs each rebuilt function with the original and compares them instruction by instruction. The project runs it with one fix backported from a later release.
3. **Compare bytes.** A separate step compares every function counted as exact against the original, byte for byte. This exists because an instruction can be encoded in more than one way, and a comparison of disassembled text cannot always tell the encodings apart.
4. **Check the address fields.** Address fields are checked to point at the same thing. Those the comparison tool cannot verify by itself are checked against a list, and an unverified one fails the gate.
5. **Ratchets.** Counts that must never get worse, such as the number of unexplained exceptions, are stored, and a change that worsens one is refused.
6. **No regressions.** Any function that was exact before and is not exact now fails the gate.

## Testing the checks themselves

A check that never fails proves nothing. So each check in the gate has controls: deliberately broken versions of the check, or deliberately wrong inputs, that must be caught. If a control is not caught, the test run fails.

At the time of writing there are more than 450 tests and about 400 controls. For example, the byte comparison is run against a copy of a real function with one instruction re-encoded, and it must flag it.

## Outside review

On 18 December 2026 a second AI model from a different company reviewed the repository read-only, without the original game. It found that several checks could report success without doing their work. It did not find any function that was wrongly counted. Each of its seven findings was tested first: five were confirmed in whole or in large part and two in part, and every confirmed gap was reproduced as a failing test before it was fixed. The fixes themselves only made the checks stricter, and every counted function was then put through the tightened checks. One function could not be verified by the tightened check and was removed from the count. In a later, separate change that had its own independent review, that check was refined to recognise a plain numeric constant, and the function was restored. A second pass by the same reviewer confirmed its original findings closed and raised narrower ones, about address fields that are encoded identically in both builds. Those are being worked through the same way. The engineering log has the details.

## Testing in the real game

Byte comparison says the code is the same. It is also run.

The rebuilt functions are compiled into a library that is loaded into the original game, with each original function redirected to its rebuilt copy. The game is then driven by recorded input from seven play sessions, about 18,000 frames in all, covering movement, combat, physics, conversation, saving and loading, and travel between maps. At each frame the game's internal state is hashed and compared with the same recording played on the untouched original. Any difference stops the merge, and an automatic search narrows it down to the function responsible.

Two safeguards keep this honest. The untouched original must first reproduce its own recording, and if it does not, the result is thrown away as an environment problem and nothing is concluded from it. And a difference that cannot be reproduced on a rerun is recorded as such and never counted as a pass.

## Where the code comes from

- Function bodies are written from the original program's machine code. There are two exceptions, both described in this document: a small amount of licensed text adapted from another project, and some early bodies written from recall, which are being rewritten.
- Since 29 November 2026, nothing is written from memory of any engine or game source, by a person or by a model. Bodies written before that rule are being rewritten from the binary.
- Names for functions and types need evidence: either something in the game's own files, or a public source that can be cited.
- Leaked or confidential source code is not used, and is not looked at.
- Where publicly available code with a license was adapted, its notice is kept. A small amount of source text was adapted from the Thief3-Decomp project under its MIT license.

## The role of AI

Most of the rewriting is done by an AI coding agent, Claude Code, running in an unattended loop. It picks functions, writes them, and submits them to the gate. A second, independent model run reviews each batch.

This is why the method leans so heavily on mechanical checks. The agent's own report that a function is correct counts for nothing. What counts is the byte comparison, the address check, the controls and the replay.

The project's owner sets the rules, decides anything that changes what a check means, and approves every change to the safety guards. Those decisions are logged with their evidence.

## Known weaknesses

These are the places where the project's claims are weaker than the headline, stated plainly.

- **Nobody outside the project can check it yet.** The source is private, so for now these figures rest on the project's word and on this description of the method. The project plans to publish a daily commitment to its private state, so that a later release can be checked against what was claimed at the time. This is built but not yet switched on.
- **The address field check has gaps.** An outside review in December 2026 found cases this check does not yet fully cover, where a field is encoded identically in both builds; those are being closed.
- **The total has small errors.** The size list used for it is slightly off in both directions, which currently understates the figure slightly.
- **"Equivalent" reviews are fallible.** A blind re-review of 20 sampled equivalent functions disagreed with one of them, which turned out to have a real difference in a rare case. That is why equivalent functions are not counted.
- **The replay tests do not cover everything.** As of 15 December 2026, about 84% of rebuilt functions (those matched or reviewed as equivalent) run in the test build. Most of the rest cannot yet run safely because the classes they belong to are not finished. Some functions are deliberately kept on the original's code in the test build, with the reason recorded for each; the 15 December entry in the [engineering log](ENGINEERING-LOG.md) explains why. Seven recorded sessions also exercise only part of the game.
- **A provenance cleanup is still in progress.** An internal audit in November 2026 found function bodies that had been written from a model's recall of engine source instead of from the binary. The rule above was added then, and those functions are being rewritten from the binary alone in separate clean sessions. Some remain to be done.
- **The source still carries test scaffolding.** A small number of functions contain branches that exist only for the test build. They do not affect the build that is compared with the original, new ones are refused by the gate, and the existing ones are being removed.
