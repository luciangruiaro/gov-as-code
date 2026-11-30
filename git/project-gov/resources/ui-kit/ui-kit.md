# WAWTech 2026 — UI Kit (web)

> Canonical design-token reference for this project's screens on the `wawtech-2026` branch: the web app, and this repository's reports, dashboards and explainers.
> The brand is **WAWTech by DOU · Warsaw · 26–27 November 2026**, extracted from the event's official slide template (vector fills, text runs, pixel samples of gradients).
> It keeps the project's token names (`--color-*`, `--font-*`, `--radius-*`, `--shadow-*`), so every page that reads them re-themes without a change ([ADR-008](../../architecture/decisions/ADR-008-wawtech-brand-on-the-wawtech-branch.md)).
> Values marked *derived* are not in the template; they were added for legibility on screens.

---

## 0. The system in eight lines

1. **Night `#0D021B` is the canvas.** Near-black violet, never pure black. Pure black `#000000` is for *cards* that sit on it.
2. **Mint `#02FEB9` is the lead accent**: the bar on top of the card that matters, highlights, focus, active numbers.
3. **Violet carries the brand's mass**: `#8236FB` on light screens, Lavender `#A19CFE` on Night (for contrast). Links, buttons, headline numbers.
4. **Magenta `#FF00AA` is the one loud thing, and it means "where it breaks"**: a failure, a regression, a risky step. One cluster per view.
5. **Type is IBM Plex Sans.** Titles are Regular or Medium, never bold, never negatively tracked. Small labels are **Inter Tight, UPPERCASE**. Code is IBM Plex Mono.
6. **No shadows, no glows, no blurs.** Depth comes from colour blocks: a black card on Night, a mint bar, one gradient card per view.
7. **Two shape families**: soft cards (big radii) for content, and **sharp blocks** (radius 0) for statements. Never both in one element.
8. **Never white text on mint.** Night text on mint (15.2:1).

---

## 1. Color Palette

### 1.1 Light Theme

Derived from the brand for daytime screens: Paper canvas, Night text, violet as the primary, mint as the accent.

| Token | Hex | CSS Variable | Usage |
|-------|-----|--------------|-------|
| `primary` | `#8236FB` | `--color-primary` | Links, buttons (white text, 5.4:1), headline numbers |
| `primaryStrong` | `#461F95` | `--color-primary-strong` | Hover and pressed states |
| `accent` | `#02FEB9` | `--color-accent` | The bar on the card that matters, highlights, focus rings. Fill only: Night text on it, never as text |
| `accentSoft` | `#80FEDA` | `--color-accent-soft` | Subtle accent backgrounds (*derived*) |
| `bgCanvas` | `#FDFDFB` | `--color-bg-canvas` | Page background (Paper) |
| `bgSurface` | `#FFFFFF` | `--color-bg-surface` | Cards, panels, modals |
| `bgSurfaceSoft` | `#F6F2FE` | `--color-bg-surface-soft` | Soft card backgrounds, alternating rows (*derived*) |
| `bgTint` | `#EEE6FE` | `--color-bg-tint` | Tinted sections, hover fills (*derived*) |
| `textPrimary` | `#0D021B` | `--color-text-primary` | Headings, body text (Night, 19.8:1) |
| `textSecondary` | `#4F4366` | `--color-text-secondary` | Supporting text, labels (8.9:1, *derived*) |
| `textTertiary` | `#6E6582` | `--color-text-tertiary` | Muted text, placeholders (5.4:1, *derived*) |
| `borderSubtle` | `#E3DAF5` | `--color-border-subtle` | Card borders, dividers (*derived*) |
| `borderStrong` | `#C6B8EA` | `--color-border-strong` | Emphasised borders, active inputs (*derived*) |

### 1.2 Dark Theme

The brand's own stage: Night canvas, black cards, Paper text.

