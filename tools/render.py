"""Yomi slip renderer for the Telegram chat.

Based on yomi-slip-generator.py (Drive folder "07 Signal slip templates (final)").
Differences: the badge image is optional, percentages may carry one decimal,
and there is a "list" slip for The Top Ten.

Usage: python3 render.py <badge png or "-"> <output png> <json file>
"""
import sys, json, base64, os
import cairosvg

badge, out, d = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding="utf-8"))
K = "#0E0E0E"; P = "#F3EFE6"; Y = "#F2C230"; S = "#6B6B6B"; LINE = "#C9C3B5"
BR = "'Bricolage Grotesque ExtraBold','Bricolage Grotesque'"
MO = "'IBM Plex Mono Medm','IBM Plex Mono Medium','IBM Plex Mono'"
MS = "'IBM Plex Mono SmBld','IBM Plex Mono SemiBold','IBM Plex Mono'"
b64 = base64.b64encode(open(badge, "rb").read()).decode() if badge != "-" and os.path.exists(badge) else None
W = 1080; x0, x1 = 90, 990; y0 = 70; pad = 56; L = x0 + pad; R = x1 - pad


def band(p):
    return (("#2FBF71", "BANKER") if p >= 80 else ("#9BD14B", "STRONG") if p >= 70 else
            ("#F2C230", "LEAN") if p >= 60 else ("#F28C28", "COIN FLIP") if p >= 50 else ("#E5483A", "DON'T"))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def t(x, y, txt, size, fam=MO, fill=K, anchor="start", ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}">{esc(txt)}</text>')


def dash(y):
    return (f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{LINE}" stroke-width="3" '
            f'stroke-dasharray="4 10" stroke-linecap="round"/>')


def img(cx, cy, s, rot=8):
    if not b64:
        return ""
    return (f'<g transform="rotate({rot} {cx} {cy})"><image x="{cx-s/2}" y="{cy-s/2}" width="{s}" height="{s}" '
            f'href="data:image/png;base64,{b64}" xlink:href="data:image/png;base64,{b64}"/></g>')


def fit(txt, size, width):
    return min(size, int(width / (len(txt) * 0.55)))


def pct_txt(p):
    return f"{int(p)}%"  # whole number, rounded down; the record keeps the exact figure


def stamp(cx, cy, txt, won, maxw=760):
    col = Y if won else P; size = fit(txt, 74, maxw - 90); w = len(txt) * size * 0.56 + 90
    return (f'<g transform="rotate(-3 {cx} {cy})"><rect x="{cx-w/2}" y="{cy-52}" width="{w}" height="104" rx="16" fill="{K}"/>'
            f'<rect x="{cx-w/2+8}" y="{cy-44}" width="{w-16}" height="88" rx="10" fill="none" stroke="{col}" stroke-width="4"/>'
            + t(cx, cy + size * 0.34, txt, size, BR, col, "middle", -1) + '</g>')


def strip(y, label, big, dots, note=None):
    o = [f'<rect x="{L}" y="{y}" width="{R-L}" height="112" rx="18" fill="{K}"/>',
         t(L + 28, y + 46, label, 20, MO, "#B9B3A5", ls=3), t(L + 28, y + 90, big, 40, BR, P, ls=-1)]
    n = len(dots); gap = min(46, int(470 / max(n, 1))); r = min(15, gap * 0.34); sx = R - 34 - (n - 1) * gap
    for i, v in enumerate(dots):
        cx = sx + i * gap; cy = y + (48 if note else 56)
        if v == 1:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{Y}"/>')
        elif v == 2:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r-2}" fill="none" stroke="{P}" stroke-width="4"/>')
        elif v == 3:
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{r-2}" fill="none" stroke="#5A5A5A" stroke-width="3"/>')
        else:
            o.append(f'<path d="M{cx-r+3} {cy-r+3} L{cx+r-3} {cy+r-3} M{cx+r-3} {cy-r+3} L{cx-r+3} {cy+r-3}" '
                     f'stroke="#8F8F8F" stroke-width="5" stroke-linecap="round"/>')
    if note:
        o.append(t(R - 28, y + 92, note, 18, MO, "#B9B3A5", "end", 1))
    return o


