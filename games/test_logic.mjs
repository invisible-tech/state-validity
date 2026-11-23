#!/usr/bin/env node
// Smoke test for the four game pages and the landing page. Dependency-free; run with `node games/test_logic.mjs` from the repository root
// (or from anywhere: paths are resolved from this file).
//
// For each page it (1) checks that the page is self-contained (no http, no src=, no <link>), (2) loads the script
// between the LOGIC-BEGIN and LOGIC-END markers in a fresh sandbox, (3) asserts the curated values the pages and
// games/README.md state, and (4) compares the page's exact solver with a brute force on small random instances.
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const here = dirname(fileURLToPath(import.meta.url));
let failures = 0;
function check(cond, msg) { console.log((cond ? 'ok   ' : 'FAIL ') + msg); if (!cond) failures++; }

function loadLogic(slug) {
  const html = readFileSync(join(here, slug, 'index.html'), 'utf8');
  check(!/https?:/i.test(html), `${slug}: no http reference`);
  check(!/\bsrc=/i.test(html), `${slug}: no src= attribute`);
  check(!/<link\b/i.test(html), `${slug}: no <link> element`);
  const m = html.match(/\/\* LOGIC-BEGIN \*\/([\s\S]*?)\/\* LOGIC-END \*\//);
  check(!!m, `${slug}: LOGIC block found`);
  if (!m) return null;   // the page's checks that need its logic are skipped; the other pages still run
  const ctx = vm.createContext({ Map, Set, Math, Number, Array, Object, Infinity });
  const names = [...m[1].matchAll(/^function\s+(\w+)/gm)].map(x => x[1]);   // every top-level function of the block
  vm.runInContext(m[1] + '\nthis.__exports = {' + names.join(',') + '};', ctx);
  return ctx.__exports;
}

// ---------------------------------------------------------------- Twin Echo Relay: curated 102 vs 101 at K <= 4
echo: {
  const g = loadLogic('twin-echo-relay');
  if (!g) break echo;
  const cur = g.curatedInstance();
  check(g.solveExact(cur).best === 102, 'twin-echo-relay: full search on the curated instance is 102');
  for (let K = 1; K <= 4; K++) check(g.solveShortlist(cur, K).best === 101, `twin-echo-relay: shortlist K=${K} returns 101`);
  for (let K = 5; K <= 6; K++) check(g.solveShortlist(cur, K).best === 102, `twin-echo-relay: shortlist K=${K} returns 102`);
  // brute force: every subsequence, legal by whyIllegal, over small random instances
  let agree = 0, total = 0;
  for (let seed = 1; seed <= 40; seed++) {
    const cp = g.randomInstance(seed, 8);
    let best = 0;
    for (let mask = 0; mask < 1 << cp.length; mask++) {
      const picks = []; let ok = true;
      for (let i = 0; i < cp.length && ok; i++) if (mask >> i & 1) { if (g.whyIllegal(cp, picks, i) !== null) ok = false; else picks.push(i); }
      if (ok) best = Math.max(best, g.planScore(cp, picks));
    }
    total++; if (g.solveExact(cp).best === best) agree++;
  }
  check(agree === total, `twin-echo-relay: exact solver agrees with brute force on ${agree} of ${total} random instances (N = 8)`);
}

// ---------------------------------------------------------------- Twin Archive Audit: curated 15 vs 19
archive: {
  const g = loadLogic('twin-archive-audit');
  if (!g) break archive;
  const cur = g.curatedInstance();
  check(g.solveExact(cur.rows, cur.D).cost === 15, 'twin-archive-audit: full search on the curated instance is 15');
  check(g.solveNearSighted(cur.rows, cur.D).cost === 19, 'twin-archive-audit: near-sighted program on the curated instance is 19');
  // Cross-check against the paper's own witness when the package is present: the page's exact solver must return the
  // comparison value recorded in package/programs/QbzoN8J/expected.txt (the program's recorded output is in output.txt).
  try {
    const wit = readFileSync(join(here, '..', 'package', 'programs', 'QbzoN8J', 'witness.in'), 'utf8').trim().split('\n');
    const expected = readFileSync(join(here, '..', 'package', 'programs', 'QbzoN8J', 'expected.txt'), 'utf8').trim().split('\n').pop().split(' ').pop();
    const rows = [wit[2], wit[3]].map(l => l.trim().split(/\s+/).map(Number));
    check(String(g.solveExact(rows, +wit[1]).cost) === expected, `twin-archive-audit: exact solver on the paper's QbzoN8J witness returns the package's comparison value (${expected})`);
  } catch (e) {
    console.log('skip twin-archive-audit: package witness not present (' + e.code + ')');
  }
  // The page's "two plans that look the same" comparison: after the idle first move and after the parked first move
  // (row 2: swap slots 4 and 5, wipe the block now in slot 5) round 1 costs 5 and slot 2 shows 3 and 5 in both,
  // but the best finishes with that first move fixed are 19 and 15.
  {
    const n = cur.rows[0].length, moves = [null];
    for (let b = 0; b < 2; b++) for (let j = 0; j + 1 < n; j++) for (let e = 0; e < 2; e++) moves.push({ b, j, e });
    const bestAfter = first => {
      let best = Infinity; const plan = new Array(n).fill(null); plan[0] = first;
      (function rec(t) {
        if (t === n) { const c = g.planCost(cur.rows, cur.D, plan); if (c >= 0 && c < best) best = c; return; }
        for (const m of moves) { plan[t] = m; rec(t + 1); }
      })(1);
      return best;
    };
    const parked = { b: 1, j: 3, e: 1 };
    const after = first => first ? g.applyMove(cur.rows, first, cur.D) : cur.rows;
    check(g.roundCost(after(null), 0) === 5 && g.roundCost(after(parked), 0) === 5, 'twin-archive-audit: round 1 costs 5 after the idle and the parked first move');
    check([0, 1].every(b => [3, 5].includes(after(null)[b][1]) && [3, 5].includes(after(parked)[b][1])) && after(null)[0][1] + after(null)[1][1] === 8 && after(parked)[0][1] + after(parked)[1][1] === 8, 'twin-archive-audit: slot 2 shows the values 3 and 5 after both first moves');
    check(bestAfter(null) === 19, 'twin-archive-audit: best finish after the idle first move is 19');
    check(bestAfter(parked) === 15, 'twin-archive-audit: best finish after the parked first move is 15');
  }
  // brute force without memoization: enumerate every move sequence for n = 3 (13 options per round)
  function brute(rows, D) {
    const n = rows[0].length, moves = [null];
    for (let b = 0; b < 2; b++) for (let j = 0; j + 1 < n; j++) for (let e = 0; e < 2; e++) moves.push({ b, j, e });
    let best = Infinity;
    const plan = new Array(n).fill(null);
    (function rec(t) {
      if (t === n) { const c = g.planCost(rows, D, plan); if (c >= 0 && c < best) best = c; return; }
      for (const m of moves) { plan[t] = m; rec(t + 1); }
    })(0);
    return best;
  }
  let agree = 0, total = 0;
  for (let seed = 1; seed <= 30; seed++) {
    const rows = g.randomInstance(seed, 3, 9);
    total++; if (g.solveExact(rows, 9).cost === brute(rows, 9)) agree++;
  }
  check(agree === total, `twin-archive-audit: exact solver agrees with brute force on ${agree} of ${total} random instances (n = 3)`);
}

// ---------------------------------------------------------------- Genetic Research: curated 1036 vs 1035 at K <= 7
genetic: {
  const g = loadLogic('genetic-research');
  if (!g) break genetic;
  const cur = g.curatedTree(3);
  check(g.solveExact(cur).best === 1036, 'genetic-research: full search on the curated tree is 1036');
  check(g.solveShortlist(cur, 7).best === 1035, 'genetic-research: shortlist K=7 (the page default) returns 1035');
  for (let K = 1; K <= 7; K++) check(g.solveShortlist(cur, K).best < 1036, `genetic-research: shortlist K=${K} returns less than the full search`);
  for (let K = 8; K <= 9; K++) check(g.solveShortlist(cur, K).best === 1036, `genetic-research: shortlist K=${K} returns 1036`);
  let agree = 0, total = 0;
  for (let seed = 1; seed <= 40; seed++) {
    const t = g.randomTree(seed, 9, 3);
    let best = -1;
    for (let mask = 0; mask < 1 << t.parent.length; mask++) {
      const chosen = new Set(); for (let i = 0; i < t.parent.length; i++) if (mask >> i & 1) chosen.add(i);
      if (g.isIndependent(t, chosen)) best = Math.max(best, g.scoreOf(t, chosen));
    }
    total++; if (g.solveExact(t).best === best) agree++;
  }
  check(agree === total, `genetic-research: exact solver agrees with brute force on ${agree} of ${total} random trees (N = 9)`);
}

// ---------------------------------------------------------------- Ember and Fuse: legal best 432, invalid five-module update 492
ember: {
  const g = loadLogic('ember-and-fuse');
  if (!g) break ember;
  const samples = [
    { modules: [{ H: 6, D: 7, G: 4 }, { H: 14, D: 6, G: 0 }, { H: 10, D: -2, G: 6 }], s: 1, want: 132 },
    { modules: [{ H: 18, D: 9, G: 6 }, { H: -5, D: -2, G: 4 }, { H: 16, D: -1, G: 0 }], s: 3, want: 75 },
    { modules: [{ H: 3, D: 3, G: 3 }, { H: 10, D: 8, G: 5 }, { H: 14, D: 9, G: 6 }, { H: 18, D: 3, G: 4 }], s: 0, want: 135 },
  ];
  samples.forEach((c, i) => check(g.solveEmberExact(c.modules, c.s).best === c.want, `ember-and-fuse: simulation reproduces the task statement's sample ${i + 1} (${c.want})`));
  const d = g.demoEmber();
  check(d.optimum.checked === 20, 'ember-and-fuse: the miniature has 20 legal three-module choices, all checked');
  check(d.optimum.best === 432 && [...d.optimum.picks].join() === '3,4,5', 'ember-and-fuse: the best legal choice is modules D, E and F, worth 432');
  check(d.invalid.length === 5 && d.invalidScore === 492 && d.invalidScore > d.optimum.best, 'ember-and-fuse: the invalid five-module update scores 492, above the legal best');
  check(g.chooseIndices(d.modules.length, 3).every(c => g.simulateEmber(d.modules, c).score <= d.optimum.best), 'ember-and-fuse: no legal three-module choice scores above 432');
  let threw = false; try { g.simulateEmber(d.modules, [0, 0, 1]); } catch (e) { threw = true; }
  check(threw, 'ember-and-fuse: selecting a module twice is rejected');
}

// ---------------------------------------------------------------- Landing page: self-contained, links to all four games
landing: {
  const html = readFileSync(join(here, 'index.html'), 'utf8');
  // The one external reference allowed is an ordinary link to the repository; nothing is loaded from anywhere.
  const external = html.match(/https?:[^\s"'<>)]*/gi) || [];
  check(external.every(u => u === 'https://github.com/invisible-tech/state-validity'), 'index: the only external reference is the link to the repository');
  check(!/\bsrc=/i.test(html) && !/<link\b/i.test(html), 'index: landing page loads nothing external');
  const hrefs = [...html.matchAll(/href="([^"#]+)"/g)].map(m => m[1]);
  const slugs = ['twin-echo-relay', 'genetic-research', 'twin-archive-audit', 'ember-and-fuse'];
  check(slugs.every(s => hrefs.includes(s + '/index.html')), 'index: links to all four game pages');
  check(hrefs.filter(h => !/^https?:/.test(h)).every(h => existsSync(join(here, h))), 'index: every relative link target exists');
}

console.log(failures ? `RESULT: ${failures} FAILED` : 'RESULT: REPRODUCED (all game checks passed)');
process.exit(failures ? 1 : 0);
