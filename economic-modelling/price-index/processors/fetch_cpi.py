#!/usr/bin/env python3
"""取 CPI 月度序列，写单元的 datasets/cpi-monthly-index.json。

只用标准库：

    python3 processors/fetch_cpi.py            # 写 datasets/cpi-monthly-index.json
    python3 processors/fetch_cpi.py --out /tmp/x.json

与 provider 里那条采集器同一套取数与解析口径，区别只在这里是独立脚本、不依赖服务：
接口参数、期别取法、原始值保留字面量、来源标注都必须一致，否则两边数据对不上。

取数来源是东方财富数据中心的转载库。原始发布方是国家统计局的「国家数据」平台，
但它的取数接口对非白名单来源一律 403（网宿 WAF，reason:UrlACL，无头浏览器同样被挡），
所以走转载链路。来源标注写全「国家统计局（东方财富数据中心转载）」，不写成官方直取。
"""

import argparse
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_OUT = ROOT / "datasets" / "cpi-monthly-index.json"
API = "https://datacenter-web.eastmoney.com/api/data/v1/get"
REPORT = "RPT_ECONOMY_CPI"
SOURCE = "国家统计局（东方财富数据中心转载）"
UNIT = "上年同月=100"
INDICATOR = "居民消费价格指数（全国，同比）"
WINDOW = 12
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"


def request_url(page_size=WINDOW):
    query = urllib.parse.urlencode(
        {
            "reportName": REPORT,
            "columns": "ALL",
            "pageNumber": 1,
            "pageSize": page_size,
            "sortColumns": "REPORT_DATE",
            "sortTypes": -1,
        }
    )
    return f"{API}?{query}"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        if resp.status != 200:
            raise SystemExit(f"取数接口返回 {resp.status}：这一轮没拿到数据")
        raw = resp.read().decode("utf-8")
    # parse_float=str 保住接口返回的数字字面量："100.6" 不会被改成 100.6 再格式化回去
    return json.loads(raw, parse_float=str)


def parse(payload):
    if not payload.get("success"):
        # 接口把失败原因放在 message 里，照原话带出来，不改写成笼统的"取数失败"
        raise SystemExit(f"接口没有返回数据：{payload.get('message') or 'result 为空'}")

    result = payload.get("result") or {}
    rows = result.get("data") or []
    if not rows:
        raise SystemExit("result.data 为空：报表名或参数可能不对")

    points = []
    for row in rows:
        period = (row.get("REPORT_DATE") or "")[:7]
        raw_value = row.get("NATIONAL_BASE")
        if len(period) != 7 or raw_value in (None, ""):
            continue
        try:
            value = float(raw_value)
        except ValueError:
            continue
        points.append(
            {
                "period": period,
                "indicator": INDICATOR,
                "value": value,
                "unit": UNIT,
                "source": SOURCE,
                "raw": str(raw_value),
            }
        )
    if not points:
        raise SystemExit("没有解析出可用期别与数值")
    points.sort(key=lambda p: p["period"])
    return points


def main():
    ap = argparse.ArgumentParser(description="取 CPI 月度序列写 dataset.json")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="输出路径，默认单元的 datasets/cpi-monthly-index.json")
    ap.add_argument("--stdout", action="store_true", help="打到标准输出，不写文件（数据云按此约定调用）")
    args = ap.parse_args()

    url = request_url()
    points = parse(fetch(url))
    dataset = {
        "recipe": "cpi-monthly-index",
        "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "keywords": [REPORT],
        "count": len(points),
        "records": [],
        "series": points,
    }
    text = json.dumps(dataset, ensure_ascii=False, indent=2) + "\n"
    if args.stdout:
        # 数据云按「入口脚本把结果 JSON 打到 stdout」的约定调用，不落文件
        print(text, end="")
        return
    out = Path(args.out)
    out.write_text(text, encoding="utf-8")
    print(f"已写 {out}：{len(points)} 期，{points[0]['period']} 至 {points[-1]['period']}")


if __name__ == "__main__":
    main()
