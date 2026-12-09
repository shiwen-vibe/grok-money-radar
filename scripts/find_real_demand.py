#!/usr/bin/env python3
"""
Grok Money Radar: Zero-subscription demand miner for Reddit, YouTube, TinyFish & HN.
Uses only Python standard library. Reads MONID_API_KEY from environment (never hardcode keys).
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

SELLER_SPAM_TERMS = [
    "i built", "we built", "i'm building", "our tool", "our platform",
    "check out my", "would anyone be interested in", "full disclosure",
    "book a demo", "affiliate", "top 10", "use my code", "launch waitlist",
    "price:", "delivery:", "classifieds", "opened the waitlist",
]
FREEBIE_ONLY_TERMS = [
    "100% free forever", "free forever", "cracked", "pirated",
    "do not message me for links", "made my paid", "completely free",
    "9 of these 11 are free",
]
GIANT_SKIP_TERMS = [
    "youtube tv", "netflix", "disney+", "comcast", "verizon", "at&t",
    "spectrum internet", "full photoshop replacement", "replace aws",
    "alternative to adobe for real professional",
]
PAY_ANCHOR_RE = re.compile(r"(?:\$|€|£|¥|₱|₹)\s?\d+(?:\.\d+)?(?:\s?/\s?(?:mo|month|yr|year))?|\b\d+x\s+increase\b", re.I)
BUY_INTENT_TERMS = [
    "alternative", "price increase", "price hike", "too expensive", "cancel",
    "canceling", "cancelled", "switching", "willing to pay", "worth paying",
    "would pay", "stuck on", "formula", "template", "ready to go",
]


def monid_post(api_key: str, provider: str, endpoint: str, payload: dict, is_qp: bool = False, timeout: int = 45):
    body = {
        "provider": provider,
        "endpoint": endpoint,
        "input": {"queryParams": payload} if is_qp else {"body": payload},
    }
    req = urllib.request.Request(
        "https://api.monid.ai/v1/run",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "GrokMoneyRadar/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return -1, str(e)


def fetch_hn_public(query: str, limit: int = 6):
    u = f"https://hn.algolia.com/api/v1/search_by_date?query={urllib.parse.quote(query)}&tags=story&hitsPerPage={limit}"
    req = urllib.request.Request(u, headers={"User-Agent": "GrokMoneyRadar/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            hits = json.loads(r.read().decode("utf-8")).get("hits", [])
            return [
                {
                    "source": "HackerNews",
                    "title": h.get("title") or "",
                    "snippet": (h.get("story_text") or "")[:240],
                    "url": h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}",
                    "engagement": h.get("num_comments") or 0,
                }
                for h in hits
            ]
    except Exception:
        return []


def score_item(item: dict) -> tuple[str, int, str]:
    blob = f"{item.get('title', '')} {item.get('snippet', '')}".lower()
    for term in SELLER_SPAM_TERMS:
        if term in blob:
            return "DROP_SELLER", 0, f"命中同行软文词: {term}"
    for term in GIANT_SKIP_TERMS:
        if term in blob:
            return "DROP_GIANT", 0, f"普通人接不住的大盘子: {term}"
    for term in FREEBIE_ONLY_TERMS:
        if term in blob:
            return "DROP_FREEBIE", 0, f"纯免费白嫖帖: {term}"

    score = 0
    reasons = []
    if PAY_ANCHOR_RE.search(blob):
        score += 3
        reasons.append("含明确价格/涨价锚点(+3)")
    intent_hits = [t for t in BUY_INTENT_TERMS if t in blob]
    if intent_hits:
        score += min(4, 2 + len(intent_hits))
        reasons.append(f"付费/求助词:{','.join(intent_hits[:2])}")
    eng = int(item.get("engagement") or 0)
    if eng >= 15:
        score += 2
        reasons.append(f"真实互动={eng}(+2)")
    elif eng >= 5:
        score += 1
        reasons.append(f"互动={eng}(+1)")

    verdict = "KEEP" if score >= 5 else "DROP_LOW"
    return verdict, min(score, 10), "；".join(reasons) or "信号偏弱"


def normalize_short_query(q: str) -> str:
    # Fix pitfall: sft /free/reddit/search returns 404 on 4+ word queries
    words = q.strip().split()
    return " ".join(words[:2]) if len(words) > 2 else q.strip()


def load_seen(path: str) -> set[str]:
    if path and os.path.exists(path):
        try:
            data = json.load(open(path, encoding="utf-8"))
            return set(data.get("urls", []))
        except Exception:
            return set()
    return set()


def save_seen(path: str, urls: set[str]):
    if not path:
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"urls": sorted(urls)}, f, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser(description="Find real paid demand across free social APIs ($0.00)")
    ap.add_argument("--keywords", default="notion template,adobe alternative", help="Comma-separated search phrases")
    ap.add_argument("--input-json", help="Offline mode: filter previously harvested JSON evidence")
    ap.add_argument("--grok-file", help="Optional text file exported from Grok free web X search")
    ap.add_argument("--seen-file", default="", help="Optional seen.json path for cross-day deduplication")
    ap.add_argument("--max-calls", type=int, default=12, help="Hard cap on free API calls per run (default: 12)")
    ap.add_argument("--out", default="radar_report.md", help="Output markdown report path")
    args = ap.parse_args()

    t0 = time.time()
    raw_items = []
    api_calls = 0

    if args.input_json and os.path.exists(args.input_json):
        data = json.load(open(args.input_json, encoding="utf-8"))
        for entry in data:
            resp = entry.get("response")
            if not isinstance(resp, dict):
                continue
            out = resp.get("output") or {}
            rows = out.get("posts") or out.get("videos") or out.get("results") or []
            for r in rows:
                body_txt = r.get("text") or r.get("snippet") or r.get("selftext") or r.get("description") or ""
                raw_items.append({
                    "source": entry.get("tag", "monid"),
                    "title": r.get("title") or r.get("name") or "",
                    "snippet": body_txt[:300],
                    "url": r.get("url") or r.get("permalink") or "",
                    "engagement": r.get("numComments") or r.get("comments") or r.get("views") or 0,
                })
    else:
        api_key = os.environ.get("MONID_API_KEY", "").strip()
        kws = [k.strip() for k in args.keywords.split(",") if k.strip()][:4]
        if not api_key:
            print(
                "[WARN] MONID_API_KEY 未设置，已跳过 Reddit/YouTube 免费接口，仅拉取 HackerNews 公开源（请先设置环境变量 MONID_API_KEY）。",
                file=sys.stderr,
            )
        if api_key:
            for kw in kws:
                if api_calls >= args.max_calls:
                    break
                short_kw = normalize_short_query(kw)
                st, res = monid_post(api_key, "sft", "/free/reddit/search", {"query": short_kw, "limit": 8})
                api_calls += 1
                posts = (res.get("output") or {}).get("posts", []) if isinstance(res, dict) else []
                if (st != 200 or not posts) and api_calls < args.max_calls:
                    # Auto-fallback to hidden free TinyFish search when social endpoint errors or returns empty
                    st2, res2 = monid_post(
                        api_key, "tinyfish", "/free/search",
                        {"query": kw, "include_domains": "reddit.com"}, is_qp=True,
                    )
                    api_calls += 1
                    posts = (res2.get("output") or {}).get("results", []) if isinstance(res2, dict) else []
                for p in posts:
                    body_txt = p.get("text") or p.get("snippet") or p.get("selftext") or p.get("description") or ""
                    raw_items.append({
                        "source": "Reddit",
                        "title": p.get("title") or "",
                        "snippet": body_txt[:300],
                        "url": p.get("url") or p.get("permalink") or "",
                        "engagement": p.get("numComments") or p.get("comments") or 0,
                    })
                # Also pull YouTube search signals within the same free --max-calls budget
                if api_calls < args.max_calls:
                    st_yt, res_yt = monid_post(api_key, "sft", "/free/youtube/search", {"query": short_kw, "limit": 5})
                    api_calls += 1
                    videos = (res_yt.get("output") or {}).get("videos", []) if (st_yt == 200 and isinstance(res_yt, dict)) else []
                    for v in videos:
                        v_txt = v.get("description") or v.get("snippet") or ""
                        raw_items.append({
                            "source": "YouTube",
                            "title": v.get("title") or "",
                            "snippet": v_txt[:300],
                            "url": v.get("url") or (f"https://www.youtube.com/watch?v={v.get('id')}" if v.get("id") else ""),
                            "engagement": v.get("views") or v.get("comments") or 0,
                        })
        for kw in kws[:2]:
            raw_items.extend(fetch_hn_public(kw, limit=4))

    if args.grok_file and os.path.exists(args.grok_file):
        for idx, line in enumerate(open(args.grok_file, encoding="utf-8"), start=1):
            s = line.strip()
            if len(s) > 20:
                raw_items.append({"source": "Grok_X", "title": s[:120], "snippet": s, "url": f"(Grok X export #{idx})", "engagement": 20})

    prior_seen = load_seen(args.seen_file)
    seen_urls = set()
    kept, drops = [], {"DROP_SELLER": 0, "DROP_GIANT": 0, "DROP_FREEBIE": 0, "DROP_LOW": 0, "DROP_SEEN": 0}
    for it in raw_items:
        u = it.get("url") or it.get("title")
        if u in seen_urls:
            continue
        seen_urls.add(u)
        if u in prior_seen:
            drops["DROP_SEEN"] += 1
            continue
        verdict, sc, reason = score_item(it)
        if verdict == "KEEP":
            kept.append({**it, "score": sc, "reason": reason})
        else:
            drops[verdict] += 1

    if args.seen_file:
        save_seen(args.seen_file, prior_seen | seen_urls)

    kept.sort(key=lambda x: (-x["score"], -int(x.get("engagement") or 0)))
    elapsed = round(time.time() - t0, 2)

    mode_note = "离线过滤实采样本" if (args.input_json and os.path.exists(args.input_json)) else f"免费调用 `{api_calls}` 次 / 上限 `{args.max_calls}`"
    lines = [
        "# Grok Money Radar 筛选简报",
        "",
        f"> 扫描原始线索 `{len(seen_urls)}` 条｜踢掉同行广告 `{drops['DROP_SELLER']}` 条、大项目 `{drops['DROP_GIANT']}` 条、纯白嫖 `{drops['DROP_FREEBIE']}` 条、弱信号 `{drops['DROP_LOW']}` 条｜**精选留存 `{len(kept)}` 条**｜耗时 `{elapsed}s`｜费用 `$0.00`（{mode_note}）",
        "",
        "| 分数 | 来源 | 原帖标题 | 命中信号 | 原始链接 |",
        "|---:|---|---|---|---|",
    ]
    for k in kept[:15]:
        t_clean = k["title"].replace("|", "/").replace("\n", " ")[:68]
        lines.append(f"| **{k['score']}** | {k['source']} | {t_clean} | {k['reason']} | {k['url']} |")

    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"OK | raw={len(seen_urls)} | kept={len(kept)} | drops={drops} | calls={api_calls} | cost=$0.00 | elapsed={elapsed}s -> {args.out}")


if __name__ == "__main__":
    main()
