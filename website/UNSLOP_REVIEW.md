# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens looked at as images: desktop-home, tablet-text-200 and phone-text-250 from qa/screenshots/.

## Direction

- Product: a study page that keeps the paper's reported result apart from a separate reimplementation and lets a reader inspect each saved run.
- Character: exact, unhurried, a little warm.
- World: plotting paper for the convection equation, pencil greys and one Prussian ink.
- Moment: the space-time characteristic diagram on the first screen and the per-beta error chart in the explorer.
- Signature: the slope glyph whose lean is the task's beta, next to beta labels in the chart axis and the table.

## Signs found and fixed

- Components: the legend markers in the explorer rendered at full chart width, so three giant circles and squares sat under the chart and pushed the labels into a narrow column. Fixed by sizing legend markers to 12px.
- Spacing: the case facts list squeezed its values into a narrow column at 200% text. Fixed by stacking label above value.
- Layout: at 250% text on a phone the seed chips and arm selects pushed the page wider than the screen. Fixed by letting the selects shrink to the column.
- Type: at 250% text on a phone, long words in section headings ran a few pixels past the screen edge. Fixed by allowing hyphenation in headings.
- Visuals: characteristic lines were cut by a clip path, which left invisible line ends outside the page. Replaced with lines computed to end at the plot edge, wrapping across the periodic domain.

## Signs checked and absent

- Surfaces and color: no gradients, glows, blobs or glass; one neutral ramp and one accent, used for the refresh arm, the primary buttons and links.
- Type: headings at weight 400, sentence case throughout, no uppercase tracked labels, figures in Menlo with tabular numerals, no italic emphasis.
- Icons: no emoji; the only glyph is the beta slope line.
- Copy: no greeting, no exclamation marks, no hype words; the headline is the study's own question.
- Components: one measured chart, no stat cards, no badges, no pills.
- Motion: one user-started, finite time sweep that pauses on hidden tabs and is static under reduced motion; hover is a colour step, press a small scale.

## Not verified

- No spoken screen-reader session and no usability test with people.
