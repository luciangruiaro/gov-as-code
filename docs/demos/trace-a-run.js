/* Draws a recorded run as a trace, replays it, walks it back to the root cause and turns it into a test.
   The recording is in trace-runs.js. */
'use strict';
const { $ } = Demo;
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;

const time = (ms) => (ms >= 995 ? (ms / 1000).toFixed(2) + ' s' : ms + ' ms');
const tokens = (tok) => (tok[0] + tok[1]).toLocaleString('en-GB');
const dollars = (tok) => '$' + ((tok[0] * 2 + tok[1] * 8) / 1e6).toFixed(4);      // $2 and $8 per million, illustrative
const total = (spans) => spans.reduce((sum, s) => (s.tok ? [sum[0] + s.tok[0], sum[1] + s.tok[1]] : sum), [0, 0]);
const clamp = (v, low, high) => Math.max(low, Math.min(high, v));
const easeOut = (f) => 1 - (1 - f) ** 3;

/* ---------- the replay clock: each run's points pair a moment on screen with a moment in the trace ---------- */
function convert(points, value, from, to) {
  for (let i = 1; i < points.length; i++) {
    const a = points[i - 1], b = points[i];
    if (value <= b[from]) return b[from] === a[from] ? a[to] : a[to] + (b[to] - a[to]) * (value - a[from]) / (b[from] - a[from]);
  }
  return points.at(-1)[to];
}
const onScreen = (run, ms) => convert(run.points, ms, 1, 0);
const inTrace = (run, at) => convert(run.points, at, 0, 1);

for (const run of RUNS) {
  let at = 200;
  run.points = [[0, 0], [at, 0]];
  for (const [from, to, lasts, pause] of run.beats) {
    run.points.push([at += 40, from], [at += lasts, to]);
    if (pause) run.points.push([at += pause, to]);
  }
  if (run.points.at(-1)[1] < run.total) run.points.push([at += 60, run.total]);
  run.end = at + 700;                                       // time for the stamp and the lesson
  run.by = Object.fromEntries(run.spans.map((s) => [s.id, s]));
  for (const s of run.spans) {
    s.starts = onScreen(run, s.t0);
    s.stops = onScreen(run, s.t1);
    s.lights = s.caught ? s.stops + 260 : Infinity;
  }
}

/* ---------- drawing helpers: colours come from the f- and s- classes in demo.css ---------- */
function E(parent, tag, cls, attrs = {}, text) {
  const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
  if (cls) e.setAttribute('class', cls);
  for (const name in attrs) e.setAttribute(name, attrs[name]);
  if (text !== undefined) e.textContent = text;
  parent.append(e);
  return e;
}
const hide = (e, hidden) => e.classList.toggle('off', Boolean(hidden));
const empty = (id) => { const g = $(id); g.replaceChildren(); return g; };

const ICONS = { ok: 'M-1 .05 L-.25 .75 L1 -.75', bad: 'M-.75 -.75 L.75 .75 M.75 -.75 L-.75 .75', hold: 'M-.5 -.85 V.85 M.5 -.85 V.85' };
const ICON_COLOUR = { ok: 's-code', bad: 's-bad', hold: 's-ink' };
const icon = (parent, kind, x, y, size, cls = ICON_COLOUR[kind]) =>
  E(parent, 'path', cls, { d: ICONS[kind], transform: `translate(${x} ${y}) scale(${size})`, fill: 'none', 'stroke-width': 4.5 / size, 'stroke-linecap': 'square' });
function pill(parent, x, y, width, height, label, box, text, size = 26) {
  const g = E(parent, 'g');
  E(g, 'rect', box, { x, y, width, height, rx: height / 2, 'stroke-width': 2.5 });
  E(g, 'text', 'lbl ' + text, { x: x + width / 2, y: y + height / 2 + size * .355, 'font-size': size, 'text-anchor': 'middle' }, label);
  return g;
}

