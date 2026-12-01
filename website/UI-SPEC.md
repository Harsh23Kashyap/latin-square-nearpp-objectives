# UI-SPEC: study-012

Written before any page code. The research object is a circulant Latin square built from one permutation sigma, and the property the paper's search looks for is a shift profile f_sigma(d) that sits on two levels, a and a + 2, for every shift d. The page is drawn from that object.

## Audience and job

- Bart Selman and his co-authors, and anyone reading the paper: in one screen, see what this study asked, the inconclusive answer with its denominator (24 seed pairs), and the control result beside it.
- A reviewer who wants to check one case: pick a held-out seed pair, read both arms (near-PP control and imbalance), see the certificate's shift profile, compare the sigma inverse build with the sigma build, and export a record that `tools/check_export.py` accepts.

## Direction (five lines)

- Product: a study page that reports one sealed comparison of two search targets and lets a visitor check any of its 24 seed pairs.
- Character: exact, patient, plain.
- World: a combinatorics notebook on quad-ruled paper, permutations written in a fixed-width hand.
- Moments: the saved certificate on the first screen (its square and its shift barcode) and the paired-ratio dot chart.
- Signature: the two-level shift barcode, one tick per shift, short at level a and tall in the accent at level a + 2.

## Type pairing

- Palatino for headings and text (`"Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", Georgia, serif`). It is the face of many typeset mathematics papers, which is the register of this paper. System fonts only, so no font download and no swap shift.
- `ui-monospace` (SF Mono, Menlo, Consolas) for permutations, shift indices and move counts, with tabular figures.
- Weights 400 and 500, 600 only for the h1. Sentence case everywhere, no tracked uppercase labels, no italic for emphasis.
- Scale (rem): 0.875, 1, 1.125, 1.375, 1.75, 2.25. Body line height 1.6, headings 1.2. Reading measure capped at 68ch.

## Palette with contrast

One cool neutral ramp tinted toward the blue of quad-ruled paper, one accent. Every pair is declared in `palette.json` and checked by `python3 -m prt contrast` (all pass).

| Role | Light | Dark | Contrast (light, dark) |
|---|---|---|---|
| Paper | #f7f8fa | #14161d | |
| Surface | #ffffff | #1b1e27 | |
| Ink (primary text) | #1c1f2b | #e7e8ef | 15.44, 14.79 on paper |
| Secondary text | #454a5c | #bcbfcd | 8.28, 9.87 on paper |
| Muted text | #5b6072 | #a3a7b7 | 5.88, 7.54 on paper |
| Accent ink (links, primary button) | #474b91 | #b6b9f0 | 7.37, 9.63 on paper |
| Accent (registry, ticks and selection) | #8083c2 | #9497d8 | 3.53, 6.09 on surface (ui) |
| Off-level mark (a shift not at a or a + 2) | #a1402f | #e08a78 | 6.38, 6.4 on surface (ui) |

The registry accent #8083c2 passed `prt registry-claim` against all 18 entries (CIEDE2000 at least 15). It is used only where it means "level a + 2" or "selected". Grid lines are the accent at low opacity, hairlines are ink at 10%.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Card padding 24, page edge 24 (16 on phones), 48 between sections, 8 under a heading. Controls at least 44px tall. `base.css` keeps `.stack-grid`, `.pair-list` and `.scroll-region` so the page holds at 200% and 250% text.

## Layout archetype

Certificate sheet. The first screen is an asymmetric split: on the left the question as the h1, the held-out finding (C1) and the control result (C4) under a heading that names the held-out setting, and one action ("Inspect a seed pair"); on the right one saved certificate (order 31, seed 10, near-PP arm) drawn as its 31 by 31 square on quad-ruled ground with its shift barcode under it. Below: the paper half (what it set out to do, its method in plain terms, the reproduction), our half (the held-out comparison and its one chart), the application (the seed-pair bench), then disclosures for checks, sigma against sigma inverse, methods and limits, evidence, sources and licenses. On phones everything stacks in reading order and the square comes after the action.

## Signature visualisation

The shift barcode: for the selected sigma, one tick for each shift d from 1 to n - 1. Height and colour say the level: a short muted tick at a, a tall accent tick at a + 2, a short off-level mark in the warm red when the sigma is not a certificate. The paper's Definition 4 is exactly this two-level condition, and Proposition 5 turns it into the minimum imbalance, so the barcode shows why a certificate is a certificate. The measured chart is a paired dot chart of the 24 log10 move ratios by order, with the per-order means, the 95% interval of the endpoint, and reference lines at 0 and at log10 2.

## Control states

- Buttons and selects: rest (surface with hairline), hover (surface step, inside `@media (hover: hover)`), focus (3px ring in accent ink), pressed (accent ink fill for the chosen segment, `aria-pressed`), disabled (muted text, no fill).
- Data: loading line with `aria-busy="true"`, explained error with Retry, missing or corrupt data handled by the same error box. Storage denied or corrupt: preferences fall back to defaults.
- Case bench: an arm that reached the cap says so in words and draws its barcode with off-level marks; an arm with a certificate shows the check result.

## Motion

One user-started playback, "Step through the 24 pairs": finite (24 steps, then stops), pausable, pauses when the tab is hidden, and under reduced motion the play button is hidden and the bench stays on the chosen pair. No entrance animation, no looping, colour transitions only (120 ms ease-out).

## Copy tone

Plain and specific, the package's own nouns (near-PP, imbalance, shift, certificate, seed pair). Every number in the prose comes from a claim's display values; claim sentences are inserted from `claims.json` at build time so they match it exactly. Numbers inside the case bench are fields of `data.json`, which `build/project_data.py` writes from the 48 validated receipts and `build/check_projection.py` compares back. No exclamation marks, no trailing periods on labels, no hype.

## References used and the decision each informed

1. The paper (arXiv 2603.08322v2), Definition 4, Proposition 5 and Table 1: the signature is the two-level shift barcode, and the saved example is a real certificate drawn as its circulant square.
2. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md: quiet chrome with one accent used for meaning only, sentence case, one main chart with neutral steps and the accent on what matters, no glows or gradients; the review is in UNSLOP_REVIEW.md.
3. The /ui skill's design-lead method and colour rule: write the token plan first, avoid the five default looks (cream paper with terracotta, near-black with acid accent, broadsheet rules, the SaaS card kit, template chrome), so the ground is cool quad-ruled paper and the accent is a muted grid-line blue.
4. The toolkit site starter: skip link, Retry, storage-safe preferences, finite playback, provenance exports, and the 200% and 250% text layout defaults.
5. This package's results/extension/analysis.json: 24 paired ratios with censoring are a paired comparison, so the chart is a dot plot by order with the interval, not bars.
