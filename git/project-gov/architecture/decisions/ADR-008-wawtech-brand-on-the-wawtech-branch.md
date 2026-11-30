# ADR-008 — The wawtech-2026 branch wears the WAWTech 2026 brand, through the same token names

> **Status:** DRAFT · **Date:** 2026-11-27 · **Decided by:** solution architect · **Supersedes:** — · **Superseded-by:** —
> **Requirements:** NFR-003, NFR-005 · **Backlog:** adr-008 · **Governs:** project-gov (resources/ui-kit, HTML pages), project-fe
> Deviations from this ADR are tracked in the [deviation register](../deviations/README.md), never here.

## 1. Context
This branch is shown at WAWTech by DOU (Warsaw, 27 November 2026), so its screens should carry the event's brand: Night canvas, mint and violet, IBM Plex. The kit's own rule says a mandated brand replaces both kit files, keeps the token names, and is recorded as an ADR ([`resources/ui-kit/README.md`](../../resources/ui-kit/README.md)).

NFR-005 asks for "the project's UI kit (the Prodigy Design System), in light and dark themes". The brand name in it is a parenthesis; whether the PRD should name the kit per branch is open (q3). NFR-003 (WCAG 2.2 AA) still applies to every screen.

The WAWTech template is dark only, and its slide rules (24 px floor, 720 × 405 pt layouts) are not screen rules.

## 2. Options
| Option | For | Against |
|---|---|---|
| **WAWTech values under the existing token names, file name kept** | Every page, the skills guide and the web app re-theme with no code change; ADR-007's checks keep working | `prodigy-tokens.css` now holds another brand's values; the name no longer says what is inside |
| Rename the tokens file and its consumers | The name matches the brand | Touches ADR-007's laws and checks, the web app's import and every page, for a branch that lives a few days |
| Theme only the web app | Smallest change | The repository's own pages would show a different brand from the app beside them |

## 3. Decision: the laws
1. **One kit, the same names.** On this branch `resources/ui-kit/ui-kit.md` is the WAWTech kit for screens, and `prodigy-tokens.css` carries its values under the existing token names (`--color-*`, `--font-*`, `--radius-*`, `--shadow-*`, `--phase-*`). The file name stays. Pages never hold raw colours (ADR-007 law 2).
2. **Dark is the brand; light is derived.** The dark theme is the template's (Night, black cards, Paper text). The light theme is derived from it (Paper canvas, Night text, violet primary), so NFR-005's two themes both exist. Mint is the accent in both, and no text sits on mint except Night.
3. **The brand's limits are the kit's.** No shadows (the shadow tokens resolve to `none`), no negative tracking, titles never bold, magenta only where something breaks.
4. **Contrast is computed, not eyeballed.** Every text pairing in the kit meets WCAG 2.2 AA in both themes (NFR-003); the ratios are written beside the values in `ui-kit.md`.

## 4. Acceptance criteria (timeless)
1. `tests/test_ui_kit.py` passes: the CSS equals `ui-kit.md` sections 1.2 and 9.
2. The web app's `npm test` passes: its copy of the tokens equals the governance repository's, and its source holds no raw colour.
3. An automated accessibility check (axe) of the web app reports no WCAG 2.2 AA violations in either theme.
4. `main` keeps the Prodigy Design System; merging this branch into `main` needs its own decision.

## 5. Consequences
- Easier: the demo looks like the event, with one kit change that every screen follows.
- Harder: the file name and the PRD's parenthesis (q3) no longer name the brand inside; readers find it in the kit's README.
- Accepted: the light theme is ours, not the template's; the categorical palette is derived and has three violets, so series are labelled.

## 6. References
- PRD v0.2: NFR-003, NFR-005.
- [ADR-007](ADR-007-sample-hello-world-react-web.md) (the web app takes its style only from the kit); its mentions of Prodigy, Manrope and Sora describe `main`.
- [`resources/ui-kit/ui-kit.md`](../../resources/ui-kit/ui-kit.md), section 12 (provenance).