/* ---------- the drawing of one run ---------- */
const TYPES = {
  run: ['RUN', 'f-surface s-wire', 'f-muted', 'f-wire'],
  tool: ['TOOL', 'f-surface s-wire', 'f-muted', 'f-surface s-wire'],
  model: ['MODEL', 'f-model-soft s-model', 'f-model-text', 'f-model'],
  loop: ['LOOP', 'f-model-soft s-model', 'f-model-text', 'f-model'],
  rule: ['RULE', 'f-code-soft s-code', 'f-code-text', 'f-code'],
  person: ['PERSON', 'f-ink', 'f-on-ink', 'f-ink'],
};
const X = { gutter: 58, left: 86, name: 100, indent: 28, type: 450, typeW: 116, from: 588, to: 1090, time: 1212, icon: 1252, result: 1278, right: 1534 };
const Y = { top: 182, bottom: 816, answer: 838, answerH: 226 };
let art;                                                    // the parts of the current drawing that paint() changes

function draw(run) {
  const rowH = Math.min(64, (Y.bottom - Y.top) / run.spans.length), below = Y.top + run.spans.length * rowH;
  art = { run, rows: {}, x: (ms) => X.from + (X.to - X.from) * ms / run.total };

  const head = empty('head');
  E(head, 'rect', 'f-ink', { x: 36, y: 28, width: 868, height: 84, rx: 42 });
  E(head, 'path', 'f-on-ink', { d: 'M90 47 a12 12 0 1 1 -.1 0 Z M68 97 C68 72 112 72 112 97 Z' });
  E(head, 'text', 'f-on-ink', { x: 130, y: 85, 'font-size': 42, 'font-weight': 700 }, QUESTION);
  E(head, 'text', 'lbl f-muted', { x: 1530, y: 60, 'font-size': 26, 'text-anchor': 'end' }, `RUN ${run.n} · ${run.name.toUpperCase()}`);
  art.clock = E(head, 'text', 'mono f-ink', { x: 1530, y: 106, 'font-size': 28, 'font-weight': 500, 'text-anchor': 'end' });

  const axis = empty('axis');
  [['STEP', X.name, 'start'], ['TYPE', X.type + X.typeW / 2, 'middle'], ['TIME', X.time, 'end'], ['RESULT', X.icon - 13, 'start']]
    .forEach(([label, x, anchor]) => E(axis, 'text', 'lbl f-muted', { x, y: 162, 'font-size': 24, 'text-anchor': anchor }, label));
  E(axis, 'path', 's-line', { d: `M${X.left} 178 H${X.right}`, 'stroke-width': 2 });
  for (let ms = 0; ms <= run.total; ms += run.tick) {
    E(axis, 'path', 's-line', { d: `M${art.x(ms)} 178 V${below}`, 'stroke-width': 2 });
    if (ms < run.total * .97) E(axis, 'text', 'mono f-muted', { x: art.x(ms), y: 162, 'font-size': 24, 'text-anchor': ms ? 'middle' : 'start' }, ms ? ms / 1000 : '0 s');
  }

  const rows = empty('rows');
  run.spans.forEach((s, i) => { art.rows[s.id] = drawRow(rows, run, s, i, rowH); });

  art.playhead = E(empty('playhead'), 'g');
  E(art.playhead, 'path', 's-ink', { d: `M0 174 V${below}`, 'stroke-width': 3 });
  E(art.playhead, 'circle', 'f-ink', { cy: 174, r: 8 });

  drawAnswer(run);
  drawLesson(run);
  drawWalk(run);
  drawTest(run);
}

