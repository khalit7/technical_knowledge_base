// Lesson 6: k6 as most load tests are written, a CLOSED loop of paced users. constant-vus: VUS users, each sending a
// read of a random seeded conversation, waiting for the answer, then sleeping out the rest of its interval
// (VUS / RATE seconds) so the total aims at RATE reads a second. A late answer is not caught up: the user simply
// sends its next read at once. k6 times each request from when it is SENT (http_req_duration).
// Env: VUS, RATE, DURATION (e.g. 60s), QUERY (e.g. burn_ms=4), BASE (default http://app:8000).
import http from 'k6/http';
import crypto from 'k6/crypto';
import { sleep } from 'k6';
const SECRET = 'world-secret-not-for-production';
const BASE = __ENV.BASE || 'http://app:8000';
const Q = __ENV.QUERY ? '?' + __ENV.QUERY : '';
const VUS = +(__ENV.VUS || 10), RATE = +(__ENV.RATE || 100), GAP = VUS / RATE;
const tokens = {};
function token(uid) { if (!tokens[uid]) tokens[uid] = uid + '.' + crypto.hmac('sha256', SECRET, String(uid), 'hex').slice(0, 24); return tokens[uid]; }
export const options = { scenarios: { read: { executor: 'constant-vus', vus: VUS, duration: __ENV.DURATION || '60s' } },
                         discardResponseBodies: true };
export default function () {
  const t0 = Date.now();
  const c = 1 + Math.floor(Math.random() * 100000), uid = Math.floor((c - 1) / 10) + 1;
  http.get(`${BASE}/v1/conversations/${c}/messages${Q}`, { headers: { Authorization: 'Bearer ' + token(uid) } });
  const left = GAP - (Date.now() - t0) / 1000;
  if (left > 0) sleep(left);
}