res = d.get("result"); body = []; kind = d.get("type", "single")
body += [f'<rect x="{L}" y="232" width="{len(d["cat"])*19+44}" height="46" rx="23" fill="{K}"/>',
         t(L + 22, 263, d["cat"], 22, MS, P, ls=4), t(R, 263, d["date"], 22, MO, S, "end", 1)]

if d.get("risk"):
    mx0 = L + len(d["cat"]) * 19 + 44 + 26
    for i in range(3):
        cx = mx0 + i * 34
        body.append(f'<circle cx="{cx}" cy="255" r="11" fill="{K if i < d["risk"] else "none"}" stroke="{K}" stroke-width="3"/>')

if kind == "single":
    sz = fit("v " + d["away"] if len(d["away"]) + 2 > len(d["home"]) else d["home"], 78, R - L)
    body += [t(L, 300 + sz, d["home"], sz, BR, K, ls=-2), t(L, 300 + sz * 2.02, "v " + d["away"], sz, BR, K, ls=-2),
             t(L, 300 + sz * 2.02 + 46, f"{d['comp']} · {d['ko']}", 23, MO, S, ls=1)]
    y = 300 + sz * 2.02 + 84; ny = y; body.append(dash(y))
    body += [t(L, y + 74, d["call"], fit(d["call"], 50, 470), BR, K, ls=-1),
             t(R, y + 74, ("FT " + res["score"]) if res else "@ " + d["price"], 44, MS, K, "end")]
    if res:
        body.append(t(R, y + 112, "@ " + d["price"], 22, MO, S, "end"))
    y += 128 if res else 108; col, name = band(d["pct"])
    body += [f'<rect x="{L}" y="{y}" width="{R-L}" height="290" rx="26" fill="{col}"/>',
             t(L + 34, y + 212, pct_txt(d["pct"]), 228, BR, K, ls=-8),
             t(L + 40, y + 262, f"So {100-int(d['pct'])}% says we’re wrong.", 22, MS, K), img(R - 128, y + 128, 270)]
    y += 290
    if d.get("closing") and not res:
        cs = min(44, min(fit(x, 44, R - L) for x in d["closing"]))
        for i, x in enumerate(d["closing"]):
            body.append(t(L, y + 70 + i * (cs + 8), x, cs, BR, K, ls=-1))
        y += 40 + len(d["closing"]) * (cs + 8)
    y -= 290
    y += 290

elif kind == "acca":
    legs = d["legs"]; n = len(legs)
    nm = d.get("title") or {2: "The Double.", 3: "The Treble.", 4: "The Four-fold.", 5: "The Five-fold."}.get(n, f"The {n}-fold.")
    body += [t(L, 372, nm, 84, BR, K, ls=-3)]; y = 410; ny = y; body.append(dash(y)); y += 14
    for l in legs:
        ti = f"{l['home']} v {l['away']}"; col, _ = band(l["pct"])
        ptxt = pct_txt(l["pct"])
        body += [t(L, y + 52, ti, fit(ti, 38, R - L - 200), BR, K, ls=-1),
                 t(L, y + 92, l["call"] + " @ " + l["price"] + (f"  ·  FT {l['score']}" if res else (f"  ·  {l['ko']}" if l.get("ko") else "")), 23, MO, S),
                 f'<rect x="{R-168}" y="{y+12}" width="168" height="92" rx="16" fill="{col}"/>',
                 t(R - 84, y + 80, ptxt, 58, BR, K, "middle", -2)]
        if res:
            mx, my = R - 4, y + 16
            body.append(f'<circle cx="{mx}" cy="{my}" r="22" fill="{K}" stroke="{P}" stroke-width="5"/>')
            body.append(f'<path d="M{mx-11} {my+1} L{mx-3} {my+9} L{mx+12} {my-9}" fill="none" stroke="{Y}" stroke-width="6" '
                        f'stroke-linecap="round" stroke-linejoin="round"/>' if l["won"] else
                        f'<path d="M{mx-9} {my-9} L{mx+9} {my+9} M{mx+9} {my-9} L{mx-9} {my+9}" fill="none" stroke="{P}" '
                        f'stroke-width="6" stroke-linecap="round"/>')
        y += 118
    body += [dash(y + 4), t(L, y + 62, "COMBINED", 22, MO, S, ls=3), t(R, y + 66, "@ " + d["price"], 44, MS, K, "end")]; y += 92
    if not res:
        w = {2: "Both", 3: "All three", 4: "All four", 5: "All five"}.get(n, "All")
        lines = d.get("closing") or [f"{w} have to land.", "That’s the hard part."]
        cw = (R - L - 200) if b64 else (R - L)
        cs = min(44, min(fit(x, 44, cw) for x in lines))
        for i, x in enumerate(lines):
            body.append(t(L, y + 62 + i * (cs + 8), x, cs, BR, K, ls=-1))
        body.append(img(R - 92, y + 86, 172)); y += 46 + len(lines) * (cs + 8)

