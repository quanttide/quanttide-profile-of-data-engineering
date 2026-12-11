#!/usr/bin/env python3
"""PSID 变量可用性采集——第 1 步：三路可达性探测（blueprint.md）。

官网直连被挡是环境事实，记「被挡」；存档旁路可用时解析检索页枚举
（文件类型、年份轴）。只用标准库，输出 JSON。
"""
import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
HEADERS = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/pdf,*/*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

PROBES = [
    ("psidonline-home", "https://psidonline.isr.umich.edu/"),
    ("simba-home", "https://simba.isr.umich.edu/"),
    ("varsearch", "https://simba.isr.umich.edu/DC/s.aspx"),
]
ARCHIVES = [
    ("userguide", "https://psidonline.isr.umich.edu/data/Documentation/UserGuide2023.pdf"),
    ("varsearch-form", "https://simba.isr.umich.edu/DC/s.aspx"),
]


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers=HEADERS)
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read()
        return resp.status, body, int((time.monotonic() - t0) * 1000)


def fetch_retry(url, timeout=25, retries=4):
    """存档侧专用：429/5xx 退避重试，官网侧不重试（被挡也是结论）。"""
    delay = 10
    last = None
    for _ in range(retries):
        try:
            return fetch(url, timeout=timeout)
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(delay)
                delay *= 2
                continue
            raise
    raise last


def verdict(status):
    if status == 200:
        return "reachable"
    if status in (403, 429, 567):
        return "blocked"
    return "failed"


def probe(url):
    try:
        status, _, ms = fetch(url)
        return {"url": url, "status": status, "elapsed_ms": ms,
                "verdict": verdict(status)}
    except urllib.error.HTTPError as exc:
        return {"url": url, "status": exc.code, "elapsed_ms": None,
                "verdict": verdict(exc.code), "detail": str(exc.reason)}
    except Exception as exc:  # 超时、DNS 失败都算 failed，与 blocked 分开
        return {"url": url, "status": None, "verdict": "failed",
                "detail": f"{type(exc).__name__}: {exc}"}


def wayback_snapshot(source_url):
    api = ("http://archive.org/wayback/available?url="
           + urllib.parse.quote(source_url, safe=""))
    try:
        status, body, _ = fetch_retry(api, timeout=20)
        if status != 200:
            return None
        closest = json.loads(body).get("archived_snapshots", {}).get("closest")
        return closest or None
    except Exception:
        return None


def parse_varsearch(html):
    text = html.decode("utf-8", errors="ignore")
    file_types = re.findall(r'dlFileType_lblType_\d+"[^>]*>([^<]+)', text)
    # 复选框是自闭合标签，年份文本在纯文本层
    stripped = re.sub(r"<script.*?</script>", "", text, flags=re.S | re.I)
    stripped = re.sub(r"<[^>]+>", "\n", stripped)
    years = sorted({int(line) for line in (l.strip() for l in stripped.split("\n"))
                    if re.fullmatch(r"(19|20)\d{2}", line) and 1968 <= int(line) <= 2024})
    return {
        "file_types": [t.strip() for t in file_types],
        "file_type_count": len(file_types),
        "years": years,
        "year_count": len(years),
    }


def main():
    ap = argparse.ArgumentParser(description="PSID 三路可达性探测")
    ap.add_argument("--out", help="结果 JSON 写入路径")
    ap.add_argument("--stdout", action="store_true", help="结果打印到标准输出")
    args = ap.parse_args()

    result = {
        "recipe": "psid-variable-coverage",
        "step": "reachability-probe",
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "probes": [],
        "archives": [],
        "parsed": None,
    }

    for name, url in PROBES:
        entry = {"name": name}
        entry.update(probe(url))
        result["probes"].append(entry)

    for name, source_url in ARCHIVES:
        snap = wayback_snapshot(source_url)
        entry = {"name": name, "source_url": source_url}
        if not snap:
            entry.update({"verdict": "failed", "detail": "no archived snapshot"})
            result["archives"].append(entry)
            continue
        raw_url = snap["url"].replace("/web/", "/web/", 1)
        ts = snap.get("timestamp", "")
        raw_url = re.sub(rf"/web/\d+/", f"/web/{ts}id_/", raw_url)
        try:
            status, body, _ = fetch_retry(raw_url, timeout=40)
            entry.update({"snapshot_url": raw_url, "timestamp": ts,
                          "status": status, "bytes": len(body),
                          "sha256": hashlib.sha256(body).hexdigest(),
                          "verdict": verdict(status)})
            if name == "varsearch-form" and status == 200:
                result["parsed"] = parse_varsearch(body)
        except Exception as exc:
            entry.update({"snapshot_url": raw_url, "verdict": "failed",
                          "detail": f"{type(exc).__name__}: {exc}"})
        result["archives"].append(entry)

    official = "blocked" if all(
        p["verdict"] == "blocked" for p in result["probes"]) else "mixed"
    archive_ok = any(a["verdict"] == "reachable" for a in result["archives"])
    result["summary"] = {
        "official": official,
        "archive": "reachable" if archive_ok else "failed",
        "note": ("官网直连被挡是环境事实，不是配方能力缺陷；"
                 "存档旁路可用时按存档口径取材。"),
    }

    payload = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(payload)
        print(f"已写 {args.out}", file=sys.stderr)
    if args.stdout or not args.out:
        sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
