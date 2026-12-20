# Engineering log

A record of things that went wrong in Project Apostle, how each was found, and what changed as a result. Newest first. It contains no game code.

The entries are the reason the method looks the way it does. Each check in the gate exists because something slipped past the checks before it.

## 18 December 2026: an outside review found the checks could pass without checking

A second AI model from a different company reviewed the repository read-only, with no access to the original game. Its verdict was that a passing gate did not prove every counted function had been checked: several checks could report success without doing their work. It found no function that was wrongly counted. Each of its seven findings was tested first: five were confirmed in whole or in large part and two in part, and every confirmed gap was reproduced as a failing test before it was fixed. While fixing them, the project's own review found further gaps the outside reviewer had missed, including address fields in a few functions that no check had ever examined.

**What changed.** The fixes themselves only made the checks stricter. Every function counted as exact was then put through the tightened checks. One function of 12,744 no longer qualified and was removed from the count, moving the share from 36.99% to 36.98%. Every address field that had gone unexamined turned out to be correct. Some limits remain and are tracked: the size list used for the total has small errors in both directions, which currently understate the figure slightly, and nobody outside the project can yet verify the count independently. In a later, separate change that had its own independent review, the check that refused the one function removed was refined to recognise a plain numeric constant, and the function was restored the same day. A second pass by the outside reviewer confirmed its seven findings closed and raised narrower ones, about address fields encoded identically in both builds, which are being fixed the same way.

## 15 December 2026: code that is identical can still behave differently in the test build

Two functions that matched the original byte for byte broke the game when swapped in. In both cases the cause was the test build itself. It mixes rebuilt code with the original, and a rebuilt function sits at a different address from the original's copy. One function stored and compared a function's address, so the two halves of the game disagreed about it. The other was recognised by the test harness through the address its original returned to.

**What changed.** The test build's loader now rewrites the rebuilt code's function addresses to the original's, so both sides agree. Functions the harness depends on by address are kept on the original's code in the test build, on a list with the reason for each. A first attempt at a fix put a test-only branch inside the function's source. That was rejected: the source has to be the reconstruction and nothing else. The gate now refuses any new branch of that kind.

## 12 December 2026: two attempts to convert "equivalent" functions in bulk found nothing

Several hundred functions have been reviewed as behaving the same but compile with different register or instruction choices. An automated search that rearranged source code moved none of 38 functions. Grouping the functions by the look of their differences and testing the five largest groups also converted nothing: three groups turned out to be artifacts of how the comparisons lined up, and two were one symptom with a different cause in each function.

**What changed.** Both approaches are closed and recorded as failures. The conversions that do work come from a shared cause found during normal work, such as one detail in a widely used class, so those are now recorded when found and applied to every function they affect.

## 10 December 2026: the comparison tool and the source disagreed about a name

Six functions were byte-identical to the original but scored below a perfect match, because the comparison tool labelled one address differently from how the source named it.

**What changed.** A narrow rule now recognises the case, and refuses when the two addresses are not the same. Functions verified this way are listed separately in every report so the number is never hidden. An independent review of the change found that removing the old labels would have silently stopped those functions from running in the test build, and that was fixed before it merged.

## 7 December 2026: a perfect score did not prove identical bytes

An agent reported a function that scored a perfect match but differed from the original by one instruction's encoding. The report turned out to be wrong, caused by a bug in a quick-compile tool, but the question it raised was real: the comparison works on disassembled text, and two encodings of one instruction can print the same.

**What changed.** Every function counted as exact was compared byte for byte. None of 11,062 differed. A byte comparison is now a permanent step in the gate, with a control that re-encodes one instruction in a real function and must be caught. The quick-compile tool's bug was fixed and its past results rechecked.

## 5 December 2026: the function-level test harness reported failures that were not real

A harness that runs small functions side by side did not fully reset its scratch memory between the original's run and the rebuilt one, so one side could read the other's leftovers. At least one correct function had been dropped because of it.

**What changed.** The memory is now fully reset and the comparison covers more of it than before. Rerunning every function under the stricter harness produced no new failures, and three functions that had been wrongly rejected were recovered.

## 4 December 2026: reviews of "equivalent" functions were too thin

A blind spot check re-reviewed six functions that had been accepted as equivalent. One was wrong: after a failed sequence of load attempts, the original's error message named the last item tried and the rebuilt version named a different one. The original review had read a shortened comparison.

**What changed.** The function was demoted and repaired. All 37 remaining reviews from that pass were redone blind to a stricter standard, with the full comparison and every differing call and constant checked: all agreed. A random sample of 20 older reviews found one more disagreement. The stricter standard now applies to every new review, and project documents describe these functions as reviewed, not verified.

## 1 December 2026: an operating system update changed the game's behaviour

After a Windows feature update, the untouched original game stopped reproducing its own recordings. The harness detected this as an environment problem and paused instead of blaming the rebuilt code.

**What changed.** The original was shown to be repeatable on the new system across many launches, with one known exception on a cold start. Reference results were regenerated from the untouched game, the old ones were kept, and a warm-up launch now precedes every test run. The last build that passed on the old system was confirmed to pass on the new references.

## 29 November 2026: some code had not come from the binary

An internal audit found function bodies described in the project's own notes as written from the engine's source, meaning from a model's recall of it, and not from the game's machine code.

**What changed.** A rule now forbids writing anything from memory of any engine or game source. The affected functions are being rewritten from the binary alone, in separate sessions that are given only the machine code and the project's own headers, followed by an independent review. A count of the remaining cases is stored and can only go down. This work is not finished.
