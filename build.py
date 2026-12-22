"""Builds Tamara Banat's GitHub profile README and its SVG artwork (light and dark).

Run: python3 build.py   -> writes README.md and assets/*.svg next to this file.
Everything is static SVG with CSS animation (GitHub renders it through <img>; no scripts, no external
requests, no third-party widgets that can rate-limit or break).
"""

from pathlib import Path
from textwrap import dedent
from html import escape as esc

OUT = Path(__file__).parent
ASSETS = OUT / "assets"
ASSETS.mkdir(exist_ok=True)

FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Inter', 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "'SF Mono', ui-monospace, 'JetBrains Mono', Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(
        bg="#0A0A0F", bg2="#121219", ink="#F5F5F7", ink2="#A1A1AA", ink3="#6B6B76",
        glass="rgba(255,255,255,0.055)", glass_stroke="rgba(255,255,255,0.12)", hair="rgba(255,255,255,0.08)",
        orb1="#7C5CFF", orb2="#4F46E5", orb3="#C084FC", orb4="#22D3EE", orb_op="0.55",
        name_a="#FFFFFF", name_b="#C9BFFF", chip="rgba(255,255,255,0.06)", chip_stroke="rgba(255,255,255,0.14)",
        accent="#A78BFA", live="#34D399",
    ),
    "light": dict(
        bg="#F5F5F7", bg2="#FFFFFF", ink="#1D1D1F", ink2="#55555C", ink3="#8A8A93",
        glass="rgba(255,255,255,0.62)", glass_stroke="rgba(0,0,0,0.08)", hair="rgba(0,0,0,0.07)",
        orb1="#8B6CFF", orb2="#6366F1", orb3="#D8B4FE", orb4="#67E8F9", orb_op="0.42",
        name_a="#1D1D1F", name_b="#5B3FD6", chip="rgba(255,255,255,0.7)", chip_stroke="rgba(0,0,0,0.09)",
        accent="#6D4AFF", live="#059669",
    ),
}


def orbs(t, w, h, scale=1.0, uid=""):
    """Slow drifting aurora behind frosted glass."""
    s = scale
    return f"""
  <defs>
    <filter id="blur{uid}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{70*s:.0f}"/></filter>
    <radialGradient id="o1{uid}"><stop offset="0" stop-color="{t['orb1']}"/><stop offset="1" stop-color="{t['orb1']}" stop-opacity="0"/></radialGradient>
    <radialGradient id="o2{uid}"><stop offset="0" stop-color="{t['orb2']}"/><stop offset="1" stop-color="{t['orb2']}" stop-opacity="0"/></radialGradient>
    <radialGradient id="o3{uid}"><stop offset="0" stop-color="{t['orb3']}"/><stop offset="1" stop-color="{t['orb3']}" stop-opacity="0"/></radialGradient>
    <radialGradient id="o4{uid}"><stop offset="0" stop-color="{t['orb4']}"/><stop offset="1" stop-color="{t['orb4']}" stop-opacity="0"/></radialGradient>
  </defs>
  <g filter="url(#blur{uid})" opacity="{t['orb_op']}">
    <circle class="d1" cx="{w*0.78:.0f}" cy="{h*0.22:.0f}" r="{230*s:.0f}" fill="url(#o1{uid})"/>
    <circle class="d2" cx="{w*0.93:.0f}" cy="{h*0.85:.0f}" r="{200*s:.0f}" fill="url(#o2{uid})"/>
    <circle class="d3" cx="{w*0.55:.0f}" cy="{h*0.95:.0f}" r="{170*s:.0f}" fill="url(#o3{uid})"/>
    <circle class="d4" cx="{w*0.66:.0f}" cy="{h*0.05:.0f}" r="{90*s:.0f}" fill="url(#o4{uid})"/>
  </g>"""


ANIM = """
    @keyframes drift1 { 0%,100% { transform: translate(0,0) } 50% { transform: translate(-60px, 40px) } }
    @keyframes drift2 { 0%,100% { transform: translate(0,0) } 50% { transform: translate(-90px,-30px) } }
    @keyframes drift3 { 0%,100% { transform: translate(0,0) } 50% { transform: translate(70px,-50px) } }
    @keyframes drift4 { 0%,100% { transform: translate(0,0) } 50% { transform: translate(40px, 30px) } }
    @keyframes rise   { from { opacity: 0; transform: translateY(14px) } to { opacity: 1; transform: none } }
    @keyframes pulse  { 0%,100% { opacity: 1 } 50% { opacity: .35 } }
    .d1 { animation: drift1 18s ease-in-out infinite }
    .d2 { animation: drift2 22s ease-in-out infinite }
    .d3 { animation: drift3 20s ease-in-out infinite }
    .d4 { animation: drift4 16s ease-in-out infinite }
    .r1 { animation: rise .9s cubic-bezier(.2,.7,.2,1) both .05s }
    .r2 { animation: rise .9s cubic-bezier(.2,.7,.2,1) both .18s }
    .r3 { animation: rise .9s cubic-bezier(.2,.7,.2,1) both .31s }
    .r4 { animation: rise .9s cubic-bezier(.2,.7,.2,1) both .44s }
    .live { animation: pulse 2.4s ease-in-out infinite }
    @media (prefers-reduced-motion: reduce) { * { animation: none !important } }
"""


