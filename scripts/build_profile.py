#!/usr/bin/env python3
"""Generate dark and light animated SVG profile cards for tmk69545-gif."""

from __future__ import annotations

import html
import math
from collections import deque
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
AVATAR_PATH = ASSETS_DIR / "avatar.jpg"

FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

GLYPHS_5X7: Dict[str, Tuple[str, ...]] = {
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "4": ("10001", "10001", "10001", "11111", "00001", "00001", "00001"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
}

THEMES: Dict[str, Dict[str, object]] = {
    "dark": {
        "bg": "#0d1117",
        "card_bg": "#11161f",
        "card_border": "#262d38",
        "border": "#28303d",
        "text": "#f0f6fc",
        "muted": "#8b949e",
        "subtle": "#484f58",
        "grid_off": "#161b22",
        "grid_dim": "#1e2530",
        "accent": "#fb714c",
        "accent_bright": "#ff9e7d",
        "accent_glow": "#f97316",
        "ramp": ("#1b2029", "#5c2116", "#9e351e", "#e0532c", "#fb714c"),
        "badge_bg": "#1a2029",
        "badge_border": "#2f3745",
        "branch": "#30363d",
        "commit_hash": "#fb923c",
        "commit_tag": "#fda4af",
        "frame_bg": "#090c11",
    },
    "light": {
        "bg": "#ffffff",
        "card_bg": "#f6f8fa",
        "card_border": "#d8dee4",
        "border": "#d0d7de",
        "text": "#1f2328",
        "muted": "#59636e",
        "subtle": "#8c959f",
        "grid_off": "#eef2f6",
        "grid_dim": "#e2e8f0",
        "accent": "#e8542a",
        "accent_bright": "#ff7a52",
        "accent_glow": "#ea580c",
        "ramp": ("#eaeef2", "#fed7aa", "#fdba74", "#f97316", "#dc2626"),
        "badge_bg": "#eff2f6",
        "badge_border": "#d0d7de",
        "branch": "#d0d7de",
        "commit_hash": "#c2410c",
        "commit_tag": "#be123c",
        "frame_bg": "#f3f6fa",
    },
}

STACK_LEFT: Sequence[Tuple[str, int, str]] = (
    ("TypeScript / JS", 13, "web & backend"),
    ("C / Binder IPC", 11, "native android"),
    ("Shell / KernelSU", 12, "rom & scripts"),
    ("HTML5 / CSS3", 13, "ui & motion"),
    ("Docker / Deploy", 10, "containers"),
    ("PLpgSQL / SQL", 10, "data layer"),
)

STACK_RIGHT: Sequence[Tuple[str, int, str]] = (
    ("Three.js / WebGL", 11, "3d video"),
    ("AI Harnesses", 12, "cinema studio"),
    ("Java / Android", 10, "system apps"),
    ("Self-Hosted Infra", 12, "mail & cloud"),
    ("Makefile / Build", 10, "toolchains"),
    ("Git / Automation", 13, "cli & ci"),
)

COMMIT_LOGS: Sequence[Tuple[str, str, str]] = (
    ("a1f8c3d", "main", "AI & 3D Web — Generative video composer, Cinema Studio & AI harnesses"),
    ("7b2e904", "infra", "Self-Hosted — Mailflare email stack, Telegram storage & Docker workflows"),
    ("4d91a62", "android", "Systems — Native C Binder IPC keymapper & KernelSU WebUIs (CMF Phone 2 Pro)"),
    ("2c50f1e", "web", "Product — Web engineering & interactive digital builds at ezzyone.com"),
)

PUBLIC_BUILDS: Sequence[Tuple[str, str, str, str, int]] = (
    (
        "Open-ganerative-ai-harness",
        "Three.js r186 real-time 3D video composer & Cinema Studio",
        "with multi-harness AI generation switcher.",
        "JavaScript · Docker",
        15,
    ),
    (
        "mailflare-v1",
        "Self-hosted email infrastructure & deployment pipeline",
        "supporting Telegram storage & PostgreSQL.",
        "TypeScript · PLpgSQL",
        14,
    ),
    (
        "universal-keymapper",
        "Native Android Binder IPC keymapper with optimized",
        "keyevent screenshot service & synced WebUI.",
        "C · Shell · Makefile",
        13,
    ),
    (
        "galaga-ram-booster",
        "Stock Nothing OS virtual RAM booster (+8GB) for",
        "CMF Phone 2 Pro custom ROMs with KernelSU WebUI.",
        "Shell · Java · HTML",
        12,
    ),
    (
        "liveboot_verbos-boot-galaga",
        "Unix-style verbose dmesg + logcat boot animation",
        "for Nothing CMF Phone 2 Pro & AOSP/custom ROMs.",
        "Shell · AOSP",
        11,
    ),
    (
        "invitation",
        "Responsive web invitation experience featuring",
        "countdown timer, maps integration & audio.",
        "JavaScript · CSS",
        10,
    ),
)


def esc(value: str) -> str:
    """Escape XML entities cleanly."""
    return html.escape(value, quote=True)


def extract_portrait_pixels(image_path: Path, grid_size: int = 28) -> List[Tuple[int, int, Tuple[int, int, int]]]:
    """Sample portrait into a crisp grid while removing outer studio backdrop via border flood-fill."""
    with Image.open(image_path) as raw:
        rgb_img = raw.convert("RGB").resize((grid_size, grid_size), Image.Resampling.LANCZOS)

    px = rgb_img.load()
    corners = [px[0, 0], px[grid_size - 1, 0], px[0, grid_size - 1], px[grid_size - 1, grid_size - 1]]
    bg_r = sum(c[0] for c in corners) / 4.0
    bg_g = sum(c[1] for c in corners) / 4.0
    bg_b = sum(c[2] for c in corners) / 4.0

    def is_bg(r: int, g: int, b: int) -> bool:
        dist = math.sqrt((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2)
        return dist < 34.0

    visited = [[False] * grid_size for _ in range(grid_size)]
    bg_mask = [[False] * grid_size for _ in range(grid_size)]
    queue: deque[Tuple[int, int]] = deque()

    for x in range(grid_size):
        for y in (0, grid_size - 1):
            if not visited[y][x] and is_bg(*px[x, y]):
                visited[y][x] = True
                queue.append((x, y))
    for y in range(grid_size):
        for x in (0, grid_size - 1):
            if not visited[y][x] and is_bg(*px[x, y]):
                visited[y][x] = True
                queue.append((x, y))

    while queue:
        cx, cy = queue.popleft()
        bg_mask[cy][cx] = True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < grid_size and 0 <= ny < grid_size and not visited[ny][nx]:
                if is_bg(*px[nx, ny]):
                    visited[ny][nx] = True
                    queue.append((nx, ny))

    pixels: List[Tuple[int, int, Tuple[int, int, int]]] = []
    for y in range(grid_size):
        for x in range(grid_size):
            if not bg_mask[y][x]:
                pixels.append((x, y, px[x, y]))
    return pixels


def quantize_rgb(rgb: Tuple[int, int, int], dark_mode: bool) -> str:
    """Keep colors clean and slightly richer against dark/light surfaces."""
    r, g, b = rgb
    step = 12
    qr = min(255, max(0, round(r / step) * step))
    qg = min(255, max(0, round(g / step) * step))
    qb = min(255, max(0, round(b / step) * step))
    if dark_mode and qr < 48 and qg < 48 and qb < 48:
        qr = min(255, qr + 16)
        qg = min(255, qg + 14)
        qb = min(255, qb + 16)
    return f"#{qr:02x}{qg:02x}{qb:02x}"


def build_name_matrix(text: str) -> Tuple[int, int, List[Tuple[int, int]]]:
    """Return grid dimensions and active (col, row) coordinates for 5x7 pixel font."""
    active: List[Tuple[int, int]] = []
    col_offset = 0
    for idx, ch in enumerate(text.upper()):
        glyph = GLYPHS_5X7[ch]
        for r_idx, row in enumerate(glyph):
            for c_idx, bit in enumerate(row):
                if bit == "1":
                    active.append((col_offset + c_idx, r_idx))
        col_offset += 5 + (1 if idx < len(text) - 1 else 0)
    return col_offset, 7, active


def render_shell(width: int, height: int, theme: Dict[str, object], body: str, styles: str) -> str:
    """Wrap card chrome and shared SVG container."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" role="img">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.12; }}
    }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 0.45; transform: scale(0.92); }}
      50% {{ opacity: 1; transform: scale(1); }}
    }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    .dot-pulse {{ animation: pulseDot 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
{styles}
  </style>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12" fill="{theme['bg']}" stroke="{theme['border']}"/>
{body}
</svg>
"""


def render_header(
    theme: Dict[str, object],
    title: str,
    cmd: str,
    y: int = 34,
    right_badge: str = "",
    width: int = 860,
) -> str:
    """Render uniform section header matching the terminal-square aesthetic."""
    parts = [
        f'  <rect x="28" y="{y - 11}" width="11" height="11" rx="2.5" fill="{theme["accent"]}" class="dot-pulse"/>',
        f'  <text x="48" y="{y - 1}" class="mono" font-size="14" font-weight="700" fill="{theme["text"]}">{esc(title)}</text>',
        f'  <text x="{58 + len(title) * 8.6:.1f}" y="{y - 1}" class="mono" font-size="13" fill="{theme["muted"]}">{esc(cmd)}</text>',
    ]
    if right_badge:
        bx = width - 28 - len(right_badge) * 7.4 - 22
        parts.append(
            f'  <rect x="{bx:.1f}" y="{y - 16}" width="{len(right_badge) * 7.4 + 22:.1f}" height="22" rx="6" '
            f'fill="{theme["badge_bg"]}" stroke="{theme["badge_border"]}"/>'
        )
        parts.append(
            f'  <text x="{bx + 11:.1f}" y="{y - 1}" class="mono" font-size="11.5" fill="{theme["muted"]}">{esc(right_badge)}</text>'
        )
    return "\n".join(parts)


def render_hero(theme: Dict[str, object], dark_mode: bool, pixels: Sequence[Tuple[int, int, Tuple[int, int, int]]]) -> str:
    """Generate animated hero SVG with pixel-by-pixel name and pixelated portrait."""
    width, height = 860, 356
    cols, rows, active_name = build_name_matrix("UNKNOWN")
    active_set = set(active_name)

    styles = f"""
    @keyframes nameLit {{
      0%, 6% {{ opacity: 0.18; fill: {theme['grid_dim']}; }}
      14% {{ opacity: 1; fill: {theme['accent_bright']}; }}
      24%, 88% {{ opacity: 1; fill: {theme['accent']}; }}
      96%, 100% {{ opacity: 0.25; fill: {theme['grid_dim']}; }}
    }}
    @keyframes pixBuild {{
      0%, 5% {{ opacity: 0.12; transform: scale(0.45); }}
      16% {{ opacity: 1; transform: scale(1.08); }}
      24%, 88% {{ opacity: 1; transform: scale(1); }}
      96%, 100% {{ opacity: 0.2; transform: scale(0.7); }}
    }}
    @keyframes ambientSpark {{
      0%, 100% {{ opacity: 0.18; }}
      50% {{ opacity: 0.92; }}
    }}
    @keyframes slideLine {{
      0%, 8% {{ opacity: 0.2; transform: translateY(4px); }}
      18%, 90% {{ opacity: 1; transform: translateY(0); }}
      98%, 100% {{ opacity: 0.25; }}
    }}
    .name-sq {{ animation: nameLit 11s ease-in-out infinite; }}
    .pix-sq {{ animation: pixBuild 11s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    .spark {{ animation: ambientSpark 3.8s ease-in-out infinite; }}
    .hero-line {{ animation: slideLine 11s ease-in-out infinite; }}
    """

    lines: List[str] = [
        render_header(theme, "tmk69545-gif", "/ README.md", y=34, right_badge="ezzyone.com", width=width),
        f'  <line x1="28" y1="50" x2="{width - 28}" y2="50" stroke="{theme["border"]}" stroke-opacity="0.7"/>',
    ]

    # Background subtle contribution matrix across hero left region
    grid_x0, grid_y0, pitch, sq = 32, 68, 9.8, 7.6
    for gy in range(9):
        for gx in range(51):
            cx = grid_x0 + gx * pitch
            cy = grid_y0 + gy * pitch
            nx, ny = gx - 2, gy - 1
            if 0 <= nx < cols and 0 <= ny < rows and (nx, ny) in active_set:
                delay = (nx * 0.045 + ny * 0.03)
                lines.append(
                    f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{sq}" height="{sq}" rx="1.8" '
                    f'fill="{theme["accent"]}" class="name-sq" style="animation-delay:{delay:.2f}s"/>'
                )
            else:
                lines.append(
                    f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{sq}" height="{sq}" rx="1.8" fill="{theme["grid_off"]}"/>'
                )

    # Bio & terminal lines under the pixel-matrix name
    lines.extend([
        f'  <text x="34" y="182" class="mono hero-line" style="animation-delay:0.6s" font-size="12.5" fill="{theme["commit_hash"]}">$ whoami --builder</text>',
        f'  <rect x="176" y="171" width="7" height="13" rx="1" fill="{theme["accent"]}" class="cursor"/>',
        f'  <text x="34" y="212" class="sans hero-line" style="animation-delay:0.85s" font-size="21" font-weight="700" fill="{theme["text"]}">unknown  ·  AI, Web &amp; Android Systems</text>',
        f'  <text x="34" y="240" class="sans hero-line" style="animation-delay:1.05s" font-size="13.5" fill="{theme["muted"]}">Shipping generative 3D/AI video studios, self-hosted email infra,</text>',
        f'  <text x="34" y="260" class="sans hero-line" style="animation-delay:1.2s" font-size="13.5" fill="{theme["muted"]}">and low-level Binder IPC / KernelSU tools for Nothing CMF Phone 2 Pro.</text>',
    ])

    # Compact status pills at bottom-left
    pills = ("6 public repos", "TS · JS · C · Shell", "Three.js · Docker · Android")
    px = 34.0
    for idx, label in enumerate(pills):
        pw = len(label) * 7.0 + 20.0
        lines.append(
            f'  <rect x="{px:.1f}" y="286" width="{pw:.1f}" height="24" rx="6" '
            f'fill="{theme["badge_bg"]}" stroke="{theme["badge_border"]}" class="hero-line" style="animation-delay:{1.35 + idx * 0.1:.2f}s"/>'
        )
        lines.append(
            f'  <text x="{px + 10:.1f}" y="302" class="mono hero-line" style="animation-delay:{1.35 + idx * 0.1:.2f}s" '
            f'font-size="11" fill="{theme["muted"]}">{esc(label)}</text>'
        )
        px += pw + 8.0

    # Right panel: pixel portrait frame
    frame_x, frame_y, frame_size = 576, 66, 254
    lines.append(
        f'  <rect x="{frame_x}" y="{frame_y}" width="{frame_size}" height="{frame_size}" rx="12" '
        f'fill="{theme["frame_bg"]}" stroke="{theme["card_border"]}"/>'
    )

    # Subtle underlying 28x28 pixel grid inside the avatar frame
    p_pitch, p_sq = 8.4, 6.8
    p_x0 = frame_x + (frame_size - 28 * p_pitch) / 2.0 + 0.8
    p_y0 = frame_y + (frame_size - 28 * p_pitch) / 2.0 + 0.8

    # Ambient contribution sparkles behind empty portrait cells
    ramp = theme["ramp"]
    spark_coords = [
        (2, 3), (4, 1), (24, 2), (26, 5), (1, 10), (26, 12),
        (3, 18), (25, 20), (2, 24), (25, 25), (6, 2), (22, 4),
        (0, 15), (27, 16), (4, 26), (23, 26),
    ]
    spark_set = set(spark_coords)
    for sx, sy in spark_coords:
        cx = p_x0 + sx * p_pitch
        cy = p_y0 + sy * p_pitch
        col = ramp[2 + (sx + sy) % 3]
        delay = ((sx * 7 + sy * 13) % 25) * 0.14
        lines.append(
            f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{p_sq}" height="{p_sq}" rx="1.6" '
            f'fill="{col}" class="spark" style="animation-delay:{delay:.2f}s"/>'
        )

    # Portrait pixels lighting up square by square
    for x, y, rgb in pixels:
        if (x, y) in spark_set:
            continue
        cx = p_x0 + x * p_pitch
        cy = p_y0 + y * p_pitch
        fill = quantize_rgb(rgb, dark_mode=dark_mode)
        # Diagonal wave from center-bottom outward
        dist = abs(x - 14) * 0.04 + (28 - y) * 0.035
        lines.append(
            f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{p_sq}" height="{p_sq}" rx="1.6" '
            f'fill="{fill}" class="pix-sq" style="animation-delay:{dist:.2f}s"/>'
        )

    lines.append(
        f'  <text x="{frame_x + frame_size / 2:.1f}" y="336" text-anchor="middle" class="mono" font-size="10.5" fill="{theme["subtle"]}">28×28 contribution-square avatar</text>'
    )

    return render_shell(width, height, theme, "\n".join(lines), styles)


def render_about(theme: Dict[str, object]) -> str:
    """Generate animated git-log about section."""
    width, height = 860, 224
    styles = f"""
    @keyframes revealRow {{
      0%, 6% {{ opacity: 0.22; transform: translateX(-6px); }}
      18%, 90% {{ opacity: 1; transform: translateX(0); }}
      98%, 100% {{ opacity: 0.25; }}
    }}
    @keyframes nodeLight {{
      0%, 6% {{ fill: {theme['grid_dim']}; }}
      15% {{ fill: {theme['accent_bright']}; }}
      24%, 90% {{ fill: {theme['accent']}; }}
      98%, 100% {{ fill: {theme['grid_dim']}; }}
    }}
    .log-row {{ animation: revealRow 11s ease-in-out infinite; }}
    .log-node {{ animation: nodeLight 11s ease-in-out infinite; }}
    """

    lines: List[str] = [
        render_header(theme, "about", "git log --graph --oneline", y=34, width=width),
        f'  <line x1="28" y1="50" x2="{width - 28}" y2="50" stroke="{theme["border"]}" stroke-opacity="0.7"/>',
        f'  <line x1="42" y1="78" x2="42" y2="192" stroke="{theme["branch"]}" stroke-width="2" stroke-dasharray="4 3"/>',
    ]

    for idx, (sha, tag, desc) in enumerate(COMMIT_LOGS):
        y = 84 + idx * 35
        delay = 0.25 + idx * 0.35
        lines.extend([
            f'  <rect x="36" y="{y - 10}" width="12" height="12" rx="3" fill="{theme["accent"]}" class="log-node" style="animation-delay:{delay:.2f}s"/>',
            f'  <g class="log-row" style="animation-delay:{delay + 0.08:.2f}s">',
            f'    <text x="62" y="{y}" class="mono" font-size="12.5" font-weight="600" fill="{theme["commit_hash"]}">{esc(sha)}</text>',
            f'    <text x="124" y="{y}" class="mono" font-size="12" fill="{theme["commit_tag"]}">({esc(tag)})</text>',
            f'    <text x="200" y="{y}" class="sans" font-size="13.5" fill="{theme["text"]}">{esc(desc)}</text>',
            '  </g>',
        ])

    return render_shell(width, height, theme, "\n".join(lines), styles)


def render_stack(theme: Dict[str, object]) -> str:
    """Generate self-building contribution-square stack bars."""
    width, height = 860, 268
    ramp = theme["ramp"]
    styles = f"""
    @keyframes barSq {{
      0%, 6% {{ opacity: 0.22; transform: scale(0.75); }}
      16%, 90% {{ opacity: 1; transform: scale(1); }}
      98%, 100% {{ opacity: 0.25; transform: scale(0.8); }}
    }}
    .bar-sq {{ animation: barSq 11s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    """

    lines: List[str] = [
        render_header(theme, "stack", "ls ~/stack | wc -l  12", y=34, right_badge="public repos", width=width),
        f'  <line x1="28" y1="50" x2="{width - 28}" y2="50" stroke="{theme["border"]}" stroke-opacity="0.7"/>',
    ]

    def draw_column(items: Sequence[Tuple[str, int, str]], x_base: int, base_delay: float) -> None:
        for row_idx, (name, level, _note) in enumerate(items):
            y = 82 + row_idx * 30
            lines.append(
                f'  <text x="{x_base}" y="{y}" class="mono" font-size="12.5" font-weight="600" fill="{theme["text"]}">{esc(name)}</text>'
            )
            meter_x = x_base + 162
            for sq_idx in range(14):
                sx = meter_x + sq_idx * 15
                if sq_idx < level:
                    tier = min(4, 1 + (sq_idx * 3) // 11)
                    color = ramp[tier]
                    delay = base_delay + row_idx * 0.14 + sq_idx * 0.045
                    lines.append(
                        f'  <rect x="{sx}" y="{y - 10}" width="11" height="11" rx="2.4" '
                        f'fill="{color}" class="bar-sq" style="animation-delay:{delay:.2f}s"/>'
                    )
                else:
                    lines.append(
                        f'  <rect x="{sx}" y="{y - 10}" width="11" height="11" rx="2.4" fill="{theme["grid_off"]}"/>'
                    )

    draw_column(STACK_LEFT, x_base=32, base_delay=0.2)
    lines.append(f'  <line x1="430" y1="68" x2="430" y2="246" stroke="{theme["border"]}" stroke-opacity="0.55"/>')
    draw_column(STACK_RIGHT, x_base=454, base_delay=0.45)

    return render_shell(width, height, theme, "\n".join(lines), styles)


def render_builds(theme: Dict[str, object]) -> str:
    """Generate self-building public repository showcase cards."""
    width, height = 860, 344
    ramp = theme["ramp"]
    styles = f"""
    @keyframes cardIn {{
      0%, 5% {{ opacity: 0.35; transform: translateY(4px); }}
      18%, 90% {{ opacity: 1; transform: translateY(0); }}
      98%, 100% {{ opacity: 0.4; }}
    }}
    @keyframes stripPulse {{
      0%, 8% {{ opacity: 0.2; }}
      22%, 88% {{ opacity: 1; }}
      98%, 100% {{ opacity: 0.25; }}
    }}
    .repo-card {{ animation: cardIn 11s ease-in-out infinite; }}
    .strip-sq {{ animation: stripPulse 11s ease-in-out infinite; }}
    """

    lines: List[str] = [
        render_header(theme, "builds", "gh repo list --public --limit 6", y=34, right_badge="featured", width=width),
        f'  <line x1="28" y1="50" x2="{width - 28}" y2="50" stroke="{theme["border"]}" stroke-opacity="0.7"/>',
    ]

    card_w, card_h = 394, 80
    gap_x, gap_y = 16, 12

    for idx, (repo, desc1, desc2, lang, activity) in enumerate(PUBLIC_BUILDS):
        col = idx % 2
        row = idx // 2
        cx = 28 + col * (card_w + gap_x)
        cy = 66 + row * (card_h + gap_y)
        delay = 0.2 + idx * 0.22

        lines.extend([
            f'  <g class="repo-card" style="animation-delay:{delay:.2f}s">',
            f'    <rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" rx="9" fill="{theme["card_bg"]}" stroke="{theme["card_border"]}"/>',
            f'    <rect x="{cx + 14}" y="{cy + 14}" width="8" height="8" rx="2" fill="{theme["accent"]}"/>',
            f'    <text x="{cx + 28}" y="{cy + 22}" class="mono" font-size="12.5" font-weight="700" fill="{theme["text"]}">{esc(repo)}</text>',
            f'    <text x="{cx + 14}" y="{cy + 40}" class="sans" font-size="11.5" fill="{theme["muted"]}">{esc(desc1)}</text>',
            f'    <text x="{cx + 14}" y="{cy + 55}" class="sans" font-size="11.5" fill="{theme["muted"]}">{esc(desc2)}</text>',
            f'    <text x="{cx + 14}" y="{cy + 71}" class="mono" font-size="10.5" fill="{theme["commit_hash"]}">{esc(lang)}</text>',
        ])

        # Mini contribution strip on bottom-right of each card
        strip_x0 = cx + card_w - 14 - 16 * 8.5
        for sq_idx in range(16):
            sx = strip_x0 + sq_idx * 8.5
            active = sq_idx < activity
            sq_col = ramp[1 + ((sq_idx + idx) % 4)] if active else theme["grid_off"]
            sq_delay = delay + 0.1 + sq_idx * 0.035
            cls = ' class="strip-sq"' if active else ""
            sty = f' style="animation-delay:{sq_delay:.2f}s"' if active else ""
            lines.append(
                f'    <rect x="{sx:.1f}" y="{cy + 63}" width="6.5" height="6.5" rx="1.5" fill="{sq_col}"{cls}{sty}/>'
            )

        lines.append("  </g>")

    return render_shell(width, height, theme, "\n".join(lines), styles)


def main() -> None:
    pixels = extract_portrait_pixels(AVATAR_PATH, grid_size=28)
    for mode, theme in THEMES.items():
        dark = mode == "dark"
        (ASSETS_DIR / f"hero-{mode}.svg").write_text(render_hero(theme, dark, pixels), encoding="utf-8")
        (ASSETS_DIR / f"about-{mode}.svg").write_text(render_about(theme), encoding="utf-8")
        (ASSETS_DIR / f"stack-{mode}.svg").write_text(render_stack(theme), encoding="utf-8")
        (ASSETS_DIR / f"builds-{mode}.svg").write_text(render_builds(theme), encoding="utf-8")
    print(f"Generated 8 SVG files in {ASSETS_DIR} ({len(pixels)} foreground avatar squares)")


if __name__ == "__main__":
    main()
