# UI kit: WAWTech 2026

The brand for everything this project builds with a screen on the `wawtech-2026` branch: the app's own UI, and this repository's reports, dashboards and explainers. It is the brand of **WAWTech by DOU, Warsaw, 26–27 November 2026**, mapped onto the project's token names ([ADR-008](../../architecture/decisions/ADR-008-wawtech-brand-on-the-wawtech-branch.md)). The `main` branch keeps the Prodigy Design System.

| File | What it is |
|---|---|
| [`ui-kit.md`](ui-kit.md) | **The canonical reference** for screens. Sections 1–9 hold the tokens (colour, type, shadows, radius, spacing, motion) and the CSS variable map; section 10 points to the full brand (slides, diagrams), which lives with the talk material. |
| [`prodigy-tokens.css`](prodigy-tokens.css) | The tokens as CSS custom properties, light and dark, with a minimal base. Values come from `ui-kit.md` sections 1 and 9; `tests/test_ui_kit.py` keeps them equal. The file keeps its name so every page and the web app's copy keep working. |

## The system at a glance
- **Colour:** dark is the brand's own stage: canvas Night `#0D021B`, black cards, Paper text `#FDFDFB`, primary Lavender `#A19CFE`. Light is derived: canvas Paper, Night text, primary Violet `#8236FB`. Mint `#02FEB9` is the accent in both. Magenta `#FF00AA` means "where it breaks", once per view.
- **Meaning:** violet = models and Markdown (non-deterministic), mint = code and rules (deterministic), white = people.
- **Type:** IBM Plex Sans for body and titles (Regular or Medium, never bold), Inter Tight UPPERCASE for labels, IBM Plex Mono for code. All are on Google Fonts.
- **Shape:** radius 8 to 26 px for cards, 0 for statement blocks. **No shadows**: the shadow tokens resolve to `none`.
- **Motion:** 180, 280 and 360 ms, plus an expo ease.

## Use it in a page
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter+Tight:wght@500;600&display=swap">
<link rel="stylesheet" href="prodigy-tokens.css">
```
Use the tokens (`var(--color-primary)`, `var(--radius-md)`), never raw hex values. For a self-contained report, inline the CSS. Offline, the fonts fall back to Segoe UI, Arial and Consolas.

## Keeping it current
- When the talk's brand changes, change `ui-kit.md` first; if sections 1 or 9 changed, update `prodigy-tokens.css` in the same commit (the test names any value that differs), then copy the CSS to `project-fe/src/` (its `npm test` fails until you do).
- To go back to the Prodigy Design System, take both files from `main`. Keep the token names in any brand, so existing pages keep working, and record each switch as an ADR.