function drawRow(parent, run, s, i, height) {
  const y = Y.top + i * height, mid = y + height / 2, x = X.name + s.lvl * X.indent, [label, box, text, fill] = TYPES[s.type];
  const g = E(parent, 'g', `row ${s.type === 'loop' ? 'model' : s.type}`, { 'data-span': s.id, role: 'button', 'aria-label': `${s.name}, ${s.type}` });
  const frame = { x: X.left, y: y + 3, width: X.right - X.left, height: height - 6, rx: 14 }, row = { g, mid, bars: [] };
  E(g, 'rect', 'back', frame);

  if (s.lvl) {                                              // the elbow to the previous sibling, or to the parent
    let j = i - 1;
    while (run.spans[j].lvl > s.lvl) j--;
    const sibling = run.spans[j].lvl === s.lvl;
    E(g, 'path', 's-wire', { d: `M${x - 18} ${Y.top + (j + .5) * height + (sibling ? 0 : 18)} V${mid} H${x - 5}`, fill: 'none', 'stroke-width': 2 });
  }
  E(g, 'text', 'mono f-ink', { x, y: mid + 11, 'font-size': 32, 'font-weight': s.lvl ? 400 : 500 }, s.name);
  E(g, 'rect', 'chip ' + box, { x: X.type, y: mid - 21, width: X.typeW, height: 42, rx: 21, 'stroke-width': 2.5 });
  E(g, 'text', 'lbl chip-text ' + text, { x: X.type + X.typeW / 2, y: mid + 8.5, 'font-size': 23, 'text-anchor': 'middle' }, label);

  const bar = (t0, t1, cls, h, min) => {
    const from = Math.min(art.x(t0), X.to - min);
    row.bars.push({ t0, t1, from, min, e: E(g, 'rect', cls, { x: from, y: mid - h / 2, height: h, rx: 6, 'stroke-width': 2.5 }) });
  };
  if (s.seg) {
    s.seg.filter(([kind]) => kind !== 'r').forEach(([, t0, t1]) => bar(t0, t1 - 40, 'f-model', 32, 6));
    s.seg.filter(([kind]) => kind === 'r').forEach(([, t0, t1]) => bar(t0, t1, 'f-code', 44, 8));
    const failed = s.seg.find(([kind]) => kind === 'x');
    row.cross = icon(g, 'bad', art.x(failed[2]) - 16, mid, 9, 's-on-model');
    row.crossAt = failed[2];
  } else {
    bar(s.t0, s.t1, fill, /run|loop/.test(s.type) ? 14 : 32, /rule|person/.test(s.type) ? 11 : 6);
  }
  row.time = E(g, 'text', 'mono f-muted', { x: X.time, y: mid + 10, 'font-size': 27, 'text-anchor': 'end' });
  row.icons = Object.fromEntries(Object.keys(ICONS).map((kind) => [kind, icon(g, kind, X.icon, mid, 12)]));
  row.result = E(g, 'text', '', { x: X.result, y: mid + 10.5, 'font-size': 29, 'font-weight': 500 });

  const beside = (width) => (art.x(s.t1) + 16 + width < X.to + 10 ? Math.max(art.x(s.t1), row.bars[0].from + row.bars[0].min) + 16 : art.x(s.t0) - 16 - width);
  if (s.caught) {
    const width = s.caught.length * 18 + 44, by = s.type === 'rule' ? 'code' : 'model';
    row.caught = pill(g, beside(width), mid - 22, width, 44, s.caught, 'f-' + by, 'f-on-' + by);
  }
  if (run.walk && run.walk.at(-1)[0] === s.id) row.cause = pill(g, Math.min(art.x(s.t1) + 18, X.to - 202), mid - 22, 216, 44, 'ROOT CAUSE', 'f-bad', 'f-on-bad');
  E(g, 'rect', 'frame s-ink', { ...frame, fill: 'none', 'stroke-width': 2.5 });
  return row;
}

