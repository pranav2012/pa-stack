---
name: pastack-unslop
description: Remove AI-sounding patterns from writing. Use when writing or editing PR descriptions, commit messages, review comments, docs, READMEs, Slack messages, or any text that should read like a person wrote it, or when the user says "unslop", "human-like", "1 liner", or "non formal".
---

# Unslop

Edit text to remove AI patterns. Scan for the patterns below, then rewrite. Keep the meaning and the intended tone.

Exception: terse inline code-review comments (the `pastack-pr-review` style of lowercase fragments) skip the "whole sentences" rule and the casing rules. Every other rule still applies to them.

## Short messages

For Slack messages, PR replies, and anything the user wants as a "1 liner", "human-like", or "non formal":

- One line, two at most. Say only what the reader has to do or know; they have the context.
- Casual, the way a teammate types: fragments, lowercase, and contractions are fine, no closing period. This overrides the whole-sentence and casing rules below.
- Leave out greetings, recaps, reasons nobody asked for, and code the reader already knows.
- Show one version, ready to paste. Asked for shorter, cut a fact, not just words.

BAD

> Hi! I've gone ahead and updated the endpoint to return `fileVersion` instead of the etag, which should ensure caching works correctly. Let me know if you have any questions!

GOOD

> endpoint returns fileVersion now instead of etag, can you switch the app to it

## Content

- **Superficial -ing phrases**: "highlighting...", "ensuring...", "reflecting...", "showcasing...". Delete them or replace with the actual fact.
- **Vague attributions**: "experts believe", "it is widely known". Name the source or delete.
- **Generic conclusions**: "this greatly improves the overall experience". State the specific result or a number.
- **Says how it feels, not what it does**: "the database stays close at hand" becomes "`.toSQL()` returns the exact SQL sent". If a sentence could appear unchanged in another project's docs, it says nothing about this one. Cut it.

## Words

- **AI vocabulary**: additionally, crucial, delve, enhance, fostering, garner, interplay, intricate, landscape, pivotal, robust, seamless, showcase, tapestry, testament, underscore, vibrant, comprehensive, streamline. Use plain words.
- **Fancy "is"**: "serves as", "stands as", "boasts", "features". Say "is" or "has".
- **Plain over fancy**: utilize/leverage become use, facilitate becomes help, numerous becomes many, "in the event that" becomes if.
- **Abstract metaphor nouns**: surface (as in "API surface"), substrate, vector, primitive, north star, flywheel, paradigm, scaffolding as a metaphor. Name the concrete thing.
- **Adverbs propping up weak verbs**: "significantly improves" becomes the measured delta; "runs quickly" becomes the number.
- **Synonym cycling**: pick one name for a thing and repeat it.

## Structure

- **"Not just X, but Y"**: state the point directly.
- **Forced groups of three**: use the natural number of items.
- **False ranges**: "from X to Y" where X and Y aren't on a scale. List the items.
- **Dense sentences**: if the reader has to backtrack, split it. One idea per sentence.
- **Passive voice**: "queries are validated" becomes "the compiler validates queries", unless the actor is unknown or irrelevant.
- **Over-compression**: dropped articles, arrows, symbol-speak. "parser rejects bad date → exit 2" becomes "The parser rejects a bad date and exits with code 2." (Not for terse review comments, see above.)
- **Mannered prose**: aphorisms, rhetorical fragments, personified code, figurative verbs. Say the literal thing.

## Formatting

- No em dashes. Use a period or a comma.
- Colons only before a list or an example, not as a mid-sentence connector.
- Don't bold every term. No bold-label-plus-colon lines that just restate the line.
- Sentence-case headings.
- No decorative emojis.
- Straight quotes, not curly quotes.

## Chat artifacts and filler

- Remove "I hope this helps", "Let me know if...", "Great question", "Certainly!", "You're absolutely right".
- "In order to" becomes "to". "Due to the fact that" becomes "because". Delete "It is important to note that" and "It's worth noting".
- Cut stacked hedges: "could potentially possibly" becomes "may".
- No AI or tool attribution ("Generated with", "Created by", co-author trailers).
