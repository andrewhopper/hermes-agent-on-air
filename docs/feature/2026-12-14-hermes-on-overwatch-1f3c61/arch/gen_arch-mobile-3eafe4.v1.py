# File UUID: 7c2e5b91-3d4a-4f0b-a8e6-3eafe41f3c61
"""Mobile (phone width) render of hermes-fork-on-overwatch: same ids, stacked. Run: python gen_arch-mobile-3eafe4.v1.py"""
from pathlib import Path

W = 430
INK, MUTED, LINE, ACC = "#111111", "#444444", "#222222", "#b3470f"
groups = [
    ("1", "UI box: Hermes dashboard", [("1.1", "F3 launcher seam", True), ("1.2", "F4 upload publish", True),
                                      ("1.3", "Session list (next)", False), ("1.4", "Auth (next)", False)]),
    ("2", "AEH node", [("2.1", "ocp-hostd", False), ("2.2", "ocpfs export hermes-uploads", False),
                       ("2.3", "overwatchd", False)]),
    ("3", "AE2 guest (OCP container)", [("3.1", "Hermes TUI + agent", False), ("3.2", "F4 redeem", True),
                                        ("3.3", "state.db (SQLite) on /memory", False), ("3.4", "Hermes hook", False)]),
    ("4", "overwatch-control", [("4.1", "owgateway", False), ("4.2", "broker (Valkey)", False)]),
]
flows = ["(1) 1.1 to 2.1: ocp run", "(2) 2.1 to 3.1: start guest", "(3) 1.2 to 2.2: publish file",
         "(4) 2.2 to 3.2: ro mount", "(5) 3.4 to 2.3: hook events", "(6) 2.3 to 4.1: events up"]
out, y = [], 0
add = out.append
body = []
y = 96
for gid, title, kids in groups:
    gh = 44 + len(kids) * 52 + 8
    body.append(f'<rect id="n{gid}" x="16" y="{y}" width="{W-32}" height="{gh}" rx="6" fill="none" stroke="{LINE}" '
                'stroke-width="2" stroke-dasharray="6 4"/>')
    body.append(f'<text x="28" y="{y+28}" font-size="17" font-weight="700" fill="{INK}">{gid} {title}</text>')
    ky = y + 44
    for kid, kt, acc in kids:
        body.append(f'<rect id="n{kid}" x="28" y="{ky}" width="{W-56}" height="44" rx="6" fill="#ffffff" '
                    f'stroke="{ACC if acc else LINE}" stroke-width="2"/>')
        body.append(f'<text x="40" y="{ky+28}" font-size="16" fill="{INK}">{kid} {kt}</text>')
        ky += 52
    y += gh + 16
body.append(f'<text x="16" y="{y+12}" font-size="17" font-weight="700" fill="{INK}">Flow</text>')
for i, f in enumerate(flows):
    body.append(f'<text x="16" y="{y+40+i*24}" font-size="16" fill="{INK}">{f}</text>')
y += 40 + len(flows) * 24 + 16
H = y + 24
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
    'font-family="Inter, DejaVu Sans, sans-serif">')
add(f'<rect width="{W}" height="{H}" fill="#fafaf7"/>')
add(f'<text x="16" y="40" font-size="21" font-weight="700" fill="{INK}">Hermes fork on Overwatch</text>')
add(f'<text x="16" y="68" font-size="16" fill="{MUTED}">Four seams. Accent = this PR.</text>')
out += body
add(f'<text x="12" y="{H-12}" font-size="13" fill="{MUTED}">Asset: hermes-fork-on-overwatch · 3eafe4 · v1 · 2026-12-14</text>')
add('</svg>')
here = Path(__file__).parent
svg = here / "hermes-fork-on-overwatch-mobile-3eafe4.v1.svg"
svg.write_text("\n".join(out))
import cairosvg  # noqa: E402
cairosvg.svg2png(url=str(svg), write_to=str(here / "hermes-fork-on-overwatch-mobile-3eafe4.v1.png"), output_width=W * 3)
