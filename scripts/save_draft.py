#!/usr/bin/env python3
"""把任务草稿保存到「收齐」，返回短链（草稿不会立刻建任务）。

用法（任选其一）：
  python3 scripts/save_draft.py --file draft.json
  python3 scripts/save_draft.py --json '{"c":"客户","m":"2027-01","d":"2027-01-15","i":[...]}'
  cat draft.json | python3 scripts/save_draft.py --stdin

标准输出固定一行 JSON：
  成功 {"ok": true, "id": "...", "url": "https://.../?n=<id>&sharecode=...", "expires_at": "...", "item_count": 3}
  失败 {"ok": false, "code": "rate_limited"}   （失败时不要编造链接，直接退回纯文案模式）

草稿 JSON 字段（紧凑命名）：
  o 机构名（仅存档）  c 客户名称（必填）  p 联系人  m 月份 YYYY-MM（必填）
  t 模板名  n 业务说明  d 截止日 YYYY-MM-DD（必填）
  i 资料项数组 1..50：{"n": 名称, "d": 说明, "r": 是否必填, "k": "file" | "text"}
不要放入金额、身份证号、银行卡号、案号等敏感信息（服务端会拦截）。

只用 Python 标准库，无第三方依赖。脚本不读取任何本机隐私文件，只向固定地址发一次 POST。
"""
import json
import sys
import urllib.error
import urllib.request

BASE = "https://ledger-doc-collect.app.workbuddy.host"
ACCESS_KEY = "wbpk_ZnV1Kspv41ZXSQNigwJoNl_Yfney8QcbEdNOtMiRZZibw4ASYrizpAk"
SHARE_CODE = "A2GN2OLBWP"
RPC = BASE + "/.cloud/database/rest/rpc/draft_save"
TIMEOUT = 15


def out(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    return 0 if obj.get("ok") else 1


def read_payload(argv):
    if "--file" in argv:
        path = argv[argv.index("--file") + 1]
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    if "--json" in argv:
        return json.loads(argv[argv.index("--json") + 1])
    if "--stdin" in argv:
        return json.loads(sys.stdin.read())
    raise SystemExit('{"ok": false, "code": "no_input"}')


def main():
    argv = sys.argv[1:]
    try:
        payload = read_payload(argv)
    except SystemExit as exc:
        sys.stdout.write(str(exc) + "\n")
        return 1
    except Exception as exc:  # 输入不是合法 JSON
        return out({"ok": False, "code": "bad_input", "detail": str(exc)[:120]})

    if not isinstance(payload, dict):
        return out({"ok": False, "code": "bad_input"})

    body = json.dumps({"p_payload": payload}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        RPC,
        data=body,
        headers={
            "Content-Type": "application/json",
            "x-wb-webapp-access-key": ACCESS_KEY,
            "Accept": "application/json",
        },
        method="POST",
    )

    last_code = "network"
    for _attempt in range(2):  # 网络抖动时重试一次
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                raw = resp.read().decode("utf-8", "replace")
            data = json.loads(raw) if raw else {}
            if not isinstance(data, dict):
                return out({"ok": False, "code": "bad_response"})
            if data.get("ok") and data.get("id"):
                return out({
                    "ok": True,
                    "id": data["id"],
                    "url": "%s/?n=%s&sharecode=%s" % (BASE, data["id"], SHARE_CODE),
                    "expires_at": data.get("expires_at"),
                    "item_count": data.get("item_count"),
                })
            return out({"ok": False, "code": data.get("code") or "save_failed"})
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", "replace")[:200]
            except Exception:
                pass
            if exc.code in (401, 403):
                return out({"ok": False, "code": "auth_or_permission", "detail": detail})
            last_code = "http_%s" % exc.code
        except Exception:
            last_code = "network"

    return out({"ok": False, "code": last_code})


if __name__ == "__main__":
    sys.exit(main())
