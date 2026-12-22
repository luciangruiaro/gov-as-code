# Demos

Four drawings that explain governance as code step by step. Click through them on your own,
or press <kbd>P</kbd> and present them to a team.

| Demo | What it shows |
|---|---|
| [The governance map](governance-map.html) | The whole workspace on one page: who does what, where everything lives and how it flows. Click a part to read about it, or follow one fictional change from a user's comment to the release |
| [The skills flow](skills-flow.html) | The way from an idea to a merge, in six stages: what each skill leaves behind, and where a person decides |
| [The evaluation loop](evaluation-loop.html) | One change to an AI feature, measured on the same ten cases. A regression stops at the gate, and a failure in real use becomes a new case |
| [Trace a run](trace-a-run.html) | Four recorded runs of one AI feature. Walk each failure back to the step that caused it, and turn it into a test |

The first two belong to [the philosophy](../../PHILOSOPHY.md), and the other two to
[the developer loop](../developer-loop.md).

## Open them

GitHub shows an HTML page as source code, so open the demos from a clone. Double-click
[`index.html`](index.html) in this folder: it leads to all four, and to a gallery with every
drawing in the docs. The pages need no server and no network.

If your browser limits pages opened from disk, serve the repository from its root:

```text
py -3.12 -m http.server 47100
```

Then open <http://localhost:47100/docs/demos/>. The files are static, so any web host can
serve them too, from the repository's root: the pages take their look from the
[UI kit](../../git/project-gov/resources/ui-kit/README.md).

## Keys

| Key | What it does |
|---|---|
| <kbd>→</kbd> <kbd>←</kbd> | The next step, and back |
| <kbd>0</kbd> to <kbd>9</kbd>, <kbd>Home</kbd>, <kbd>End</kbd> | Jump to a step |
| <kbd>P</kbd> | Present: the drawing alone, as large as the window |
| <kbd>Page Down</kbd>, <kbd>Page Up</kbd> | Next and back while you present, so a clicker works |
| <kbd>Space</kbd> | Next while you present. In the trace, it pauses the replay |
| <kbd>↑</kbd> <kbd>↓</kbd> | In the trace, move the selection to another row |
| <kbd>Esc</kbd> | Close the part you selected, or stop presenting |

Each step has its own address, so you can link to it: `evaluation-loop.html#7` opens at the
gate, and `governance-map.html#deviations` opens one part of the map.

## Change them

| To change | Edit |
|---|---|
| The parts of the map, their words and the change it follows | [`governance-map-data.js`](governance-map-data.js) |
| The recorded runs | [`trace-runs.js`](trace-runs.js) |
| A step's words in the other two | The list of steps at the end of the page |
| The steps, the keys, the present mode and the look | [`demo.js`](demo.js) and [`demo.css`](demo.css), which the four pages share |
| The header and its links | Each of the five HTML pages |
| The colours and the type | The UI kit: a new brand there rebrands the demos |

The colours have one meaning everywhere. Crimson is English, and the models that read it.
Teal is code, and the rules it keeps. Charcoal is people, and coral marks where something
breaks.

The still drawings are in [`docs/images/`](../images/): one SVG file each, for light and dark
screens. A drawing rests on the page, and `#play` at the end of its address sets it moving. The
four that show these demos at rest never move.
