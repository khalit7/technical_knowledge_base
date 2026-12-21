// Lesson 6: a copy of the course world's harness/k6/read.js (unchanged below this header), mounted from this folder so
// every k6 run of this lesson uses scripts kept with the page. MODE=closed: constant-vus; MODE=open: constant-arrival-rate
// (RATE per second, evenly spaced iteration starts). k6 times each request from when it is SENT.
// Env: MODE, VUS, RATE, DURATION, QUERY, BASE (default http://app:8000).
import http from 'k6/http';
import crypto from 'k6/crypto';
const SECRET = 'world-secret-not-for-production';
const BASE = __ENV.BASE || 'http://app:8000';
const Q = __ENV.QUERY ? '?' + __ENV.QUERY : '';
const tokens = {};
function token(uid) { if (!tokens[uid]) tokens[uid] = uid + '.' + crypto.hmac('sha256', SECRET, String(uid), 'hex').slice(0, 24); return tokens[uid]; }
const scen = (__ENV.MODE || 'closed') === 'closed'
  ? { executor: 'constant-vus', vus: +(__ENV.VUS || 8), duration: __ENV.DURATION || '15s' }
  : { executor: 'constant-arrival-rate', rate: +(__ENV.RATE || 100), timeUnit: '1s', duration: __ENV.DURATION || '15s',
      preAllocatedVUs: 200, maxVUs: 2000 };
export const options = { scenarios: { read: scen }, discardResponseBodies: true };
export default function () {
  const c = 1 + Math.floor(Math.random() * 100000), uid = Math.floor((c - 1) / 10) + 1;
  http.get(`${BASE}/v1/conversations/${c}/messages${Q}`, { headers: { Authorization: 'Bearer ' + token(uid) } });
}
