// node tools/weapon_research/main.mjs "Heckler & Koch MP5" [options]
//
// Builds refs/<slug>/brief.md, sources.json and images/ from the Wikipedia and IMFDB
// articles on one weapon. Both sites are read as wikitext (action=raw) because the
// rendered pages change layout and IMFDB's API is switched off. Wikipedia's API and
// REST paths sit under /w/ and /api/, which its robots.txt disallows, so revision ids
// come from the ?action=info page and Commons licences from the file page's
// machine-readable licence markup instead.

import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { HarnessError, PoliteFetcher, USER_AGENT } from './fetcher.mjs';
import { decodeEntities, fileLinks, headings, normaliseFileName, parseTitle, prose, redirectTarget, renderInline, sectionRange, stripNoise } from './wikitext.mjs';
import { compareRow, FIELDS, imfdbSpecBlocks, pick, wikipediaInfobox } from './specs.mjs';

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..', '..', '..');
const WP = 'https://en.wikipedia.org';
const COMMONS = 'https://commons.wikimedia.org';
const IMFDB = 'https://www.imfdb.org';
const VIEWS = ['left', 'right', 'top', 'underside', 'front', 'rear'];
// IMFDB headings that hold screen appearances rather than the gun itself.
const MEDIA = /^(film|films|television|tv|video games?|anime|animation|music videos?|comics?|web series|theatre|books?|see also|specifications?)$/i;
const STILL_FORMATS = /\.(jpe?g|png|gif|webp|svg|bmp)$/i;

function usage(msg) {
  if (msg) console.error(msg);
  console.error('usage: node tools/weapon_research/main.mjs "<weapon>" [--wikipedia "<title>"] [--imfdb "<title>"]\n' +
    '         [--max-wikipedia N] [--max-imfdb N] [--refresh]');
  process.exit(2);
}

function parseArgs(argv) {
  const opts = { maxWikipedia: 10, maxImfdb: 10, refresh: false };
  const rest = [];
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    const next = () => (i + 1 < argv.length ? argv[++i] : usage(`${a} needs a value`));
    if (a === '--wikipedia') opts.wikipedia = next();
    else if (a === '--imfdb') opts.imfdb = next();
    else if (a === '--max-wikipedia') opts.maxWikipedia = Number(next());
    else if (a === '--max-imfdb') opts.maxImfdb = Number(next());
    else if (a === '--refresh') opts.refresh = true;
    else if (a.startsWith('--')) usage(`unknown option ${a}`);
    else rest.push(a);
  }
  if (rest.length !== 1) usage();
  opts.weapon = rest[0];
  return opts;
}

export const slugify = (s) => s.toLowerCase().replace(/&/g, ' ').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const titlePath = (t) => encodeURIComponent(t.replace(/ /g, '_')).replace(/%2F/g, '/').replace(/%3A/g, ':');
const iso = (httpDate) => (httpDate ? new Date(httpDate).toISOString().replace('.000Z', 'Z') : null);
const text = (res) => res.body.toString('utf8');

function pageInfo(html, site) {
  const rev = html.match(/"wgCurRevisionId":(\d+)/);
  const name = html.match(/"wgPageName":"((?:[^"\\]|\\.)*)"/);
  if (!rev || !name) throw new HarnessError(`${site}: the info page carries no revision id; refusing to cite an unversioned article`);
  return { revisionId: Number(rev[1]), title: JSON.parse(`"${name[1]}"`).replace(/_/g, ' ') };
}

