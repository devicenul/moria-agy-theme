#!/usr/bin/env python3
"""
Deterministic stdlib-only generator for the Mines of Moria (moria-agy-theme) Antigravity theme plugin.

Outputs:
  - themes/moria-dark.json
  - assets/moria-home.svg
  - assets/moria-chat.svg

Also validates WCAG 2.1 contrast ratios, XML well-formedness, forbidden tokens,
and the <= 400 KiB SVG byte budget.
"""
import base64
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_IMG = ROOT / "tools" / "source" / "moria-base.jpg"
THEMES_DIR = ROOT / "themes"
ASSETS_DIR = ROOT / "assets"
SVG_BUDGET_BYTES = 400 * 1024  # 400 KiB soft budget (512 KiB hard cap)

THEME_DARK = {
    "id": "moria-dark",
    "label": "Mines of Moria",
    "mode": "dark",
    "seeds": {
        "background": "#0b0e12",
        "foreground": "#dfe6ee",
        "primary": "#ff5a1f",
        "primaryForeground": "#0d0704",
        "codeForeground": "#f2cb82",
        "sidebar": "#0f131a",
        "card": "#131820",
        "homeGlow": "#ff5a1f28",
        "border": "#9cb0c91f",
        "cardBorder": "#9cb0c929",
        "link": "#82bce6",
        "success": "#74c994",
        "warning": "#f2b852",
        "error": "#f26d6b",
        "sidebarStrong": "#080a0e",
        "cardStrong": "#19202b",
        "borderStrong": "#b0c6e045",
        "cardBorderStrong": "#bed4f054",
    },
    "syntax": {
        "comment": "#8494a8",
        "punctuation": "#9eb0c4",
        "property": "#8ac6f2",
        "deleted": "#f07178",
        "inserted": "#78cca0",
        "tag": "#ff7442",
        "constant": "#f5c962",
        "number": "#f2a866",
        "string": "#88d4b0",
        "attrName": "#ebd38a",
        "builtin": "#82d8ec",
        "operator": "#cfa47e",
        "variable": "#dfe6ee",
        "attrValue": "#88d4b0",
        "keyword": "#aeb6f5",
        "function": "#f29e61",
        "className": "#f7d88b",
        "regex": "#e08eb0",
    },
    "wallpapers": {
        "home": {
            "src": "assets/moria-home.svg",
            "rendering": "auto",
            "opacity": 1,
        },
        "chat": {
            "src": "assets/moria-chat.svg",
            "rendering": "auto",
            "opacity": 0.72,
        },
    },
}


def rel_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = rel_luminance(fg), rel_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_wcag(theme: dict) -> bool:
    seeds = theme["seeds"]
    syntax = theme["syntax"]
    checks = [
        ("foreground / background", seeds["foreground"], seeds["background"], 4.5),
        ("foreground / card", seeds["foreground"], seeds["card"], 4.5),
        ("primaryForeground / primary", seeds["primaryForeground"], seeds["primary"], 4.5),
        ("codeForeground / background", seeds["codeForeground"], seeds["background"], 3.0),
        ("codeForeground / card", seeds["codeForeground"], seeds["card"], 3.0),
        ("link / background", seeds["link"], seeds["background"], 3.0),
        ("link / card", seeds["link"], seeds["card"], 3.0),
        ("success / background", seeds["success"], seeds["background"], 3.0),
        ("success / card", seeds["success"], seeds["card"], 3.0),
        ("warning / background", seeds["warning"], seeds["background"], 3.0),
        ("warning / card", seeds["warning"], seeds["card"], 3.0),
        ("error / background", seeds["error"], seeds["background"], 3.0),
        ("error / card", seeds["error"], seeds["card"], 3.0),
    ]
    for token, fg in syntax.items():
        for bg_key in ("background", "card", "cardStrong"):
            checks.append((f"syntax.{token} / {bg_key}", fg, seeds[bg_key], 4.5))
    print(f"WCAG 2.1 Contrast Check ({theme['id']}):")
    ok = True
    for name, fg, bg, req in checks:
        ratio = contrast_ratio(fg, bg)
        status = "PASS" if ratio >= req else "LOW"
        if status == "LOW":
            ok = False
        print(f"  {status:4s}  {ratio:5.2f}:1 (req >= {req:.1f}:1)  {name} ({fg} on {bg})")
    return ok