def chip(x, y, text, t, mono=False, accent=False):
    w = 14 + len(text) * (7.6 if mono else 7.4) + 14
    color = t["accent"] if accent else t["ink2"]
    fam = MONO if mono else FONT
    return (w, f'<g transform="translate({x:.1f},{y})"><rect width="{w:.1f}" height="30" rx="15" fill="{t["chip"]}" '
               f'stroke="{t["chip_stroke"]}"/><text x="{w/2:.1f}" y="19.5" text-anchor="middle" font-family="{fam}" '
               f'font-size="12.5" font-weight="500" fill="{color}" letter-spacing=".2">{text}</text></g>')


def chips_row(x, y, items, t, gap=8, mono=False):
    out, cx = [], x
    for i, it in enumerate(items):
        w, svg = chip(cx, y, it, t, mono=mono, accent=(i == 0 and not mono))
        out.append(svg)
        cx += w + gap
    return "\n    ".join(out)


def header(theme):
    t = THEMES[theme]
    W, H = 1200, 520
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">
  <title id="title">Tamara Banat</title>
  <desc id="desc">UI/UX designer working on AI models. Designing interfaces that feel inevitable, and the models that make them think.</desc>
  <style>{ANIM}</style>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="32"/></clipPath>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{t['bg']}"/>
    {orbs(t, W, H, uid="h")}
    <!-- fine grid -->
    <g stroke="{t['hair']}" stroke-width="1">
      {''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}"/>' for x in range(80, W, 80))}
    </g>
    <rect width="{W}" height="{H}" fill="{t['bg']}" opacity=".35"/>
    <!-- glass panel -->
    <g class="r1">
      <rect x="56" y="56" width="700" height="408" rx="26" fill="{t['glass']}" stroke="{t['glass_stroke']}"/>
      <rect x="57" y="57" width="698" height="1.2" rx=".6" fill="#FFFFFF" opacity=".35"/>
    </g>
    <text class="r2" x="100" y="128" font-family="{MONO}" font-size="14" letter-spacing="3.2" fill="{t['ink3']}">UI/UX DESIGN  ·  AI MODELS  ·  PRODUCT</text>
    <defs><linearGradient id="nameg" x1="0" x2="1"><stop offset="0" stop-color="{t['name_a']}"/><stop offset="1" stop-color="{t['name_b']}"/></linearGradient></defs>
    <text class="r2" x="96" y="232" font-family="{FONT}" font-size="96" font-weight="650" letter-spacing="-3.6" fill="url(#nameg)">Tamara Banat</text>
    <text class="r3" x="100" y="292" font-family="{FONT}" font-size="25" font-weight="400" letter-spacing="-.3" fill="{t['ink2']}">Designing interfaces that feel inevitable,</text>
    <text class="r3" x="100" y="326" font-family="{FONT}" font-size="25" font-weight="400" letter-spacing="-.3" fill="{t['ink2']}">and the models that make them think.</text>
    <g class="r4">
      <text x="100" y="400" font-family="{MONO}" font-size="13" letter-spacing="1" fill="{t['ink3']}">design · build · intelligence_</text>
    </g>
    <!-- orbit mark -->
    <g transform="translate(965,260)"><g class="r3" fill="none" stroke="{t['accent']}">
      <circle r="132" stroke-opacity=".22"/>
      <circle r="92" stroke-opacity=".34"/>
      <circle r="52" stroke-opacity=".5"/>
      <g style="transform-origin:0 0; animation: spin 26s linear infinite">
        <circle cx="132" cy="0" r="5" fill="{t['accent']}" stroke="none"/>
      </g>
      <g style="transform-origin:0 0; animation: spin 14s linear infinite reverse">
        <circle cx="0" cy="-92" r="4" fill="{t['ink']}" stroke="none" opacity=".8"/>
      </g>
      <circle r="9" fill="{t['accent']}" stroke="none"/>
    </g></g>
    <style>@keyframes spin {{ to {{ transform: rotate(360deg) }} }}</style>
  </g>
