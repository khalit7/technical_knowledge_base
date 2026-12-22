// k6, closed loop: VUS users follow links as fast as they are answered. ONE=1: all of them the same link; otherwise a random one of 100,000.
import http from 'k6/http';
import { SharedArray } from 'k6/data';
const codes = new SharedArray('codes', () => JSON.parse(open('/data/codes.json')));
export const options = { scenarios: { c: { executor: 'constant-vus', vus: +__ENV.VUS, duration: __ENV.DURATION } }, discardResponseBodies: true, maxRedirects: 0 };
export default function () {
  const c = __ENV.ONE === '1' ? codes[0] : codes[Math.floor(Math.random() * codes.length)];
  http.get('http://links:8000/' + c, { tags: { name: 'a link' } });
}