| Token | Hex | CSS Variable | Usage |
|-------|-----|--------------|-------|
| `primary` | `#A19CFE` | `--color-primary` | Links, buttons (Night or black text, 8.7:1), headline numbers (Lavender) |
| `primaryStrong` | `#D6C2FF` | `--color-primary-strong` | Hover states, brand-coloured text (12.5:1) |
| `accent` | `#02FEB9` | `--color-accent` | The bar on the card that matters, highlights, focus rings (Mint, 15.2:1) |
| `accentSoft` | `#06281F` | `--color-accent-soft` | Subtle accent backgrounds (mint tint) |
| `bgCanvas` | `#0D021B` | `--color-bg-canvas` | Page background (Night) |
| `bgSurface` | `#000000` | `--color-bg-surface` | Cards, panels, modals (Black) |
| `bgSurfaceSoft` | `#1A0B36` | `--color-bg-surface-soft` | Soft card backgrounds (violet tint) |
| `bgTint` | `#271444` | `--color-bg-tint` | Tinted sections, hover fills (the ring colour on Night) |
| `textPrimary` | `#FDFDFB` | `--color-text-primary` | Headings, body text (Paper, 19.8:1) |
| `textSecondary` | `#D8D8D8` | `--color-text-secondary` | Supporting text, labels (14.1:1) |
| `textTertiary` | `#A5A5A5` | `--color-text-tertiary` | Muted text, captions (8.2:1) |
| `borderSubtle` | `#3A2466` | `--color-border-subtle` | Card borders, dividers (hairline) |
| `borderStrong` | `#4943B9` | `--color-border-strong` | Emphasised borders, active inputs (Indigo line) |

### 1.3 The brand palette (from the template)

The raw colours the themes above are built from. Use them through the theme tokens; reach for these only in diagrams.

| Name | Hex | Role |
|---|---|---|
| Night | `#0D021B` | canvas; dark text on mint |
| Black | `#000000` | cards and panels on Night |
| Paper | `#FDFDFB` | titles, body text, light lines |
| Mint | `#02FEB9` | lead accent, numbers, thin arrows |
| Magenta | `#FF00AA` | the one highlight: where it breaks |
| Violet | `#8236FB` | gradient end, bars, icons |
| Indigo | `#655CFE` | pills, accent bars, map pins |
| Indigo line | `#4943B9` | 1 pt pill border |
| Lavender | `#A19CFE` | small labels, icon tiles |
| Orchid | `#C285FF` | tint, photo placeholder |
| Deep violet | `#3F078D` | table rules, text on mint |

Gradients, one gradient card per view: violet `linear-gradient(25deg, #120B3E 0%, #461F95 55%, #8236FB 100%)` · mint `linear-gradient(180deg, #41FBC8, #0BBC8C)` · magenta `linear-gradient(180deg, #FC40BD, #BC0A81)`.

### 1.4 The colour code (meaning, not decoration)

| Colour | Means | Examples |
|---|---|---|
| **Violet** | model and English: **non-deterministic** | a model, a prompt, a `SKILL.md`, an agent, a judge |
| **Mint** | code and rules: **deterministic** | a check, a gate, a schema, a test, a CI rule |
| **Paper (white)** | **people** | user, developer, reviewer |
| **Black card, lavender line** | neutral plumbing | app, data, storage |
| **Magenta** | **where it breaks** | a failed case, a regression, a risky step |

Rule of thumb: *if you ran it twice, would you get the same result?* Yes → mint. No → violet.

### 1.5 Contrast (WCAG 2, computed)

| Pair | Ratio | Verdict |
|---|---|---|
| Paper on Night / Black | 19.8 / 20.6 | any text |
| Mint on Night | 15.2 | any text |
| Night on Mint | 15.2 | **the** text colour on mint |
| Lavender on Night / Black | 8.4 / 8.7 | any text |
| Violet on Paper | 5.3 | any text |
| White on Violet | 5.4 | button labels |
| Magenta on Night | 5.6 | text ≥ 24 px, lines |
| Paper on Mint | 1.3 | **never** |

---

## 2. Typography

### 2.1 Font Families

| Role | Family | Weights | Source |
|------|--------|---------|--------|
| Body | **IBM Plex Sans** | 400, 500, 600, 700 | Google Fonts |
| Display | **IBM Plex Sans** | 400, 500 (titles are Regular or Medium, never bold) | Google Fonts |
| Label | **Inter Tight** | 500, 600, UPPERCASE, tracked 0.08em | Google Fonts |
| Mono | **IBM Plex Mono** | 400, 500, 600 | Google Fonts |

```
https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter+Tight:wght@500;600&display=swap
```

### 2.2 Type Scale

| Token | Size | Typical Use |
|-------|------|-------------|
| `xs` | 12px / 0.75rem | Labels, captions, footnotes |
| `sm` | 14px / 0.875rem | Secondary text, table cells |
| `md` | 16px / 1rem | Body copy (base) |
| `lg` | 18px / 1.125rem | Lead paragraphs, sub-headings |
| `xl` | 20px / 1.25rem | Section headings |

