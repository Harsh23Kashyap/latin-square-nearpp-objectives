# Unslop review: study-012 site

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md passes and references/signs.md, credited in THIRD_PARTY_NOTICES.md. Reviewed on 2026-12-01 from the first QA run's screenshots: `qa/screenshots/desktop-home.png`, `tablet-text-200.png` and `phone-text-250.png` (3 opened, each tiled into one sheet). The fixes were then built and the full QA rerun once: 41 of 41 checks pass (`qa/qa-report.json`; the first report, 40 of 41, is in `qa/history/`).

## Audit verdict

Light slop. The page was written to the direction in UI-SPEC.md, so the audit found craft faults, not template signs: no gradients, glows, blobs, emoji, pills, tracked uppercase labels, hype words or exclamation marks. Polish mode: fix what the audit found, keep the palette, type and layout.

## Direction (unchanged)

- Product: a study page that reports one sealed comparison of two search targets and lets a visitor check any of its 24 seed pairs.
- Character: exact, patient, plain.
- World: a combinatorics notebook on quad-ruled paper.
- Moments: the saved certificate (square and shift barcode) and the paired-ratio dot chart.
- Signature: the two-level shift barcode.

## Signs found and what changed

| Where | Sign | Fix |
|---|---|---|
| Bench, imbalance result line | "3I = 1,240" set in Palatino reads as "31 = 1,240", and 31 is also an order | Reworded to "3 times the imbalance is 1,240 on the full square, against 1,240 at the bound" |
| Chart labels | Labels were fixed in SVG units: about 22px on desktop, heavier than the 16px body, and only a few pixels tall at 200% and 250% text | The chart now takes its width from the text size (44em, at most 60em) inside its scroll region; measured after the fix, row labels are about 26px tall on desktop and grow to about 38px at 200% and 47px at 250% |
| Chart, order 40 | Five ratios of exactly 0 were stacked 4px apart and read as one coil | Vertical offset raised to 7px with radius 6, so each pair stays a separate ring |
| Chart, endpoint row | The mean and the interval sat in one long mono string | Split into two short lines: "mean 0.207" and "95% interval -0.251 to 0.664" |
| Bench, "Result" value | A sentence ("Certificate found") was set in mono, the face kept for numbers and paths | Words use the text face; mono stays for counts, permutations and paths |
| Bench, receipt paths | Automatic hyphenation inserted hyphens inside file paths ("exten-sion") | `hyphens: manual` on those values; they still wrap anywhere |
| First screen, setting heading | The inherited 34ch heading width forced the short setting line onto two lines | Width limit removed for that heading |
| Every control | The `hidden` attribute lost to the button display rule, so the reduced-motion path still showed the play button (the one QA failure) | `[hidden] { display: none !important; }` |

## Kept on purpose

- Two equal cards side by side in the bench. Unslop warns against equal cards, but here they hold the same fields for the two arms of one pair, and the comparison needs them aligned.
- One accent hue in two shades: #8083c2 (the registry accent) for ticks, symbol-0 cells and selection, and #474b91 for links, the two primary buttons and the interval, because the light shade is under 4.5:1 as text.
- Automatic hyphenation in paragraphs (from the starter's base.css), since it keeps 250% text from overflowing.

## Not fixed, suggested

- On desktop the chart is 960px wide inside a 1,326px card, leaving empty card space on the right. Capping the card at the chart's width would remove it. Not applied after the final QA run, so that the report matches the shipped build.

## Limits of this review

- `phone-text-250.png` is 29,623px tall in the first run and 30,156px in the rerun, past Chrome's 16,384px full-page capture limit, so the lower part of that image repeats the top of the page. The bench at 250% text was checked by the QA's overflow and narrow-column checks (both pass) and by measuring the chart labels in the page, not by eye.
- No screen reader session and no usability study with people (`qa/qa-report.json`, unverified list).
- The template check: with another study's name swapped in, the square, the shift barcode and the seed-pair bench would not fit it.