</svg>
"""


PROJECTS = [
    dict(slug="clarity-compass", title="Clarity Compass", kicker="COGNITIVE MODELING",
         line1="Models cognitive load, forecasts burnout risk", line2="and adapts to your rhythm.",
         tags=["React", "TypeScript", "Framer Motion", "Spline 3D"], url="https://github.com/tamara-banat/Clarity-Compass"),
    dict(slug="geo-vision", title="geo-vision", kicker="OPEN-SOURCE MAPS",
         line1="Composable OpenStreetMap components for", line2="React & Next.js, with live docs.",
         tags=["Next.js", "MapLibre GL", "Tailwind", "A11y"], url="https://geo-vision.vercel.app"),
    dict(slug="design-studies", title="Design Studies", kicker="UI/UX · FIGMA",
         line1="Five product studies: meditation, adoption,", line2="productivity, events and an art gallery.",
         tags=["Figma", "Prototyping", "Systems"], url="https://github.com/tamara-banat/UI-UX-Design-Tasks"),
]


def card(p, theme, idx, W=600):
    t = THEMES[theme]
    p = {k: (esc(v) if isinstance(v, str) and k != "url" else v) for k, v in p.items()}
    H = 300
    uid = f"{p['slug'][:3]}{idx}"
    live = p["url"] is None
    arrow = "" if live else f'<g transform="translate({W-64},40)" stroke="{t["ink2"]}" stroke-width="2" fill="none" stroke-linecap="round"><circle cx="12" cy="12" r="20" stroke="{t["chip_stroke"]}" fill="{t["chip"]}"/><path d="M6 18 L18 6 M9 6 H18 V15"/></g>'
    badge = (f'<g transform="translate({W-148},34)"><rect width="104" height="28" rx="14" fill="{t["chip"]}" stroke="{t["chip_stroke"]}"/>'
             f'<circle class="live" cx="18" cy="14" r="4.5" fill="{t["live"]}"/><text x="30" y="18.5" font-family="{FONT}" font-size="12" font-weight="600" fill="{t["ink2"]}">Building now</text></g>') if live else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{p['title']}: {p['line1']} {p['line2']}">
  <style>{ANIM}</style>
  <clipPath id="c{uid}"><rect width="{W}" height="{H}" rx="26"/></clipPath>
  <g clip-path="url(#c{uid})">
    <rect width="{W}" height="{H}" fill="{t['bg2']}"/>
    {orbs(t, W, H, scale=0.55 if W <= 600 else 0.8, uid=uid)}
    <rect width="{W}" height="{H}" fill="{t['bg2']}" opacity=".55"/>
    <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="25.5" fill="none" stroke="{t['glass_stroke']}"/>
    <text x="40" y="56" font-family="{MONO}" font-size="12" letter-spacing="2.4" fill="{t['accent']}">{p['kicker']}</text>
    <text x="38" y="118" font-family="{FONT}" font-size="44" font-weight="650" letter-spacing="-1.6" fill="{t['ink']}">{p['title']}</text>
    <text x="40" y="160" font-family="{FONT}" font-size="18" fill="{t['ink2']}">{p['line1']}</text>
    <text x="40" y="186" font-family="{FONT}" font-size="18" fill="{t['ink2']}">{p['line2']}</text>
    {chips_row(40, 228, p['tags'], t, mono=True)}
    {arrow}{badge}
  </g>
</svg>
"""


STACK = [
    ("Design", ["Figma", "Design systems", "Prototyping", "Motion", "Liquid glass"]),
    ("Build", ["TypeScript", "React", "Next.js", "Tailwind", "NestJS", "Supabase"]),
    ("Intelligence", ["Python", "FastAPI", "Matching models", "Explainability", "Evaluation"]),
]


def stack(theme):
    t = THEMES[theme]
    W, H = 1200, 260
    rows = []
    for i, (label, items) in enumerate(STACK):
        y = 52 + i * 66
        rows.append(f'<text x="48" y="{y+20}" font-family="{MONO}" font-size="13" letter-spacing="2.6" fill="{t["ink3"]}">{label.upper()}</text>')
        rows.append(chips_row(220, y, items, t))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tools: {'; '.join(l + ': ' + ', '.join(i) for l, i in STACK)}">
  <clipPath id="sc"><rect width="{W}" height="{H}" rx="26"/></clipPath>
  <g clip-path="url(#sc)">
    <rect width="{W}" height="{H}" fill="{t['bg2']}"/>
    <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="25.5" fill="none" stroke="{t['glass_stroke']}"/>
    <line x1="200" y1="36" x2="200" y2="{H-36}" stroke="{t['hair']}"/>
    {chr(10).join('    ' + r for r in rows)}
  </g>