// Raw wikitext of an article, redirects followed, with its revision id and edit time.
async function article(fetcher, base, rawUrl, infoUrl, title, site) {
  // A title may carry a section ("Series#Variant"); only the part before '#' is fetched.
  const asked = parseTitle(title);
  let current = asked.title;
  let anchor = asked.anchor;
  const redirects = [];
  for (let hop = 0; hop < 4; hop += 1) {
    const res = await fetcher.get(rawUrl(current), { okStatus: [200, 404] });
    if (res.status === 404) throw new HarnessError(`${site}: no article titled "${current}" (HTTP 404)`);
    const body = text(res);
    const target = redirectTarget(body);
    if (target) {
      redirects.push(current);
      current = target.title;
      anchor = target.anchor ?? anchor;
      continue;
    }
    if (body.trim().length < 500) throw new HarnessError(`${site}: "${current}" is empty or a stub (${body.trim().length} characters)`);
    const info = await fetcher.get(infoUrl(current));
    const { revisionId, title: canonical } = pageInfo(text(info), site);
    return {
      site,
      requested: title,
      redirects,
      anchor,
      title: canonical,
      canonicalUrl: `${base}/wiki/${titlePath(canonical)}`,
      permanentUrl: `${base}${site === 'Wikipedia' ? '/w/index.php' : '/index.php'}?title=${titlePath(canonical)}&oldid=${revisionId}`,
      revisionId,
      lastEdited: iso(res.headers['last-modified']),
      retrievedAt: res.fetchedAt,
      wikitext: body,
    };
  }
  throw new HarnessError(`${site}: too many redirects from "${title}"`);
}

async function imfdbTitle(fetcher, weapon) {
  const res = await fetcher.get(`${IMFDB}/index.php?title=${titlePath(weapon)}&action=raw`, { okStatus: [200, 404] });
  if (res.status === 200 && text(res).trim()) return weapon;
  const search = await fetcher.get(`${IMFDB}/index.php?search=${encodeURIComponent(weapon)}&title=Special%3ASearch&fulltext=1`);
  const hit = text(search).match(/mw-search-result-heading"><a href="[^"]*" title="([^"]+)"/);
  if (!hit) throw new HarnessError(`IMFDB: no article for "${weapon}" and the search found nothing`);
  console.error(`  IMFDB has no "${weapon}"; its search's first result is "${decodeEntities(hit[1])}"`);
  return decodeEntities(hit[1]);
}

function galleryFiles(wikitext) {
  const out = [];
  for (const g of wikitext.matchAll(/<gallery\b[^>]*>([\s\S]*?)<\/gallery>/gi)) {
    for (const line of g[1].split('\n')) {
      const m = line.trim().match(/^(?:(?:File|Image):)?([^|]+\.[a-z0-9]{3,4})\s*(?:\|(.*))?$/i);
      if (m) out.push({ name: normaliseFileName(m[1]), caption: m[2] ? renderInline(m[2]) : '' });
    }
  }
  return out;
}

function wikipediaImages(wp, infobox) {
  const seen = new Set();
  const list = [];
  const add = (name, caption, where) => {
    if (!name || seen.has(name) || !STILL_FORMATS.test(name)) return;
    seen.add(name);
    list.push({ name, caption, where });
  };
  if (infobox?.image) add(normaliseFileName(infobox.image.replace(/^(File|Image):/i, '')), infobox.caption ?? '', 'infobox');
  const body = stripNoise(wp.wikitext);
  for (const f of fileLinks(body)) add(f.name, f.caption, 'article');
  for (const f of galleryFiles(body)) add(f.name, f.caption, 'gallery');
  return list;
}

// Images that show the gun itself: the ones in a variant's section before its first
// Film/Television/... heading. Screen captures carry the scene, not the shape. When the
// article was asked for by section (an anchor, from the title or a redirect), only that
// section and its subsections count; otherwise a series page fills the cap with whichever
// variant comes first.
function imfdbGunImages(imfdb) {
  const body = stripNoise(imfdb.wikitext);
  const heads = headings(body);
  const lines = body.split('\n');
  const lineAt = (offset) => body.slice(0, offset).split('\n').length - 1;
  const range = imfdb.anchor ? sectionRange(body, imfdb.anchor, lines.length) : null;
  if (imfdb.anchor && !range) {
    console.error(`  IMFDB: no heading "${imfdb.anchor}" in "${imfdb.title}"; taking images from the whole article`);
  }
  const out = [];
  const seen = new Set();
  for (const f of fileLinks(body)) {
    const line = lineAt(f.at);
    if (range && (line < range.from || line >= range.to)) continue;
    const above = heads.filter((h) => h.line < line);
    const last = above[above.length - 1];
    if (last && MEDIA.test(last.title)) continue;
    if (seen.has(f.name) || !STILL_FORMATS.test(f.name)) continue;
    seen.add(f.name);
    out.push({ ...f, section: last ? last.title : '(lead)', line: lines[line] });
  }
  return out;
}

