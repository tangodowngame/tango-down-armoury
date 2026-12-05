// Just enough wikitext handling to read an infobox, IMFDB's specification bullets and
// file links as plain text. Anything it does not understand is dropped rather than
// guessed at, so a value it cannot read shows up as absent, never as a wrong number.

export function stripNoise(text) {
  return text
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<ref\b[^>]*\/>/gi, '')
    .replace(/<ref\b[^>]*>[\s\S]*?<\/ref>/gi, '')
    .replace(/\u200e|\u200f/g, '');
}

// Index just past the '}}' closing the template that opens at `start`, or -1.
export function closeOf(text, start) {
  let depth = 0;
  for (let i = start; i < text.length - 1; i += 1) {
    if (text[i] === '{' && text[i + 1] === '{') {
      depth += 1;
      i += 1;
    } else if (text[i] === '}' && text[i + 1] === '}') {
      depth -= 1;
      i += 1;
      if (depth === 0) return i + 1;
    }
  }
  return -1;
}

// Splits on '|' that are not inside a nested template or link.
export function splitTop(inner) {
  const parts = [];
  let curly = 0;
  let square = 0;
  let last = 0;
  for (let i = 0; i < inner.length; i += 1) {
    const two = inner.slice(i, i + 2);
    if (two === '{{') { curly += 1; i += 1; continue; }
    if (two === '}}') { curly -= 1; i += 1; continue; }
    if (two === '[[') { square += 1; i += 1; continue; }
    if (two === ']]') { square -= 1; i += 1; continue; }
    if (inner[i] === '|' && curly === 0 && square === 0) {
      parts.push(inner.slice(last, i));
      last = i + 1;
    }
  }
  parts.push(inner.slice(last));
  return parts;
}

export function parseTemplate(source) {
  const inner = source.slice(2, -2);
  const parts = splitTop(inner);
  const name = parts[0].trim();
  const named = {};
  const positional = [];
  for (const p of parts.slice(1)) {
    const eq = topLevelEquals(p);
    if (eq >= 0) named[p.slice(0, eq).trim().toLowerCase()] = p.slice(eq + 1).trim();
    else positional.push(p.trim());
  }
  const bar = inner.indexOf('|');
  return { name, named, positional, rest: bar >= 0 ? inner.slice(bar + 1) : '' };
}

function topLevelEquals(part) {
  let depth = 0;
  for (let i = 0; i < part.length; i += 1) {
    const two = part.slice(i, i + 2);
    if (two === '{{' || two === '[[') { depth += 1; i += 1; continue; }
    if (two === '}}' || two === ']]') { depth -= 1; i += 1; continue; }
    if (part[i] === '=' && depth === 0) return i;
    if (part[i] === '<') return -1;
  }
  return -1;
}

// The first template whose name matches, with its source span.
export function findTemplate(text, nameRe) {
  const re = /\{\{/g;
  let m;
  while ((m = re.exec(text))) {
    const end = closeOf(text, m.index);
    if (end < 0) return null;
    const src = text.slice(m.index, end);
    const t = parseTemplate(src);
    if (nameRe.test(t.name)) return { ...t, start: m.index, end, source: src };
  }
  return null;
}

const numeric = (s) => /^[-+]?[\d.,]+$/.test((s ?? '').trim());
const RANGE_WORDS = new Set(['-', '–', 'to', 'and', 'or', 'x', '×', 'by', 'to(-)']);

function listItems(text) {
  return text
    .split(/\n/)
    .map((l) => l.replace(/^\s*[*#:]+\s*/, '').trim())
    .filter(Boolean);
}

function renderTemplate(src) {
  const t = parseTemplate(src);
  const name = t.name.toLowerCase().replace(/_/g, ' ');
  const a = t.positional.map((p) => renderInline(p));
  if (name === 'convert' || name === 'cvt') {
    if (numeric(a[0])) {
      if (RANGE_WORDS.has(a[1]) && numeric(a[2])) return `${a[0]}-${a[2]} ${a[3] ?? ''}`.trim();
      return `${a[0]} ${a[1] ?? ''}`.trim();
    }
    // IMFDB writes the unit first: {{convert|mm|940}}.
    if (numeric(a[1])) return `${a[1]} ${a[0]}`;
    return '';
  }
  if (['plainlist', 'plain list', 'flatlist', 'flat list'].includes(name)) {
    return listItems(renderInline(t.rest.replace(/^\s*1\s*=/, ''), { keepLines: true })).join('; ');
  }
  if (['ubl', 'unbulleted list', 'bulleted list', 'hlist', 'plainlist/items'].includes(name)) {
    return a.join('; ');
  }
  if (['nowrap', 'nobr', 'small', 'nobold', 'noitalic', 'big', 'vanchor', 'ill', 'abbr', 'sic', 'val', 'lang-en'].includes(name)) {
    return a[0] ?? '';
  }
  if (name === 'langx') return a[1] ?? '';
  if (name === 'lang') return a[1] ?? '';
  if (name.startsWith('lang-')) return a[0] ?? '';
  if (name === 'frac' && a.length >= 2) return a.length === 3 ? `${a[0]} ${a[1]}/${a[2]}` : `${a[0]}/${a[1]}`;
  if (name === 'circa' || name === 'c.') return `c. ${a[0] ?? ''}`.trim();
  if (name === '!') return '|';
  if (['snd', 'spaced ndash', 'spaced en dash', 'ndash', 'mdash', 'spnd'].includes(name)) return ' - ';
  if (name === 'gun title') return '';
  return '';
}

export function renderTemplates(text) {
  let out = '';
  let i = 0;
  while (i < text.length) {
    const at = text.indexOf('{{', i);
    if (at < 0) { out += text.slice(i); break; }
    out += text.slice(i, at);
    const end = closeOf(text, at);
    if (end < 0) { out += text.slice(at); break; }
    out += renderTemplate(text.slice(at, end));
    i = end;
  }
  return out;
}

const ENTITIES = { amp: '&', nbsp: ' ', ndash: '-', mdash: '-', minus: '-', times: 'x', quot: '"', apos: "'", lt: '<', gt: '>', thinsp: ' ', hairsp: '' };

export function decodeEntities(s) {
  return s
    .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(Number(n)))
    .replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
    .replace(/&([a-z]+);/gi, (m, n) => ENTITIES[n.toLowerCase()] ?? m);
}

// Plain text of a fragment; list structure is kept as newlines for the caller.
export function renderInline(text, { keepLines = false } = {}) {
  let s = renderTemplates(stripNoise(text));
  s = s
    .replace(/\[\[(?:File|Image):[^\]]*(?:\[\[[^\]]*\]\][^\]]*)*\]\]/gi, '')
    .replace(/\[\[[^|\]]*\|([^\]]*)\]\]/g, '$1')
    .replace(/\[\[([^\]]*)\]\]/g, '$1')
    .replace(/\[https?:[^\s\]]+\s([^\]]*)\]/g, '$1')
    .replace(/\[https?:[^\]]+\]/g, '')
    .replace(/<br\s*\/?>/gi, '; ')
    .replace(/<[^>]+>/g, '')
    .replace(/'{2,}/g, '');
  s = decodeEntities(s).replace(/[\u2013\u2014\u2212]/g, '-');
  if (keepLines) return s.split('\n').map((l) => l.replace(/[ \t]+/g, ' ').trim()).join('\n');
  return s.replace(/\s+/g, ' ').replace(/(;\s*)+/g, '; ').replace(/^;\s*|;\s*$/g, '').trim();
}