def build_dust_motes(is_home: bool) -> str:
    """Beam-aware dust motes with pre-softened radial halos (no per-frame group blur)."""
    motes = [
        # (x, y, core_r, halo_r, dur, delay, cls, fill)
        (454, 125, 0.95, 2.4, 14.9, -2.1, "dust-core-a", "#eef7ff"),
        (476, 178, 0.85, 2.2, 17.3, -6.4, "dust-core-b", "#e8f4ff"),
        (490, 224, 1.00, 2.5, 15.7, -10.3, "dust-core-a", "#eef7ff"),
        (506, 276, 0.90, 2.3, 19.1, -3.7, "dust-core-b", "#e8f4ff"),
        (444, 252, 0.80, 2.1, 16.3, -8.2, "dust-edge-a", "#bcd8f0"),
        (548, 312, 0.90, 2.2, 18.7, -12.6, "dust-edge-b", "#bcd8f0"),
        (492, 338, 0.85, 2.2, 15.1, -5.3, "dust-core-a", "#eef7ff"),
        (574, 365, 0.85, 2.1, 21.1, -1.5, "dust-edge-b", "#b6d2ec"),
        (424, 198, 0.80, 2.0, 16.7, -9.8, "dust-edge-a", "#b6d2ec"),
        (482, 152, 0.90, 2.3, 13.9, -4.4, "dust-core-b", "#eef7ff"),
    ]
    selected = motes if is_home else motes[::2]
    return "\n      ".join(
        f'<g class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
        f'<circle cx="{x}" cy="{y}" r="{halo_r}" fill="url(#dustHalo)"/>'
        f'<circle cx="{x}" cy="{y}" r="{core_r}" fill="{fill}" opacity="0.9"/>'
        f"</g>"
        for x, y, core_r, halo_r, dur, delay, cls, fill in selected
    )


def build_balrog_embers(is_home: bool) -> str:
    """Soft-haloed fiery embers rising from the abyssal chasm when the Balrog stirs below."""
    embers = [
        (525, 725, 3.2, 9.7, -1.1, "ember-a"),
        (572, 740, 2.7, 11.3, -4.1, "ember-b"),
        (618, 715, 3.5, 10.1, -2.4, "ember-a"),
        (658, 736, 2.9, 12.7, -5.8, "ember-b"),
        (705, 720, 3.2, 10.7, -3.2, "ember-a"),
        (595, 690, 2.7, 8.9, -6.5, "ember-b"),
        (438, 540, 2.5, 10.9, -4.7, "ember-b"),
        (462, 526, 2.6, 9.3, -1.9, "ember-a"),
        (418, 534, 2.3, 11.9, -7.2, "ember-a"),
    ]
    selected = embers if is_home else embers[::2]
    return "\n      ".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#emberGlow)" class="{cls}" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for x, y, r, dur, delay, cls in selected
    )


def build_water_drips(is_home: bool) -> str:
    """Ultra-faint cavern water-drip glints falling from the roof-cleft rock."""
    drips = [
        (404, 62, 23.0, -6.0, "drip-a"),
        (470, 48, 31.0, -17.0, "drip-b"),
    ]
    drips_calm = "" if is_home else ' class="calm-hide"'
    inner = "\n        ".join(
        f'<g transform="translate({x},{y})">'
        f'<ellipse cx="0" cy="0" rx="0.85" ry="3.2" fill="#d8ecff" class="{cls}" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        f"</g>"
        for x, y, dur, delay, cls in drips
    )
    return f"""
      <g id="cavern-drips"{drips_calm}>
        {inner}
      </g>"""