function drawAnswer(run) {
  const g = empty('answer'), y = Y.answer, line = y + 152;
  art.answer = { box: E(g, 'rect', 'f-surface s-line', { x: 36, y, width: 840, height: Y.answerH, rx: 26, 'stroke-width': 3 }) };
  art.answer.label = E(g, 'text', 'lbl f-muted', { x: 72, y: y + 52, 'font-size': 25 });
  art.answer.text = E(g, 'text', 'f-ink', { x: 72, y: y + 118, 'font-size': 45, 'font-weight': 500 });
  let x = 72;
  if (run.cites) {
    const width = run.cites.length * 15.6 + 78, cite = art.answer.cite = E(g, 'g');
    art.answer.citeBox = E(cite, 'rect', 's-wire', { x, y: line, width, height: 48, rx: 24, fill: 'none', 'stroke-width': 2.5 });
    E(cite, 'path', 's-ink', { transform: `translate(${x + 20} ${line + 11})`, d: 'M1 1 H13 L20 8 V25 H1 Z M13 1 V8 H20', fill: 'none', 'stroke-width': 2.5 });
    E(cite, 'text', 'mono f-ink', { x: x + 52, y: line + 33, 'font-size': 26 }, run.cites);
    x += width + 16;
  }
  /* what the checks said: rules and judge, or one verdict per cycle */
  const checks = run.badges || run.cycles.map((id, i) => [String(i + 1), id]);
  art.answer.badges = checks.map(([label, id]) => {
    const s = run.by[id], stop = s.caught === 'STOP', bad = s.st === 'bad', width = stop ? 160 : run.badges ? 172 : 104, b = E(g, 'g');
    const tone = bad ? 'bad' : s.type === 'rule' ? 'code' : 'model';
    E(b, 'rect', stop ? 'f-code' : `f-${tone}-soft s-${tone}`, { x, y: line, width, height: 48, rx: 24, 'stroke-width': 2.5 });
    E(b, 'text', 'lbl ' + (stop ? 'f-on-code' : 'f-ink'), { x: stop ? x + width / 2 : x + 24, y: line + 33, 'font-size': 25, 'text-anchor': stop ? 'middle' : 'start' }, stop ? label + ' · STOP' : label);
    if (!stop) icon(b, bad ? 'bad' : 'ok', x + width - 34, line + 24, 10, bad ? 's-bad' : `s-${tone}`);
    x += width + 14;
    return [b, s];
  });
  const [word, , tone] = run.stamp, width = word.length * 27 + 56, cx = 846 - width / 2, cy = y + 15;
  art.answer.stamp = E(g, 'g', '', { transform: `rotate(-5 ${cx} ${cy})` });
  const stamp = E(art.answer.stamp, 'g', 'slam');
  E(stamp, 'rect', 'f-' + tone, { x: cx - width / 2, y: cy - 30, width, height: 60 });
  E(stamp, 'text', 'lbl f-on-' + tone, { x: cx, y: cy + 13, 'font-size': 37, 'text-anchor': 'middle' }, word);
}

/* what to remember: two offset blocks, coloured by who does the work */
function drawLesson(run) {
  const g = empty('lesson');
  hide(g, false);                                           // text has no width while it is hidden
  run.lesson.forEach(([words, tone], i) => {
    const y = Y.answer + 12 + i * 101, block = E(g, 'g', 'slide'), box = E(block, 'rect', 'f-' + tone, { y, height: 101.5 });
    const text = E(block, 'text', 'f-on-' + tone, { y: y + 66, 'font-size': 44, 'font-weight': 700 }, words);
    const width = Math.round(text.getComputedTextLength() + 60), x = i ? Math.min(952, 1538 - width) : 908;
    box.setAttribute('x', x);
    box.setAttribute('width', width);
    text.setAttribute('x', x + 30);
  });
}

function drawWalk(run) {
  const g = empty('walk');
  if (!run.walk) return;
  art.stops = [Y.answer, ...run.walk.map(([id]) => art.rows[id].mid)];
  art.line = E(g, 'path', 's-bad', { fill: 'none', 'stroke-width': 5 });
  art.tip = E(g, 'path', 's-bad', { d: 'M-11 10 L0 -2 L11 10', fill: 'none', 'stroke-width': 5 });
  E(g, 'circle', 'f-bad', { cx: X.gutter, cy: Y.answer, r: 11 });
  art.discs = run.walk.map((_, i) => {
    const disc = E(g, 'g', '', { transform: `translate(${X.gutter} ${art.stops[i + 1]})` }), inner = E(disc, 'g', 'pop');
    E(inner, 'circle', 'f-bad', { r: 23 });
    E(inner, 'text', 'f-on-bad', { y: 10, 'font-size': 28, 'font-weight': 700, 'text-anchor': 'middle' }, i + 1);
    return disc;
  });
}