// Prose paragraphs of a wikitext block: templates, tables, files and headings removed.
export function prose(text, maxChars) {
  let s = stripNoise(text);
  s = s.replace(/\{\|[\s\S]*?\n\|\}/g, '');
  s = renderTemplates(s);
  const paras = s
    .split(/\n\s*\n/)
    .map((p) => p.split('\n').filter((l) => !/^\s*(=|\[\[(File|Image|Category):|__|\*|#|:|;|\||!)/i.test(l)).join(' '))
    .map((p) => renderInline(p))
    .filter((p) => p.length > 40);
  let out = '';
  for (const p of paras) {
    if (out && out.length + p.length > maxChars) break;
    out += (out ? '\n\n' : '') + p;
  }
  return out.length > maxChars ? out.slice(0, maxChars).replace(/\s+\S*$/, '') + ' ...' : out;
}

export function redirectTarget(text) {
  const m = text.match(/^\s*#REDIRECT\s*:?\s*\[\[([^\]|]+)/i);
  if (!m) return null;
  return parseTitle(m[1]);
}

// "M16 rifle series#M4/M4A1 Carbine" -> the article title and the section it names.
export function parseTitle(text) {
  const [title, ...rest] = text.split('#');
  const anchor = rest.join('#').trim();
  return { title: title.trim(), anchor: anchor || null };
}

const sameHeading = (a, b) => a.replace(/_/g, ' ').trim().toLowerCase() === b.replace(/_/g, ' ').trim().toLowerCase();

// Line range [from, to) of the section a heading title names: from its heading to the next
// heading of the same or a higher level, so its subsections stay inside. Null if no heading
// carries that title.
export function sectionRange(text, anchor, totalLines) {
  const heads = headings(text);
  const at = heads.findIndex((h) => sameHeading(h.title, anchor));
  if (at < 0) return null;
  const next = heads.slice(at + 1).find((h) => h.level <= heads[at].level);
  return { from: heads[at].line, to: next ? next.line : totalLines };
}

export function headings(text) {
  const out = [];
  const lines = text.split('\n');
  lines.forEach((line, i) => {
    const m = line.match(/^(={1,6})\s*(.*?)\s*\1\s*$/);
    if (m) out.push({ level: m[1].length, title: renderInline(m[2]), line: i });
  });
  return out;
}

// [[File:Name|...|caption]] links, in order, with the rendered caption.
export function fileLinks(text) {
  const out = [];
  const re = /\[\[\s*(?:File|Image)\s*:/gi;
  let m;
  while ((m = re.exec(text))) {
    let depth = 0;
    let end = -1;
    for (let i = m.index; i < text.length - 1; i += 1) {
      const two = text.slice(i, i + 2);
      if (two === '[[') { depth += 1; i += 1; } else if (two === ']]') { depth -= 1; i += 1; if (depth === 0) { end = i + 1; break; } }
    }
    if (end < 0) break;
    const parts = splitTop(text.slice(m.index + 2, end - 2));
    const name = parts[0].replace(/^\s*(File|Image)\s*:/i, '');
    const opts = parts.slice(1).map((p) => p.trim());
    const caption = [...opts].reverse().find((p) => p && !/^(thumb|thumbnail|frame|frameless|right|left|center|centre|none|upright(=.*)?|border|\d+(x\d+)?px|alt=.*|link=.*|class=.*|lang=.*|page=.*)$/i.test(p));
    out.push({ name: normaliseFileName(name), caption: caption ? renderInline(caption) : '', at: m.index });
    re.lastIndex = end;
  }
  return out;
}

export function normaliseFileName(name) {
  const n = decodeEntities(name).replace(/\u200e|\u200f/g, '').replace(/_/g, ' ').replace(/\s+/g, ' ').trim();
  return n.charAt(0).toUpperCase() + n.slice(1);
}
