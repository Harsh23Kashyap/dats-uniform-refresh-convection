# UI spec: DATS convection case explorer

## Audience and job

A reader who knows PINNs or meta-learning and has a few minutes. Their job: learn what DATS set out to do, see what the paper reported for the convection cell with 100 residual points per task, then see what this independent study ran, check one real case, and take away an exported record they can verify.

## Direction

- Product: a study page that separates the paper's result from a separate reimplementation and lets a reader inspect each saved run.
- Character: exact, unhurried, a little warm.
- World: plotting paper for the convection equation. Space on one axis, time on the other, straight characteristic lines whose slope is the wave speed beta. Pencil greys, one ink.
- Moment: the space-time diagram on the first screen, with one characteristic line per training beta, and the per-beta error chart in the explorer.
- Signature: a short characteristic-line glyph whose slope encodes the task's beta, drawn beside every beta label and nowhere else.

## Type pairing

Baskerville at weight 400 for headings (system serif fallback Georgia), Seravek for text (fallback Avenir Next, then system sans), Menlo for figures and file names with tabular numerals. Sizes: 0.875, 1, 1.25, 1.75, 2.5 rem. Weights 400 and 500 only.

## Palette with contrast

One neutral ramp tinted slightly warm (paper #f6f5f0, raised #ffffff, ink text #1b1d22) and one accent, Prussian ink #0c2b59, used for the uniform-refresh arm in the chart, the primary button and links. Dark scheme: #16181d page, #1f2228 raised, accent lifted to #a9c2ea. Every text and line pair is in palette.json and checked by prt contrast (all pairs pass: text at least 4.5, lines at least 3).

## Spacing

4px grid. Page edge 24 (phone 16), section gap 64, group gap 24, inside groups 8 to 12. Cards pad 20. Radius 6 on controls, 10 on panels.

## Layout archetype

Split first screen: question and the paper's reported result on the left, the space-time diagram on the right; stacks on narrow screens with text first. Below it, sections in reading order, each heading naming its own setting: the paper's setting, our setting (separate reimplementation), the case explorer, checks on our numbers, then disclosures for methods, limits, evidence, sources and licenses.

## Signature visualisation

Space-time diagram (x from 0 to 2 pi, t from 0 to 1) with the 5 training betas as characteristic lines; the playback control sweeps a time cursor up the diagram once, finite and pausable. In the explorer, a dot chart of relative L2 per beta for the three arms on one seed, with fixed uniform and DATS in neutral greys and uniform refresh in the accent.

## Control states

Seed and arm pair are native radio groups and selects. Default, hover (surface step), focus (3px outline in text colour, offset 2), checked (accent fill), disabled not used. Buttons are at least 44px tall.

## Motion

Only the diagram's time cursor moves, only after a click, for a fixed number of steps; it pauses when the tab is hidden and is replaced by a static end state under reduced motion. No entrance animation.

## Copy tone

Plain sentences with denominators. The first screen leads with the question and the paper's reported result. Our differing result sits in the study section and is framed as a difference in setup. No hype, no exclamation marks, sentence case.

## References used

1. Unslop signs and passes (Damir Sokolovsky, CC BY 4.0): one accent, sentence case, no glows, one main chart; set the quiet chrome and the single accent.
2. The paper's own Figure 3 layout (per-beta error by sampler): informed plotting error against beta rather than a bar per arm.
3. Textbook characteristic diagrams for linear advection: informed the space-time diagram and the slope glyph.
4. The site starter's base.css stacking rules: informed the pair lists and card rows that hold at 200% and 250% text.
