/* Draws the governance map, tells you about the part you select, and follows one change through it.
   What it shows is in governance-map-data.js. */
'use strict';
const { $, E, H } = Demo;
const svg = $('map');
const STAGES = Object.keys(PARTS).filter((id) => PARTS[id].type === 'stage');
const PEOPLE = Object.keys(PARTS).filter((id) => PARTS[id].type === 'person');
const COLUMN = 1152 / STAGES.length;                          // one stage wide: each person stands under the stage they lead

/* ---------- who works with what, both ways: the lines, and the lists in the data ---------- */
const near = Object.fromEntries(Object.keys(PARTS).map((id) => [id, new Set()]));
const join = (a, b) => { near[a].add(b); near[b].add(a); };
for (const [from, to] of LINES) if (PARTS[from].type !== 'stage') join(from, to);
for (const [id, part] of Object.entries(PARTS)) {
  for (const other of part.with ?? []) if (part.type === 'stage') near[id].add(other); else join(id, other);
}
const inside = (id) => Object.keys(PARTS).filter((other) => PARTS[other].on === id);

/* ---------- drawing ---------- */
const ICONS = {
  page: 'M6 3h8l4 4v14H6z M14 3v4h4 M9 12h6 M9 16h6',
  voice: 'M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3z M6 11a6 6 0 0 0 12 0 M12 17v4 M9 21h6',
  board: 'M4.5 4h15A1.5 1.5 0 0 1 21 5.5v13a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5v-13A1.5 1.5 0 0 1 4.5 4z M9 4v16 M15 4v16',
  talk: 'M4.5 4.5h15A1.5 1.5 0 0 1 21 6v9a1.5 1.5 0 0 1-1.5 1.5H10l-4.5 3.5v-3.5h-1A1.5 1.5 0 0 1 3 15V6a1.5 1.5 0 0 1 1.5-1.5z M7.5 9h9 M7.5 12h5.5',
  branch: 'M7 3.5v17 M7 9c0 4.5 10 3 10 8 M9 5.5a2 2 0 1 1-4 0 2 2 0 0 1 4 0z M19 19a2 2 0 1 1-4 0 2 2 0 0 1 4 0z',
  chat: 'M3 4.5h11A1.5 1.5 0 0 1 15.5 6v6a1.5 1.5 0 0 1-1.5 1.5H8L4.5 16.5v-3H3A1.5 1.5 0 0 1 1.5 12V6A1.5 1.5 0 0 1 3 4.5z M18.5 9H21a1.5 1.5 0 0 1 1.5 1.5v6A1.5 1.5 0 0 1 21 18h-1.5v3L16 18h-5a1.5 1.5 0 0 1-1.5-1.5v-.5',
  bars: 'M3.5 20h17 M7 16.5v-5 M12 16.5V6.5 M17 16.5v-8',
  cloud: 'M7 18.5h10.5a3.8 3.8 0 0 0 .5-7.6A5.8 5.8 0 0 0 6.9 9.6 4.5 4.5 0 0 0 7 18.5z',
  screen: 'M4 4.5h16A1.5 1.5 0 0 1 21.5 6v9.5A1.5 1.5 0 0 1 20 17H4a1.5 1.5 0 0 1-1.5-1.5V6A1.5 1.5 0 0 1 4 4.5z M8.5 20.5h7 M12 17v3.5',
  spark: 'M12 2.8l1.9 5.5 5.5 1.9-5.5 1.9L12 17.6l-1.9-5.5-5.5-1.9 5.5-1.9z M18.5 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z',
};
const icon = (parent, name, x, y, cls = 's-ink') =>
  E(parent, 'path', cls, { d: ICONS[name], transform: `translate(${x} ${y})`, fill: 'none', 'stroke-width': 1.8, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
const text = (parent, x, y, words, { size = 17, weight = 400, cls = 'f-ink', anchor = 'start' } = {}) =>
  E(parent, 'text', cls, { x, y, 'font-size': size, 'font-weight': weight, 'text-anchor': anchor }, words);
const box = (parent, cls, [x, y, width, height], rx, extra = {}) => E(parent, 'rect', cls, { x, y, width, height, rx, 'stroke-width': 2, ...extra });
function person(parent, x, y, r) {
  E(parent, 'circle', 'f-ink', { cx: x, cy: y, r });
  const g = E(parent, 'g', 'f-on-ink', { transform: `translate(${x} ${y}) scale(${r / 24})` });
  E(g, 'circle', '', { cy: -6.5, r: 7 });
  E(g, 'path', '', { d: 'M-12.5 13.5 C-12.5 1.5 12.5 1.5 12.5 13.5 Z' });
}

const drawn = {}, corner = {}, lines = [];                    // each part's group, where its number goes, and the lines
function part(parent, id, [x, y, width, height], rx) {
  const g = E(parent, 'g', 'part', { 'data-id': id, role: 'button', tabindex: 0, 'aria-label': PARTS[id].title });
  E(g, 'rect', 'ring s-ink', { x: x - 6, y: y - 6, width: width + 12, height: height + 12, rx: rx + 6, 'stroke-width': 3 });
  corner[id] = [x + width - 4, y + 2];
  return (drawn[id] = g);
}

function line([from, to, d, words]) {
  const g = E($('lines'), 'g', 'line'), path = E(g, 'path', 's-wire', { d, fill: 'none', 'stroke-width': 2.5 });
  const length = path.getTotalLength(), end = path.getPointAtLength(length), before = path.getPointAtLength(length - 1);
  const angle = Math.atan2(end.y - before.y, end.x - before.x) * 180 / Math.PI;
  E(g, 'path', 's-wire head', { d: 'M-8 -6 L1 0 L-8 6', transform: `translate(${end.x} ${end.y}) rotate(${angle})`, fill: 'none', 'stroke-width': 2.5 });
  if (words) text(g, end.x + 16, (end.y + path.getPointAtLength(0).y) / 2 + 6, words, { cls: 'f-muted' });
  lines.push({ from, to, g });
}

function stage(id, i) {
  const x = 24 + i * COLUMN, w = COLUMN - 4, g = part(svg, id, [x, 24, w, 46], 6), middle = i ? 14 : 0;
  E(g, 'path', 'shape f-surface s-line', { d: `M${x} 24 H${x + w - 14} L${x + w} 47 L${x + w - 14} 70 H${x} L${x + middle} 47 Z`, 'stroke-width': 2, 'stroke-linejoin': 'round' });
  E(g, 'circle', 'dot f-ink', { cx: x + 20 + middle, cy: 47, r: 12 });
  text(g, x + 20 + middle, 53, i + 1, { weight: 700, cls: 'number f-on-ink', anchor: 'middle' });
  text(g, x + 40 + middle, 54, PARTS[id].title, { size: 20, weight: 700, cls: 'name f-ink' });
}
function someone(id, i) {
  const x = 24 + (i + .5) * COLUMN - 2, g = part(svg, id, [x - 66, 110, 132, 100], 14);
  E(g, 'rect', 'hit', { x: x - 66, y: 110, width: 132, height: 100 });
  person(g, x, 138, 22);
  PARTS[id].sub.forEach((words, n) => text(g, x, 182 + n * 20, words, { weight: 500, anchor: 'middle' }));
  corner[id] = [x + 24, 122];
}
function outside(id) {                                        // a box on the left or the right of the workspace
  const { at, title, sub, icon: name } = PARTS[id], [x, y, , h] = at, g = part(svg, id, at, 16), top = y + (h - 100) / 2;
  box(g, 'f-surface s-line', at, 16);
  icon(g, name, x + 14, top + 14);
  text(g, x + 44, top + 33, title, { size: 19, weight: 700 });
  sub.forEach((words, n) => text(g, x + 16, top + 60 + n * 21, words, { cls: 'f-muted' }));
}
function card(id, cls, ink) {
  const { at, title, path } = PARTS[id], [x, y, w] = at, g = part(svg, id, at, 18);
  box(g, cls, at, 18);
  text(g, x + 22, y + 33, title, { size: 23, weight: 700, cls: ink });
  text(g, x + w - 22, y + 32, path, { cls: `mono ${ink}`, anchor: 'end' });
}
function files(id, measure) {                                 // its files, in as many rows as they need
  const [left, top, width] = PARTS[id].at;
  let x = left + 22, y = top + 52;
  for (const file of inside(id)) {
    const { title, tool } = PARTS[file];
    const w = Math.round(measure(title)) + 24;
    if (x + w > left + width - 20) [x, y] = [left + 22, y + 39];
    const g = part(svg, file, [x, y, w, 32], 16), law = id === 'gov';
    box(g, law ? 'chip s-on-code' : tool ? 'f-code-soft s-code' : 'f-soft s-line', [x, y, w, 32], 16, { 'stroke-width': 1.5 });
    text(g, x + w / 2, y + 22, title, { weight: 500, cls: law ? 'f-on-code' : 'f-ink', anchor: 'middle' });
    corner[file] = corner[id];                                // the number would hide a name this short
    x += w + 8;
  }
}
function repository(id) {
  const { at, title, path } = PARTS[id], [x, y, w] = at, wide = w > 200, g = part(svg, id, at, 12);
  box(g, 'f-code-soft s-code', at, 12);
  text(g, x + 14, y + (wide ? 34 : 24), title, { size: 19, weight: 700 });
  text(g, wide ? x + w - 14 : x + 14, y + (wide ? 34 : 45), path, { cls: 'mono f-code-text', anchor: wide ? 'end' : 'start' });
}

function draw(measure) {
  E(svg, 'rect', 'f-bg', { width: 1200, height: 960 });
  const frame = part(svg, 'workspace', PARTS.workspace.at, 24);
  box(frame, 's-wire', PARTS.workspace.at, 24, { fill: 'none', 'stroke-dasharray': '7 6' });
  E(frame, 'rect', 'f-bg', { x: 508, y: 224, width: 184, height: 24 });
  text(frame, 600, 242, 'THE WORKSPACE', { weight: 700, cls: 'f-muted caps', anchor: 'middle' });
  STAGES.forEach(stage);
  PEOPLE.forEach(someone);
  text(svg, 24, 248, 'COMING IN', { weight: 700, cls: 'f-muted caps' });
  text(svg, 986, 248, 'GOING OUT', { weight: 700, cls: 'f-muted caps' });
  Object.keys(PARTS).filter((id) => /^(in|out)$/.test(PARTS[id].type)).forEach(outside);
  card('live', 'f-surface s-line', 'f-ink');
  files('live', measure);
  card('gov', 'f-code s-code', 'f-on-code');
  files('gov', measure);
  card('repos', 'f-surface s-code', 'f-ink');
  inside('repos').forEach(repository);
  E(svg, 'g', '', { id: 'lines' });
  LINES.forEach(line);
  const loop = lines[0].g;                                    // from Learn back to Discover
  E(loop, 'rect', 'f-bg', { x: 455, y: 80, width: 290, height: 24 });
  text(loop, 600, 98, 'what we learn feeds the next round', { cls: 'f-muted', anchor: 'middle' });

  const agents = part(svg, 'agents', PARTS.agents.at, 18);
  box(agents, 'f-model-soft s-model', PARTS.agents.at, 18);
  icon(agents, 'spark', 270, 901, 's-model');
  text(agents, 304, 921, PARTS.agents.title, { size: 23, weight: 700 });
  text(agents, 930, 920, PARTS.agents.sub[0], { anchor: 'end' });
  const merge = part(svg, 'merge', PARTS.merge.at, 17);
  person(merge, 600, 857, 17);
  text(merge, 628, 863, 'a person makes every merge', { weight: 700 });
  corner.merge = [558, 857];

  [['f-ink', 'people'], ['f-model', 'agents'], ['f-code', 'rules, and code']].forEach(([cls, words], i) => {
    E(svg, 'circle', cls, { cx: 32, cy: 872 + i * 28, r: 8 });
    text(svg, 50, 878 + i * 28, words, { cls: 'f-muted' });
  });
  const token = E(svg, 'g', 'token', { id: 'token' });
  E(token, 'circle', 's-bg', { r: 17, 'stroke-width': 3 });
  text(token, 0, 6.5, '', { size: 18, weight: 700, anchor: 'middle', cls: 'number' });
}

/* ---------- what is lit ---------- */
const state = { step: 0, selected: null };

function paint() {
  const { step, selected } = state, focus = selected ?? CHANGE[step].lit[0];
  const lit = new Set(selected ? [selected, ...near[selected]] : CHANGE[step].lit);
  for (const id of [...lit]) if (PARTS[id].on) lit.add(PARTS[id].on);                       // a file lights its card
  svg.classList.toggle('lit', lit.size > 0);
  for (const [id, g] of Object.entries(drawn)) {
    const { type, on } = PARTS[id];
    g.classList.toggle('on', lit.has(id) || (type === 'file' && lit.has(on)));              // and a card its files
    g.classList.toggle('focus', id === focus);
    g.setAttribute('aria-pressed', id === selected);
  }
  for (const { from, to, g } of lines) {
    const on = lit.has(from) && lit.has(to);
    g.classList.toggle('on', on);
    if (on) g.parentNode.append(g);                           // lines share parts of their way: the lit one goes on top
  }
  show(focus);
  const token = $('token'), numbered = !selected && step > 0;
  token.classList.toggle('shown', numbered);
  if (!numbered) return;
  token.style.transform = `translate(${corner[focus].map((n) => n + 'px').join()})`;
  token.lastChild.textContent = step;
}

function show(id) {                                           // on a phone, the drawing scrolls to the part
  const canvas = svg.parentElement, [x] = corner[id] ?? [0];
  if (canvas.scrollWidth <= canvas.clientWidth) return;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  canvas.scrollTo({ left: x / 1200 * svg.clientWidth - canvas.clientWidth / 2, behavior: calm ? 'auto' : 'smooth' });
}

/* ---------- the panel ---------- */
const KINDS = { in: 'Coming in', out: 'Going out', card: 'The workspace', frame: 'The workspace', repo: 'A product repository', band: 'On the team', gate: 'On the team' };
const kind = (id) => {
  const { type, leads, on } = PARTS[id];
  if (type === 'stage') return `Stage ${STAGES.indexOf(id) + 1} of ${STAGES.length}`;
  if (type === 'person') return `Leads ${PARTS[leads].title}`;
  return type === 'file' ? `In the ${PARTS[on].title.toLowerCase()}` : KINDS[type];
};
const pageLink = (page) => {
  const a = H('a', 'mono', page.split('/').slice(-2).join('/'));
  a.href = '../../' + encodeURI(page);
  a.title = page;
  return H('p', 'page', 'Read ', a);
};
function buttons(heading, ids) {
  if (!ids.length) return [];
  const row = H('div', 'near', ...ids.map((id) => {
    const b = H('button', '', PARTS[id].title);
    b.type = 'button';
    b.addEventListener('click', () => select(id));
    return b;
  }));
  return [H('h3', 'lg-label', heading), row];
}

function paintPanel() {
  $('more').replaceChildren(pageLink(CHANGE[state.step].page));
  const id = state.selected;
  if (!id) return Demo.detail(null);
  const p = PARTS[id], ids = Object.keys(PARTS).filter((other) => near[id].has(other) || other === p.on);
  const isPerson = (other) => PARTS[other].type === 'person';
  const paragraphs = Object.keys(HEADINGS).filter((key) => p[key]).flatMap((key) => {
    const words = H('p');
    words.innerHTML = p[key];
    return p.type === 'file' ? [words] : [H('h3', 'lg-label', HEADINGS[key]), words];
  });
  Demo.detail(H('div', '', H('p', 'demo__count', kind(id)), H('h2', '', p.title)), [
    ...paragraphs,
    ...buttons('Inside', inside(id)),
    ...buttons(p.type === 'stage' ? 'Who takes part' : 'People', ids.filter(isPerson)),
    ...buttons(p.type === 'stage' ? 'Where it happens' : p.type === 'file' ? 'Part of' : 'Works with', ids.filter((other) => !isPerson(other))),
    ...(p.page ? [pageLink(p.page)] : []),
  ], () => select(null));
}

function select(id) {
  state.selected = state.selected === id ? null : id;
  paint();
  paintPanel();
  try { history.replaceState(null, '', '#' + (state.selected ?? state.step)); } catch { /* some file:// setups refuse */ }
}

/* ---------- wiring: widths depend on the kit's font, so wait for it ---------- */
const pen = document.createElement('canvas').getContext('2d');
pen.font = '500 17px ' + getComputedStyle(document.body).fontFamily;
document.fonts.load(pen.font).catch(() => {}).then(() => {
  draw((words) => pen.measureText(words).width);
  const linked = decodeURIComponent(location.hash.slice(1));
  Demo.stepper({
    steps: CHANGE,
    onStep: (step) => { Object.assign(state, { step, selected: null }); paint(); paintPanel(); },
    more: { Escape: () => (state.selected ? select(null) : false) },
  });
  if (PARTS[linked]) select(linked);                          // a link can open a part: governance-map.html#deviations
  svg.addEventListener('click', (e) => {
    const id = e.target.closest('.part')?.dataset.id;
    if (id) select(id); else if (state.selected) select(null);
  });
  svg.addEventListener('keydown', (e) => {
    const id = e.target.closest('.part')?.dataset.id;
    if (id && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); select(id); }
  });
});
