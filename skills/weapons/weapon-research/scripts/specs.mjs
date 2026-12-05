// Turns the two articles into rows of a specification table. Each value keeps the
// article it came from; nothing here fills a gap, so a field one source lacks stays
// absent for that source.

import { findTemplate, headings, renderInline, stripNoise } from './wikitext.mjs';

// The table's rows, with the infobox keys and IMFDB bullet labels that feed each.
export const FIELDS = [
  { id: 'type', label: 'Type', wp: ['type'], imfdb: ['type'] },
  { id: 'service', label: 'In service / years', wp: ['service', 'production_date'], imfdb: ['(years)'] },
  { id: 'cartridge', label: 'Cartridge', wp: ['cartridge', 'calibre', 'caliber'], imfdb: ['caliber(s)', 'caliber', 'calibre', 'calibre(s)', 'cartridge'] },
  { id: 'action', label: 'Action', wp: ['action'], imfdb: ['action', 'operation'] },
  { id: 'mass', label: 'Mass', wp: ['weight'], imfdb: ['weight'], unit: 'kg' },
  { id: 'length', label: 'Overall length', wp: ['length'], imfdb: ['length', 'overall length'], unit: 'mm' },
  { id: 'barrel', label: 'Barrel length', wp: ['part_length', 'barrel_length'], imfdb: ['barrel length'], unit: 'mm' },
  { id: 'width', label: 'Width', wp: ['width'], imfdb: ['width'], unit: 'mm' },
  { id: 'height', label: 'Height', wp: ['height'], imfdb: ['height'], unit: 'mm' },
  { id: 'rate', label: 'Rate of fire', wp: ['rate'], imfdb: ['rate of fire'], unit: 'rpm' },
  { id: 'velocity', label: 'Muzzle velocity', wp: ['velocity'], imfdb: ['muzzle velocity'], unit: 'm/s' },
  { id: 'range', label: 'Effective range', wp: ['range', 'effective_range'], imfdb: ['effective range', 'effective firing range'], unit: 'm' },
  { id: 'feed', label: 'Feed / capacity', wp: ['feed'], imfdb: ['capacity', 'feed system', 'feed'] },
  { id: 'modes', label: 'Fire modes', wp: [], imfdb: ['fire modes', 'fire mode'] },
  { id: 'sights', label: 'Sights', wp: ['sights'], imfdb: ['sights'] },
];

export function wikipediaInfobox(text) {
  const t = findTemplate(stripNoise(text), /^infobox\s+(weapon|firearm|gun)/i);
  if (!t) return null;
  const out = {};
  for (const [k, v] of Object.entries(t.named)) {
    const value = renderInline(v);
    if (value) out[k] = value;
  }
  return out;
}

// IMFDB writes specifications as "* '''Label:''' value" bullets under a Specifications
// heading, closed by a ---- rule; the first bare line is the years in service.
export function imfdbSpecBlocks(text) {
  const lines = stripNoise(text).split('\n');
  const heads = headings(text);
  const blocks = [];
  heads.forEach((h, idx) => {
    if (!/^specifications?$/i.test(h.title)) return;
    const parent = [...heads.slice(0, idx)].reverse().find((p) => p.level < h.level);
    const values = {};
    for (let i = h.line + 1; i < lines.length; i += 1) {
      const line = lines[i].trim();
      if (/^-{4,}/.test(line) || /^=/.test(line)) break;
      const bullet = line.match(/^\*+\s*'''\s*([^']+?)\s*:?\s*'''\s*:?\s*(.*)$/);
      if (bullet) {
        const value = renderInline(bullet[2]);
        if (value) values[bullet[1].replace(/:$/, '').trim().toLowerCase()] = value;
      } else if (/^\(.*\)$/.test(line) && !values['(years)']) {
        values['(years)'] = renderInline(line.slice(1, -1));
      }
    }
    blocks.push({ line: h.line, under: parent ? parent.title : null, values });
  });
  return blocks;
}

const UNIT = [
  [/^(mm|millimet(re|er)s?)$/i, 'mm', 1],
  [/^(cm|centimet(re|er)s?)$/i, 'mm', 10],
  [/^(in|inch|inches|")$/i, 'mm', 25.4],
  [/^(kg|kilograms?)$/i, 'kg', 1],
  [/^(g|grams?)$/i, 'kg', 0.001],
  [/^(lb|lbs|pounds?)$/i, 'kg', 0.45359237],
  [/^(oz|ounces?)$/i, 'kg', 0.028349523],
  [/^m\/s$/i, 'm/s', 1],
  [/^(ft\/s|fps)$/i, 'm/s', 0.3048],
  [/^(rounds\/min|rpm|rds\/min|round\/min|rounds per minute)$/i, 'rpm', 1],
  [/^(m|met(re|er)s?)$/i, 'm', 1],
  [/^(yd|yards?)$/i, 'm', 0.9144],
];

// The first "<number> <unit>" in a value, in the field's base unit, or null.
export function firstMeasure(value, base) {
  if (!value || !base) return null;
  const re = /(\d[\d,]*(?:\.\d+)?)\s*(?:-\s*\d[\d,]*(?:\.\d+)?\s*)?(rounds per minute|rounds\/min|rds\/min|round\/min|millimetres?|millimeters?|centimetres?|centimeters?|kilograms?|ounces?|pounds?|inches|inch|yards?|metres?|meters?|ft\/s|fps|m\/s|rpm|mm|cm|kg|lbs?|oz|in|yd|g|m)\b/gi;
  let m;
  while ((m = re.exec(value))) {
    const n = Number(m[1].replace(/,/g, ''));
    for (const [pat, unit, factor] of UNIT) {
      if (pat.test(m[2]) && unit === base) return { value: n * factor, text: m[0] };
    }
  }
  return null;
}

export function compareRow(field, wp, imfdb) {
  if (!wp && !imfdb) return 'absent from both';
  if (!wp) return 'IMFDB only';
  if (!imfdb) return 'Wikipedia only';
  if (!field.unit) return 'both shown, not compared (text)';
  const a = firstMeasure(wp, field.unit);
  const b = firstMeasure(imfdb, field.unit);
  if (!a || !b) return 'both shown, not compared (no figure in one)';
  // Any difference counts: 943 mm against 940 mm is exactly what a modeller must see.
  const round = (n) => Math.round(n * 10) / 10;
  return round(a.value) === round(b.value) ? 'agree (first figure)' : `DISAGREE: ${a.text} against ${b.text}`;
}

export function pick(values, keys) {
  for (const k of keys) if (values?.[k]) return { key: k, value: values[k] };
  return null;
}
