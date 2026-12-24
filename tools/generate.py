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
        "comment": "#7d8b9e",
        "punctuation": "#99a6b8",
        "property": "#82bce6",
        "deleted": "#f26d6b",
        "inserted": "#74c994",
        "tag": "#ff6e38",
        "constant": "#f2b852",
        "number": "#f59e56",
        "string": "#8fd1a2",
        "attrName": "#ebd086",
        "builtin": "#76c4d4",
        "operator": "#d49c6e",
        "variable": "#dfe6ee",
        "attrValue": "#8fd1a2",
        "keyword": "#c49eeb",
        "function": "#f5914a",
        "className": "#f2cb82",
        "regex": "#e386a2",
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
            "opacity": 0.78,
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
        ("syntax.comment / background", syntax["comment"], seeds["background"], 3.0),
        ("syntax.comment / card", syntax["comment"], seeds["card"], 3.0),
    ]
    print(f"WCAG 2.1 Contrast Check ({theme['id']}):")
    ok = True
    for name, fg, bg, req in checks:
        ratio = contrast_ratio(fg, bg)
        status = "PASS" if ratio >= req else "LOW"
        if status == "LOW":
            ok = False
        print(f"  {status:4s}  {ratio:5.2f}:1 (req >= {req:.1f}:1)  {name} ({fg} on {bg})")
    return ok


def build_dust_motes() -> str:
    """Tiny dust motes drifting lazily through the pale shaft of cavern light."""
    motes = [
        (438, 125, 1.1, 14.5, -2.0), (468, 178, 0.9, 17.2, -6.1),
        (492, 224, 1.2, 15.8, -10.4), (518, 276, 1.0, 19.0, -3.7),
        (456, 252, 0.9, 16.4, -8.2), (542, 312, 1.1, 18.1, -12.6),
        (482, 338, 0.9, 15.0, -5.3), (568, 365, 1.0, 20.4, -1.5),
        (432, 198, 0.85, 16.9, -9.8), (508, 152, 1.0, 14.0, -4.4),
    ]
    return "\n      ".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#d6e8f8" class="dust-float" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for x, y, r, dur, delay in motes
    )


def build_balrog_embers() -> str:
    """Bright fiery embers rising from the abyssal chasm when the Balrog stirs below."""
    embers = [
        (525, 725, 1.8, 9.2, -1.0, "ember-a"),
        (572, 740, 1.5, 10.8, -4.1, "ember-b"),
        (618, 715, 2.0, 9.8, -2.4, "ember-a"),
        (658, 736, 1.6, 11.4, -5.8, "ember-b"),
        (705, 720, 1.8, 10.2, -3.2, "ember-a"),
        (595, 690, 1.5, 8.8, -6.5, "ember-b"),
        (438, 540, 1.4, 10.6, -4.7, "ember-b"),
        (462, 526, 1.5, 9.5, -1.9, "ember-a"),
        (418, 534, 1.3, 11.1, -7.2, "ember-a"),
    ]
    return "\n      ".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ff9436" class="{cls}" '
        f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>'
        for x, y, r, dur, delay, cls in embers
    )


