import { describe, it, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert/strict';

import { setBaseUrl, request, apiGet, apiPost, ApiError } from '../../js/services/api.js';

/**
 * Minimal fetch mock helper. Swaps global.fetch for the duration
 * of a test and restores it afterward.
 */
let originalFetch;

beforeEach(() => {
  originalFetch = global.fetch;
  setBaseUrl('http://test.local');
});

afterEach(() => {
  global.fetch = originalFetch;
});

function mockFetchOnce({ ok = true, status = 200, jsonBody = null, textBody = null }) {
  global.fetch = async () => ({
    ok,
    status,
    headers: {
      get: (name) =>
        name.toLowerCase() === 'content-type'
          ? (jsonBody !== null ? 'application/json' : 'text/plain')
          : null,
    },
    json: async () => jsonBody,
    text: async () => textBody ?? '',
  });
}

describe('request()', () => {
  it('resolves with parsed JSON on a successful response', async () => {
    mockFetchOnce({ ok: true, status: 200, jsonBody: { displacement: 4500 } });
    const result = await request('/hydrostatics/calculate', { method: 'POST', body: {} });
    assert.deepEqual(result, { displacement: 4500 });
  });

  it('throws an ApiError with the backend message on a non-OK response', async () => {
    mockFetchOnce({ ok: false, status: 422, jsonBody: { detail: 'Invalid draft value' } });

    await assert.rejects(
      () => request('/hydrostatics/calculate', { method: 'POST', body: {} }),
      (error) => {
        assert.ok(error instanceof ApiError);
        assert.equal(error.status, 422);
        assert.equal(error.message, 'Invalid draft value');
        return true;
      }
    );
  });

  it('throws a status-0 ApiError when the network request fails', async () => {
    global.fetch = async () => {
      throw new TypeError('Failed to fetch');
    };

    await assert.rejects(
      () => request('/hydrostatics/calculate'),
      (error) => {
        assert.ok(error instanceof ApiError);
        assert.equal(error.status, 0);
        return true;
      }
    );
  });

  it('serializes query params onto the request URL', async () => {
    let capturedUrl = null;
    global.fetch = async (url) => {
      capturedUrl = url;
      return {
        ok: true,
        status: 200,
        headers: { get: () => 'application/json' },
        json: async () => ({}),
      };
    };

    await apiGet('/design', { limit: 10, active: true });
    assert.ok(capturedUrl.includes('limit=10'));
    assert.ok(capturedUrl.includes('active=true'));
  });
});

describe('apiPost()', () => {
  it('sends the body as JSON with a POST method', async () => {
    let capturedOptions = null;
    global.fetch = async (url, options) => {
      capturedOptions = options;
      return {
        ok: true,
        status: 200,
        headers: { get: () => 'application/json' },
        json: async () => ({ id: 'design-1' }),
      };
    };

    const result = await apiPost('/design', { name: 'Test Design' });

    assert.equal(capturedOptions.method, 'POST');
    assert.equal(capturedOptions.headers['Content-Type'], 'application/json');
    assert.deepEqual(JSON.parse(capturedOptions.body), { name: 'Test Design' });
    assert.deepEqual(result, { id: 'design-1' });
  });
});