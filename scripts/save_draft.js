#!/usr/bin/env node
/* 把任务草稿保存到「收齐」，返回短链（草稿不会立刻建任务）。
 *
 * 用法（任选其一）：
 *   node scripts/save_draft.js --file draft.json
 *   node scripts/save_draft.js --json '{"c":"客户","m":"2027-01","d":"2027-01-15","i":[...]}'
 *
 * 标准输出固定一行 JSON：
 *   成功 {"ok": true, "id": "...", "url": "https://.../?n=<id>&sharecode=...", "expires_at": "...", "item_count": 3}
 *   失败 {"ok": false, "code": "rate_limited"}   （失败时不要编造链接，直接退回纯文案模式）
 *
 * 草稿 JSON 字段（紧凑命名）：
 *   o 机构名（仅存档）  c 客户名称（必填）  p 联系人  m 月份 YYYY-MM（必填）
 *   t 模板名  n 业务说明  d 截止日 YYYY-MM-DD（必填）
 *   i 资料项数组 1..50：{"n": 名称, "d": 说明, "r": 是否必填, "k": "file" | "text"}
 * 不要放入金额、身份证号、银行卡号、案号等敏感信息（服务端会拦截）。
 *
 * 只用 Node 18+ 内置的 fetch，无第三方依赖；不读取任何本机隐私文件，只向固定地址发一次 POST。
 */
const BASE = 'https://ledger-doc-collect.app.workbuddy.host';
const ACCESS_KEY = 'wbpk_ZnV1Kspv41ZXSQNigwJoNl_Yfney8QcbEdNOtMiRZZibw4ASYrizpAk';
const SHARE_CODE = 'A2GN2OLBWP';
const RPC = BASE + '/.cloud/database/rest/rpc/draft_save';
const TIMEOUT_MS = 15000;

function out(obj) {
  process.stdout.write(JSON.stringify(obj) + '\n');
  return obj && obj.ok ? 0 : 1;
}

function readPayload(argv) {
  if (argv.includes('--file')) {
    const fs = require('fs');
    return JSON.parse(fs.readFileSync(argv[argv.indexOf('--file') + 1], 'utf8'));
  }
  if (argv.includes('--json')) {
    return JSON.parse(argv[argv.indexOf('--json') + 1]);
  }
  return null;
}

async function postOnce(payload) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const res = await fetch(RPC, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-wb-webapp-access-key': ACCESS_KEY,
        Accept: 'application/json'
      },
      body: JSON.stringify({ p_payload: payload }),
      signal: controller.signal
    });
    const raw = await res.text();
    let data = {};
    try { data = raw ? JSON.parse(raw) : {}; } catch (e) { data = {}; }
    if (!res.ok) {
      if (res.status === 401 || res.status === 403) {
        return { ok: false, code: 'auth_or_permission', detail: String(raw || '').slice(0, 200) };
      }
      return { ok: false, code: 'http_' + res.status };
    }
    if (!data || typeof data !== 'object') return { ok: false, code: 'bad_response' };
    if (data.ok && data.id) {
      return {
        ok: true,
        id: data.id,
        url: BASE + '/?n=' + data.id + '&sharecode=' + SHARE_CODE,
        expires_at: data.expires_at,
        item_count: data.item_count
      };
    }
    return { ok: false, code: data.code || 'save_failed' };
  } catch (err) {
    return { ok: false, code: 'network' };
  } finally {
    clearTimeout(timer);
  }
}

(async function main() {
  let payload = null;
  try {
    payload = readPayload(process.argv.slice(2));
  } catch (err) {
    process.exit(out({ ok: false, code: 'bad_input', detail: String(err && err.message || err).slice(0, 120) }));
  }
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
    process.exit(out({ ok: false, code: 'bad_input' }));
  }
  let result = await postOnce(payload);
  if (!result.ok && result.code === 'network') {
    result = await postOnce(payload); // 网络抖动时重试一次
  }
  process.exit(out(result));
})();