def render_svg(b64_img: str, surface: str) -> str:
    is_home = surface == "home"
    y_shift = -46 if is_home else 0
    dust_xml = build_dust_motes(is_home)
    embers_xml = build_balrog_embers(is_home)
    drips_xml = build_water_drips(is_home)

    balrog_delay = "-6s" if is_home else "-5s"
    b_p1, b_p2, b_p3, b_p4 = (0.72, 0.60, 0.80, 0.64) if is_home else (0.64, 0.54, 0.72, 0.58)
    b_rm = 0.50 if is_home else 0.44

    dust_b_kf = (
        """    @keyframes dustCoreB {
      0% { transform: translate(18px, 0px) scale(0.66); opacity: 0; }
      18% { opacity: 0.22; }
      50% { transform: translate(-2px, 20px) scale(1.16); opacity: 0.90; }
      80% { transform: translate(-20px, 36px) scale(0.78); opacity: 0.26; }
      100% { transform: translate(-30px, 48px) scale(0.60); opacity: 0; }
    }
    @keyframes dustEdgeB {
      0% { transform: translate(0px, 0px) scale(0.65); opacity: 0; }
      20% { opacity: 0.38; }
      52% { transform: translate(-14px, 16px) scale(0.94); opacity: 0.52; }
      80% { transform: translate(-4px, 30px) scale(0.74); opacity: 0.18; }
      100% { transform: translate(8px, 42px) scale(0.58); opacity: 0; }
    }
"""
        if is_home
        else ""
    )
    dust_b_cls = (
        """    .dust-core-b { transform-box: fill-box; transform-origin: center; animation: dustCoreB 18s ease-in-out infinite; }
    .dust-edge-b { transform-box: fill-box; transform-origin: center; animation: dustEdgeB 19s ease-in-out infinite; }
"""
        if is_home
        else ""
    )
    drip_kf = """    @keyframes waterDrip {
      0%, 84% { transform: translateY(0px) scaleY(0.6); opacity: 0; }
      87% { transform: translateY(12px) scaleY(1.0); opacity: 0.32; }
      94% { transform: translateY(118px) scaleY(1.55); opacity: 0.24; }
      98%, 100% { transform: translateY(152px) scaleY(0.8); opacity: 0; }
    }
"""
    drip_cls = """    .drip-a { animation: waterDrip 23s ease-in infinite -6s; }
    .drip-b { animation: waterDrip 31s ease-in infinite -17s; }
"""
    dust_core_rm = ".dust-core-a, .dust-core-b" if is_home else ".dust-core-a"
    dust_edge_rm = ".dust-edge-a, .dust-edge-b" if is_home else ".dust-edge-a"
    drip_rm_rule = "      .drip-a, .drip-b { opacity: 0; }\n"

    surface_grad = (
        """    <linearGradient id="homeBottomFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0b0e12" stop-opacity="0"/>
      <stop offset="44%" stop-color="#0b0e12" stop-opacity="0.72"/>
      <stop offset="78%" stop-color="#0b0e12" stop-opacity="1"/>
      <stop offset="100%" stop-color="#0b0e12" stop-opacity="1"/>
    </linearGradient>"""
        if is_home
        else """    <radialGradient id="chatVignette" cx="50%" cy="48%" r="74%">
      <stop offset="0%" stop-color="#0b0e12" stop-opacity="0.14"/>
      <stop offset="70%" stop-color="#0b0e12" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#06080b" stop-opacity="0.54"/>
    </radialGradient>"""
    )

    extra_fade_comment = "Home bottom fade" if is_home else "Chat surface vignette"
    extra_fade = (
        '<rect x="0" y="545" width="1344" height="211" fill="url(#homeBottomFade)"/>'
        if is_home
        else '<rect x="0" y="0" width="1344" height="756" fill="url(#chatVignette)"/>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1344 756" preserveAspectRatio="xMidYMid slice">
  <defs>
    <filter id="blurSoft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="20"/>
    </filter>
    <filter id="blurGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="7"/>
    </filter>
    <filter id="maskFeather" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>

    <!-- Under-Bridge Mask: protects the foreground left walkway, abutment, and Bridge of Khazad-dum
         stonework so the Balrog's abyssal crimson glow rises organically from the chasm and far doorway -->
    <mask id="underBridgeMask" maskUnits="userSpaceOnUse" x="0" y="0" width="1344" height="756">
      <rect x="0" y="0" width="1344" height="756" fill="#ffffff"/>
      <path d="M 0 515 L 365 515 L 405 538 L 455 540 Q 660 462 855 480 L 1120 510 L 1120 665 L 980 635 Q 890 520 755 520 Q 595 545 470 675 L 465 756 L 0 756 Z"
            fill="#000000" opacity="0.92" filter="url(#maskFeather)"/>
    </mask>

    <!-- Cavern Moonlight Shaft (dims and shifts subtly as unseen clouds pass above the roof cleft) -->
    <linearGradient id="shaftGrad" x1="25%" y1="0%" x2="72%" y2="100%">
      <stop offset="0%" stop-color="#dcf0ff" stop-opacity="0.38"/>
      <stop offset="45%" stop-color="#96c2e8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#5c82a8" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="moonFloorGrad" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#cfe8ff" stop-opacity="0.30"/>
      <stop offset="52%" stop-color="#8ab8e0" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#5c82a8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="dustHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#e8f4ff" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#e8f4ff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="emberGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffcf70" stop-opacity="0.95"/>
      <stop offset="45%" stop-color="#ff7a1f" stop-opacity="0.58"/>
      <stop offset="100%" stop-color="#ff4810" stop-opacity="0"/>
    </radialGradient>

    <!-- Distant Abyss Depth-Plane Mist & Foreground Chasm Mist -->
    <radialGradient id="farChasmMist" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#607c9c" stop-opacity="0.14"/>
      <stop offset="58%" stop-color="#3c526b" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#1b2634" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="chasmMist" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#6e8ba8" stop-opacity="0.20"/>
      <stop offset="65%" stop-color="#485e75" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#222e3d" stop-opacity="0"/>
    </radialGradient>

    <!-- Balrog Shadow-and-Flame Chasm Underglow (rich, unmistakable fiery red-orange) -->
    <radialGradient id="balrogDeepGlow" cx="50%" cy="74%" r="56%">
      <stop offset="0%" stop-color="#ffbb4d" stop-opacity="0.98"/>
      <stop offset="28%" stop-color="#ff4810" stop-opacity="0.82"/>
      <stop offset="60%" stop-color="#c41804" stop-opacity="0.46"/>
      <stop offset="86%" stop-color="#6e0a00" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#2e0200" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="balrogFarGlow" cx="50%" cy="66%" r="52%">
      <stop offset="0%" stop-color="#ff8c28" stop-opacity="0.55"/>
      <stop offset="42%" stop-color="#e62c06" stop-opacity="0.34"/>
      <stop offset="78%" stop-color="#8a1002" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#3a0400" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bridgeRimGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ff6b1a" stop-opacity="0"/>
      <stop offset="26%" stop-color="#ff8a2b" stop-opacity="0.52"/>
      <stop offset="56%" stop-color="#ffba4d" stop-opacity="0.68"/>
      <stop offset="82%" stop-color="#ff5a14" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#c41804" stop-opacity="0"/>
    </linearGradient>

    <!-- Surface Fade -->
{surface_grad}
  </defs>

  <style>
    /* Cavern Moonlight Shaft (cloud-passing shimmer + gentle translation, no skew re-blur) */
    @keyframes shaftCloudPass {{
      0%, 100% {{ opacity: 0.96; transform: translateX(0px); }}
      28% {{ opacity: 0.62; transform: translateX(6px); }}
      44% {{ opacity: 0.52; transform: translateX(9px); }}
      66% {{ opacity: 0.92; transform: translateX(3px); }}
      84% {{ opacity: 0.74; transform: translateX(-5px); }}
    }}
    @keyframes shaftCloudPass2 {{
      0%, 100% {{ opacity: 0.88; transform: translateX(0px); }}
      36% {{ opacity: 0.54; transform: translateX(-8px); }}
      70% {{ opacity: 0.96; transform: translateX(6px); }}
    }}
    @keyframes moonFloorFade {{
      0%, 100% {{ opacity: 0.96; }}
      28% {{ opacity: 0.62; }}
      44% {{ opacity: 0.52; }}
      66% {{ opacity: 0.92; }}
      84% {{ opacity: 0.74; }}
    }}
    @keyframes dustCoreA {{
      0% {{ transform: translate(-18px, 0px) scale(0.68); opacity: 0; }}
      16% {{ opacity: 0.24; }}
      48% {{ transform: translate(2px, 18px) scale(1.18); opacity: 0.94; }}
      78% {{ transform: translate(22px, 34px) scale(0.80); opacity: 0.28; }}
      100% {{ transform: translate(32px, 46px) scale(0.62); opacity: 0; }}
    }}
    @keyframes dustEdgeA {{
      0% {{ transform: translate(0px, 0px) scale(0.65); opacity: 0; }}
      22% {{ opacity: 0.42; }}
      54% {{ transform: translate(14px, 18px) scale(0.96); opacity: 0.56; }}
      82% {{ transform: translate(4px, 32px) scale(0.76); opacity: 0.20; }}
      100% {{ transform: translate(-6px, 42px) scale(0.60); opacity: 0; }}
    }}
{dust_b_kf}    @keyframes farMistDrift {{
      0%, 100% {{ transform: translate(-26px, 4px); opacity: 0.42; }}
      50% {{ transform: translate(30px, -6px); opacity: 0.82; }}
    }}
    @keyframes mistRise {{
      0%, 100% {{ transform: translate(-18px, 8px); opacity: 0.42; }}
      50% {{ transform: translate(22px, -12px); opacity: 0.78; }}
    }}
{drip_kf}    .shaft-ray {{ transform-origin: 448px 0px; animation: shaftCloudPass 43s ease-in-out infinite 0s; }}
    .shaft-ray-2 {{ transform-origin: 452px 0px; animation: shaftCloudPass2 61s ease-in-out infinite -19s; }}
    .moon-floor {{ transform-origin: 548px 402px; animation: moonFloorFade 43s ease-in-out infinite 0s; }}
    .dust-core-a {{ transform-box: fill-box; transform-origin: center; animation: dustCoreA 16s ease-in-out infinite; }}
    .dust-edge-a {{ transform-box: fill-box; transform-origin: center; animation: dustEdgeA 17s ease-in-out infinite; }}
{dust_b_cls}    .far-mist-drift {{ animation: farMistDrift 47s ease-in-out infinite -19s; }}
    .mist-rise-1 {{ animation: mistRise 29s ease-in-out infinite -7s; }}
    .mist-rise-2 {{ animation: mistRise 37s ease-in-out infinite -19s; }}
{drip_cls}
    /* Balrog Stirring Below the Bridge of Khazad-dum (prime 47s cycle: dormant 0-30%, flaring 40-76%, receding by 88%) */
    @keyframes balrogCycle {{
      0%, 30% {{ opacity: 0.12; }}
      40% {{ opacity: {b_p1:.2f}; }}
      52% {{ opacity: {b_p2:.2f}; }}
      64% {{ opacity: {b_p3:.2f}; }}
      76% {{ opacity: {b_p4:.2f}; }}
      88%, 100% {{ opacity: 0.12; }}
    }}
    @keyframes flameBreath {{
      0%, 100% {{ opacity: 0.84; }}
      38% {{ opacity: 1.00; }}
      72% {{ opacity: 0.90; }}
    }}
    @keyframes emberRiseA {{
      0% {{ transform: translate(0px, 0px) scale(0.7); opacity: 0; }}
      16% {{ opacity: 0.96; }}
      40% {{ transform: translate(-18px, -68px) scale(0.58); }}
      74% {{ transform: translate(6px, -134px) scale(0.42); opacity: 0.56; }}
      100% {{ transform: translate(-24px, -185px) scale(0.25); opacity: 0; }}
    }}
    @keyframes emberRiseB {{
      0% {{ transform: translate(0px, 0px) scale(0.6); opacity: 0; }}
      18% {{ opacity: 0.90; }}
      42% {{ transform: translate(16px, -60px) scale(0.54); }}
      76% {{ transform: translate(-8px, -122px) scale(0.38); opacity: 0.46; }}
      100% {{ transform: translate(20px, -165px) scale(0.25); opacity: 0; }}
    }}
    .balrog-cycle {{ animation: balrogCycle 47s ease-in-out infinite {balrog_delay}; }}
    .flame-breath-1 {{ animation: flameBreath 11s ease-in-out infinite -1.7s; }}
    .flame-breath-2 {{ animation: flameBreath 17s ease-in-out infinite -4.9s; }}
    .flame-breath-3 {{ animation: flameBreath 23s ease-in-out infinite -9.1s; }}
    .ember-a {{ transform-box: fill-box; transform-origin: center; animation: emberRiseA 9.7s ease-out infinite; }}
    .ember-b {{ transform-box: fill-box; transform-origin: center; animation: emberRiseB 11.3s ease-out infinite; }}

    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .balrog-cycle {{ opacity: {b_rm:.2f}; }}
      .flame-breath-1, .flame-breath-2, .flame-breath-3 {{ opacity: 0.92; }}
      .shaft-ray {{ opacity: 0.90; }}
      .shaft-ray-2 {{ opacity: 0.85; }}
      .moon-floor {{ opacity: 0.85; }}
      .mist-rise-1, .mist-rise-2 {{ opacity: 0.60; }}
      {dust_core_rm} {{ opacity: 0.56; }}
      {dust_edge_rm} {{ opacity: 0.28; }}
      .far-mist-drift {{ opacity: 0.52; transform: none; }}
{drip_rm_rule}      .ember-a, .ember-b {{ opacity: 0; }}
    }}
  </style>

  <!-- Deep basalt base fill -->
  <rect width="1344" height="756" fill="#0b0e12"/>

  <g transform="translate(0, {y_shift})">
    <!-- 1. Photorealistic Mines of Moria Matte Painting Base -->
    <image href="data:image/jpeg;base64,{b64_img}" x="0" y="0" width="1344" height="756" preserveAspectRatio="none"/>

    <!-- 2. Combined Atmospheric Screen Layer: Far Mist, Moonlight Shaft, Dust Motes, Chasm Mist -->
    <g id="cavern-atmosphere" style="mix-blend-mode:screen">
      <ellipse cx="780" cy="395" rx="340" ry="74" fill="url(#farChasmMist)" class="far-mist-drift"/>
      <ellipse cx="320" cy="375" rx="260" ry="62" fill="url(#farChasmMist)" class="far-mist-drift" style="animation-delay:-37s"/>
      <polygon points="418,0 486,0 655,440 365,440" fill="url(#shaftGrad)" class="shaft-ray" filter="url(#blurSoft)"/>
      <polygon points="434,0 472,0 595,410 420,410" fill="url(#shaftGrad)" class="shaft-ray-2" filter="url(#blurGlow)"/>
      <ellipse cx="548" cy="402" rx="90" ry="16" fill="url(#moonFloorGrad)" class="moon-floor"/>
      <g id="cavern-dust">
        {dust_xml}
      </g>{drips_xml}
      <ellipse cx="595" cy="690" rx="220" ry="64" fill="url(#chasmMist)" class="mist-rise-1"/>
      <ellipse cx="442" cy="510" rx="110" ry="44" fill="url(#chasmMist)" class="mist-rise-2"/>
    </g>

    <!-- 3. Shadow & Flame: Balrog Crimson-Orange Chasm Underglow and Rising Embers -->
    <g id="balrog-stir" class="balrog-cycle" mask="url(#underBridgeMask)" style="mix-blend-mode:screen">
      <ellipse cx="615" cy="705" rx="330" ry="245" fill="url(#balrogDeepGlow)" class="flame-breath-1"/>
      <ellipse cx="615" cy="730" rx="195" ry="130" fill="url(#balrogDeepGlow)" class="flame-breath-2"/>
      <ellipse cx="438" cy="492" rx="115" ry="105" fill="url(#balrogFarGlow)" class="flame-breath-3"/>
      <g id="balrog-embers">
        {embers_xml}
      </g>
    </g>

    <!-- 3b. Warm Under-Arch Bridge Rim Reflection (synced to Balrog stir) -->
    <g id="bridge-rim" class="balrog-cycle" style="mix-blend-mode:screen">
      <path d="M 478 690 Q 560 572 762 518 Q 905 528 978 632"
            fill="none" stroke="url(#bridgeRimGrad)" stroke-width="5.5" stroke-linecap="round" filter="url(#blurGlow)"/>
    </g>
  </g>

  <!-- 4. {extra_fade_comment} -->
  {extra_fade}
