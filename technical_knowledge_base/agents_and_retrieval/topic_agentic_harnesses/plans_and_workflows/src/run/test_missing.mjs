// The printed lines of section 8 with made-up answers (no agents): the file whose agent failed (null) or gave an empty text must be named. usage: node src/run/test_missing.mjs
import fs from 'node:fs';
const code = fs.readFileSync(new URL('./missing.js', import.meta.url), 'utf8'), said = [];
const run = new Function('found', 'audits', 'log', code), files = ['a.ts', 'b.ts', 'c.ts'];
const r = run({ files }, ['ok', null, 'no check'], t => said.push(t)), all = run({ files }, ['x', 'y', 'z'], t => said.push(t));
const blank = run({ files }, ['x', '', 'z'], t => said.push(t));
const ok = blank.missing.join() === 'b.ts' && blank.answers.length === 2 && r.missing.join() === 'b.ts' && r.answers.length === 2 && said.length === 2 && said[0] === 'No answer for: b.ts' && all.missing.length === 0 && all.answers.length === 3;
console.log(ok ? 'missing.js: as described' : 'missing.js: WRONG ' + JSON.stringify([r, all, said])); process.exit(ok ? 0 : 1);
