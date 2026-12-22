# The UI kit: the brand every page wears

Two files hold the brand. Every HTML page this project makes, whether a report, a dashboard, an
explainer or the app itself, loads them and takes its colours, type, spacing, shadows and
motion from them. Replace the two files, and every one of those pages wears the new brand, with
nothing to rebuild.

| File | Holds |
|---|---|
| [`lgro-ui.css`](lgro-ui.css) | The design tokens, the `--lg-*` custom properties, for the light and the dark theme, and a few components, the `.lg-*` classes |
| [`fonts.css`](fonts.css) | The typefaces, Roboto and Roboto Mono, embedded so that pages work offline |
| [`preview.html`](preview.html) | The whole kit on one page: open it to see the brand in both themes |

The kit that ships here is **LGRO UI**. It is a default, not a fixed look: a project with a
brand of its own swaps it in on the first day.

The typefaces, Roboto and Roboto Mono, belong to their project authors and come under the
[SIL Open Font License 1.1](https://openfontlicense.org): you may use, embed and share them.

## Use it in a page

```html
<link rel="stylesheet" href="../ui-kit/fonts.css">
<link rel="stylesheet" href="../ui-kit/lgro-ui.css">
```

Take every value from a token, such as `var(--lg-accent)` or `var(--lg-r-m)`, and never write
a colour of your own. For a report that travels as one file, inline both stylesheets.

The theme follows the reader's system. To let them choose, set `data-theme="light"` or
`data-theme="dark"` on the `<html>` element, as `preview.html` does.

## Change the brand

1. Write your brand's stylesheet, or adapt `lgro-ui.css`. Keep the token names and give them
   your values. Set the light values on `:root` and the dark ones twice, as the file does:
   once for readers whose system is dark, and once for those who chose dark.
2. Save it over `lgro-ui.css`, and your typefaces over `fonts.css`, embedded rather than
   linked. Keep both file names, because the pages link them by name.
3. Open `preview.html` and look at both themes.
4. Run the kit's checks:

   ```text
   py -3.12 -m unittest discover -s tests -p test_ui_kit.py
   ```

   They name any token that a page uses and your stylesheet lacks. They also name each Mermaid
   diagram that still wears the old colours: Markdown can't load a stylesheet, so a diagram names
   its colours in its `classDef` lines. Change them there.
5. Copy the two files into any repository that keeps its own copy, as a web app does. The shared
   drive's `README.md` and `Team/README.md` have a diagram each, too.

When a client mandates the brand, record the switch as a decision (an ADR).

## What the pages rely on

The tokens are the contract.

| Group | Examples | Used for |
|---|---|---|
| Colour roles | `--lg-accent`, `--lg-ink`, `--lg-muted`, `--lg-bg`, `--lg-surface`, `--lg-line` | Text, backgrounds, borders and the accent, per theme |
| States | `--lg-info`, `--lg-warn`, `--lg-danger` | Alerts, chips and chart marks |
| Palette | `--lg-crimson`, `--lg-cyan`, `--lg-teal`, `--lg-gold`, `--lg-coral` | The fixed colours of charts and diagrams |
| Type | `--lg-font`, `--lg-mono`, `--lg-fs-0` to `--lg-fs-7` | The typefaces and the type scale |
| Shape and depth | `--lg-s1` to `--lg-s7`, `--lg-r-s`, `--lg-r-m`, `--lg-shadow-1`, `--lg-shadow-2` | Spacing, corners and shadows |
| Motion | `--lg-t-fast`, `--lg-t-med`, `--lg-ease`, `--lg-spring` | Transition times and curves |

The classes, such as `.lg-btn`, `.lg-card` and `.lg-table`, are a convenience. A replacement
brand should keep them, or the parts of a page that use them lose their style.

## Keep it current

`lgro-ui.css` and `fonts.css` are unmodified copies from the LGRO UI kit. To take a newer
version, copy its two files over these and run the checks. Don't edit them here: a style that
one page needs belongs in that page.