</svg>
"""


def main() -> int:
    if not SRC_IMG.is_file():
        print(f"ERROR: Missing source matte painting: {SRC_IMG}", file=sys.stderr)
        return 1

    if not check_wcag(THEME_DARK):
        print("ERROR: WCAG contrast check failed!", file=sys.stderr)
        return 1

    THEMES_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    theme_path = THEMES_DIR / "moria-dark.json"
    theme_json = json.dumps(THEME_DARK, indent=2) + "\n"
    theme_path.write_text(theme_json, encoding="utf-8")
    assert len(theme_json.encode("utf-8")) <= 64 * 1024
    print(f"Wrote {theme_path.relative_to(ROOT)} ({len(theme_json.encode('utf-8')):,} bytes)")

    b64_img = base64.b64encode(SRC_IMG.read_bytes()).decode("ascii")
    for surface, fname in [("home", "moria-home.svg"), ("chat", "moria-chat.svg")]:
        svg = render_svg(b64_img, surface)
        out_path = ASSETS_DIR / fname
        out_path.write_text(svg, encoding="utf-8")
        sz = out_path.stat().st_size
        assert sz <= SVG_BUDGET_BYTES, f"{fname} exceeds {SVG_BUDGET_BYTES} bytes: {sz}"
        assert "<!DOCTYPE" not in svg and "<script" not in svg.lower()
        assert "prefers-reduced-motion" in svg
        root = ET.fromstring(svg)
        assert root.tag == "{http://www.w3.org/2000/svg}svg"
        print(f"Wrote {out_path.relative_to(ROOT)} ({sz:,} bytes / {sz / 1024:.1f} KiB) - XML OK")

    print("All checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