</svg>
"""


PRINCIPLES = [
    ("01", "Clarity first", "If it needs explaining, it isn't finished."),
    ("02", "Explainable AI", "Every score shows its reasons."),
    ("03", "Detail is the product", "Spacing, motion and type carry the meaning."),
]


def principles(theme):
    t = THEMES[theme]
    W, H = 1200, 200
    colw = (W - 96) / 3
    cols = []
    for i, (n, head, body) in enumerate(PRINCIPLES):
        x = 48 + i * colw
        cols.append(f"""<g transform="translate({x:.0f},0)">
      <text x="0" y="62" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{t['accent']}">{n}</text>
      <text x="0" y="104" font-family="{FONT}" font-size="26" font-weight="620" letter-spacing="-.6" fill="{t['ink']}">{head}</text>
      <text x="0" y="140" font-family="{FONT}" font-size="16" fill="{t['ink2']}">{body}</text>
    </g>""")
        if i:
            cols.append(f'<line x1="{x-24:.0f}" y1="44" x2="{x-24:.0f}" y2="{H-44}" stroke="{t["hair"]}"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Principles: {'; '.join(h + ' — ' + b for _, h, b in PRINCIPLES)}">
  <clipPath id="pc"><rect width="{W}" height="{H}" rx="26"/></clipPath>
  <g clip-path="url(#pc)">
    <rect width="{W}" height="{H}" fill="{t['bg2']}"/>
    <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="25.5" fill="none" stroke="{t['glass_stroke']}"/>
    {chr(10).join(cols)}
  </g>
</svg>
"""


def section_title(text, theme):
    t = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 70" width="1200" height="70" role="img" aria-label="{text}">
  <text x="8" y="46" font-family="{FONT}" font-size="30" font-weight="650" letter-spacing="-.9" fill="{t['ink']}">{text}</text>
  <line x1="{8 + len(text)*16.5 + 24:.0f}" y1="36" x2="1192" y2="36" stroke="{t['hair']}"/>
</svg>
"""


def footer(theme):
    t = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 90" width="1200" height="90" role="img" aria-label="Designed in detail.">
  <style>{ANIM}</style>
  <line x1="8" y1="20" x2="1192" y2="20" stroke="{t['hair']}"/>
  <text x="600" y="62" text-anchor="middle" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{t['ink3']}">DESIGNED IN DETAIL</text>
  <circle class="live" cx="600" cy="80" r="3" fill="{t['accent']}"/>
</svg>
"""


def write(name, fn, *args):
    for theme in THEMES:
        (ASSETS / f"{name}-{theme}.svg").write_text(fn(*args, theme) if args else fn(theme))


def pic(name, alt, width="100%"):
    return (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">\n'
            f'  <img src="assets/{name}-light.svg" width="{width}" alt="{alt}">\n</picture>')


def main():
    write("header", header)
    write("stack", stack)
    write("principles", principles)
    write("footer", footer)
    for title in ["Selected work", "How I work", "Toolkit"]:
        slug = title.lower().replace(" ", "-")
        for theme in THEMES:
            (ASSETS / f"title-{slug}-{theme}.svg").write_text(section_title(title, theme))
    for i, p in enumerate(PROJECTS):
        for theme in THEMES:
            (ASSETS / f"card-{p['slug']}-{theme}.svg").write_text(card(p, theme, i, W=1200 if i == 2 else 600))

    def card_html(p, width="49%"):
        img = pic(f"card-{p['slug']}", f"{p['title']} — {p['line1']} {p['line2']}", width=width)
        return f'<a href="{p["url"]}">{img}</a>' if p["url"] else img

    readme = dedent(f"""\
    {pic("header", "Tamara Banat — UI/UX design, AI models and product. Designing interfaces that feel inevitable, and the models that make them think.")}

    <br><br>

    {pic("title-selected-work", "Selected work")}

    <p>{card_html(PROJECTS[0])}{card_html(PROJECTS[1])}</p>
    <p>{card_html(PROJECTS[2], width="98%")}</p>

    <br>

    {pic("title-how-i-work", "How I work")}

    {pic("principles", "Clarity first. Explainable AI. Detail is the product.")}

    <br><br>

    {pic("title-toolkit", "Toolkit")}

    {pic("stack", "Design: Figma, design systems, prototyping, motion. Build: TypeScript, React, Next.js, Tailwind, NestJS, Supabase. Intelligence: Python, FastAPI, matching models, explainability, evaluation.")}

    <br>

    {pic("footer", "Designed in detail.")}
    """)
    readme = "\n".join(line.strip() for line in readme.splitlines()) + "\n"
    (OUT / "README.md").write_text(readme)
    print("wrote", OUT / "README.md", "and", len(list(ASSETS.glob('*.svg'))), "SVGs")


if __name__ == "__main__":
    main()
