/* "Show an example instead": the visitor picks a picture of an input and the result they want, two models read it (/api/picture), and what both
   read lands in fields the visitor can change. It counts only after a click. Local app only. Everything a model read is added as text, never as HTML.
   window.pictureButton(d, useExample) -> an element. d is the request on the page, with d.req and d.params. useExample(args, out) counts one example
   and draws the page again, without this element; false means that no program agreed with it. */
window.pictureButton = (() => {
const el = (t, c, ...kids) => { const e = document.createElement(t); if (c) e.className = c; e.append(...kids.filter(k => k != null)); return e; };
const AREA = 'display:block;width:100%;margin-top:4px;padding:8px 12px;background:#0a0e14;border:1px solid var(--hair-strong);color:var(--ink);font:400 1rem var(--sans)';
const SIDE = 1200, MAX = 400000; // the longest side in pixels, and the longest data URL the app takes
// Drawing it again makes it small and drops what a photo carries along, such as where it was taken.
async function shrink(file) {
  const img = await createImageBitmap(file), c = el('canvas');
  for (let side = SIDE, q = .85; side > 400; side *= .75, q = .75) {
    const k = Math.min(1, side / Math.max(img.width, img.height)); c.width = Math.max(1, Math.round(img.width * k)); c.height = Math.max(1, Math.round(img.height * k));
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height);
    const url = c.toDataURL('image/jpeg', q); if (url.length <= MAX) return url;
  }
  throw new Error('too big');
}
async function ask(request, image) {
  const res = await fetch('/api/picture', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ request, image }) });
  const all = (await res.text()).split('\n').filter(Boolean).map(l => JSON.parse(l)), bad = all.find(e => e.type === 'error'), got = all.find(e => e.type === 'picture');
  return got || { cant: bad ? bad.message : 'The connection to the local app broke.' };
}
// a text stays a text; everything else is written as JSON, so 4 stays a number and [4, 3, 3] a list
const show = v => typeof v === 'string' ? v : JSON.stringify(v);
function value(field, type) {
  const v = field.value; field.setCustomValidity('');
  if (type === 'string') return v;
  try { const x = JSON.parse(v); if (x !== null && (type !== 'number' || typeof x === 'number') && (type !== 'boolean' || typeof x === 'boolean')) return x; } catch { /* said below */ }
  field.setCustomValidity(type === 'number' ? 'A number, please.' : type === 'boolean' ? 'true or false, please.' : 'That isn’t complete. A list looks like [4, 3, 3], and a text inside it needs "quotes".');
}
return (d, useExample) => {
  const params = d.params;
  const box = el('div', 'picture'), open = el('button', 'btn', 'Show an example instead'); open.type = 'button'; box.append(open); box.style.margin = '18px 0';
  open.onclick = () => {
    const pick = el('input'), said = el('div'); pick.type = 'file'; pick.accept = 'image/*'; said.setAttribute('role', 'status'); let turn = 0;
    box.replaceChildren(el('label', '', 'A picture of an input and the result you want', pick), el('p', 'note', 'A receipt, a list, a note. The picture goes to two models on Nebius Token Factory.'), said); pick.focus({ preventScroll: true });
    pick.onchange = async () => {
      if (!pick.files[0]) return; const me = ++turn; said.replaceChildren(el('p', 'note', 'Reading it…')); let got, image = null;
      try { image = await shrink(pick.files[0]); } catch { got = { cant: 'This browser can’t open that file as a picture. Try a PNG or a JPEG.' }; }
      if (image) try { got = await ask(d.req, image); } catch { got = { cant: 'The connection to the local app broke.' }; }
      if (me !== turn || !box.isConnected) return;
      if (!got.examples) return said.replaceChildren(el('p', 'say', got.cant), el('p', 'note', 'Try another picture, or answer the question instead.'));
      const many = got.examples.length > 1, form = el('form'), rows = got.examples.map(x => {
        const on = el('input'); on.type = 'checkbox'; on.checked = true; on.style.cssText = 'display:inline-block;width:auto;min-height:0;margin:0 8px 0 0';
        const field = (name, v, type) => { const f = el(/\n/.test(show(v)) || show(v).length > 60 ? 'textarea' : 'input'); f.value = show(v); // an input would drop line breaks
          if (f.rows) { f.rows = 3; f.style.cssText = AREA; } f.oninput = () => f.setCustomValidity(''); return { f, type, line: el('label', '', name, f) }; };
        const ins = x.args.map((v, i) => field(params[i].name, v, params[i].type)), out = field('should give', x.out, typeof x.out === 'string' ? 'string' : 'json');
        const row = el('div', '', many ? el('label', '', on, 'Use this one') : null, ...ins.map(i => i.line), out.line); row.style.cssText = 'display:grid;gap:8px;flex:1 1 100%;min-width:0;margin-bottom:8px'; form.append(row); return { on, ins, out };
      });
      const go = el('button', 'btn btn-go', many ? 'Yes, use what I ticked' : 'Yes, that’s what I want'), no = el('button', 'btn', 'No'); go.type = 'submit'; no.type = 'button'; no.onclick = () => { turn++; said.replaceChildren(); pick.value = ''; pick.focus(); };
      const last = el('p', 'actions', go, no); last.style.margin = '0'; form.append(last); form.noValidate = true;
      form.onsubmit = async e => { e.preventDefault(); const list = rows.filter(r => r.on.checked).map(r => ({ args: r.ins.map(i => value(i.f, i.type)), out: value(r.out.f, r.out.type) })); // a field that doesn't parse says so
        const wrong = rows.filter(r => r.on.checked).flatMap(r => [...r.ins, r.out]).find(i => !i.f.checkValidity()); if (wrong) return wrong.f.reportValidity();
        if (!list.length) return no.onclick(); go.disabled = true; for (const x of list) if (await useExample(x.args, x.out) === false) break; };
      const seen = el('img'); seen.src = image; seen.alt = 'Your picture'; seen.style.cssText = 'display:block;max-width:100%;max-height:240px;margin:0 0 14px'; // two models can agree and still be wrong
      said.replaceChildren(el('p', 'label', 'Both models read this. Does it match your picture?'), seen, form); go.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    };
  };
  return box;
};
})();