elif kind == "list":
    # The Top Ten: ranked rows, each with its own percentage chip. No combined price.
    body += [t(L, 372, d["title"], 84, BR, K, ls=-3)]; y = 410; ny = y; body.append(dash(y)); y += 10
    for i, r in enumerate(d["rows"], 1):
        col, _ = band(r["pct"]); ptxt = pct_txt(r["pct"])
        body += [t(L, y + 58, f"{i:02d}", 26, MS, S, ls=1),
                 t(L + 62, y + 54, r["pick"] + (" †" if r.get("flag") else ""), fit(r["pick"], 40, 400), BR, K, ls=-1),
                 t(L + 62, y + 90, r["sub"], 21, MO, S),
                 f'<rect x="{R-150}" y="{y+18}" width="150" height="76" rx="14" fill="{col}"/>',
                 t(R - 75, y + 71, ptxt, 40, BR, K, "middle", -1),
                 t(R - 172, y + 52, "@ " + r["price"], 26, MS, K, "end")]
        y += 108
        if i < len(d["rows"]):
            body.append(f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{LINE}" stroke-width="2"/>')
    body.append(dash(y + 6)); y += 20
    if any(r.get("flag") for r in d["rows"]):
        body.append(t(L, y + 34, "† players listed out", 20, MO, S, ls=1)); y += 34
    if d.get("line"):
        body += [t(L, y + 62, d["line"], fit(d["line"], 44, R - L), BR, K, ls=-1)]; y += 80

elif kind == "guide":
    # Pinned explainer: what each post is.
    body += [t(L, 372, d["title"], 84, BR, K, ls=-3)]; y = 410; ny = y; body.append(dash(y)); y += 14
    for i, r in enumerate(d["rows"]):
        body.append(t(L, y + 62, r["name"], 46, BR, K, ls=-1))
        from PIL import ImageFont
        _f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "BricolageGrotesque-ExtraBold.ttf"), 46)
        nx = L + _f.getlength(r["name"]) - len(r["name"]) + 30
        for j in range(r.get("dots", 0)):
            body.append(f'<circle cx="{nx + j*32}" cy="{y+46}" r="10" fill="{K}"/>')
        if r.get("when"):
            body.append(t(R, y + 58, r["when"], 20, MO, S, "end", 2))
        body.append(t(L, y + 104, r["desc"], fit(r["desc"], 24, R - L) if len(r["desc"]) * 14.4 > R - L else 24, MO, S))
        y += 136
        if i < len(d["rows"]) - 1:
            body.append(f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{LINE}" stroke-width="2"/>')
    body.append(dash(y + 6)); y += 26
    box = 60 + len(d["lines"]) * 54
    body.append(f'<rect x="{L}" y="{y}" width="{R-L}" height="{box}" rx="22" fill="{Y}"/>')
    for i, x in enumerate(d["lines"]):
        body.append(t(L + 32, y + 68 + i * 54, x, min(42, fit(x, 42, R - L - 64)), BR, K, ls=-1))
    y += box

elif kind == "nothing":
    body += [t(L, 372, d["title"], 84, BR, K, ls=-3)]; y = 410; ny = y; body.append(dash(y)); y += 30
    cs = min(48, min(fit(x, 48, R - L) for x in d["lines"]))
    for i, x in enumerate(d["lines"]):
        body.append(t(L, y + 60 + i * (cs + 10), x, cs, BR, K, ls=-1))
    y += 50 + len(d["lines"]) * (cs + 10)

else:
    body += [t(L, 372, d["title"], 84, BR, K, ls=-3)]; y = 410; ny = y; body.append(dash(y))
    body += [t(L, y + 250, d["score"], 280, BR, K, ls=-8), img(R - 130, y + 150, 270), t(L + 6, y + 300, "CALLED – MISSED", 22, MS, S, ls=4)]; y += 340
    body.append(dash(y))
    for i, (a, b) in enumerate(d["rows"]):
        body += [t(L, y + 62 + i * 56, a, 24, MO, S, ls=3), t(R, y + 64 + i * 56, b, 36, MS, K, "end")]
    y += 30 + len(d["rows"]) * 56; res = None

if res and d.get("sticker"):
    # result with the character: lines on the left, the figure (it carries its own line) on the right
    sb = base64.b64encode(open(d["sticker"], "rb").read()).decode(); sz = 360
    lines = res.get("lines", [])
    cs = min(76, min(fit(x, 76, R - L - sz + 30) for x in lines)) if lines else 0
    for i, x in enumerate(lines):
        body.append(t(L, y + 150 + i * (cs + 10), x, cs, BR, K, ls=-2))
    body.append(f'<g transform="rotate(4 {R - sz/2 + 20} {y + sz/2})"><image x="{R - sz + 20}" y="{y}" width="{sz}" height="{sz}" '
                f'href="data:image/png;base64,{sb}" xlink:href="data:image/png;base64,{sb}"/></g>')
    y += sz - 10
elif res:
    body.append(stamp(W / 2, y + 88, res["text"], res["won"])); y += 150
y += 36
if d.get("challenge"):
    c = d["challenge"]
    body += strip(y, c["name"], f"Step {c['step']} of {c['total']}",
                  [1] * (c["step"] - 1) + [2 if not d.get("result") else 1 if d["result"]["won"] else 0] + [3] * (c["total"] - c["step"]),
                  c.get("note")); y += 112
elif d.get("record"):
    r = d["record"]
    w_ = r["w"] if "w" in r else sum(1 for v in r["last"] if v == 1)
    l_ = r["l"] if "l" in r else sum(1 for v in r["last"] if v == 0)
    body += strip(y, r.get("label", "RECORD"), f"{w_}–{l_}", r["last"], r.get("note")); y += 112
body.append(t(W / 2, y + 54, d.get("foot", "Percentages, not promises. · 18+"), 20, MO, S, "middle", 1))
y1 = y + 112; H = y1 + 70
m = 20; step = (x1 - x0) / m
zig = "".join(f" L{x1-(i+0.5)*step:.1f} {y1-22} L{x1-(i+1)*step:.1f} {y1}" for i in range(m))
shape = f'M{x0} {y0} H{x1} V{ny-22} A22 22 0 0 0 {x1} {ny+22} V{y1}{zig} V{ny+22} A22 22 0 0 0 {x0} {ny-22} Z'
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
       f'<rect width="{W}" height="{H}" fill="{K}"/>', f'<path d="{shape}" fill="{P}"/>',
       f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="130" fill="{K}"/>', f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="8" fill="{Y}"/>',
       t(L, y0 + 94, "yomi", 84, BR, P, ls=-3), f'<circle cx="{L+218}" cy="{y0+80}" r="14" fill="{Y}"/>',
       t(R, y0 + 90, f"No. {d['no']:03d}" if "no" in d else d.get("tag", ""), 34, MS, Y, "end")] + body + ['</svg>']
cairosvg.svg2png(bytestring="".join(svg).encode(), write_to=out, output_width=1080)
