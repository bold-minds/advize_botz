---
name: humanize-copy
description: Rewrite customer-facing words (page lines, ad lines, emails, button labels) so they read like a person wrote them, without changing any fact or promise, then cold-read each line for every way it could be misread. Returns a key, current, final, why table to paste back into a copy file. Use before any wording goes to whoever approves copy, and whenever lines sound stiff, templated, "like a bot" or need checking for how they could be taken.
---

# Humanize copy

## In
- The lines: each line's key and its exact words, and which lines a reader sees together (a screen, an email, an ad).
- What the product is and who reads the lines.
- The facts and promises that must not change: prices, guarantees, conditions, times, what happens next.
- The lines, or parts of lines, that must stay word for word because a rule requires them or they are already approved.
- Optional: lines the approver liked and rejected before.
- A folder for the output.

## Out
In the output folder:
- `in.md`: the inputs, in this form:
  ```
  # In
  ## Product
  <what it is; who reads it>
  ## Facts
  - <one fact or promise per line>
  ## Lines
  | Key | Screen | Words |
  ## Must stay
  | Key | Screen | Words |
  ## Liked
  - <line>
  ## Rejected
  - <line>
  ```
  A Must stay row whose key is in Lines holds words that must appear verbatim in that line's final; any other Must stay row is an approved line shown on that screen, read but never rewritten.
- `habits.md` and `cold-read.md`: the two readers' findings.
- `humanized.md`, in this form:
  ```
  # Humanized copy
  ## Lines
  | Key | Current | Final | Why |
  |---|---|---|---|
  | <key> | <words now> | <words to ship> | <habits fixed; cold-read fix; or "kept: must stay" or "unchanged"> |
  ## Questions
  - <key>: <the risk>. Pick: (a) keep "<words>" (b) "<replacement>"
  ```
  One row per Lines key, in the order given. A `|` inside words is written `\|`. `## Questions` holds `- None` when there are none.
- Returned: the path of `humanized.md`, `check-humanized.py`'s last line, and the questions.

## Think
- Would a person in this trade say this line out loud to the owner, in these words?
- Is a fact, number, condition or promise gone, softened or made bigger?
- Does this line tell the reader something, or explain how the product works or protect the writer?
- Would a non-native reader, or a cautious reader in a formal trade, take it the same way?
- Does a line contradict another on the same screen?

## Act
1. Check the inputs against `## In`. If the lines, the product, the facts or the must-stay lines are missing, write nothing; return which is missing and what it must contain. Missing liked and rejected lines are fine.
2. Write `in.md`. When screens aren't given, put lines from the same section of the caller's input on one screen. Lines that never show together (alternatives for different results, such as a pass line and a fail line) go on separate screens.
3. Start together:
   - `python3 <this SKILL.md's folder>/scripts/habits.py <output folder>/in.md`: the mechanical habits (semicolons, label colons, phrases repeated on a screen, list items opening with the same word, sentences on a screen opening the same way, "this time", the share of lines opening with "we").
   - A fresh subagent (sonnet, medium effort) given only `## Product`, `## Lines` and `## Must stay` of `in.md` and the habit list below, no other findings. It writes `habits.md`: `| Key | Habits | Note |`, habits by number, `none` for a clean line.

   The habits that make lines read machine-written:
   1. Explaining how it works ("each tied to a line on your page", "we'd rather show you nothing than guess").
   2. The same reassurance repeated word for word.
   3. Labels with colons ("Worth knowing first:", "On your page now:").
   4. Every line a claim plus a reassurance, sometimes joined by a semicolon.
   5. Formal, abstract words ("would thank you for", "Proof people can trust you").
   6. Hedges and "this time".
   7. Disclaimers that protect the writer ("Our suggestions, from what your page says today.").
   8. A system-reporting "we" in almost every line.
   9. Template sameness across a list: every item opening the same way ("Put…", "Add…"), every reason in the same shape ("A customer… knows right away").
4. Rewrite each line either finding flags:
   - Say it once, the way a person in the trade would say it out loud; talk to the reader as "you".
   - Keep every fact, number, price, guarantee, condition and promise. Moving one to a neighbouring line on the same screen is fine; dropping one is not.
   - Shorter is better; a fragment is fine.
   - Where a reassurance repeats on a screen, keep it once, where the reader has the worry.
   - Plain words a non-native reader knows; no idioms.
   - Keep must-stay words verbatim; quoted words from the reader's own page stay as they are. The rest of a line that holds must-stay words is rewritten like any line.
   - Liked lines set the voice; rejected lines show what to avoid.
   - A flagged line is rewritten, not patched: a label becomes a sentence (a colon swapped for a full stop is still a label), a formal word gets the plain one ("trade membership" → "a trade association"), a disclaimer is cut or said in fewer words, never more.
   - A fix that would add a fact the caller didn't give goes to `## Questions`, not into Final.
   - A line nothing flagged stays as it is, Why `unchanged`.
5. Write `humanized.md`, then run `python3 <this SKILL.md's folder>/scripts/check-humanized.py <output folder>`; fix lines until `FAILS: 0`.
6. A fresh subagent (sonnet, high effort) given `## Product`, `## Facts`, the screens with each line's final words and the other must-stay lines, and none of the reasons or current words. First it reads every line cold as: a busy owner on a phone; an owner burned before who expects a catch; a non-native English reader; an ad reviewer; owners in very different trades (therapist, restaurant, mechanic, online shop); someone who isn't the owner (an employee, a competitor). It hunts idioms ("stays put", "came up empty", "folks"), double meanings ("get into your site" reads as hacking), scam-sounding words, words implying the site was already copied or changed, anything too casual for a law firm or a therapist, claims about the reader's customers the page doesn't support, and contradictions between lines. Only then is it given each line's current words, and with `## Facts` it hunts promises dropped or changed and information lost (a wait time, a follow-up disclosure). It writes `cold-read.md`: `| Key | Reading | Who | Fix |` for risky lines only, then the clean keys as a list.
7. Put each fix into Final and its Why, held to step 4's rules: a fix that adds a label, an order or a stock phrase ("Start here.") is reworded. A risk in a must-stay line or an approved line, or a fix that adds a fact, goes to `## Questions` with a pick; never change one. Rerun the check until `FAILS: 0`; when a cold-read fix fails the check, find words that pass both rather than dropping either.
8. Return what `## Out` says.