function imfdbVariants(imfdb) {
  const body = stripNoise(imfdb.wikitext);
  const heads = headings(body);
  const lines = body.split('\n');
  return heads
    .map((h, i) => ({ h, next: heads[i + 1] }))
    .filter(({ h }) => !MEDIA.test(h.title))
    .map(({ h, next }) => {
      const chunk = lines.slice(h.line + 1, next ? next.line : lines.length).join('\n');
      const images = fileLinks(chunk).length;
      return { level: h.level, title: h.title, images, notes: prose(chunk, 600) };
    });
}

function md5Path(name) {
  const file = name.replace(/ /g, '_');
  const h = createHash('md5').update(file).digest('hex');
  return `${h[0]}/${h.slice(0, 2)}/${encodeURIComponent(file)}`;
}

const cls = (name) => `(?:${name.replace(/_/g, '(?:_|&#95;)')})`;

function commonsMeta(html) {
  const grab = (re) => {
    const m = html.match(re);
    return m ? decodeEntities(m[1].replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim() : null;
  };
  const shorts = [...html.matchAll(new RegExp(`class="${cls('licensetpl_short')}"[^>]*>([^<]*)<`, 'g'))].map((m) => decodeEntities(m[1]).trim()).filter(Boolean);
  const links = [...html.matchAll(new RegExp(`class="${cls('licensetpl_link')}"[^>]*>([^<]*)<`, 'g'))].map((m) => decodeEntities(m[1]).trim()).filter(Boolean);
  const original = html.match(/class="fullMedia"><bdi[^>]*><a href="([^"?]+)/) ?? html.match(/<div class="fullMedia">\s*<p>\s*<a href="([^"?]+)/);
  const size = html.match(/class="fileInfo">\(([\d,]+) × ([\d,]+) pixels/);
  return {
    author: grab(new RegExp(`id="${cls('fileinfotpl_aut')}"[^>]*>[\\s\\S]*?</td>\\s*<td[^>]*>([\\s\\S]*?)</td>`)),
    attribution: grab(new RegExp(`class="${cls('licensetpl_attr')}"[^>]*>([\\s\\S]*?)</span>`)),
    licence: [...new Set(shorts)].join(' or ') || null,
    licenceUrls: [...new Set(links)],
    originalUrl: original ? decodeEntities(original[1]) : null,
    width: size ? Number(size[1].replace(/,/g, '')) : null,
  };
}

function thumbUrl(originalUrl, width) {
  const u = new URL(originalUrl);
  const m = u.pathname.match(/^\/wikipedia\/commons\/([0-9a-f])\/([0-9a-f]{2})\/(.+)$/);
  if (!m) return originalUrl;
  const name = m[3];
  const png = /\.svg$/i.test(name) ? '.png' : '';
  return `${u.origin}/wikipedia/commons/thumb/${m[1]}/${m[2]}/${name}/${width}px-${name}${png}`;
}

const extOf = (url, type) => {
  if (/png/.test(type)) return '.png';
  if (/gif/.test(type)) return '.gif';
  if (/webp/.test(type)) return '.webp';
  if (/jpe?g/.test(type)) return '.jpg';
  const m = url.match(/\.([a-z0-9]{3,4})$/i);
  return m ? '.' + m[1].toLowerCase() : '.bin';
};
const safeName = (s) => s.replace(/\.[a-z0-9]{3,4}$/i, '').replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);

