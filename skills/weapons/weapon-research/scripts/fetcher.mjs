// Every request the harness makes goes through here: one at a time, at least a
// second apart per host (longer if robots.txt asks), robots.txt checked first, and
// every answer kept under the weapon's cache/ so a re-run asks nobody anything.

import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import https from 'node:https';
import { join } from 'node:path';
import { Robots } from './robots.mjs';

export const PRODUCT = 'TangoDownWeaponResearch';
export const USER_AGENT = `${PRODUCT}/1.0 (reference research for modelling weapons in the Tango Down game; ` +
  'https://github.com/tomaytotomato/tango-down; one request at a time, at least 1 s apart per host)';
const MIN_GAP_MS = 1100;
const TIMEOUT_MS = 60000;
const MAX_REDIRECTS = 5;

export class HarnessError extends Error {}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// node:https rather than the built-in fetch: IMFDB's Cloudflare answered fetch with a
// challenge while the same User-Agent over node:https and curl was served (checked
// 30 November 2026). The cause was not established; nothing here imitates a browser.
function httpsGet(url) {
  return new Promise((resolveGet, reject) => {
    const req = https.get(url, { headers: { 'user-agent': USER_AGENT, accept: '*/*' }, timeout: TIMEOUT_MS }, (res) => {
      const chunks = [];
      res.on('data', (c) => chunks.push(c));
      res.on('end', () => resolveGet({ status: res.statusCode, headers: res.headers, body: Buffer.concat(chunks) }));
      res.on('error', reject);
    });
    req.on('timeout', () => req.destroy(new HarnessError(`timed out after ${TIMEOUT_MS / 1000} s: ${url}`)));
    req.on('error', reject);
  });
}

export class PoliteFetcher {
  constructor(cacheDir, { refresh = false, log = (m) => console.error(m) } = {}) {
    this.cacheDir = cacheDir;
    this.refresh = refresh;
    this.log = log;
    this.lastAt = new Map();
    this.robots = new Map();
    this.chain = Promise.resolve();
    this.network = 0;
    this.cached = 0;
  }

  cachePaths(url) {
    const host = new URL(url).host;
    const key = createHash('sha1').update(url).digest('hex');
    const dir = join(this.cacheDir, host);
    return { dir, body: join(dir, key + '.body'), meta: join(dir, key + '.json') };
  }

  readCache(url) {
    if (this.refresh) return null;
    const p = this.cachePaths(url);
    if (!existsSync(p.meta) || !existsSync(p.body)) return null;
    const meta = JSON.parse(readFileSync(p.meta, 'utf8'));
    return { ...meta, body: readFileSync(p.body), fromCache: true };
  }

  writeCache(url, res) {
    const p = this.cachePaths(url);
    mkdirSync(p.dir, { recursive: true });
    writeFileSync(p.body, res.body);
    const { body, fromCache, ...meta } = res;
    writeFileSync(p.meta, JSON.stringify(meta, null, 2) + '\n');
  }

  // Serialised so that two callers can never have requests in flight together.
  get(url, opts = {}) {
    const run = this.chain.then(() => this.getNow(url, opts));
    this.chain = run.catch(() => {});
    return run;
  }

  async getNow(url, { okStatus = [200], skipRobots = false } = {}) {
    const hit = this.readCache(url);
    if (hit) {
      this.cached += 1;
      if (!okStatus.includes(hit.status)) throw new HarnessError(`HTTP ${hit.status} for ${url} (cached)`);
      return hit;
    }
    let current = url;
    for (let hop = 0; hop <= MAX_REDIRECTS; hop += 1) {
      if (!skipRobots) await this.checkRobots(current);
      const res = await this.request(current);
      if ([301, 302, 303, 307, 308].includes(res.status) && res.headers.location) {
        current = new URL(res.headers.location, current).href;
        continue;
      }
      const out = { ...res, url, finalUrl: current, fromCache: false };
      // 404 is cached too: a page that is not there should fail the same way next run.
      if (res.status === 200 || res.status === 404) this.writeCache(url, out);
      if (!okStatus.includes(res.status)) throw new HarnessError(`HTTP ${res.status} for ${current}`);
      return out;
    }
    throw new HarnessError(`more than ${MAX_REDIRECTS} redirects from ${url}`);
  }

  async request(url, retried = false) {
    const host = new URL(url).host;
    const robots = this.robots.get(host);
    const gap = Math.max(MIN_GAP_MS, robots?.crawlDelay ? robots.crawlDelay * 1000 : 0);
    const wait = (this.lastAt.get(host) ?? 0) + gap - Date.now();
    if (wait > 0) await sleep(wait);
    this.lastAt.set(host, Date.now());
    this.network += 1;
    const fetchedAt = new Date().toISOString();
    const r = await httpsGet(url);
    const body = r.body;
    const headers = {};
    for (const k of ['content-type', 'last-modified', 'location', 'retry-after', 'cf-mitigated']) {
      const v = r.headers[k];
      if (v) headers[k] = Array.isArray(v) ? v.join(', ') : v;
    }
    const challenged = headers['cf-mitigated'] === 'challenge' ||
      ([403, 503].includes(r.status) && body.toString('utf8', 0, 4000).includes('Just a moment'));
    if (challenged) {
      throw new HarnessError(`${host} answered ${url} with a Cloudflare challenge (HTTP ${r.status}); ` +
        'this is a blocker, not something to work around');
    }
    if ((r.status === 429 || r.status === 503) && !retried) {
      const after = Number(headers['retry-after']);
      if (Number.isFinite(after) && after <= 60) {
        this.log(`  ${host} asked us to wait ${after} s; waiting once`);
        await sleep(after * 1000);
        return this.request(url, true);
      }
    }
    this.lastAt.set(host, Date.now());
    return { status: r.status, headers, fetchedAt, body };
  }

  async robotsFor(origin) {
    const host = new URL(origin).host;
    if (this.robots.has(host)) return this.robots.get(host);
    const url = `https://${host}/robots.txt`;
    const res = await this.getNow(url, { okStatus: [200, 404], skipRobots: true });
    if (res.status >= 500) throw new HarnessError(`robots.txt at ${host} answered ${res.status}; not fetching from it`);
    const robots = new Robots(res.status === 200 ? res.body.toString('utf8') : '', PRODUCT);
    this.robots.set(host, robots);
    return robots;
  }

  async checkRobots(url) {
    const u = new URL(url);
    const robots = await this.robotsFor(u.origin);
    if (!robots.allows(u.pathname + u.search)) {
      throw new HarnessError(`robots.txt at ${u.host} disallows ${u.pathname}${u.search}; not fetching it`);
    }
  }
}
