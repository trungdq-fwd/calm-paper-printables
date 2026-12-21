// Tiny in-browser/Node PDF generator for printable planners (US Letter, built-in fonts).
// Usage: const bytes = await PG.build(spec)  -> Uint8Array
(function (root) {
  const W = 612, H = 792, M = 48;
  const esc = s => String(s).replace(/[\\()]/g, m => '\\' + m).replace(/[^\x20-\x7e]/g, '');
  const hex = h => { h = h.replace('#', ''); return [0, 2, 4].map(i => (parseInt(h.substr(i, 2), 16) / 255).toFixed(3)).join(' '); };
  // approx Helvetica width for centering
  const tw = (s, sz) => String(s).length * sz * 0.52;

  function Page(ac) {
    const o = [];
    const P = {
      o,
      col(c, stroke) { o.push(hex(c) + (stroke ? ' RG' : ' rg')); return P; },
      lw(w) { o.push(w + ' w'); return P; },
      line(x1, y1, x2, y2, c = '#c8c8c8', w = 0.6) { P.col(c, 1).lw(w); o.push(`${x1} ${y1} m ${x2} ${y2} l S`); return P; },
      rect(x, y, w, h, c = '#c8c8c8', lw = 0.8, fill) { if (fill) { P.col(fill); o.push(`${x} ${y} ${w} ${h} re f`); } if (c) { P.col(c, 1).lw(lw); o.push(`${x} ${y} ${w} ${h} re S`); } return P; },
      text(s, x, y, sz = 11, f = 'F1', c = '#2b2b2b') { P.col(c); o.push(`BT /${f} ${sz} Tf ${x} ${y} Td (${esc(s)}) Tj ET`); return P; },
      ctext(s, y, sz, f, c) { return P.text(s, (W - tw(s, sz)) / 2, y, sz, f, c); },
      header(t, sub) {
        P.text(t, M, H - 70, 24, 'F3');
        P.rect(M, H - 82, W - 2 * M, 3, null, 0, ac);
        if (sub) P.text(sub, M, H - 100, 9, 'F1', '#777777');
        return H - (sub ? 118 : 104);
      },
      field(label, x, y, w) { P.text(label, x, y, 9, 'F2', ac); P.line(x + tw(label, 9) + 6, y - 2, x + w, y - 2, '#9a9a9a'); return P; },
      foot(brand) { P.ctext(brand, 26, 7, 'F1', '#aaaaaa'); return P; }
    };
    return P;
  }

  // ---- page types ----
  const T = {
    cover(p, a, spec) {
      p.rect(0, 0, W, H, null, 0, spec.bg || '#f6f3ee');
      p.rect(0, H - 14, W, 14, null, 0, spec.accent);
      p.rect(0, 0, W, 14, null, 0, spec.accent);
      p.rect(96, 180, W - 192, 430, spec.accent, 1.5, '#ffffff');
      const words = spec.title.split(' '); const lines = []; let cur = '';
      for (const w of words) { const t = cur ? cur + ' ' + w : w; if (tw(t, 34) > W - 250) { lines.push(cur); cur = w; } else cur = t; }
      lines.push(cur);
      lines.forEach((l, i) => p.ctext(l, 470 - i * 42, 34, 'F3'));
      p.rect(W / 2 - 40, 470 - lines.length * 42 + 10, 80, 2, null, 0, spec.accent);
      p.ctext((a.sub || spec.subtitle || 'PRINTABLE PLANNER').toUpperCase(), 470 - lines.length * 42 - 20, 10, 'F2', spec.accent);
      p.ctext('Name: ______________________________', 260, 11, 'F1', '#555555');
      p.ctext('Year: ________', 232, 11, 'F1', '#555555');
    },
    lined(p, a) {
      let y = p.header(a.t, a.sub);
      for (; y > 60; y -= 24) p.line(M, y, W - M, y);
    },
    dotgrid(p, a) {
      let y0 = p.header(a.t, a.sub);
      p.col('#b5b5b5');
      for (let y = y0; y > 60; y -= 18) for (let x = M; x <= W - M; x += 18) p.o.push(`${x} ${y} 0.7 0.7 re f`);
    },
    table(p, a) {
      let y = p.header(a.t, a.sub);
      if (a.fields) { let x = M; const fw = (W - 2 * M) / a.fields.length; a.fields.forEach(f => { p.field(f, x, y, x + fw - 12 - x); x += fw; }); y -= 26; }
      const cols = a.cols, tot = cols.reduce((s, c) => s + (c.w || 1), 0), cw = (W - 2 * M) / tot;
      const rh = a.rh || 22; const n = Math.floor((y - 60 - rh) / rh);
      p.rect(M, y - rh, W - 2 * M, rh, null, 0, p.ac);
      let x = M; cols.forEach(c => { p.text(c.n || c, x + 5, y - rh + 7, 8.5, 'F2', '#ffffff'); x += cw * (c.w || 1); });
      const top = y - rh, bot = top - n * rh;
      for (let i = 0; i <= n; i++) p.line(M, top - i * rh, W - M, top - i * rh, '#c8c8c8');
      x = M; for (let i = 0; i <= cols.length; i++) { p.line(x, top + rh, x, bot, '#c8c8c8'); if (i < cols.length) x += cw * (cols[i].w || 1); }
    },
    checklist(p, a) {
      let y = p.header(a.t, a.sub);
      const items = a.items || [];
      const twoCol = a.two; const colW = twoCol ? (W - 2 * M) / 2 : W - 2 * M;
      const rows = Math.floor((y - 60) / 24);
      for (let i = 0; i < (twoCol ? rows * 2 : rows); i++) {
        const c = twoCol ? Math.floor(i / rows) : 0, r = twoCol ? i % rows : i;
        const x = M + c * colW, yy = y - r * 24;
        p.rect(x, yy - 3, 10, 10, '#8a8a8a', 0.8);
        if (items[i]) p.text(items[i], x + 18, yy - 1, 10);
        p.line(x + 18, yy - 5, x + colW - 14, yy - 5, '#dddddd');
      }
    },
    month(p, a) {
      let y = p.header(a.t || 'Month: ________________', a.sub);
      const d = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'], cw = (W - 2 * M) / 7;
      d.forEach((s, i) => { p.rect(M + i * cw, y - 18, cw, 18, null, 0, p.ac); p.text(s, M + i * cw + cw / 2 - 10, y - 13, 8, 'F2', '#ffffff'); });
      const top = y - 18, ch = (top - 160) / 6;
      for (let r = 0; r < 6; r++) for (let c = 0; c < 7; c++) p.rect(M + c * cw, top - (r + 1) * ch, cw, ch, '#c8c8c8', 0.6);
      p.text('NOTES', M, 140, 9, 'F2', p.ac);
      for (let yy = 124; yy > 60; yy -= 20) p.line(M, yy, W - M, yy);
    },
    weekly(p, a) {
      let y = p.header(a.t || 'Week of: ________________', a.sub);
      const d = a.days || ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'Notes'];
      const cw = (W - 2 * M - 12) / 2, bh = (y - 56) / 4;
      d.forEach((s, i) => {
        const x = M + (i % 2) * (cw + 12), yy = y - Math.floor(i / 2) * bh;
        p.rect(x, yy - bh + 8, cw, bh - 8, '#c8c8c8', 0.8);
        p.rect(x, yy - 18, cw, 18, null, 0, '#f0f0f0');
        p.text(s.toUpperCase(), x + 8, yy - 13, 9, 'F2', p.ac);
        for (let l = yy - 38; l > yy - bh + 16; l -= 18) p.line(x + 8, l, x + cw - 8, l, '#e0e0e0');
      });
    },
    daily(p, a) {
      let y = p.header(a.t || 'Date: ________________', a.sub);
      const lw = 300;
      p.text('SCHEDULE', M, y, 9, 'F2', p.ac);
      const hrs = ['6 AM', '7', '8', '9', '10', '11', '12 PM', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10'];
      hrs.forEach((h, i) => { const yy = y - 22 - i * 34; p.text(h, M, yy + 4, 8, 'F1', '#888888'); p.line(M + 38, yy, M + lw - 10, yy); });
      const x = M + lw + 10, w = W - M - x;
      const box = (t, top, h, lines) => { p.rect(x, top - h, w, h, '#c8c8c8'); p.text(t, x + 8, top - 14, 9, 'F2', p.ac); if (lines) for (let l = top - 34; l > top - h + 8; l -= 20) { p.rect(x + 8, l - 1, 8, 8, '#8a8a8a', 0.6); p.line(x + 22, l - 2, x + w - 8, l - 2, '#e0e0e0'); } };
      box('TOP 3 PRIORITIES', y + 10, 100, true);
      box('TO DO', y - 100, 250, true);
      box('NOTES', y - 360, y - 360 - 56, false);
    },
    habit(p, a) {
      let y = p.header(a.t || 'Habit Tracker  -  Month: ____________', a.sub);
      const days = 31, nameW = 150, cw = (W - 2 * M - nameW) / days, rh = 22, n = a.rows || 20;
      p.rect(M, y - rh, W - 2 * M, rh, null, 0, p.ac);
      p.text(a.first || 'HABIT', M + 6, y - 15, 8.5, 'F2', '#ffffff');
      for (let d = 1; d <= days; d++) p.text(String(d), M + nameW + (d - 1) * cw + (d < 10 ? 4 : 1.5), y - 15, 6.5, 'F2', '#ffffff');
      for (let r = 0; r < n; r++) { const yy = y - rh - (r + 1) * rh; p.line(M, yy, W - M, yy); if (a.items && a.items[r]) p.text(a.items[r], M + 6, yy + 7, 9); }
      for (let d = 0; d <= days; d++) p.line(M + nameW + d * cw, y, M + nameW + d * cw, y - rh - n * rh, '#d5d5d5', 0.4);
      p.line(M, y, M, y - rh - n * rh); p.line(W - M, y, W - M, y - rh - n * rh);
    },
    prompts(p, a) {
      let y = p.header(a.t, a.sub);
      const per = Math.floor((y - 60) / a.q.length);
      a.q.forEach((q, i) => {
        const top = y - i * per;
        p.text(q, M, top - 4, 10.5, 'F2', '#2b2b2b');
        for (let l = top - 26; l > top - per + 12; l -= 22) p.line(M, l, W - M, l);
      });
    },
    tracker100(p, a) { // numbered grid (savings challenge etc.)
      let y = p.header(a.t, a.sub);
      const n = a.n || 100, cols = a.cols || 10, rows = Math.ceil(n / cols), cw = (W - 2 * M) / cols, ch = Math.min(cw, (y - 70) / rows);
      for (let i = 0; i < n; i++) { const c = i % cols, r = Math.floor(i / cols), x = M + c * cw, yy = y - (r + 1) * ch; p.rect(x + 3, yy + 3, cw - 6, ch - 6, p.ac, 0.8); const lab = (a.prefix || '') + (a.vals ? a.vals[i] : i + 1); p.text(lab, x + cw / 2 - tw(lab, 10) / 2, yy + ch / 2 - 3, 10, 'F2', '#444444'); }
    }
  };

  async function deflate(bytes) {
    const cs = new CompressionStream('deflate');
    const s = new Blob([bytes]).stream().pipeThrough(cs);
    return new Uint8Array(await new Response(s).arrayBuffer());
  }

  async function build(spec) {
    const enc = new TextEncoder();
    const pages = [];
    const brand = spec.brand || 'Calm Paper Studio  -  for personal use only';
    const list = [{ type: 'cover' }].concat(spec.pages);
    for (const a of list) {
      const reps = a.repeat || 1;
      for (let k = 0; k < reps; k++) {
        const p = Page(spec.accent); p.ac = spec.accent;
        T[a.type](p, a, spec);
        if (a.type !== 'cover') p.foot(brand);
        pages.push(await deflate(enc.encode(p.o.join('\n'))));
      }
    }
    // assemble
    const objs = []; // strings or byte arrays
    const add = o => { objs.push(o); return objs.length; };
    const cat = add(null), pg = add(null);
    const f1 = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>');
    const f2 = add('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>');
    const f3 = add('<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold /Encoding /WinAnsiEncoding >>');
    const kids = [];
    for (const c of pages) {
      const cid = add([enc.encode(`<< /Length ${c.length} /Filter /FlateDecode >>\nstream\n`), c, enc.encode('\nendstream')]);
      kids.push(add(`<< /Type /Page /Parent ${pg} 0 R /MediaBox [0 0 ${W} ${H}] /Resources << /Font << /F1 ${f1} 0 R /F2 ${f2} 0 R /F3 ${f3} 0 R >> >> /Contents ${cid} 0 R >>`));
    }
    objs[cat - 1] = `<< /Type /Catalog /Pages ${pg} 0 R >>`;
    objs[pg - 1] = `<< /Type /Pages /Kids [${kids.map(k => k + ' 0 R').join(' ')}] /Count ${kids.length} >>`;
    const info = add(`<< /Title (${esc(spec.title)}) /Author (Calm Paper Studio) /Producer (Calm Paper Studio) >>`);
    const chunks = [enc.encode('%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')]; let off = chunks[0].length; const xref = [];
    objs.forEach((o, i) => {
      xref.push(off);
      const parts = [enc.encode(`${i + 1} 0 obj\n`)].concat(Array.isArray(o) ? o : [enc.encode(o)]).concat([enc.encode('\nendobj\n')]);
      parts.forEach(p => { chunks.push(p); off += p.length; });
    });
    let x = `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n` + xref.map(n => String(n).padStart(10, '0') + ' 00000 n \n').join('');
    x += `trailer\n<< /Size ${objs.length + 1} /Root ${cat} 0 R /Info ${info} 0 R >>\nstartxref\n${off}\n%%EOF\n`;
    chunks.push(enc.encode(x));
    const total = chunks.reduce((s, c) => s + c.length, 0), out = new Uint8Array(total); let p = 0;
    chunks.forEach(c => { out.set(c, p); p += c.length; });
    return { bytes: out, pages: pages.length };
  }
  root.PG = { build, T };
})(typeof window !== 'undefined' ? window : globalThis);
