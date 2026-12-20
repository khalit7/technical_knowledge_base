// k6 on the app's read path: GET the latest messages of a random seeded conversation as its owner.
// Closed loop (MODE=closed, VUS users, each sends its next request when the last returns) or open loop with evenly spaced
// arrivals (MODE=open, RATE per second; k6's constant-arrival-rate). k6 times each request from when it is SENT, not from
// when it was due, so the world's own open-loop generator (harness/world.py run_open) is the one used for queueing curves.
// Env: MODE, VUS, RATE, DURATION (e.g. 15s), QUERY (extra query string, e.g. burn_ms=4), BASE (default http://app:8000).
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
