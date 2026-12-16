"""Builds the animated SVGs and project GIF thumbnails used by the profile README.

Everything here is drawn from code: no third-party widgets, so nothing on the
profile breaks when someone else's service goes down.

Run: python scripts/build_assets.py   (needs numpy, pillow)
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

BG, PANEL, GRID = "#0b0f14", "#121821", "#1f2a37"
CREAM, MUTED = "#f3efe4", "#8b95a5"
SAFFRON, GREEN, RED, BLUE = "#F5A524", "#2eb961", "#e25151", "#5a8cf2"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"


def logo_path() -> str:
    svg = (ASSETS / "na-logo.svg").read_text()
    return re.search(r'd="([^"]+)"', svg).group(1)


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# --------------------------------------------------------------------------- header
def candles(n: int, seed: int = 9):
    """A seeded random walk drawn as OHLC candles. Decoration, not market data."""
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0.004, 0.018, n)))
    open_ = np.r_[close[0] / 1.005, close[:-1]]
    hi = np.maximum(open_, close) * (1 + rng.uniform(0.002, 0.012, n))
    lo = np.minimum(open_, close) * (1 - rng.uniform(0.002, 0.012, n))
    return open_, hi, lo, close


def header_svg() -> str:
    W, H = 1200, 340
    o, h, l, c = candles(30)
    x0, x1, y0, y1 = 770, 1150, 60, 262
    lo_, hi_ = l.min(), h.max()
    sy = lambda v: y1 - (v - lo_) / (hi_ - lo_) * (y1 - y0)
    step = (x1 - x0) / len(c)
    parts = []
    for i in range(len(c)):
        x = x0 + step * (i + 0.5)
        col = GREEN if c[i] >= o[i] else RED
        top, bot = sy(max(o[i], c[i])), sy(min(o[i], c[i]))
        d = 0.08 * i
        parts.append(
            f'<g class="cd" style="animation-delay:{d:.2f}s">'
            f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{sy(h[i]):.1f}" y2="{sy(l[i]):.1f}" stroke="{col}" stroke-width="1.4"/>'
            f'<rect x="{x - step*0.32:.1f}" y="{top:.1f}" width="{step*0.64:.1f}" height="{max(bot-top,1.5):.1f}" fill="{col}" rx="1"/></g>'
        )
    # 8-period moving average line drawn over the candles
    ma = np.convolve(c, np.ones(8) / 8, mode="valid")
    pts = " ".join(f"{x0 + step*(i+7.5):.1f},{sy(v):.1f}" for i, v in enumerate(ma))

    lines = [
        "Valuation models, quant tools and market research",
        "DCF, reverse DCF and sensitivity grids in Python",
        "Options pricing, Greeks and implied volatility",
        "Writing The Market Lens on Indian markets",
        "Open to Summer 2027 internships in ER and IB",
    ]
    cycle = 4.0 * len(lines)
    typing = []
    for k, t in enumerate(lines):
        start, end = k / len(lines), (k + 1) / len(lines)
        # visible only during its own slot of the cycle
        if k:
            kt, vals = f"0;{start:.4f};{end:.4f};1", "0;1;0;0"
        else:
            kt, vals = f"0;{end:.4f};1", "1;0;0"
        width = 11.2 * len(t) + 14
        typing.append(
            f'<g opacity="0"><animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" '
            f'calcMode="discrete" keyTimes="{kt}" values="{vals}"/>'
            f'<clipPath id="tc{k}"><rect x="56" y="214" height="34" width="0">'
            f'<animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" '
            f'keyTimes="0;{start:.4f};{start + 0.4/len(lines):.4f};{end:.4f};1" '
            f'values="0;0;{width:.0f};{width:.0f};{width:.0f}"/></rect></clipPath>'
            f'<text x="58" y="238" clip-path="url(#tc{k})" class="mono" font-size="19" fill="{CREAM}">{esc(t)}</text></g>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Neelakanta Adimulam. Finance, trading and analytics.">
<style>
.mono{{font-family:{MONO}}} .serif{{font-family:{SERIF}}}
.cd{{opacity:0;animation:pop .5s ease-out forwards}}
@keyframes pop{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
.ma{{stroke-dasharray:1400;stroke-dashoffset:1400;animation:draw 3.2s 1.2s ease-out forwards}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
.cur{{animation:blink 1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}
.pulse{{animation:pulse 2s ease-out infinite;transform-origin:72px 296px}}
@keyframes pulse{{0%{{opacity:.8;transform:scale(1)}}100%{{opacity:0;transform:scale(3)}}}}
.fade{{opacity:0;animation:fin 1s .3s ease-out forwards}} @keyframes fin{{to{{opacity:1}}}}
</style>
<defs>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="{GRID}" stroke-width="1"/></pattern>
<linearGradient id="glow" x1="0" x2="1"><stop offset="0" stop-color="{SAFFRON}" stop-opacity=".0"/><stop offset=".5" stop-color="{SAFFRON}" stop-opacity=".9"/><stop offset="1" stop-color="{SAFFRON}" stop-opacity="0"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="18" fill="url(#grid)" opacity=".55"/>
{''.join(parts)}
<polyline class="ma" points="{pts}" fill="none" stroke="{SAFFRON}" stroke-width="2.2" stroke-linejoin="round"/>
<text x="1150" y="292" text-anchor="end" class="mono" font-size="11" fill="{MUTED}">MA(8) · seeded random walk, not market data</text>
<g class="fade">
<g transform="translate(56 46) scale(0.088)"><path fill="{SAFFRON}" fill-rule="evenodd" d="{logo_path()}"/></g>
<text x="128" y="82" class="mono" font-size="13" letter-spacing="2" fill="{MUTED}">17.6868° N · 83.2185° E · VIZAG, INDIA</text>
<text x="54" y="160" class="serif" font-size="58" fill="{CREAM}" letter-spacing="1">Neelakanta Adimulam</text>
<text x="58" y="194" class="mono" font-size="16" letter-spacing="3" fill="{SAFFRON}">FINANCE · TRADING · ANALYTICS</text>
</g>
<text x="40" y="238" class="mono" font-size="19" fill="{SAFFRON}">›</text>
{''.join(typing)}
<circle cx="72" cy="296" r="5" fill="{GREEN}"/><circle class="pulse" cx="72" cy="296" r="5" fill="{GREEN}"/>
<text x="88" y="301" class="mono" font-size="13" letter-spacing="1.5" fill="{MUTED}">BBA FINANCE · SP JAIN SCHOOL OF GLOBAL MANAGEMENT</text>
<rect x="0" y="{H-3}" width="{W}" height="3" fill="url(#glow)"><animate attributeName="x" values="-1200;1200" dur="5s" repeatCount="indefinite"/></rect>
</svg>'''


# --------------------------------------------------------------------------- ticker
TAPE = [
    ("DCF", 1), ("REVERSE DCF", 1), ("WACC · CAPM", 1), ("SENSITIVITY 11×9", 1), ("M&amp;A", 1),
    ("BLACK-SCHOLES", 1), ("GREEKS", 1), ("IMPLIED VOL", 1), ("BINOMIAL TREES", 1),
    ("EFFICIENT FRONTIER", 1), ("RISK PARITY", 1), ("KELLY", 1), ("SHARPE · SORTINO", 1),
    ("VaR · CVaR", -1), ("MAX DRAWDOWN", -1), ("MONTE CARLO", 1), ("SECTOR MOMENTUM", 1),
    ("PYTHON", 1), ("PANDAS", 1), ("NUMPY · SCIPY", 1), ("EXCEL", 1),
]


def ticker_svg() -> str:
    W, H = 1200, 44
    x, items = 0.0, []
    for name, d in TAPE:
        col, arrow = (GREEN, "▲") if d > 0 else (RED, "▼")
        items.append(f'<text x="{x:.0f}" y="28" class="mono" font-size="14" letter-spacing="1.5">'
                     f'<tspan fill="{CREAM}">{name}</tspan><tspan fill="{col}" dx="8">{arrow}</tspan></text>')
        x += 9.4 * len(name.replace("&amp;", "&")) + 52
    span = x
    tape = "".join(items)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Skills: valuation, derivatives, portfolio and risk models in Python and Excel">
<style>.mono{{font-family:{MONO}}}</style>
<rect width="{W}" height="{H}" rx="10" fill="{PANEL}"/>
<rect x="0" y="0" width="92" height="{H}" rx="10" fill="{SAFFRON}"/>
<text x="46" y="28" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{BG}" letter-spacing="1">SKILLS</text>
<svg x="100" y="0" width="{W-108}" height="{H}">
<g><animateTransform attributeName="transform" type="translate" from="0 0" to="{-span:.0f} 0" dur="{span/60:.0f}s" repeatCount="indefinite"/>
<g>{tape}</g><g transform="translate({span:.0f} 0)">{tape}</g></g>
</svg>
</svg>'''


# --------------------------------------------------------------------------- terminal
TERM = [
    ("cmd", "whoami"),
    ("out", "Neelakanta Adimulam · BBA (Finance), SP Jain School of Global Management"),
    ("cmd", "cat focus.txt"),
    ("out", "equity research · valuation · quant models · Indian markets"),
    ("cmd", "ls ~/now"),
    ("out", "foahk-2027/   group leader · Family Office Association Hong Kong case"),
    ("out", "bcsp-2027/    team member · Bianca Caragliano Stock Pitch, William &amp; Mary"),
    ("out", "market-lens/  my newsletter on Indian markets, deals and macro"),
    ("cmd", "cat risk.yaml"),
    ("out", "risk_per_trade: 1-2%   daily_stop: -4%   min_reward_to_risk: 1:2"),
    ("cmd", "echo $LOOKING_FOR"),
    ("out", "Summer 2027 internship · equity research or IB · virtual or hybrid"),
]


def terminal_svg() -> str:
    W = 1200
    lh, top = 30, 74
    H = top + lh * len(TERM) + 40
    rows, t = [], 0.4
    for i, (kind, text) in enumerate(TERM):
        y = top + i * lh
        if kind == "cmd":
            n = len(text)
            dur = max(0.35, 0.055 * n)
            w = 11.6 * n + 6
            rows.append(
                f'<text x="34" y="{y}" class="mono" font-size="17" fill="{GREEN}" opacity="0">na:~$'
                f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
                f'<clipPath id="c{i}"><rect x="104" y="{y-20}" height="28" width="0">'
                f'<animate attributeName="width" from="0" to="{w:.0f}" begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
                f'<text x="106" y="{y}" class="mono" font-size="17" fill="{CREAM}" clip-path="url(#c{i})">{text}</text>'
            )
            t += dur + 0.25
        else:
            col = SAFFRON if text.startswith(("foahk", "bcsp", "market")) else MUTED
            if text.startswith(("foahk", "bcsp", "market")):
                name, rest = text.split("/", 1)
                body = f'<tspan fill="{BLUE}">{name}/</tspan><tspan fill="{MUTED}">{rest}</tspan>'
            else:
                body = f'<tspan fill="{col}">{text}</tspan>'
            rows.append(
                f'<text x="34" y="{y}" class="mono" font-size="17" opacity="0">{body}'
                f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
            )
            t += 0.3
    yl = top + lh * len(TERM)
    rows.append(f'<text x="34" y="{yl}" class="mono" font-size="17" fill="{GREEN}" opacity="0">na:~$ '
                f'<tspan fill="{SAFFRON}" class="cur">█</tspan><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="About me, as a terminal session">
<style>.mono{{font-family:{MONO}}} .cur{{animation:blink 1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}</style>
<rect width="{W}" height="{H}" rx="14" fill="{BG}" stroke="{GRID}"/>
<rect width="{W}" height="40" rx="14" fill="{PANEL}"/><rect y="26" width="{W}" height="14" fill="{PANEL}"/>
<circle cx="26" cy="20" r="6.5" fill="{RED}"/><circle cx="48" cy="20" r="6.5" fill="{SAFFRON}"/><circle cx="70" cy="20" r="6.5" fill="{GREEN}"/>
<text x="{W/2}" y="25" text-anchor="middle" class="mono" font-size="13" fill="{MUTED}">neelakanta.terminal: ~ (zsh)</text>
{''.join(rows)}
</svg>'''


# --------------------------------------------------------------------------- divider + footer
def divider_svg(label: str) -> str:
    W, H = 1200, 46
    rng = np.random.default_rng(len(label))
    xs = np.linspace(170 + 9 * len(label), W - 10, 90)
    ys = 23 + np.cumsum(rng.normal(0, 1.6, xs.size))
    ys = 23 + (ys - ys.mean()) * 0.8
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(xs, np.clip(ys, 6, 40)))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">
<style>.mono{{font-family:{MONO}}} .ln{{stroke-dasharray:1300;stroke-dashoffset:1300;animation:d 2.4s ease-out forwards}} @keyframes d{{to{{stroke-dashoffset:0}}}}</style>
<text x="4" y="30" class="mono" font-size="20" font-weight="700" fill="{SAFFRON}">▍</text>
<text x="26" y="30" class="mono" font-size="19" font-weight="700" letter-spacing="2" fill="#c9d1d9">{label.upper()}</text>
<polyline class="ln" points="{pts}" fill="none" stroke="{SAFFRON}" stroke-opacity=".75" stroke-width="1.6"/>
</svg>'''


def footer_svg() -> str:
    W, H = 1200, 120
    def wave(phase, amp, base):
        xs = np.linspace(0, W, 61)
        ys = base + amp * np.sin(xs / W * 4 * np.pi + phase)
        return "M0 " + f"{H} L" + " L".join(f"{x:.0f} {y:.1f}" for x, y in zip(xs, ys)) + f" L{W} {H} Z"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="neelakanta.in">
<style>.mono{{font-family:{MONO}}}</style>
<path fill="{SAFFRON}" fill-opacity=".18" d="{wave(0, 10, 58)}"><animate attributeName="d" dur="7s" repeatCount="indefinite" values="{wave(0,10,58)};{wave(3.14,10,58)};{wave(6.28,10,58)}"/></path>
<path fill="{PANEL}" d="{wave(1, 8, 70)}"><animate attributeName="d" dur="9s" repeatCount="indefinite" values="{wave(1,8,70)};{wave(4.1,8,70)};{wave(7.3,8,70)}"/></path>
<text x="{W/2}" y="104" text-anchor="middle" class="mono" font-size="15" letter-spacing="4" fill="{SAFFRON}">NEELAKANTA.IN</text>
</svg>'''


# --------------------------------------------------------------------------- project GIF thumbs
def thumbs():
    from PIL import Image, ImageSequence
    src = ROOT.parent
    for repo in ["india-dcf-valuation", "portfolio-lab", "nifty-options-lab", "nifty-sector-momentum"]:
        p = src / repo / "assets" / "hero.gif"
        if not p.exists():
            continue
        im = Image.open(p)
        frames, durs = [], []
        for fr in ImageSequence.Iterator(im):
            f = fr.convert("RGB")
            f = f.resize((560, round(560 * f.height / f.width)), Image.LANCZOS)
            frames.append(f.quantize(colors=128, method=Image.Quantize.MEDIANCUT))
            durs.append(fr.info.get("duration", 80))
        out = ASSETS / "projects" / f"{repo}.gif"
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True, disposal=1)
        print(out.name, out.stat().st_size // 1024, "KB")


def main():
    (ASSETS / "projects").mkdir(parents=True, exist_ok=True)
    (ASSETS / "header.svg").write_text(header_svg())
    (ASSETS / "ticker.svg").write_text(ticker_svg())
    (ASSETS / "terminal.svg").write_text(terminal_svg())
    for slug, label in [("models", "Models"), ("desk", "On the desk"), ("toolkit", "Toolkit"), ("principles", "How I work"), ("activity", "Activity")]:
        (ASSETS / f"divider-{slug}.svg").write_text(divider_svg(label))
    (ASSETS / "footer.svg").write_text(footer_svg())
    thumbs()


if __name__ == "__main__":
    main()