def render_svg(b64_img: str, surface: str) -> str:
    y_shift = -46 if surface == "home" else 0
    dust_xml = build_dust_motes()
    embers_xml = build_balrog_embers()

    extra_fade = (
        '<rect x="0" y="545" width="1344" height="211" fill="url(#homeBottomFade)"/>'
        if surface == "home"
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
    <filter id="blurTight" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.4"/>
    </filter>

    <!-- Under-Bridge Mask: protects the foreground Bridge of Khazad-dum stonework
         so the Balrog's abyssal crimson glow rises cleanly from the chasm beneath it -->
    <mask id="underBridgeMask">
      <rect x="0" y="0" width="1344" height="756" fill="#ffffff"/>
      <path d="M 350 560 L 455 545 Q 660 462 855 480 L 1060 510 L 1040 555 Q 840 515 740 538 Q 585 572 470 675 L 350 660 Z"
            fill="#000000" opacity="0.88" filter="url(#blurTight)"/>
    </mask>

    <!-- Cavern Moonlight Shaft (dims and shifts subtly as unseen clouds pass above the roof cleft) -->
    <linearGradient id="shaftGrad" x1="25%" y1="0%" x2="72%" y2="100%">
      <stop offset="0%" stop-color="#dcf0ff" stop-opacity="0.38"/>
      <stop offset="45%" stop-color="#96c2e8" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#5c82a8" stop-opacity="0"/>
    </linearGradient>

    <!-- Abyssal Chasm Mist -->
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
      <stop offset="0%" stop-color="#ff8c28" stop-opacity="0.92"/>
      <stop offset="42%" stop-color="#e62c06" stop-opacity="0.58"/>
      <stop offset="78%" stop-color="#8a1002" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#3a0400" stop-opacity="0"/>
    </radialGradient>

    <!-- Surface Fades -->
    <linearGradient id="homeBottomFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0b0e12" stop-opacity="0"/>
      <stop offset="48%" stop-color="#0b0e12" stop-opacity="0.72"/>
      <stop offset="84%" stop-color="#0b0e12" stop-opacity="0.98"/>
      <stop offset="100%" stop-color="#0b0e12" stop-opacity="1"/>
    </linearGradient>
    <radialGradient id="chatVignette" cx="50%" cy="48%" r="74%">
      <stop offset="0%" stop-color="#0b0e12" stop-opacity="0.14"/>
      <stop offset="70%" stop-color="#0b0e12" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#06080b" stop-opacity="0.54"/>
    </radialGradient>
  </defs>

  <style>
    /* Cavern Moonlight Shaft (subtle slow cloud-passing drift + dimming) and Dust Motes */
    @keyframes shaftCloudPass {{
      0%, 100% {{ opacity: 0.94; transform: translateX(0px) skewX(0deg); }}
      24% {{ opacity: 0.36; transform: translateX(10px) skewX(1.2deg); }}
      38% {{ opacity: 0.22; transform: translateX(14px) skewX(1.6deg); }}
      58% {{ opacity: 0.88; transform: translateX(4px) skewX(0.4deg); }}
      78% {{ opacity: 0.54; transform: translateX(-8px) skewX(-0.9deg); }}
    }}
    @keyframes shaftCloudPass2 {{
      0%, 100% {{ opacity: 0.72; transform: translateX(0px); }}
      35% {{ opacity: 0.24; transform: translateX(-12px); }}
      68% {{ opacity: 0.90; transform: translateX(10px); }}
    }}
    @keyframes dustFloat {{
      0%, 100% {{ transform: translate(0px, 0px) scale(0.75); opacity: 0.16; }}
      38% {{ transform: translate(12px, 18px) scale(1.1); opacity: 0.78; }}
      72% {{ transform: translate(-8px, 34px) scale(0.9); opacity: 0.45; }}
    }}
    @keyframes mistRise {{
      0%, 100% {{ transform: translate(-18px, 8px); opacity: 0.42; }}
      50% {{ transform: translate(22px, -12px); opacity: 0.78; }}
    }}
    .shaft-ray {{ transform-origin: 448px 0px; animation: shaftCloudPass 42s ease-in-out infinite; }}
    .shaft-ray-2 {{ transform-origin: 452px 0px; animation: shaftCloudPass2 57s ease-in-out infinite -14s; }}
    .dust-float {{ transform-box: fill-box; transform-origin: center; animation: dustFloat 16s ease-in-out infinite; }}
    .mist-rise {{ animation: mistRise 28s ease-in-out infinite; }}

    /* Balrog Stirring Below the Bridge of Khazad-dum (44s cycle, bold unmistakable crimson-orange glow) */
    @keyframes balrogCycle {{
      0%, 18% {{ opacity: 0.12; }}
      32% {{ opacity: 0.96; }}
      46% {{ opacity: 0.74; }}
      60% {{ opacity: 1.00; }}
      76% {{ opacity: 0.82; }}
      90%, 100% {{ opacity: 0.12; }}
    }}
    @keyframes flameBreath {{
      0%, 100% {{ transform: scale(0.94); }}
      38% {{ transform: scale(1.08); }}
      72% {{ transform: scale(0.98); }}
    }}
    @keyframes emberRiseA {{
      0% {{ transform: translate(0px, 0px) scale(0.7); opacity: 0; }}
      18% {{ opacity: 0.96; }}
      82% {{ opacity: 0.56; }}
      100% {{ transform: translate(-24px, -185px) scale(0.25); opacity: 0; }}
    }}
    @keyframes emberRiseB {{
      0% {{ transform: translate(0px, 0px) scale(0.6); opacity: 0; }}
      20% {{ opacity: 0.90; }}
      84% {{ opacity: 0.46; }}
      100% {{ transform: translate(20px, -165px) scale(0.25); opacity: 0; }}
    }}
    .balrog-cycle {{ animation: balrogCycle 44s ease-in-out infinite; }}
    .flame-breath {{ transform-box: fill-box; transform-origin: center bottom; animation: flameBreath 3.8s ease-in-out infinite; }}
    .ember-a {{ animation: emberRiseA 9.5s ease-out infinite; }}
    .ember-b {{ animation: emberRiseB 11.0s ease-out infinite; }}

    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .balrog-cycle {{ opacity: 0.78; }}
      .dust-float {{ opacity: 0.45; }}
    }}
  </style>

  <!-- Deep basalt base fill -->
  <rect width="1344" height="756" fill="#0b0e12"/>

  <g transform="translate(0, {y_shift})">
    <!-- 1. Photorealistic Mines of Moria Matte Painting Base -->
    <image href="data:image/jpeg;base64,{b64_img}" x="0" y="0" width="1344" height="756" preserveAspectRatio="none"/>

    <!-- 2. Pale Shaft of Cavern Moonlight (slow cloud-passing shimmer) and Drifting Dust Motes -->
    <g id="cavern-light" style="mix-blend-mode:screen">
      <polygon points="418,0 486,0 655,440 365,440" fill="url(#shaftGrad)" class="shaft-ray" filter="url(#blurSoft)"/>
      <polygon points="434,0 472,0 595,410 420,410" fill="url(#shaftGrad)" class="shaft-ray-2" filter="url(#blurGlow)"/>
      <g filter="url(#blurTight)">
        {dust_xml}
      </g>
    </g>

    <!-- 3. Cool Subterranean Chasm Mist -->
    <g id="chasm-mist" style="mix-blend-mode:screen" filter="url(#blurSoft)">
      <ellipse cx="595" cy="690" rx="220" ry="64" fill="url(#chasmMist)" class="mist-rise"/>
      <ellipse cx="442" cy="510" rx="110" ry="44" fill="url(#chasmMist)" class="mist-rise" style="animation-delay:-12s"/>
    </g>

    <!-- 4. Shadow & Flame: Balrog Crimson-Orange Chasm Underglow and Rising Embers -->
    <g id="balrog-stir" class="balrog-cycle" mask="url(#underBridgeMask)" style="mix-blend-mode:screen">
      <ellipse cx="615" cy="705" rx="330" ry="245" fill="url(#balrogDeepGlow)" class="flame-breath" filter="url(#blurSoft)"/>
      <ellipse cx="615" cy="730" rx="195" ry="130" fill="url(#balrogDeepGlow)" class="flame-breath" style="animation-delay:-1.2s" filter="url(#blurGlow)"/>
      <ellipse cx="438" cy="508" rx="165" ry="145" fill="url(#balrogFarGlow)" class="flame-breath" style="animation-delay:-2.1s" filter="url(#blurSoft)"/>
      <g filter="url(#blurTight)">
        {embers_xml}
      </g>
    </g>
  </g>

  <!-- 5. Surface-specific edge glaze / Home bottom fade -->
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
