import http from 'k6/http';
import { check } from 'k6';

const BASE = __ENV.BASE_URL || 'http://localhost:8000';
const RATE = Number(__ENV.RATE || 2);
const DURATION = __ENV.DURATION || '30s';

export const options = {
  scenarios: {
    mixed: {
      executor: 'constant-arrival-rate',
      rate: RATE,
      timeUnit: '1s',
      duration: DURATION,
      preAllocatedVUs: 20,
      maxVUs: 100,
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

  // Просто передадим куки как строку в заголовке
  const cookieHeader = res.headers['Set-Cookie'];

  // Получаем список ID заявок для последующих запросов
  const ticketsRes = http.get(`${BASE}/api/tickets?page=1&size=100`, {
    headers: { Cookie: cookieHeader.split(';')[0] },
  });

  let ticketIds = [];
  if (ticketsRes.status === 200) {
    ticketIds = ticketsRes.json('items').map(t => t.id);
  }

  return { cookieHeader: cookieHeader.split(';')[0], ticketIds: ticketIds };
}

function isExpected(r) {
  return r.status === 200 || r.status === 201 || r.status === 204 || r.status === 404 || r.status === 422;
}

export default function (data) {
  const params = { headers: { Cookie: data.cookieHeader } };
  const jsonParams = { headers: { Cookie: data.cookieHeader, 'Content-Type': 'application/json' } };

  const r = Math.random() * 100;

  let res;

  if (r < 40) {
    res = http.get(`${BASE}/api/tickets?page=1&size=20`, params);
    check(res, { 'GET tickets ok': isExpected });
  } else if (r < 65) {
    if (data.ticketIds.length > 0) {
      const id = data.ticketIds[Math.floor(Math.random() * data.ticketIds.length)];
      res = http.get(`${BASE}/api/tickets/${id}`, params);
      check(res, { 'GET ticket by id ok': isExpected });
    }
  } else if (r < 80) {
    res = http.get(`${BASE}/api/summary`, params);
    check(res, { 'GET summary ok': isExpected });
  } else if (r < 90) {
    res = http.post(`${BASE}/api/tickets`, JSON.stringify({
      title: 'Load test ticket',
      body: 'Created by k6',
      category_id: 6,
    }), jsonParams);
    check(res, { 'POST ticket ok': isExpected });
  } else if (r < 95) {
    if (data.ticketIds.length > 0) {
      const id = data.ticketIds[Math.floor(Math.random() * data.ticketIds.length)];
      res = http.patch(`${BASE}/api/tickets/${id}/status`, JSON.stringify({ status: 'in_progress' }), jsonParams);
      check(res, { 'PATCH status ok': isExpected });
    }
  } else {
    if (data.ticketIds.length > 0) {
      const id = data.ticketIds[Math.floor(Math.random() * data.ticketIds.length)];
      res = http.post(`${BASE}/api/tickets/${id}/comment`, JSON.stringify({ body: 'k6 comment' }), jsonParams);
      check(res, { 'POST comment ok': isExpected });
    }
  }
}