function saveImage(dir, stem, res, url) {
  const type = res.headers['content-type'] ?? '';
  if (!type.startsWith('image/')) throw new HarnessError(`${url} answered ${type || 'no content type'}, not an image`);
  if (res.body.length < 1000) throw new HarnessError(`${url} answered only ${res.body.length} bytes`);
  const file = join(dir, stem + extOf(url, type));
  writeFileSync(file, res.body);
  return file;
}

// Commons thumbnails come only at the standard widths; 1280 is enough to trace from.
const THUMB_WIDTH = 1280;

async function fetchWikipediaImages(fetcher, list, imagesDir, max) {
  const out = [];
  const skipped = [];
  for (const img of list) {
    if (out.length >= max) { skipped.push({ ...img, why: `over the --max-wikipedia cap of ${max}` }); continue; }
    const page = `${COMMONS}/wiki/File:${titlePath(img.name)}`;
    const res = await fetcher.get(page, { okStatus: [200, 404] });
    if (res.status === 404) {
      // A file held on English Wikipedia itself is usually non-free; it is not reference
      // material anyone may keep, so it is listed and left.
      skipped.push({ ...img, why: 'not on Commons (a local, probably non-free, Wikipedia file)' });
      continue;
    }
    const meta = commonsMeta(text(res));
    if (!meta.originalUrl) throw new HarnessError(`Commons: ${page} names no original file`);
    if (!meta.licence) throw new HarnessError(`Commons: ${page} carries no machine-readable licence; refusing to download it unattributed`);
    const direct = meta.width && meta.width > THUMB_WIDTH ? thumbUrl(meta.originalUrl, THUMB_WIDTH) : meta.originalUrl;
    const got = await fetcher.get(direct);
    const n = String(out.length + 1).padStart(2, '0');
    const file = saveImage(imagesDir, `wp-${n}-${safeName(img.name)}`, got, direct);
    out.push({
      file,
      origin: 'Wikipedia (Commons)',
      name: img.name,
      placement: img.where,
      sourcePage: page,
      directUrl: direct,
      originalUrl: meta.originalUrl,
      originalWidth: meta.width,
      author: meta.author,
      attribution: meta.attribution,
      licence: meta.licence,
      licenceUrls: meta.licenceUrls,
      caption: img.caption || null,
      retrievedAt: got.fetchedAt,
    });
    console.error(`  wp ${n} ${img.name} (${meta.licence})`);
  }
  return { images: out, skipped };
}

async function fetchImfdbImages(fetcher, list, imagesDir, max) {
  const out = [];
  const skipped = [];
  for (const img of list) {
    if (out.length >= max) { skipped.push({ name: img.name, caption: img.caption, where: img.section, why: `over the --max-imfdb cap of ${max}` }); continue; }
    const page = `${IMFDB}/index.php?title=File:${titlePath(img.name)}`;
    const raw = await fetcher.get(`${page}&action=raw`, { okStatus: [200, 404] });
    const note = raw.status === 200 ? renderInline(text(raw).replace(/\[\[Category:[^\]]*\]\]/gi, '')) || null : null;
    const direct = `${IMFDB}/images/${md5Path(img.name)}`;
    const got = await fetcher.get(direct, { okStatus: [200, 404] });
    if (got.status === 404) { skipped.push({ name: img.name, caption: img.caption, where: img.section, why: `no file at ${direct}` }); continue; }
    const n = String(out.length + 1).padStart(2, '0');
    const file = saveImage(imagesDir, `imfdb-${n}-${safeName(img.name)}`, got, direct);
    out.push({
      file,
      origin: 'IMFDB',
      name: img.name,
      placement: img.section,
      sourcePage: `${IMFDB}/wiki/File:${titlePath(img.name)}`,
      directUrl: direct,
      author: null,
      filePageNote: note,
      licence: 'IMFDB media still, fair use - not a shippable asset',
      caption: img.caption || null,
      retrievedAt: got.fetchedAt,
    });
    console.error(`  imfdb ${n} ${img.name}`);
  }
  return { images: out, skipped };
}