### 2.3 Line Height & Letter Spacing

| Context | Line Height | Letter Spacing |
|---------|-------------|----------------|
| Headings / tight | `1.2` | `0` (the brand never tracks negatively) |
| Body / copy | `1.6` | `0` |
| Labels (Inter Tight, UPPERCASE) | — | `0.08em` |

Titles are sentence case. No gradient text, no italics.

---

## 3. Shadows

**None.** Shadows are invisible on Night and the brand never uses them; elevation comes from a black card on Night, a hairline border or a mint bar on top. The shadow tokens exist so that pages written for the project's token names keep working; they resolve to `none`.

---

## 4. Border Radius

| Token | Value | Usage |
|-------|-------|-------|
| `sm` | 8px | Badges, small tags |
| `md` | 12px | Buttons, inputs, small cards |
| `lg` | 16px | Cards, dropdowns |
| `xl` | 20px | Large cards, modals |
| `2xl` | 26px | Hero cards, feature panels (the template's card radius) |
| `pill` | 999px | Chips and outline pills |
| `block` | 0 | Statement blocks (the cover lockup): sharp, edges touching |

---

## 5. Spacing

### 5.1 Base Scale (4px increments)

4, 8, 12, 16, 20, 24, 32, 40, 48, 64 px.

### 5.2 Layout Dimensions

| Element | Value | CSS Variable |
|---------|-------|--------------|
| Sidebar (expanded) | 260px | `--layout-sidebar` |
| Sidebar (collapsed) | 68px | `--layout-sidebar-collapsed` |
| Topbar height | 56px | `--layout-topbar` |
| Footer height | 36px | `--layout-footer` |

---

## 6. Component Patterns

### 6.1 Buttons
- **Primary:** fill `--color-primary`, text `--color-bg-surface` (white on violet in light, black on lavender in dark), radius `md`, weight 600. Hover: `--color-primary-strong`.
- **Outline pill:** no fill, 1.5–2 px border in `--color-text-primary`, radius `pill`, Inter Tight UPPERCASE label.
- **Focus:** 3 px outline in `--color-primary`, offset 2 px.

### 6.2 Cards
- Fill `--color-bg-surface`, 1 px `--color-border-subtle`, radius `2xl`, no shadow.
- **The card that matters** gets a mint bar on top (`border-top: 4px solid var(--color-accent)`). One per view.
- One gradient card per view, at most (violet gradient, Paper text).

### 6.3 Labels and tags
- Eyebrow: Inter Tight 600, `xs`, UPPERCASE, tracked `0.08em`, `--color-text-secondary`.
- Tag with a bar: a 6 px Indigo bar to the left of an UPPERCASE label.

### 6.4 Code
- `--font-mono` on `--color-bg-surface`, sharp corners, a bar on top: mint for code, violet for Markdown.

---

## 7. Animations

### 7.1 Duration Tokens

| Token | Value | Use |
|-------|-------|-----|
| `--transition-fast` | 180ms ease | Hover, colour changes |
| `--transition-base` | 280ms | Panels, toggles |
| `--transition-slow` | 360ms | Page-level changes |

### 7.2 Named Easings
`--ease-expo`: `cubic-bezier(0.16, 1, 0.3, 1)`, for things that glide into place. Decorative loops (flow dashes, pulses) run at 1.2, 2.4 or 4.8 s and stop under `prefers-reduced-motion`.

---

## 8. Categorical Palette

Six series colours, constant across themes, taken from the brand's palette and ring gradient and tuned to read on both canvases (≥ 3:1 on Paper and on Night). They keep the project's `--phase-*` names, so the workflow maps and charts that read them re-colour on their own.

| CSS Variable | Hex | Brand source | On Paper / Night |
|--------------|-----|--------------|------------------|
| `--phase-planning` | `#655CFE` | Indigo | 4.6 / 4.3 |
| `--phase-routing` | `#0093FC` | ring gradient blue | 3.1 / 6.3 |
| `--phase-execution` | `#00A87C` | mint, deepened (*derived*) | 3.0 / 6.6 |
| `--phase-evaluation` | `#B05CFF` | orchid, deepened (*derived*) | 3.5 / 5.6 |
| `--phase-replan` | `#FF00AA` | Magenta: a step failed | 3.5 / 5.6 |
| `--phase-synthesis` | `#8236FB` | Violet | 5.3 / 3.7 |

Three of the six are violets: label every series, and never rely on colour alone.

---

## 9. CSS Variable Reference

Complete map of all custom properties with their default (light-theme) values. The dark theme overrides the thirteen colours in section 1.2.

### Colors

```css
:root {
  --color-primary:            #8236FB;
  --color-primary-strong:     #461F95;
  --color-accent:             #02FEB9;
  --color-accent-soft:        #80FEDA;
  --color-bg-canvas:          #FDFDFB;
  --color-bg-surface:         #FFFFFF;
  --color-bg-surface-soft:    #F6F2FE;
  --color-bg-tint:            #EEE6FE;
  --color-text-primary:       #0D021B;
  --color-text-secondary:     #4F4366;
  --color-text-tertiary:      #6E6582;
  --color-border-subtle:      #E3DAF5;
  --color-border-strong:      #C6B8EA;

  /* Categorical palette — see §8. */
  --phase-planning:     #655CFE;
  --phase-routing:      #0093FC;
  --phase-execution:    #00A87C;
  --phase-evaluation:   #B05CFF;
  --phase-replan:       #FF00AA;
  --phase-synthesis:    #8236FB;
  --phase-conversation: var(--phase-execution);
  --phase-idle:         var(--color-text-tertiary);
}
```

### Typography

```css
:root {
  --font-body:    'IBM Plex Sans', 'Segoe UI', Arial, sans-serif;
  --font-display: 'IBM Plex Sans', 'Segoe UI', Arial, sans-serif;
  --font-label:   'Inter Tight', 'IBM Plex Sans', Arial, sans-serif;
  --font-mono:    'IBM Plex Mono', Consolas, monospace;

  --font-size-xs: 0.75rem;   /* 12px */
  --font-size-sm: 0.875rem;  /* 14px */
  --font-size-md: 1rem;      /* 16px */
  --font-size-lg: 1.125rem;  /* 18px */
  --font-size-xl: 1.25rem;   /* 20px */

  --line-height-tight: 1.2;
  --line-height-copy:  1.6;

  --letter-spacing-tight:  0;
  --letter-spacing-normal: 0;
  --letter-spacing-label:  0.08em;
}
```

### Shadows

```css
:root {
  --shadow-brand-sm: none;
  --shadow-brand-md: none;
  --shadow-brand-lg: none;
}
```

### Radius

```css
:root {
  --radius-sm:  8px;
  --radius-md:  12px;
  --radius-lg:  16px;
  --radius-xl:  20px;
  --radius-2xl: 26px;
  --radius-pill: 999px;
  --radius-block: 0;
}
```

### Layout

```css
:root {
  --layout-sidebar:           260px;
  --layout-sidebar-collapsed:  68px;
  --layout-topbar:             56px;
  --layout-footer:             36px;
}
```

### Transitions

```css
:root {
  --transition-fast: 180ms ease;
  --transition-base: 280ms cubic-bezier(0.2, 0.8, 0.2, 1);
  --transition-slow: 360ms cubic-bezier(0.2, 0.8, 0.2, 1);
  --ease-expo:       cubic-bezier(0.16, 1, 0.3, 1);
}
```

---

## 10. Slides and diagrams

The full brand, with slide layouts, the ring key art and the SVG diagram vocabulary, lives with the talk material, outside this repository (the `WAWTech-2026-UI-KIT.md` of the talk folder). This file carries only what screens need. When the two disagree on a colour, the talk's kit wins and this file follows it in one commit.

## 11. Do / Don't

| Do | Don't |
|---|---|
| Night canvas, black cards, one mint bar or one gradient card per view | Shadows, glows, blurs |
| Violet for models and Markdown, mint for code and rules | Violet or mint as decoration |
| One magenta cluster, where it breaks | Magenta as "series 2" |
| Night text on mint | White text on mint |
| Regular or Medium titles, sentence case | Bold titles, negative tracking, gradient text |
| Sharp blocks for statements only | Rounded and sharp corners in one element |

## 12. Provenance

| Value group | Source |
|---|---|
| Dark theme, brand palette, fonts, gradients | the WAWTech 2026 official slide template (vector fills, text runs, pixel samples) |
| Light theme, tints, categorical palette | *derived* for screens; contrast computed with the WCAG 2 formula |
| Spacing, layout, motion, type scale | kept from the project's previous kit, so layouts do not move |
