// A small robots.txt reader (RFC 9309): groups, longest-match Allow/Disallow with
// * and $ wildcards, and Crawl-delay. Written here rather than pulled from npm because
// the harness takes no dependencies; it needs only what the three sites publish.

export function parseRobots(text) {
  const groups = [];
  let current = null;
  let lastWasAgent = false;
  for (const raw of text.replace(/^\uFEFF/, '').split(/\r?\n/)) {
    const line = raw.replace(/#.*/, '').trim();
    if (!line) continue;
    const m = line.match(/^([A-Za-z-]+)\s*:\s*(.*)$/);
    if (!m) continue;
    const field = m[1].toLowerCase();
    const value = m[2].trim();
    if (field === 'user-agent') {
      // Consecutive User-agent lines share one group; a rule line closes the list.
      if (!current || !lastWasAgent) {
        current = { agents: [], rules: [], crawlDelay: null, contentSignal: null };
        groups.push(current);
      }
      current.agents.push(value.toLowerCase());
      lastWasAgent = true;
      continue;
    }
    lastWasAgent = false;
    if (!current) continue;
    if (field === 'allow' || field === 'disallow') {
      // An empty Disallow means "allow everything", which is the same as no rule.
      if (value) current.rules.push({ allow: field === 'allow', pattern: value });
    } else if (field === 'crawl-delay') {
      const n = Number(value);
      if (Number.isFinite(n)) current.crawlDelay = n;
    } else if (field === 'content-signal') {
      current.contentSignal = value;
    }
  }
  return groups;
}

function decode(s) {
  try {
    return decodeURIComponent(s);
  } catch {
    return s;
  }
}

function toRegex(pattern) {
  const anchored = pattern.endsWith('$');
  const body = (anchored ? pattern.slice(0, -1) : pattern)
    .split('*')
    .map((part) => part.replace(/[.+?^${}()|[\]\\]/g, '\\$&'))
    .join('.*');
  return new RegExp('^' + body + (anchored ? '$' : ''));
}

export class Robots {
  constructor(text, productToken) {
    const token = productToken.toLowerCase();
    const groups = parseRobots(text);
    const specific = groups.filter((g) => g.agents.some((a) => a !== '*' && token.includes(a)));
    const chosen = specific.length ? specific : groups.filter((g) => g.agents.includes('*'));
    this.rules = chosen.flatMap((g) => g.rules).map((r) => ({ ...r, re: toRegex(decode(r.pattern)) }));
    const delays = chosen.map((g) => g.crawlDelay).filter((d) => d !== null);
    this.crawlDelay = delays.length ? Math.max(...delays) : null;
    const signals = chosen.map((g) => g.contentSignal).filter(Boolean);
    this.contentSignal = signals.length ? signals.join('; ') : null;
  }

  allows(pathAndQuery) {
    const path = decode(pathAndQuery);
    let best = null;
    for (const rule of this.rules) {
      if (!rule.re.test(path)) continue;
      const len = rule.pattern.length;
      // Longest pattern wins; on a tie Allow wins, as RFC 9309 asks.
      if (!best || len > best.len || (len === best.len && rule.allow)) best = { len, allow: rule.allow };
    }
    return best ? best.allow : true;
  }
}
