// Shared by the demos: the theme button, the present button, a stepper with buttons, keys and a link to every step, and the
// card about the part you selected.
const Demo = (() => {
  const root = document.documentElement;
  const $ = (id) => document.getElementById(id);

  // An SVG element, and an HTML one.
  function E(parent, tag, cls, attrs = {}, text) {
    const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
    if (cls) e.setAttribute('class', cls);
    for (const name in attrs) e.setAttribute(name, attrs[name]);
    if (text !== undefined) e.textContent = text;
    parent.append(e);
    return e;
  }
  function H(tag, cls, ...children) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    e.append(...children);
    return e;
  }

  // System, light, dark: the choice is shared with the UI kit's preview page, and beats the system's.
  function theme() {
    const button = $('theme'), modes = ['system', 'light', 'dark'];
    let mode = 'system';
    try { mode = localStorage.getItem('lg-theme') || mode; } catch { /* no storage: start from the system's */ }
    const apply = () => {
      if (mode === 'system') root.removeAttribute('data-theme'); else root.dataset.theme = mode;
      button.textContent = 'Theme: ' + mode;
    };
    button.addEventListener('click', () => {
      mode = modes[(modes.indexOf(mode) + 1) % modes.length];
      try { localStorage.setItem('lg-theme', mode); } catch { /* the choice lasts for this page only */ }
      apply();
    });
    apply();
  }

  const presenting = () => root.classList.contains('present');
  const present = (on = !presenting()) => { root.classList.toggle('present', on); };

  /* Every page has the same key handling. An action that returns false passes the key on, in the end to the browser.
     While presenting, the keys a clicker sends work too, because nothing scrolls. */
  const common = { p: () => present(), Escape: () => (presenting() ? present(false) : false) };
  const clicker = { PageDown: 'ArrowRight', PageUp: 'ArrowLeft', ' ': 'ArrowRight' };
  function keys(map) {
    document.addEventListener('keydown', (e) => {
      if (e.ctrlKey || e.metaKey || e.altKey || /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
      if (/^( |Enter)$/.test(e.key) && e.target.closest('a, button, [role="button"]')) return;   // the control's own keys
      const key = e.key.length === 1 ? e.key.toLowerCase() : e.key;
      const actions = [map[key], presenting() && map[clicker[key]], common[key]];
      if (actions.some((action) => action && action() !== false)) e.preventDefault();
    });
  }

  /* steps: [{ title, text }]. The step is in the address, so every step can be linked.
     busy() returns true when the page used a Next itself, to finish an animation; more is a map of extra keys. */
  function stepper({ steps, first = 0, onStep, busy = () => false, more = {} }) {
    const last = steps.length - 1 + first, clamp = (n) => Math.max(first, Math.min(last, n));
    let now = first;
    const buttons = steps.map((step, i) => {
      const li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button';
      b.dataset.n = i + first;
      b.textContent = step.title;
      b.addEventListener('click', () => go(i + first));
      li.append(b);
      $('steps').append(li);
      return b;
    });
    function go(n) {
      now = clamp(n);
      const step = steps[now - first];
      $('count').textContent = `Step ${now} of ${last}`;
      $('title').textContent = step.title;
      $('text').innerHTML = step.text;
      buttons.forEach((b, i) => { if (i + first === now) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
      $('back').disabled = now === first;
      $('next').disabled = now === last;
      onStep(now);
      try { history.replaceState(null, '', '#' + now); } catch { /* some file:// setups refuse; the step still works */ }
    }
    const next = () => busy() || go(now + 1), back = () => go(now - 1);
    const press = (action) => (e) => { if (e.detail) e.currentTarget.blur(); action(); };   // after a click, Space is the page's again
    $('back').addEventListener('click', press(back));
    $('next').addEventListener('click', press(next));
    const jumps = Object.fromEntries(Array.from({ length: Math.min(10, last + 1) }, (_, n) => [String(n), () => go(n)]));
    keys({ ArrowRight: next, ArrowLeft: back, Home: () => go(first), End: () => go(last), ...jumps, ...more });
    const linked = /^#(\d+)$/.exec(location.hash);
    go(linked ? Number(linked[1]) : first);
    window.addEventListener('hashchange', () => { const m = /^#(\d+)$/.exec(location.hash); if (m && Number(m[1]) !== now) go(Number(m[1])); });
    return { go, next, back };
  }

  /* The card about the part you selected: a heading, then its contents. It takes the place of what follows it on the
     page until it is closed. Without a heading it hides. */
  function detail(heading, contents, close) {
    const card = $('detail'), button = H('button', 'lg-btn lg-btn--ghost lg-btn--sm', 'Close');
    card.hidden = !heading;
    button.type = 'button';
    button.addEventListener('click', close);
    card.replaceChildren(...(heading ? [H('div', 'lg-row', heading, H('span', 'lg-spacer'), button), ...contents] : []));
  }

  theme();
  $('present')?.addEventListener('click', (e) => { e.currentTarget.blur(); present(); });   // the index has no such button
  return { $, E, H, detail, keys, present, stepper };
})();