function drawTest(run) {
  const g = empty('test'), { file, from, yaml, line } = run.test, x = 628, y = 136, width = X.right + 4 - x, height = 804 - y, left = x + 38;
  art.link = E(g, 'path', 's-code', { d: `M${X.type + X.typeW + 10} ${art.rows[from].mid} H${x - 6}`, 'stroke-width': 4, 'marker-end': 'url(#arrow-code)' });
  const card = art.card = E(g, 'g');
  E(card, 'rect', 'f-surface s-line', { x, y, width, height, 'stroke-width': 2 });
  E(card, 'rect', 'f-code', { x, y, width, height: 12 });
  E(card, 'text', 'mono f-muted', { x: left, y: y + 68, 'font-size': 25 }, '# ' + file);
  pill(card, x + width - 38 - 176, y + 36, 176, 46, '+1 CASE', 'f-code', 'f-on-code', 24);
  art.lines = yaml.map((source, i) => {
    const text = E(card, 'text', 'mono f-ink indented', { x: left, y: y + 146 + i * 47, 'font-size': 27 });
    const [, indent, key, gap, value, note = ''] = source.match(/^(\s*(?:- )?)([\w-]+:)(\s*)([^#]*?)(\s*#.*)?$/);
    const tone = /must_not/.test(key) ? 'f-bad-text' : /\.(md|py)$|page_current|^refund-|^timeout|^hand_over/.test(value) ? 'f-code-text' : 'f-ink';
    [[indent, ''], [key, 'f-muted'], [gap + value, tone], [note, 'f-muted']].forEach(([part, cls]) => part && E(text, 'tspan', cls, {}, part));
    return text;
  });
  const strip = E(card, 'g'), at = y + height - 50;
  E(card, 'path', 's-line', { d: `M${left} ${at - 50} H${x + width - 38}`, 'stroke-width': 2 });
  let cx = left;
  line.forEach((part, i) => {
    if (i) { E(strip, 'path', 's-wire', { d: `M${cx + 11} ${at} h34`, 'stroke-width': 3, 'marker-end': 'url(#arrow-wire)' }); cx += 62; }
    if (Array.isArray(part)) {
      const [kind, label] = part, w = label.length * 15.8 + 78, bad = kind === 'bad';
      E(strip, 'rect', bad ? 'f-bad-soft s-bad' : 'f-code', { x: cx, y: at - 26, width: w, height: 52, rx: 26, 'stroke-width': 3 });
      icon(strip, kind, cx + 32, at, 10, bad ? 's-bad' : 's-on-code');
      E(strip, 'text', 'lbl ' + (bad ? 'f-ink' : 'f-on-code'), { x: cx + 53, y: at + 9, 'font-size': 24 }, label);
      cx += w;
    } else {
      E(strip, 'text', 'mono f-ink', { x: cx, y: at + 9, 'font-size': 25 }, part);
      cx += part.length * 15;
    }
  });
  art.lines.push(strip);
}

/* ---------- paint the state: nothing here depends on what was on screen before ---------- */
const state = { step: 0, view: 'ready', at: 0, walk: 0, test: 0, selected: null };

function paint() {
  const { run } = art, { at } = state, now = inTrace(run, at), hops = run.walk || [], walked = Math.floor(state.walk + 1e-6);
  const stamped = at >= run.by[run.stamp[1]].stops, done = [];
  hide($('ready'), state.view !== 'ready');

  for (const s of run.spans) {
    const row = art.rows[s.id], on = at > s.starts, over = at >= s.stops, lit = at >= s.lights;
    const hop = hops.findIndex(([id]) => id === s.id), hopped = hop >= 0 && hop < walked, cause = hopped && hop === hops.length - 1;
    const flag = (name, value) => row.g.classList.toggle(name, Boolean(value));
    flag('on', on);
    flag('running', on && !over);
    flag('fail', over && s.st === 'bad' && !lit && !/^(check|order)$/.test(s.id));
    flag('lit', lit);
    flag('hop', hopped);
    flag('cause', cause);
    flag('dim', (state.walk || state.test) && !hopped && !lit && !(state.test && s.id === run.test.from));
    flag('selected', state.selected === s.id);
    if (on) row.g.setAttribute('tabindex', 0); else row.g.removeAttribute('tabindex');
    for (const { e, t0, t1, from, min } of row.bars) {
      hide(e, !on || now <= t0);
      e.setAttribute('width', Math.min(X.to - from, Math.max(min, art.x(clamp(now, t0, t1)) - art.x(t0))));
    }
    if (row.cross) hide(row.cross, !on || now < row.crossAt);
    row.time.textContent = on ? time(over ? s.t1 - s.t0 : Math.max(0, Math.round(now - s.t0))) : '';
    const mark = !over ? null : cause ? 'bad' : s.st || 'ok';
    for (const kind in row.icons) hide(row.icons[kind], kind !== mark);
    row.result.textContent = !over ? '' : hopped ? hops[hop][2] : s.res;
    row.result.setAttribute('class', hopped || s.st === 'bad' ? 'f-bad-text' : 'f-ink');
    if (row.caught) hide(row.caught, !lit);
    if (row.cause) hide(row.cause, !cause || state.test);
    if (over) done.push(s);
  }
  const spent = total(done);
  art.clock.textContent = at ? `${(now / 1000).toFixed(2)} s · ${tokens(spent)} tokens · ${dollars(spent)}` : 'recorded, not started';
  hide(art.playhead, !at || now >= run.total);
  art.playhead.setAttribute('transform', `translate(${art.x(now)} 0)`);

  paintAnswer(run, at, stamped);
  hide($('lesson'), at < run.by[run.stamp[1]].stops + 220);

  hide($('walk'), !state.walk);
  if (state.walk) {
    const k = Math.min(walked, hops.length), next = art.stops[k + 1] ?? art.stops[k];
    const y = art.stops[k] + (next - art.stops[k]) * easeOut(clamp((state.walk - k) * 1.25, 0, 1));
    art.line.setAttribute('d', `M${X.gutter} ${Y.answer} V${y}`);
    art.tip.setAttribute('transform', `translate(${X.gutter} ${y})`);
    hide(art.tip, k === hops.length);
    art.discs.forEach((disc, i) => hide(disc, i >= walked));
  }

  hide($('test'), !state.test);
  $('axis').setAttribute('opacity', state.test ? .3 : 1);
  if (state.test) {
    art.card.setAttribute('transform', `translate(${(1 - easeOut(clamp(state.test / .55, 0, 1))) * 980} 0)`);
    hide(art.link, state.test < .5 || run.ok);
    art.lines.forEach((line, i) => line.setAttribute('opacity', clamp((state.test - .4) / .6 * (art.lines.length + 2) - i, 0, 1)));
  }
}

function paintAnswer(run, at, stamped) {
  const { answer } = art, caught = !run.ok && !run.cycles && at >= run.spans.find((s) => s.caught).lights;
  const i = run.drafts.findLastIndex((id) => at > run.by[id].starts);
  let words = [['. . .']], shown = 5, writing = false;
  if (i >= 0) {
    const s = run.by[run.drafts[i]], [from, to] = s.seg ? [onScreen(run, s.seg[0][1]), onScreen(run, s.seg[0][2])] : [s.starts, s.stops];
    const written = clamp((at - from) / (to - from), 0, 1);
    words = stamped && run.final ? run.final : run.answer;
    writing = written < 1;
    shown = Math.ceil(words.reduce((n, [part]) => n + part.length, 0) * written);
  }
  answer.label.textContent = i < 0 || (stamped && run.ok) ? 'ANSWER' : stamped && run.final ? 'REPLY' : run.cycles ? `DRAFT ${i + 1}` : 'DRAFT ANSWER';
  answer.text.replaceChildren();
  for (const [part, wrong] of words) {
    if (shown > 0) E(answer.text, 'tspan', wrong && caught ? 'wrong f-bad-text' : i < 0 ? 'f-muted' : '', {}, part.slice(0, shown));
    shown -= part.length;
  }
  if (writing) E(answer.text, 'tspan', 'caret f-model', {}, ' ▌');
  if (answer.cite) {
    hide(answer.cite, at < run.by[run.drafts[0]].stops);
    answer.citeBox.setAttribute('class', caught && run.citesBad ? 's-bad' : 's-wire');
  }
  for (const [badge, s] of answer.badges) hide(badge, at < (s.caught ? s.lights : s.stops));
  answer.box.setAttribute('class', 'f-surface ' + (caught ? 's-bad' : stamped && run.ok ? 's-code' : 's-line'));
  hide(answer.stamp, !stamped);
}

/* ---------- one animation at a time ---------- */
let playing = 0, settle = null;                             // settle() jumps to the end of the animation that is running
function animate(frame, end) {
  const mine = ++playing;
  let last = performance.now();
  settle = () => { stop(); end(); };
  const wait = () => {
    let used = false;
    const go = () => {
      if (used || mine !== playing) return;
      used = true;
      const now = performance.now(), more = frame(Math.min(250, now - last));
      last = now;
      if (more) wait(); else settle();
    };
    requestAnimationFrame(go);
    setTimeout(go, 100);                                    // a hidden tab gets no animation frames
  };
  wait();
  paintPlay();
}
function stop() { playing++; settle = null; }

/* ---------- the story: four runs, and what each step shows ---------- */
const STEPS = [
  { run: 0, view: 'ready', title: 'One question, many steps', text: 'A customer asks an AI feature one question. The trace records every step as a <b>span</b>: what went in, what came out, how long it took and what it cost. Next replays the run.' },
  { run: 0, view: 'run', title: 'A healthy run', text: 'The agent routes the question, finds the refund page and writes an answer. Two checks agree: a rule and a judge. Click any row to read what went in and what came out.' },
  { run: 1, view: 'run', title: 'The stale page', text: 'Same question, same code. An archived page was indexed again last night, and the agent answers from it. The judge passes the answer, because it matches the page. The rule <code>page_current</code> reads the page’s status, and catches it.' },
  { run: 1, view: 'walk', title: 'Walk back to the cause', text: 'Start at the wrong answer and go up. At each step, ask whether its input was already wrong. The first step with a good input and a bad output is the root cause.' },
  { run: 1, view: 'test', title: 'Turn the trace into a test', text: 'The trace becomes an evaluation case. It fails today, and passes once the search asks for current pages only. Every later change has to pass it too.' },
  { run: 2, view: 'run', title: 'The confident guess', text: 'The agent looks up the order, and the order service times out twice. The model fills the gap with a date. Every rule passes, because the format and the source are right. The judge finds a claim with no evidence, and catches it.' },
  { run: 2, view: 'walk', title: 'Walk back to the cause', text: 'The date is in no input, so the writing step made it up. One step earlier, <code>get_order</code> had turned two timeouts into an empty result, and to a model that looks like an answer.' },
  { run: 2, view: 'test', title: 'Turn the trace into a test', text: 'The case replays the timeout on purpose. It passes once the tool raises an error and the agent says that it can’t see the order.' },
  { run: 3, view: 'run', title: 'The loop that won’t stop', text: 'Now the agent judges its own draft, and tries again until it is satisfied. It never is. A limit in code ends the loop after four cycles, and hands the draft and the trace to a person.' },
  { run: 3, view: 'walk', title: 'Walk back to the cause', text: 'All three notes are the same, so the loop learned nothing. The rubric asks for a date that the pages don’t hold.' },
  { run: 3, view: 'test', title: 'Turn the trace into a test', text: 'The limit contained the problem, and the rubric fixes it. The case checks that the loop finishes within two cycles and never repeats a prompt.' },
];

function show(step) {
  const { run, view } = STEPS[step], forward = step > state.step && !REDUCED, hops = RUNS[run].walk?.length || 0;
  const end = () => { Object.assign(state, { at: view === 'ready' ? 0 : RUNS[run].end, walk: view === 'walk' || view === 'test' ? hops : 0, test: view === 'test' ? 1 : 0 }); paint(); paintPanel(); };
  stop();
  if (art?.run !== RUNS[run]) draw(RUNS[run]);
  Object.assign(state, { step, view, selected: null });
  end();
  if (forward) replay();
}

/* replays what this step adds: the run, the walk back or the test */
function replay() {
  const { run } = art, { view } = state, hops = run.walk?.length || 0;
  const end = () => { Object.assign(state, { at: run.end, walk: view === 'run' ? 0 : hops, test: view === 'test' ? 1 : 0 }); paint(); paintPanel(); };
  if (view === 'ready') return;
  if (view === 'run' && state.at >= run.end) state.at = .001;
  if (view === 'walk') state.walk = .001;
  if (view === 'test') state.test = .001;
  animate((ms) => {
    if (view === 'run') state.at += ms;
    if (view === 'walk') state.walk += ms / 760;
    if (view === 'test') state.test += ms / 1150;
    const more = view === 'run' ? state.at < run.end : view === 'walk' ? state.walk < hops : state.test < 1;
    if (more) paint();
    return more;
  }, end);
  paint();
  paintPanel();
}
function playOrPause() {
  if (settle && state.view === 'run') { stop(); paintPanel(); } else replay();
}
const canPause = () => state.view === 'run' && (Boolean(settle) || state.at < art.run.end);

/* ---------- the panel ---------- */
function H(tag, cls, ...children) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  e.append(...children);
  return e;
}
const facts = (pairs) => H('dl', 'facts', ...pairs.map(([name, value]) => H('div', '', H('dt', '', name), H('dd', '', value))));
const block = (name, text, tone = '') => [H('h3', 'lg-label', name), H('pre', 'lg-code ' + tone, text)];

function paintPlay() {
  const run = state.view === 'run';
  $('play').textContent = run && settle ? 'Pause' : run && state.at < art.run.end ? 'Resume' : 'Replay';
  $('play').disabled = state.view === 'ready' || Boolean(settle && !run);
}

function paintPanel() {
  const { run } = art, more = $('more'), detail = $('detail'), s = run.by[state.selected], over = !settle && state.at >= run.end;
  paintPlay();
  more.replaceChildren();
  if (state.view === 'run' && over) {
    const spent = total(run.spans), hero = run.spans.find((span) => span.caught);
    more.append(facts([['Time', time(run.total)], ['Tokens', tokens(spent)], ['Cost', dollars(spent)]]));
    if (hero) more.append(H('p', 'by', (hero.caught === 'STOP' ? 'Stopped by ' : 'Caught by '), H('code', '', hero.name), ` in ${time(hero.t1 - hero.t0)}, ${hero.tok ? 'for ' + dollars(hero.tok) : 'with no tokens'}.`));
  }
  if (state.view === 'walk') {
    more.append(H('ol', 'hops', ...run.walk.map(([id, why]) => {
      const button = H('button', '', H('code', '', run.by[id].name), ' ' + why);
      button.type = 'button';
      button.addEventListener('click', () => select(id));
      return H('li', '', button);
    })));
  }
  if (state.view === 'test') more.append(...block('Fails today', run.test.red, 'bad'), ...block('The fix', run.test.fix[1], run.test.fix[0]), H('p', 'why', run.test.say));

  detail.hidden = !s;
  detail.replaceChildren();
  if (!s) return;
  const spent = s.id === 'root' ? total(run.spans) : s.tok, close = H('button', 'lg-btn lg-btn--ghost lg-btn--sm', 'Close');
  close.type = 'button';
  close.addEventListener('click', () => select(null));
  detail.append(
    H('div', 'lg-row', H('h2', 'mono', s.name), H('span', 'lg-spacer'), close),
    facts([['Type', s.type], ['Time', time(s.t1 - s.t0)], ['Tokens', spent ? tokens(spent) : '0'], ['Cost', spent ? dollars(spent) : '$0']]),
    ...block(s.seg ? 'Draft, then the limit' : 'In', s.in), ...block(s.seg ? 'Evaluate, then the next prompt' : 'Out', s.out, s.st === 'bad' ? 'bad' : s.type),
    H('p', 'why', s.why));
}

function select(id) {
  if (settle) stop();
  state.selected = state.selected === id ? null : id;
  paint();
  paintPanel();
}
function selectNext(by) {
  const seen = art.run.spans.filter((s) => state.at > s.starts), i = seen.findIndex((s) => s.id === state.selected);
  select(seen[(i + by + seen.length) % seen.length].id);
}

/* ---------- wiring ---------- */
const { next } = Demo.stepper({
  steps: STEPS, onStep: show,
  busy: () => Boolean(settle) && (settle(), true),          // the first Next ends the replay, the second moves on
  more: {                                                   // each takes its key only when there is something to do with it
    ' ': () => (canPause() ? playOrPause() : false),
    ArrowDown: () => (state.selected ? selectNext(1) : false),
    ArrowUp: () => (state.selected ? selectNext(-1) : false),
    Escape: () => (state.selected ? select(null) : false),
  },
});
$('play').addEventListener('click', playOrPause);
$('trace').addEventListener('click', (e) => {
  const row = e.target.closest('.row.on');
  if (e.target.closest('#ready')) next(); else if (row) select(row.dataset.span);
});
$('trace').addEventListener('keydown', (e) => {
  const row = e.target.closest('.row.on');
  if (row && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); select(row.dataset.span); }
});
document.fonts.addEventListener('loadingdone', () => { draw(art.run); paint(); });      // widths change with the font
