# American English spelling: why the rule exists, and its sources

Shared across both sandboxes (canonical: github.com/billsix/runClaudeInContainer). Read
on demand. The rule and the word list are `american-english-spelling.md`, next to this
file, which the shared `CLAUDE.md` imports into every session.

**Created:** 2026-12-26 (work record:
`tasks/archive/2026/12/26/american-english-spelling.md`)

## What was observed

In a session of 2026-12-26 the agent wrote "colour", "behaviour" and "labelled"
throughout its reports, task documents and code comments, and the maintainer, who writes
American English, asked for a standing rule (William Emerison Six <billsix@gmail.com>,
2026-12-26).

## What is published about language models and spelling

The published studies point the other way from what was observed: models default to
American spelling.

- **Fleisig and others, "Linguistic Bias in ChatGPT" (2024)**
  (https://bair.berkeley.edu/blog/2024/09/20/linguistic-bias/,
  https://arxiv.org/abs/2406.08818): GPT-3.5 Turbo and GPT-4, given prompts in ten
  varieties of English, answered prompts written with British spelling in American
  spelling almost every time.
- **Nielsen, Kirov and Roark, "Spelling convention sensitivity in neural language
  models" (Findings of EACL 2023)** (https://arxiv.org/abs/2303.03457): text scraped
  from the web is mostly American; T5 prefers to stay consistent with the spelling a
  text has used so far, less strongly for British than for American, and only for words
  it saw in training.
- **Nayeem and Rafiei, "Which English Do LLMs Prefer?" (arXiv, April 2026)**
  (https://arxiv.org/abs/2604.04204): 1,813 pairs of American and British variants,
  traced through training text, tokenizers and generation; current models treat American
  English as the norm. Only its abstract and setup were read.

None of the three tests Claude, and none was found that does.

## The likely cause here (not tested)

The second study's result, that a model stays consistent with the spelling in front of
it, fits what this repository held. On 2026-12-26 the shared `CLAUDE.md` and the
reference documents, which earlier sessions of the agent wrote and every session reads,
held about 145 British spellings in 58 files ("behaviour" 34 times, "licence" 31). A
session that reads them continues them, and what it writes is read by the next session.
This explanation was not tested (no session was run with the documents swept and the
rule absent). Both fixes were made together: the documents were swept, and the rule is
imported.

## Why the list is imported, when no other topic document is

The shared `CLAUDE.md` imports only what every session needs whatever its task. Spelling
is in every sentence the agent writes, and no trigger fires for it, so a read-on-demand
document would never be opened. The imported file is kept under 50 lines (about 350
words) for that reason, and this background is kept out of it.

## What the spelling differences come from

The patterns in the list are the standard ones: Noah Webster's reforms (-or, -er, -ize,
the single l) against the later British conventions. General accounts:

- https://en.wikipedia.org/wiki/American_and_British_English_spelling_differences
- https://www.dictionary.com/e/british-english-vs-american-english/
- https://our-languages.canada.ca/en/writing-tips-plus/spelling-international-variations
- https://languagetool.org/insights/post/re-vs-er/

Two points that are easy to get wrong: the words that end in -ise in both varieties
(advise, exercise, revise, surprise), and the l that stays doubled when the last
syllable is stressed (controlled, referred).

## What a sweep leaves alone

Learned from the sweep of this repository (2026-12-26): a rewrite by stem broke a link
(`towardsai.net`) and another project's function name until both were listed as kept.
Check every changed line that sits in a link, a path or code, and keep a data file's
field names (`licence = "…"` in a `tasks/sources/*.toml` outline).
