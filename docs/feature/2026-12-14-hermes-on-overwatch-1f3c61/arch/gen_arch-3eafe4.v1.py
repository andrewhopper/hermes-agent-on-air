# File UUID: 3eafe4a0-6c1d-4b8e-9f20-1f3c61d2a7b5
"""Renders arch/hermes-fork-on-overwatch-3eafe4.v1.{svg,png}. Run: python gen_arch-3eafe4.v1.py"""
from pathlib import Path

W, H = 1440, 800
INK, MUTED, LINE, ACC = "#111111", "#444444", "#222222", "#b3470f"
out = []
add = out.append
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
    'font-family="Inter, DejaVu Sans, sans-serif">')
add('<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
    f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>')
add(f'<rect width="{W}" height="{H}" fill="#fafaf7"/>')
add(f'<text x="32" y="44" font-size="24" font-weight="700" fill="{INK}">Hermes fork on Overwatch + OCP: four seams</text>')
add(f'<text x="32" y="70" font-size="15" fill="{MUTED}">Fork andrewhopper/hermes-agent-on-air, branch claude/hermes-on-overwatch. '
    'Canonical: overwatch docs/ARCHITECTURE.md</text>')


def box(x, y, w, h, nid, title, lines=(), accent=False, container=False):
    stroke = ACC if accent else LINE
    fill = "none" if container else "#ffffff"
    dash = ' stroke-dasharray="6 4"' if container else ""
    add(f'<rect id="n{nid}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="2"{dash}/>')
    add(f'<text x="{x+12}" y="{y+24}" font-size="16" font-weight="700" fill="{INK}">{nid} {title}</text>')
    for i, ln in enumerate(lines):
        add(f'<text x="{x+12}" y="{y+46+i*20}" font-size="14" fill="{MUTED}">{ln}</text>')


def arrow(x1, y1, x2, y2, label, lx, ly):
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINE}" stroke-width="2" marker-end="url(#a)"/>')
    add(f'<text x="{lx}" y="{ly}" font-size="14" font-weight="600" fill="{INK}">{label}</text>')


# 1 UI box
box(32, 100, 344, 470, "1", "UI box: Hermes dashboard", container=True)
box(52, 150, 304, 90, "1.1", "F3 launcher seam", ["HERMES_AGENT_LAUNCHER", "chat runs `ocp run`, not the agent"], accent=True)
box(52, 260, 304, 90, "1.2", "F4 upload publish", ["copy to ocpfs export", "receipt gets an ocpfs ref"], accent=True)
box(52, 370, 304, 90, "1.3", "Session list (next)", ["read guest state.db through", "the /memory export, read-only"])
box(52, 480, 304, 70, "1.4", "Auth (next)", ["shared broker sign-in + OBO grant"])

# 2 node
box(548, 100, 344, 470, "2", "AEH node", container=True)
box(568, 150, 304, 90, "2.1", "ocp-hostd", ["places one guest per session", "mounts /workspace /memory /uploads"])
box(568, 260, 304, 90, "2.2", "ocpfs export hermes-uploads", ["storage gateway backed (spec 5.3)", "UI writes, guest reads ro"])
box(568, 370, 304, 90, "2.3", "overwatchd", ["local socket: hook events, e-stop", "one outbound link to owgateway"])

# 3 guest
box(1064, 100, 344, 470, "3", "AE2 guest (OCP container)", container=True)
box(1084, 150, 304, 90, "3.1", "Hermes TUI + agent", ["image hermes, entrypoint @default", "terminal tools run here"])
box(1084, 260, 304, 90, "3.2", "F4 redeem", ["HERMES_OCPFS_UPLOADS_MOUNT", "checks path, size, sha256"], accent=True)
box(1084, 370, 304, 90, "3.3", "state.db (SQLite)", ["HERMES_HOME on /memory", "no new DB provider"])
box(1084, 480, 304, 70, "3.4", "Hermes hook", ["Pre/PostToolUse to overwatchd"])

# 4 control plane
box(548, 610, 860, 120, "4", "overwatch-control", container=True)
box(568, 650, 400, 64, "4.1", "owgateway", ["gRPC edge, nodes dial out"])
box(988, 650, 400, 64, "4.2", "broker (Valkey)", ["ocp.container.run, ocp.io.*"])

arrow(356, 195, 568, 195, "(1) ocp run", 400, 185)
arrow(872, 195, 1084, 195, "(2) start guest", 912, 185)
arrow(356, 305, 568, 305, "(3) publish file", 392, 295)
arrow(872, 305, 1084, 305, "(4) ro mount", 920, 295)
arrow(1084, 515, 872, 440, "(5) hook events", 920, 500)
arrow(768, 460, 768, 650, "(6) events up", 780, 590)
add(f'<text x="32" y="{H-20}" font-size="13" fill="{MUTED}">Asset: hermes-fork-on-overwatch · 3eafe4 · v1 · 2026-12-14 · '
    'accent = fork deltas in this PR</text>')
add('</svg>')

here = Path(__file__).parent
svg = here / "hermes-fork-on-overwatch-3eafe4.v1.svg"
svg.write_text("\n".join(out))
import cairosvg  # noqa: E402
cairosvg.svg2png(url=str(svg), write_to=str(here / "hermes-fork-on-overwatch-3eafe4.v1.png"), output_width=W * 2)
