import http from 'k6/http';
import { check } from 'k6';

const BASE = __ENV.BASE_URL || 'http://localhost:8000';
const RATE = Number(__ENV.RATE || 1);
const DURATION = __ENV.DURATION || '30s';

export const options = {
  scenarios: {
    heavy: {
      executor: 'constant-arrival-rate',
      rate: RATE,
      timeUnit: '1s',
      duration: DURATION,
      preAllocatedVUs: 40,
      maxVUs: 200,
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
  },
};

export function setup() {
  const res = http.post(`${BASE}/api/auth/login`, JSON.stringify({
    username: 'user0',
    password: 'demo',
  }), { headers: { 'Content-Type': 'application/json' } });

  if (res.status !== 200) {
    throw new Error(`Login failed: ${res.status} ${res.body}`);
  }

  // Достаем заголовок Set-Cookie и оставляем только "session=..."
  const cookieHeader = res.headers['Set-Cookie'].split(';')[0];
  return { cookieHeader: cookieHeader };
}

export default function (data) {
  const params = { headers: { Cookie: data.cookieHeader } };
  const res = http.get(`${BASE}/api/summary`, params);
  check(res, { 'GET summary ok': (r) => r.status === 200 });
}