// Which views an image shows is recorded by someone who has looked at it, in
// refs/<slug>/views.json; the harness never guesses one from a name or a caption.
function readViews(path) {
  if (!existsSync(path)) return {};
  const data = JSON.parse(readFileSync(path, 'utf8'));
  for (const [file, entry] of Object.entries(data)) {
    for (const v of entry.views ?? []) {
      if (!VIEWS.includes(v)) throw new HarnessError(`${path}: "${file}" names an unknown view "${v}" (known: ${VIEWS.join(', ')})`);
    }
  }
  return data;
}

const cell = (s) => (s ?? '').replace(/\|/g, '\\|').replace(/\n/g, ' ');

function brief({ weapon, slug, wp, imfdb, infobox, specBlock, specBlocks, rows, variants, images, skipped, views, generatedAt, outDir }) {
  const rel = (f) => relative(outDir, f);
  const W = `Wikipedia "${wp.title}", revision ${wp.revisionId} (edited ${wp.lastEdited ?? 'time not given'})`;
  const I = `IMFDB "${imfdb.title}", revision ${imfdb.revisionId} (edited ${imfdb.lastEdited ?? 'time not given'})` +
    (specBlock ? `, specification block under "${specBlock.under ?? 'the article top'}"` : ', no specification block found');
  const L = [];
  L.push(`# ${weapon}: modelling brief`, '');
  L.push(`Generated ${generatedAt} by \`node tools/weapon_research/main.mjs "${weapon}"\`. Reference material only: nothing here is a shippable asset.`, '');
  L.push('## Sources', '');
  for (const a of [wp, imfdb]) {
    const via = a.redirects.length ? ` (asked for "${a.requested}", redirected${a.anchor ? ` to section "${a.anchor}"` : ''})` : '';
    L.push(`- **${a.site}**: [${a.title}](${a.canonicalUrl})${via}, revision ${a.revisionId}, last edited ${a.lastEdited ?? 'time not given'}, retrieved ${a.retrievedAt}. Permanent link: ${a.permanentUrl}`);
  }
  L.push('');
  L.push('## Wikipedia summary', '', prose(wp.wikitext.split(/\n==[^=]/)[0], 1600) || '_The lead section has no prose._', '');
  L.push(`Source: ${W}.`, '');
  L.push('## Specification', '');
  L.push(`**[W]** ${W}, infobox.  `, `**[I]** ${I}.`, '');
  L.push('Every value is quoted as its source gives it; "absent" means the source has no such field. Where both give a figure the first figure of each is compared; both are always shown.', '');
  L.push('| Field | Wikipedia [W] | IMFDB [I] | Comparison |', '|---|---|---|---|');
  for (const r of rows) {
    L.push(`| ${r.label} | ${r.wp ? cell(r.wp.value) + ' [W]' : 'absent'} | ${r.imfdb ? cell(r.imfdb.value) + ' [I]' : 'absent'} | ${r.comparison} |`);
  }
  L.push('');
  const length = rows.find((r) => r.id === 'length');
  L.push(`Scale references to the overall length: ${[length.wp && `${length.wp.value} [W]`, length.imfdb && `${length.imfdb.value} [I]`].filter(Boolean).join(', or ') || 'neither source gives one, so the owner must supply it'}.`, '');
  if (specBlocks.length > 1) {
    L.push('### Every IMFDB specification block', '', `All from ${I.replace(/, specification block.*$/, '')}.`, '');
    for (const b of specBlocks) {
      L.push(`- **${b.under ?? 'article top'}**: ${Object.entries(b.values).map(([k, v]) => `${k}: ${v} [I]`).join('; ') || 'empty'}`);
    }
    L.push('');
  }
  L.push('## IMFDB variants and identification notes', '', `From ${I.replace(/, specification block.*$/, '')}. Image counts include screen captures.`, '');
  for (const v of variants) {
    L.push(`${'  '.repeat(Math.max(0, v.level - 1))}- **${v.title}** (${v.images} images)${v.notes ? ': ' + v.notes.replace(/\n+/g, ' ') : ''}`);
  }
  L.push('');
  L.push('## Reference images', '', '| File | Origin | Caption | Author | Licence | Source page |', '|---|---|---|---|---|---|');
  for (const im of images) {
    const author = im.author ?? (im.filePageNote ? `not stated (file page: "${im.filePageNote}")` : 'not stated');
    L.push(`| ${cell(rel(im.file))} | ${im.origin} | ${cell(im.caption) || '_none_'} | ${cell(author)} | ${cell(im.licence)} | ${im.sourcePage} |`);
  }
  L.push('');
  if (skipped.length) {
    L.push('Not downloaded:', '');
    for (const s of skipped) L.push(`- ${s.name}: ${s.why}`);
    L.push('');
  }
  L.push('## Views: what the references show', '');
  const looked = images.filter((im) => views[rel(im.file)]);
  const covered = new Map(VIEWS.map((v) => [v, []]));
  for (const im of looked) for (const v of views[rel(im.file)].views ?? []) covered.get(v).push(rel(im.file));
  L.push(`Recorded in \`refs/${slug}/views.json\` by someone who looked at each image; never read off a file name or caption. ${looked.length} of ${images.length} images have been looked at.`, '');
  L.push('| View | Covered by |', '|---|---|');
  for (const v of VIEWS) L.push(`| ${v} | ${covered.get(v).length ? covered.get(v).join(', ') : '**NOT COVERED**'} |`);
  L.push('');
  const missing = VIEWS.filter((v) => !covered.get(v).length);
  const unlooked = images.length - looked.length;
  if (unlooked) L.push(`**${unlooked} image(s) have not been looked at**, so this table is incomplete until they are.`, '');
  L.push(missing.length
    ? `**Not covered: ${missing.join(', ')}.** Ask the owner for these before the blockout (weapon-authoring needs both sides and the top or underside).`
    : 'Every one of the six views is covered by at least one image.', '');
  const threeOk = covered.get('left').length && covered.get('right').length && (covered.get('top').length || covered.get('underside').length);
  L.push(`Three-view requirement (both sides and the top or underside): **${threeOk ? 'met' : 'NOT met'}**.`, '');
  const notes = looked.filter((im) => views[rel(im.file)].note);
  if (notes.length) {
    L.push('Notes from the look:', '');
    for (const im of notes) L.push(`- ${rel(im.file)}: ${views[rel(im.file)].note}`);
    L.push('');
  }
  L.push('## Disagreements between the sources', '');
  const dis = rows.filter((r) => r.comparison.startsWith('DISAGREE'));
  L.push(...(dis.length ? dis.map((r) => `- ${r.label}: ${r.wp.value} [W] against ${r.imfdb.value} [I]. Neither is picked; ask the owner which wins.`) : ['- None in the figures compared.']), '');
  L.push('## Absent fields', '');
  L.push(`- Absent from both: ${rows.filter((r) => !r.wp && !r.imfdb).map((r) => r.label).join(', ') || 'none'}.`);
  L.push(`- Wikipedia only: ${rows.filter((r) => r.wp && !r.imfdb).map((r) => r.label).join(', ') || 'none'}.`);
  L.push(`- IMFDB only: ${rows.filter((r) => !r.wp && r.imfdb).map((r) => r.label).join(', ') || 'none'}.`, '');
  return L.join('\n');
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const slug = slugify(opts.weapon);
  if (!slug) usage('the weapon name has no letters or digits');
  const outDir = join(REPO, 'refs', slug);
  const imagesDir = join(outDir, 'images');
  mkdirSync(imagesDir, { recursive: true });
  const fetcher = new PoliteFetcher(join(outDir, 'cache'), { refresh: opts.refresh });
  console.error(`${opts.weapon} -> refs/${slug}/  (User-Agent: ${USER_AGENT})`);

  const wp = await article(fetcher, WP,
    (t) => `${WP}/wiki/${titlePath(t)}?action=raw`,
    (t) => `${WP}/wiki/${titlePath(t)}?action=info`,
    opts.wikipedia ?? opts.weapon, 'Wikipedia');
  console.error(`  Wikipedia "${wp.title}" revision ${wp.revisionId}`);
  const imfdb = await article(fetcher, IMFDB,
    (t) => `${IMFDB}/index.php?title=${titlePath(t)}&action=raw`,
    (t) => `${IMFDB}/index.php?title=${titlePath(t)}&action=info`,
    opts.imfdb ?? (await imfdbTitle(fetcher, opts.weapon)), 'IMFDB');
  console.error(`  IMFDB "${imfdb.title}" revision ${imfdb.revisionId}${imfdb.anchor ? `, section "${imfdb.anchor}"` : ''}`);

  const infobox = wikipediaInfobox(wp.wikitext);
  if (!infobox) console.error('  Wikipedia: no weapon infobox; every Wikipedia field is absent');
  const specBlocks = imfdbSpecBlocks(imfdb.wikitext);
  // The block for the section a redirect pointed at, else the article's first.
  const specBlock = (imfdb.anchor && specBlocks.find((b) => b.under === imfdb.anchor)) || specBlocks[0] || null;
  const rows = FIELDS.map((f) => {
    const w = pick(infobox, f.wp);
    const i = pick(specBlock?.values, f.imfdb);
    return { id: f.id, label: f.label, wp: w, imfdb: i, comparison: compareRow(f, w?.value, i?.value) };
  });
  if (rows.every((r) => !r.wp && !r.imfdb)) throw new HarnessError('neither article yields a single specification field');

  const wpImgs = await fetchWikipediaImages(fetcher, wikipediaImages(wp, infobox), imagesDir, opts.maxWikipedia);
  const imfImgs = await fetchImfdbImages(fetcher, imfdbGunImages(imfdb), imagesDir, opts.maxImfdb);
  const images = [...wpImgs.images, ...imfImgs.images];
  if (!images.length) throw new HarnessError('no reference image could be downloaded');

  const views = readViews(join(outDir, 'views.json'));
  const generatedAt = new Date().toISOString();
  const strip = ({ wikitext, ...rest }) => rest;
  const sources = {
    weapon: opts.weapon,
    generatedAt,
    userAgent: USER_AGENT,
    articles: { wikipedia: strip(wp), imfdb: strip(imfdb) },
    imfdbContentSignal: fetcher.robots.get('www.imfdb.org')?.contentSignal ?? null,
    images: images.map((im) => ({ ...im, file: relative(outDir, im.file) })),
    notDownloaded: [...wpImgs.skipped, ...imfImgs.skipped],
  };
  writeFileSync(join(outDir, 'sources.json'), JSON.stringify(sources, null, 2) + '\n');
  const variants = imfdbVariants(imfdb);
  writeFileSync(join(outDir, 'brief.md'), brief({
    weapon: opts.weapon, slug, wp, imfdb, infobox, specBlock, specBlocks, rows, variants, images,
    skipped: sources.notDownloaded, views, generatedAt, outDir,
  }));
  console.error(`  ${images.length} images, ${fetcher.network} network requests, ${fetcher.cached} from cache`);
  console.log(relative(REPO, join(outDir, 'brief.md')));
}

main().catch((e) => {
  console.error(`weapon_research: ${e instanceof HarnessError ? e.message : e.stack}`);
  process.exit(1);
});
