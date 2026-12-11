#!/usr/bin/env python3
"""按单元的 samples/cpi-monthly-index.json 绘 CPI 月度折线，输出 samples/chart.svg。

只用标准库，不装任何绘图包：本机没有 matplotlib，为一张图引依赖不值。
数据变了重跑即可，图不单独维护。

    python3 processors/draw_chart.py

几个刻意的画法：
- 纵轴不从 0 起。指数只在 100.2–101.3 之间波动，从 0 起会压成一条顶端的平线，
  看不出形状；起点取数据两端各留白，让折线占满纵向空间。
- 100 画成虚线基准：它表示「与上年同月持平」，是读涨跌的分界，不是普通网格线。
- 局部低点的数值标签放点下方，否则会压在折线上。
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SAMPLES = ROOT / "samples"
FONT = "'Noto Serif CJK SC','Noto Sans CJK SC',serif"
W, H = 1040, 620
L, R, T, B = 78, 34, 112, 108
BASELINE = 100.0


def load():
    data = json.loads((SAMPLES / "cpi-monthly-index.json").read_text(encoding="utf-8"))
    points = data["series"]
    return data, points


def draw(data, points) -> str:
    periods = [p["period"] for p in points]
    values = [p["value"] for p in points]
    pw, ph = W - L - R, H - T - B

    # 纵轴范围：数据两端各留半格，避免点贴边
    low, high = min(values), max(values)
    ymin = round(min(low - 0.4, BASELINE - 0.2), 1)
    ymax = round(high + 0.3, 1)

    def x_of(i):
        return L + pw / 2 if len(points) == 1 else L + pw * i / (len(points) - 1)

    def y_of(v):
        return T + ph * (ymax - v) / (ymax - ymin)

    svg = []
    add = svg.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    indicator = points[0]["indicator"] if points else "居民消费价格指数"
    add(f'<text x="{L}" y="52" font-family="{FONT}" font-size="27" fill="#16181d">{indicator}</text>')
    add(
        f'<text x="{L}" y="82" font-family="{FONT}" font-size="15" fill="#5b626d">'
        f'{points[0]["unit"]} · {periods[0]} 至 {periods[-1]} · {len(points)} 期</text>'
    )

    # 网格与纵轴刻度：0.3 一格
    tick = ymin
    while tick <= ymax + 1e-9:
        y = y_of(tick)
        on_base = abs(tick - BASELINE) < 1e-9
        stroke = "#8d94a1" if on_base else "#c9ced8"
        dash = "" if on_base else ' stroke-dasharray="3 4"'
        add(f'<line x1="{L}" y1="{y:.1f}" x2="{L + pw}" y2="{y:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>')
        add(
            f'<text x="{L - 12}" y="{y + 5:.1f}" text-anchor="end" font-family="{FONT}" '
            f'font-size="14" fill="#5b626d">{tick:g}</text>'
        )
        tick = round(tick + 0.3, 1)

    add(
        f'<text x="{L + pw}" y="{y_of(BASELINE) - 8:.1f}" text-anchor="end" font-family="{FONT}" '
        f'font-size="13" fill="#8d94a1">{BASELINE:g} = 与上年同月持平</text>'
    )

    line = " ".join(f'{x_of(i):.1f},{y_of(v):.1f}' for i, v in enumerate(values))
    add(f'<polygon points="{L},{y_of(ymin):.1f} {line} {L + pw},{y_of(ymin):.1f}" fill="#1f6feb" opacity="0.07"/>')
    add(f'<polyline points="{line}" fill="none" stroke="#1f6feb" stroke-width="2.6" stroke-linejoin="round"/>')

    for i, v in enumerate(values):
        x, y = x_of(i), y_of(v)
        prev = values[i - 1] if i > 0 else None
        nxt = values[i + 1] if i < len(values) - 1 else None
        local_low = (prev is None or prev >= v) and (nxt is None or nxt >= v)
        label_y = y + 26 if local_low else y - 14
        add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.6" fill="#ffffff" stroke="#1f6feb" stroke-width="2.4"/>')
        add(
            f'<text x="{x:.1f}" y="{label_y:.1f}" text-anchor="middle" font-family="{FONT}" '
            f'font-size="13.5" fill="#16181d">{v:g}</text>'
        )

    add(f'<line x1="{L}" y1="{T + ph}" x2="{L + pw}" y2="{T + ph}" stroke="#c9ced8" stroke-width="1"/>')
    for i, period in enumerate(periods):
        add(
            f'<text x="{x_of(i):.1f}" y="{T + ph + 26}" text-anchor="middle" font-family="{FONT}" '
            f'font-size="13" fill="#5b626d">{period}</text>'
        )

    add(f'<line x1="{L}" y1="{H - 40}" x2="{L + pw}" y2="{H - 40}" stroke="#e5e8ee" stroke-width="1"/>')
    add(
        f'<text x="{L}" y="{H - 16}" font-family="{FONT}" font-size="12.5" fill="#8d94a1">'
        f'来源：{points[0]["source"]} · 采集于 {data["collected_at"]}</text>'
    )
    add("</svg>")
    return "\n".join(svg)


def main():
    data, points = load()
    if not points:
        raise SystemExit("cpi-monthly-index.json 里没有序列点，不画空图")
    out = SAMPLES / "chart.svg"
    out.write_text(draw(data, points), encoding="utf-8")
    print(f"已写 {out.name}：{len(points)} 期，{points[0]['value']:g}–{max(p['value'] for p in points):g}")


if __name__ == "__main__":
    main()
