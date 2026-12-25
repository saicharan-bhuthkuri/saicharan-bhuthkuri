import html
import json
import os
import re
import urllib.request
from collections import Counter
from datetime import datetime, timezone


ASSETS_DIR = ".github/assets"

FONT_HEAD = '"Outfit", "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
FONT_BODY = '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'

# Exact tokens from https://saivortex.web.app/assets/index-yfqv8EcW.css
THEMES = {
    "dark": {
        "name": "dark",
        "bg": "#030712",
        "bg_alt": "#090d16",
        "bg_header": "#030712",
        "card": "#111827",
        "card_op": "0.72",
        "card_solid": "#0d1321",
        "inner_cell": "#0b1220",
        "border": "#ffffff",
        "border_op": "0.09",
        "border_strong_op": "0.14",
        "border_glow": "#14b8a6",
        "border_glow_op": "0.45",
        "specular_op": "0.10",
        "text_main": "#f9fafb",
        "text_muted": "#9ca3af",
        "text_dim": "#6b7280",
        "teal": "#14b8a6",
        "teal_sec": "#2dd4bf",
        "purple": "#7c3aed",
        "purple_sec": "#a78bfa",
        "pink": "#ec4899",
        "green": "#10b981",
        "blue": "#3b82f6",
        "indigo": "#6366f1",
        "star": "#fbbf24",
        "blob_teal_op": "0.24",
        "blob_purple_op": "0.26",
        "blob_center_op": "0.14",
        "pill_bg_op": "0.14",
        "pill_stroke_op": "0.32",
        "tag_bg": "#111827",
        "tag_bg_op": "0.85",
        "sec_btn_bg": "#111827",
        "sec_btn_op": "0.82",
        "wordmark_dark": "#f9fafb",
        "row_alt": "#111827",
        "row_alt_op": "0.52",
        "shadow_op": "0.0",
        "chip_bg": "#111827",
        "chip_bg_op": "0.85",
        "pet_sky_center": "#0c2330",
        "pet_sky_edge": "#040914",
        "pet_hill": "#070d19",
        "pet_shadow": "#020617",
        "pet_slot_off": "#0f172a",
        "pet_slot_stroke": "#1e293b",
    },
    "light": {
        "name": "light",
        "bg": "#f8fafc",
        "bg_alt": "#f1f5f9",
        "bg_header": "#f8fafc",
        "card": "#ffffff",
        "card_op": "0.88",
        "card_solid": "#ffffff",
        "inner_cell": "#f8fafc",
        "border": "#0f172a",
        "border_op": "0.09",
        "border_strong_op": "0.14",
        "border_glow": "#14b8a6",
        "border_glow_op": "0.38",
        "specular_op": "0.85",
        "text_main": "#0f172a",
        "text_muted": "#475569",
        "text_dim": "#64748b",
        "teal": "#14b8a6",
        "teal_sec": "#0d9488",
        "purple": "#7c3aed",
        "purple_sec": "#6d28d9",
        "pink": "#ec4899",
        "green": "#10b981",
        "blue": "#3b82f6",
        "indigo": "#6366f1",
        "star": "#f59e0b",
        "blob_teal_op": "0.17",
        "blob_purple_op": "0.15",
        "blob_center_op": "0.08",
        "pill_bg_op": "0.10",
        "pill_stroke_op": "0.26",
        "tag_bg": "#ffffff",
        "tag_bg_op": "0.92",
        "sec_btn_bg": "#ffffff",
        "sec_btn_op": "0.95",
        "wordmark_dark": "#0b1024",
        "row_alt": "#f1f5f9",
        "row_alt_op": "0.68",
        "shadow_op": "0.045",
        "chip_bg": "#ffffff",
        "chip_bg_op": "0.92",
        "pet_sky_center": "#e6f7f5",
        "pet_sky_edge": "#eef2ff",
        "pet_hill": "#e2e8f0",
        "pet_shadow": "#94a3b8",
        "pet_slot_off": "#e2e8f0",
        "pet_slot_stroke": "#cbd5e1",
    },
}

LANG_FALLBACK_COLORS = {
    "HTML": "#E34F26",
    "CSS": "#1572B6",
    "Shell": "#4EAA25",
    "C#": "#239120",
    "C++": "#00599C",
    "C": "#A8B9CC",
    "Java": "#ED8B00",
    "Vue": "#4FC08D",
    "Jupyter Notebook": "#F37626",
    "Python": "#3776AB",
    "TypeScript": "#3178C6",
    "JavaScript": "#F7DF1E",
    "PHP": "#777BB4",
    "Svelte": "#FF3E00",
    "Markdown": "#14B8A6",
    "Typst": "#239DAD",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
    "Dart": "#0175C2",
    "SCSS": "#CC6699",
    "Hack": "#878787",
    "Lua": "#38BDF8",
    "Dockerfile": "#38BDF8",
    "PowerShell": "#38BDF8",
    "Batchfile": "#38BDF8",
}

ICON_PATHS = {
    "code": '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6" rx="1"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/>',
    "palette": '<path d="M12 22a1 1 0 0 1 0-20 10 9 0 0 1 10 9 5 5 0 0 1-5 5h-2.25a1.75 1.75 0 0 0-1.4 2.8l.3.4a1.75 1.75 0 0 1-1.4 2.8z"/><circle cx="13.5" cy="6.5" r="0.8" fill="currentColor"/><circle cx="17.5" cy="10.5" r="0.8" fill="currentColor"/><circle cx="7.5" cy="12" r="0.8" fill="currentColor"/>',
    "brain": '<path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/><path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/><path d="M12 5v13"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "cloud": '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
    "folder": '<path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.93a2 2 0 0 1-1.66-.9l-.82-1.2A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13c0 1.1.9 2 2 2Z"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "star": '<path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/><path d="m22 12.5-9.17 4.16a2 2 0 0 1-1.66 0L2 12.5"/><path d="m22 17.5-9.17 4.16a2 2 0 0 1-1.66 0L2 17.5"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "layout": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>',
    "server": '<rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/><path d="M6 6h.01M6 18h.01"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3"/>',
    "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "sparkles": '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>',
}


def esc(text: str) -> str:
    return html.escape(str(text if text is not None else ""), quote=True)


def trunc(text: str, max_len: int) -> str:
    clean = (str(text or "")).replace("\r", " ").replace("\n", " ").strip()
    return (clean[: max_len - 1] + "…") if len(clean) > max_len else clean


def format_date_plain(iso_str: str) -> str:
    if not iso_str:
        return "—"
    return datetime.strptime(iso_str[:10], "%Y-%m-%d").strftime("%b %d, %Y")


def lang_color(lang: str, gh_colors: dict) -> str:
    col = gh_colors.get(lang)
    if col:
        return col if col.startswith("#") else "#" + col
    return LANG_FALLBACK_COLORS.get(lang, "#14B8A6")


def write_svg(base: str, theme_key: str, svg: str) -> None:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    fname = f"{base}-light.svg" if theme_key == "light" else f"{base}.svg"
    with open(os.path.join(ASSETS_DIR, fname), "w", encoding="utf-8") as f:
        f.write(svg.strip() + "\n")


def card_rect(t: dict, x: int, y: int, w: int, h: int, rx: int = 20, glow: bool = False) -> str:
    shadow = ""
    if t["name"] == "light":
        shadow = (
            f'<rect x="{x}" y="{y + 4}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="#0f172a" fill-opacity="{t["shadow_op"]}"/>\n  '
        )
    stroke = t["border_glow"] if glow else t["border"]
    stroke_op = t["border_glow_op"] if glow else t["border_op"]
    return (
        f"{shadow}"
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{t["card"]}" fill-opacity="{t["card_op"]}" '
        f'stroke="{stroke}" stroke-opacity="{stroke_op}" stroke-width="1.2"/>\n  '
        f'<line x1="{x + rx}" y1="{y + 0.6}" x2="{x + w - rx}" y2="{y + 0.6}" '
        f'stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.8"/>'
    )


def icon_svg(name: str, color: str, size: int = 18) -> str:
    scale = size / 24.0
    body = ICON_PATHS.get(name, "")
    return (
        f'<g transform="scale({scale:.4f})" fill="none" stroke="{color}" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{body}</g>'
    )


def emblem_svg(prefix: str, x: int, y: int, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({x}, {y}) scale({scale})">\n'
        f'  <defs>\n'
        f'    <linearGradient id="{prefix}-tl" x1="70" y1="39" x2="120" y2="10" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#0d9488"/><stop offset="55%" stop-color="#14b8a6"/><stop offset="100%" stop-color="#2dd4bf"/></linearGradient>\n'
        f'    <linearGradient id="{prefix}-tr" x1="120" y1="10" x2="170" y2="48" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#0f766e"/><stop offset="100%" stop-color="#042f2e"/></linearGradient>\n'
        f'    <linearGradient id="{prefix}-tm" x1="70" y1="42" x2="120" y2="88" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#0d9488"/><stop offset="100%" stop-color="#065f5b"/></linearGradient>\n'
        f'    <linearGradient id="{prefix}-tb" x1="70" y1="90" x2="120" y2="136" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#2dd4bf"/><stop offset="50%" stop-color="#14b8a6"/><stop offset="100%" stop-color="#0f766e"/></linearGradient>\n'
        f'    <linearGradient id="{prefix}-pm" x1="120" y1="38" x2="170" y2="86" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#7c3aed"/><stop offset="55%" stop-color="#6d28d9"/><stop offset="100%" stop-color="#4c1d95"/></linearGradient>\n'
        f'    <linearGradient id="{prefix}-pb" x1="120" y1="136" x2="170" y2="96" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#7c3aed"/><stop offset="55%" stop-color="#6d28d9"/><stop offset="100%" stop-color="#4c1d95"/></linearGradient>\n'
        f'    <linearGradient id="{prefix}-ct" x1="12" y1="73" x2="72" y2="73" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#2dd4bf"/><stop offset="100%" stop-color="#0f766e"/></linearGradient>\n'
        f'    <linearGradient id="{prefix}-cp" x1="168" y1="73" x2="228" y2="73" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#7c3aed"/><stop offset="100%" stop-color="#a78bfa"/></linearGradient>\n'
        f'  </defs>\n'
        f'  <g fill="none" stroke="url(#{prefix}-ct)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M72 58 L54 44 L28 44"/><path d="M69 68 L42 68 L36 62"/><path d="M72 76 L20 76"/><path d="M72 86 L46 86 L34 98 L24 98"/></g>\n'
        f'  <g fill="none" stroke="#14b8a6" stroke-width="2.4"><circle cx="24" cy="44" r="3.9"/><circle cx="33" cy="59" r="3.5"/><circle cx="16" cy="76" r="3.9"/><circle cx="20" cy="98" r="3.9"/></g>\n'
        f'  <g fill="none" stroke="url(#{prefix}-cp)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M168 58 L186 44 L212 44"/><path d="M171 68 L198 68 L204 62"/><path d="M168 76 L220 76"/><path d="M168 86 L194 86 L206 98 L216 98"/></g>\n'
        f'  <g fill="none" stroke="#7c3aed" stroke-width="2.4"><circle cx="216" cy="44" r="3.9"/><circle cx="207" cy="59" r="3.5"/><circle cx="224" cy="76" r="3.9"/><circle cx="220" cy="98" r="3.9"/></g>\n'
        f'  <polygon points="70,40 120,11 120,30 88,49" fill="url(#{prefix}-tl)"/>\n'
        f'  <polygon points="120,11 170,40 164,53 120,30" fill="url(#{prefix}-tr)"/>\n'
        f'  <polygon points="70,40 88,49 88,58 120,77 120,97 70,68" fill="url(#{prefix}-tm)"/>\n'
        f'  <polygon points="70,89 120,117 120,135 70,107" fill="url(#{prefix}-tb)"/>\n'
        f'  <polygon points="120,44 170,73 170,92 152,82 120,63" fill="url(#{prefix}-pm)"/>\n'
        f'  <polygon points="120,44 109,50 120,63" fill="#4c1d95" opacity="0.92"/>\n'
        f'  <polygon points="152,82 170,73 170,107 152,97" fill="#6d28d9"/>\n'
        f'  <polygon points="120,117 152,97 170,107 120,135" fill="url(#{prefix}-pb)"/>\n'
        f'  <polygon points="120,77 131,84 120,97" fill="#064e4b" opacity="0.9"/>\n'
        f'  <line x1="120" y1="11" x2="120" y2="30" stroke="#5eead4" stroke-width="0.9" stroke-opacity="0.6"/>\n'
        f'  <line x1="120" y1="117" x2="120" y2="135" stroke="#a78bfa" stroke-width="0.9" stroke-opacity="0.55"/>\n'
        f'</g>'
    )


def fetch_json(url: str, headers: dict):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode())


def fetch_contributions_graphql(user: str, headers: dict) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                date
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": user}}).encode("utf-8")
    gql_headers = {**headers, "Content-Type": "application/json"}
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=payload, headers=gql_headers, method="POST"
    )
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode())
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    active_weeks = sum(
        1 for w in weeks if any(d["contributionCount"] > 0 for d in w["contributionDays"])
    )
    streak_weeks = 0
    for w in reversed(weeks):
        if any(d["contributionCount"] > 0 for d in w["contributionDays"]):
            streak_weeks += 1
        else:
            break
    all_days = [d for w in weeks for d in w["contributionDays"]]
    last_active_date = next(
        (d["date"] for d in reversed(all_days) if d["contributionCount"] > 0), ""
    )
    quiet_days = 0
    if last_active_date:
        quiet_days = (
            datetime.now(timezone.utc).date()
            - datetime.strptime(last_active_date, "%Y-%m-%d").date()
        ).days
    return {
        "total": cal["totalContributions"],
        "active_weeks": active_weeks,
        "total_weeks": len(weeks),
        "streak_weeks": min(streak_weeks, 13),
        "quiet_days": quiet_days,
    }


def fetch_all_repo_languages_graphql(user: str, headers: dict):
    query = """
    query($login: String!, $cursor: String) {
      user(login: $login) {
        repositories(first: 100, after: $cursor, ownerAffiliations: OWNER) {
          pageInfo {
            hasNextPage
            endCursor
          }
          nodes {
            name
            languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node {
                  name
                  color
                }
              }
            }
          }
        }
      }
    }
    """
    byte_totals: Counter = Counter()
    repo_counts: Counter = Counter()
    gh_colors: dict = {}
    gql_headers = {**headers, "Content-Type": "application/json"}
    cursor = None

    while True:
        payload = json.dumps(
            {"query": query, "variables": {"login": user, "cursor": cursor}}
        ).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql", data=payload, headers=gql_headers, method="POST"
        )
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
        repo_conn = data["data"]["user"]["repositories"]
        for repo in repo_conn["nodes"]:
            if repo["name"] == user:
                continue
            for edge in repo["languages"]["edges"]:
                lname = edge["node"]["name"]
                lcolor = (edge["node"].get("color") or "").lstrip("#")
                byte_totals[lname] += edge["size"]
                repo_counts[lname] += 1
                if lcolor:
                    gh_colors[lname] = "#" + lcolor
        if not repo_conn["pageInfo"]["hasNextPage"]:
            break
        cursor = repo_conn["pageInfo"]["endCursor"]

    return byte_totals, repo_counts, gh_colors


def render_header(theme_key: str, profile: dict) -> None:
    t = THEMES[theme_key]
    followers = profile.get("followers", 0)
    blog = re.sub(r"^https?://", "", (profile.get("blog") or "saivortex.web.app").strip()).rstrip("/")
    sai_end = "#14b8a6" if t["name"] == "dark" else "#0f766e"
    glow_op = "0.20" if t["name"] == "dark" else "0.07"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 398" width="900" height="398" fill="none">
  <style>
    .nav-word {{ font: 800 13px {FONT_HEAD}; letter-spacing: 1.6px; }}
    .nav-link {{ font: 500 12px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .nav-active {{ font: 600 12px {FONT_BODY}; fill: {t["teal"]}; }}
    .nav-cta {{ font: 600 11.5px {FONT_HEAD}; fill: #ffffff; }}
    .badge {{ font: 700 10px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1.2px; }}
    .h1 {{ font: 800 35px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.9px; }}
    .sub {{ font: 400 13.5px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .btn-pri {{ font: 700 12.5px {FONT_HEAD}; fill: #ffffff; }}
    .btn-sec {{ font: 600 12.5px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .meta {{ font: 500 11.5px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .word-v {{ font: 800 20px {FONT_HEAD}; letter-spacing: 3.6px; }}
    .word-tag {{ font: 700 8px {FONT_HEAD}; letter-spacing: 1.8px; }}
    .tab-on {{ font: 700 9.5px {FONT_HEAD}; fill: #ffffff; letter-spacing: 0.6px; }}
    .tab-off {{ font: 700 9.5px {FONT_HEAD}; fill: {t["text_muted"]}; letter-spacing: 0.6px; }}
    .float {{ animation: floatLogo 6s ease-in-out infinite; }}
    @keyframes floatLogo {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }} }}
  </style>
  <defs>
    <clipPath id="hdr-clip-{t["name"]}"><rect x="1" y="1" width="898" height="396" rx="24"/></clipPath>
    <linearGradient id="hdr-teal-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["teal_sec"]}"/></linearGradient>
    <linearGradient id="hdr-purple-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["purple"]}"/><stop offset="100%" stop-color="{t["purple_sec"]}"/></linearGradient>
    <linearGradient id="hdr-sai-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal_sec"]}"/><stop offset="100%" stop-color="{sai_end}"/></linearGradient>
    <radialGradient id="blob-tl-{t["name"]}" cx="0.14" cy="0.15" r="0.48"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{t["blob_teal_op"]}"/><stop offset="55%" stop-color="{t["teal"]}" stop-opacity="0.06"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="blob-br-{t["name"]}" cx="0.86" cy="0.78" r="0.50"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{t["blob_purple_op"]}"/><stop offset="55%" stop-color="{t["purple"]}" stop-opacity="0.07"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="blob-mid-{t["name"]}" cx="0.52" cy="0.52" r="0.44"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{t["blob_center_op"]}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="showcase-glow-{t["name"]}" cx="0.5" cy="0.42" r="0.55"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{glow_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#hdr-clip-{t["name"]})">
    <rect x="1" y="1" width="898" height="396" rx="24" fill="{t["bg"]}"/>
    <rect x="1" y="1" width="898" height="396" fill="url(#blob-tl-{t["name"]})"/>
    <rect x="1" y="1" width="898" height="396" fill="url(#blob-br-{t["name"]})"/>
    <rect x="1" y="1" width="898" height="396" fill="url(#blob-mid-{t["name"]})"/>
    <rect x="1" y="1" width="898" height="58" fill="{t["bg_header"]}" fill-opacity="0.82"/>
    <line x1="1" y1="59" x2="899" y2="59" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
    {emblem_svg("nav-em-" + t["name"], 30, 14, 0.21)}
    <text x="88" y="35" class="nav-word"><tspan fill="url(#hdr-sai-{t["name"]})">SAI</tspan><tspan fill="{t["wordmark_dark"]}">VORTEX</tspan></text>
    <text x="372" y="35" class="nav-active">Home</text>
    <text x="424" y="35" class="nav-link">About</text>
    <text x="478" y="35" class="nav-link">Services</text>
    <text x="546" y="35" class="nav-link">Portfolio</text>
    <text x="614" y="35" class="nav-link">Why Us</text>
    <text x="676" y="35" class="nav-link">Contact</text>
    <rect x="756" y="15" width="116" height="30" rx="15" fill="url(#hdr-teal-{t["name"]})"/>
    <text x="814" y="34" text-anchor="middle" class="nav-cta">Get in Touch</text>
  </g>
  <rect x="1" y="1" width="898" height="396" rx="24" fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
  <line x1="28" y1="1.5" x2="872" y2="1.5" stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.9"/>
  <rect x="44" y="88" width="268" height="26" rx="13" fill="{t["teal"]}" fill-opacity="{t["pill_bg_op"]}" stroke="{t["teal"]}" stroke-opacity="{t["pill_stroke_op"]}" stroke-width="1"/>
  <text x="178" y="105" text-anchor="middle" class="badge">INNOVATE  •  BUILD  •  DESIGN  •  ELEVATE</text>
  <text x="44" y="160" class="h1">Building Software,</text>
  <text x="44" y="201" class="h1">Hardware &amp; Creative</text>
  <text x="44" y="242" class="h1">Solutions for <tspan fill="url(#hdr-purple-{t["name"]})">Tomorrow</tspan></text>
  <text x="44" y="274" class="sub">Saicharan Bhuthkuri — Software Engineer, AI &amp; ML Undergraduate &amp;</text>
  <text x="44" y="294" class="sub">Founder of SaiVortex. Turning ideas into intelligent digital systems.</text>
  <rect x="44" y="316" width="212" height="42" rx="21" fill="url(#hdr-teal-{t["name"]})"/>
  <text x="150" y="341" text-anchor="middle" class="btn-pri">Visit {esc(trunc(blog, 17))}  ↗</text>
  <rect x="268" y="316" width="152" height="42" rx="21" fill="{t["sec_btn_bg"]}" fill-opacity="{t["sec_btn_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1.2"/>
  <text x="344" y="341" text-anchor="middle" class="btn-sec">Explore Work  ↓</text>
  <circle cx="49" cy="376" r="3" fill="{t["teal"]}"/>
  <text x="59" y="380" class="meta">Hyderabad, India  •  B.Tech AI &amp; ML  •  {followers} GitHub followers</text>
  {card_rect(t, 540, 82, 326, 250, 24, True)}
  <rect x="541" y="83" width="324" height="248" rx="23" fill="url(#showcase-glow-{t["name"]})"/>
  <g class="float">{emblem_svg("hero-em-" + t["name"], 583, 108, 1.0)}</g>
  <text x="703" y="284" text-anchor="middle" class="word-v"><tspan fill="url(#hdr-sai-{t["name"]})">SAI</tspan><tspan fill="{t["wordmark_dark"]}">VORTEX</tspan></text>
  <text x="703" y="308" text-anchor="middle" class="word-tag"><tspan fill="{t["teal"]}">INNOVATE</tspan><tspan fill="{t["teal"]}">  •  </tspan><tspan fill="{t["text_main"]}">BUILD</tspan><tspan fill="{t["purple"]}">  •  </tspan><tspan fill="{t["purple"]}">DESIGN</tspan><tspan fill="{t["purple"]}">  •  </tspan><tspan fill="{t["text_main"]}">ELEVATE</tspan></text>
  <rect x="565" y="344" width="90" height="26" rx="10" fill="{t["purple"]}"/>
  <text x="610" y="361" text-anchor="middle" class="tab-on">BRAND LOGO</text>
  <rect x="663" y="344" width="76" height="26" rx="10" fill="{t["card"]}" fill-opacity="{t["card_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="701" y="361" text-anchor="middle" class="tab-off">EMBLEM</text>
  <rect x="747" y="344" width="96" height="26" rx="10" fill="{t["card"]}" fill-opacity="{t["card_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="795" y="361" text-anchor="middle" class="tab-off">SQUARE ED.</text>
</svg>"""
    write_svg("header", theme_key, svg)


def render_stats_bar(
    theme_key: str,
    total_repos: int,
    pub_count: int,
    priv_count: int,
    total_stars: int,
    contrib_total: int,
    langs_count: int,
) -> None:
    t = THEMES[theme_key]
    items = [
        (f"{total_repos}+", "Repositories", "folder", t["teal"]),
        (f"{contrib_total:,}", "Contributions", "activity", t["purple"]),
        (str(langs_count), "Languages", "code", t["blue"]),
        (str(total_stars), "Total Stars", "star", t["indigo"]),
        (f"{pub_count} / {priv_count}", "Public / Private", "layers", t["pink"]),
    ]
    parts = []
    for i, (val, label, icon, col) in enumerate(items):
        cx = i * 179 + 2
        if i > 0:
            parts.append(
                f'  <line x1="{cx}" y1="22" x2="{cx}" y2="82" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>'
            )
        parts.append(
            f'  <rect x="{cx + 18}" y="30" width="44" height="44" rx="13" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.28" stroke-width="1"/>'
        )
        parts.append(f'  <g transform="translate({cx + 30}, 42)">{icon_svg(icon, col, 20)}</g>')
        parts.append(f'  <text x="{cx + 74}" y="49" class="sv">{esc(val)}</text>')
        parts.append(f'  <text x="{cx + 74}" y="67" class="sl">{esc(label)}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 104" width="900" height="104" fill="none">
  <style>
    .sv {{ font: 800 19px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.4px; }}
    .sl {{ font: 500 11.5px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
  {card_rect(t, 1, 1, 898, 98, 22, False)}
{chr(10).join(parts)}
</svg>"""
    write_svg("stats-bar", theme_key, svg)


SECTIONS = [
    ("section-01", "ABOUT & LEADERSHIP", "About SaiVortex & The Founder", "Bridging hardware prototyping, cloud architecture, and refined digital aesthetics."),
    ("section-02", "WHAT WE DO", "Core Capabilities", "Modern digital engineering, embedded electronics, AI pipelines, and visual branding."),
    ("section-03", "OUR WORK", "Featured Projects", "Latest active public and private repositories, auto-synced via GitHub Actions."),
    ("section-04", "OUR TOOLS", "Technologies & Telemetry", "Languages, frameworks, cloud utilities, and live contribution activity."),
    ("section-05", "METHODOLOGY", "How I Work", "A structured engineering pipeline translating raw ideas into production systems."),
    ("section-06", "ARCHIVE", "Repository Index", "Complete auto-synced directory of public and private builds."),
]


def render_sections(theme_key: str) -> None:
    t = THEMES[theme_key]
    gl_op = "0.10" if t["name"] == "dark" else "0.06"
    for idx, (fname, tag, title, desc) in enumerate(SECTIONS):
        tag_w = max(120, int(len(tag) * 8.4 + 34))
        tag_x = (900 - tag_w) // 2
        glow_col = t["teal"] if idx % 2 == 0 else t["purple"]
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 96" width="900" height="96" fill="none">
  <style>
    .stag {{ font: 700 10px {FONT_HEAD}; letter-spacing: 1.5px; }}
    .stitle {{ font: 800 25px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.5px; }}
    .sdesc {{ font: 400 13px {FONT_BODY}; fill: {t["text_muted"]}; }}
  </style>
  <defs>
    <linearGradient id="sg-{idx}-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <radialGradient id="sgl-{idx}-{t["name"]}" cx="0.5" cy="0.5" r="0.35"><stop offset="0%" stop-color="{glow_col}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <rect x="0" y="0" width="900" height="96" fill="url(#sgl-{idx}-{t["name"]})"/>
  <rect x="{tag_x}" y="8" width="{tag_w}" height="24" rx="12" fill="{t["tag_bg"]}" fill-opacity="{t["tag_bg_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1"/>
  <text x="450" y="23.5" text-anchor="middle" class="stag" fill="url(#sg-{idx}-{t["name"]})">{esc(tag)}</text>
  <text x="450" y="61" text-anchor="middle" class="stitle">{esc(title)}</text>
  <text x="450" y="83" text-anchor="middle" class="sdesc">{esc(desc)}</text>
</svg>"""
        write_svg(fname, theme_key, svg)


def render_about_bento(theme_key: str) -> None:
    t = THEMES[theme_key]
    gl_l = "0.14" if t["name"] == "dark" else "0.09"
    gl_r = "0.14" if t["name"] == "dark" else "0.08"
    skills = [
        ("Full-Stack Dev", 96),
        ("Machine Learning", 112),
        ("Embedded Systems", 118),
        ("IoT Integration", 98),
        ("UI/UX Design", 88),
        ("System Architecture", 120),
    ]
    sx, sy = 28, 196
    sk_parts = []
    for label, w in skills:
        if sx + w > 474:
            sx = 28
            sy += 31
        sk_parts.append(
            f'  <rect x="{sx}" y="{sy}" width="{w}" height="24" rx="12" fill="{t["inner_cell"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1"/>'
        )
        sk_parts.append(
            f'  <text x="{sx + w / 2:.1f}" y="{sy + 15.5}" text-anchor="middle" class="sk">{esc(label)}</text>'
        )
        sx += w + 8

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 278" width="900" height="278" fill="none">
  <style>
    .eyebrow {{ font: 700 10px {FONT_HEAD}; fill: {t["purple_sec"]}; letter-spacing: 1.2px; }}
    .fname {{ font: 800 19px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.3px; }}
    .frole {{ font: 600 12px {FONT_HEAD}; fill: {t["teal"]}; }}
    .fmeta {{ font: 500 11px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .body {{ font: 400 12.2px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .mono {{ font: 800 20px {FONT_HEAD}; fill: #ffffff; letter-spacing: -0.5px; }}
    .sk {{ font: 600 10.5px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .ct {{ font: 700 14px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .cb {{ font: 400 11.4px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .yr {{ font: 800 13px {FONT_HEAD}; fill: {t["teal"]}; }}
    .mt {{ font: 700 11.5px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .md {{ font: 400 10.5px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
  <defs>
    <linearGradient id="ab-ring-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <radialGradient id="ab-gl-{t["name"]}" cx="0.12" cy="0.12" r="0.55"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{gl_l}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="ab-gr-{t["name"]}" cx="0.9" cy="0.88" r="0.5"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{gl_r}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
  </defs>
  {card_rect(t, 1, 1, 492, 272, 24, True)}
  <rect x="2" y="2" width="490" height="270" rx="23" fill="url(#ab-gl-{t["name"]})"/>
  <circle cx="62" cy="60" r="32" fill="url(#ab-ring-{t["name"]})"/>
  <circle cx="62" cy="60" r="29" fill="{t["card_solid"]}"/>
  <circle cx="62" cy="60" r="25" fill="url(#ab-ring-{t["name"]})" fill-opacity="0.92"/>
  <text x="62" y="67" text-anchor="middle" class="mono">SB</text>
  <text x="110" y="39" class="eyebrow">ABOUT THE FOUNDER</text>
  <text x="110" y="62" class="fname">Saicharan Bhuthkuri</text>
  <text x="110" y="81" class="frole">Software Engineer  •  Founder of SaiVortex</text>
  <text x="110" y="97" class="fmeta">B.Tech AI &amp; ML (Trinity College)  •  Hyderabad, India</text>
  <line x1="28" y1="112" x2="466" y2="112" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="28" y="136" class="body">Passionate about building scalable software, innovative hardware</text>
  <text x="28" y="154" class="body">solutions, and creative digital experiences. Founded SaiVortex to</text>
  <text x="28" y="172" class="body">unite embedded engineering, cloud backends, and clean UI design.</text>
{chr(10).join(sk_parts)}
  {card_rect(t, 509, 1, 188, 134, 20, False)}
  <rect x="527" y="20" width="34" height="34" rx="10" fill="{t["teal"]}" fill-opacity="0.12" stroke="{t["teal"]}" stroke-opacity="0.28" stroke-width="1"/>
  <g transform="translate(535, 28)">{icon_svg("target", t["teal"], 18)}</g>
  <text x="571" y="42" class="ct">Mission</text>
  <text x="527" y="76" class="cb">Empower teams with</text>
  <text x="527" y="94" class="cb">robust software pipelines</text>
  <text x="527" y="112" class="cb">&amp; custom electronics.</text>
  {card_rect(t, 711, 1, 188, 134, 20, False)}
  <rect x="729" y="20" width="34" height="34" rx="10" fill="{t["purple"]}" fill-opacity="0.12" stroke="{t["purple"]}" stroke-opacity="0.28" stroke-width="1"/>
  <g transform="translate(737, 28)">{icon_svg("compass", t["purple_sec"], 18)}</g>
  <text x="773" y="42" class="ct">Vision</text>
  <text x="729" y="76" class="cb">Launchpad for integrated</text>
  <text x="729" y="94" class="cb">IoT ecosystems, AI agents</text>
  <text x="729" y="112" class="cb">&amp; refined interfaces.</text>
  {card_rect(t, 509, 151, 390, 122, 20, False)}
  <rect x="510" y="152" width="388" height="120" rx="19" fill="url(#ab-gr-{t["name"]})"/>
  <text x="529" y="177" class="eyebrow" style="fill:{t["teal"]}">SAIVORTEX MILESTONES</text>
  <line x1="546" y1="201" x2="848" y2="201" stroke="url(#ab-ring-{t["name"]})" stroke-width="2" stroke-opacity="0.45"/>
  <circle cx="546" cy="201" r="6" fill="{t["teal"]}" stroke="{t["bg"]}" stroke-width="2.5"/>
  <text x="536" y="226" class="yr">2024</text>
  <text x="536" y="242" class="mt">Founding &amp; IoT</text>
  <text x="536" y="257" class="md">PCB &amp; lab setup</text>
  <circle cx="670" cy="201" r="6" fill="{t["teal"]}" stroke="{t["bg"]}" stroke-width="2.5"/>
  <text x="660" y="226" class="yr">2025</text>
  <text x="660" y="242" class="mt">Cloud &amp; AI</text>
  <text x="660" y="257" class="md">ML &amp; cloud APIs</text>
  <circle cx="794" cy="201" r="6" fill="url(#ab-ring-{t["name"]})" stroke="{t["bg"]}" stroke-width="2.5"/>
  <text x="784" y="226" class="yr" style="fill:{t["purple_sec"]}">2026</text>
  <text x="784" y="242" class="mt">Ecosystems</text>
  <text x="784" y="257" class="md">IoT + Web + AI</text>
</svg>"""
    write_svg("about-bento", theme_key, svg)


def render_services(theme_key: str) -> None:
    t = THEMES[theme_key]
    gl_op = "0.16" if t["name"] == "dark" else "0.09"
    cards = [
        ("Software Development", t["teal"], "code", "High-performance web, mobile &", "enterprise software architectures."),
        ("Hardware Solutions", t["purple"], "cpu", "Embedded systems, IoT projects,", "ESP32 firmware & custom PCBs."),
        ("Graphic Designing", t["pink"], "palette", "Brand identity, logos & UI/UX", "design systems built to scale."),
        ("AI & Machine Learning", t["green"], "brain", "Predictive analytics, RAG agents", "& intelligent automation flows."),
        ("Web Development", t["blue"], "globe", "Responsive, SEO-tuned websites,", "storefronts & modern web apps."),
        ("Cloud & DevOps", t["indigo"], "cloud", "Containerized deploys, CI/CD", "pipelines & AWS/Azure infra."),
    ]
    cw, ch, gx, gy = 288, 128, 18, 16
    defs, bodies = [], []
    for i, (title, col, icon, d1, d2) in enumerate(cards):
        r, c = divmod(i, 3)
        x = c * (cw + gx) + 1
        y = r * (ch + gy) + 1
        defs.append(
            f'    <radialGradient id="sv-gl-{i}-{t["name"]}" cx="0.16" cy="0.2" r="0.65">'
            f'<stop offset="0%" stop-color="{col}" stop-opacity="{gl_op}"/>'
            f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/></radialGradient>'
        )
        bodies.append(
            f'  {card_rect(t, x, y, cw, ch, 22, False)}\n'
            f'  <rect x="{x + 1}" y="{y + 1}" width="{cw - 2}" height="{ch - 2}" rx="21" fill="url(#sv-gl-{i}-{t["name"]})"/>\n'
            f'  <rect x="{x + 22}" y="{y + 22}" width="40" height="40" rx="12" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.28" stroke-width="1"/>\n'
            f'  <g transform="translate({x + 32}, {y + 32})">{icon_svg(icon, col, 20)}</g>\n'
            f'  <text x="{x + 76}" y="{y + 47}" class="st">{esc(title)}</text>\n'
            f'  <text x="{x + 22}" y="{y + 88}" class="sd">{esc(d1)}</text>\n'
            f'  <text x="{x + 22}" y="{y + 106}" class="sd">{esc(d2)}</text>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 280" width="900" height="280" fill="none">
  <style>
    .st {{ font: 700 14px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.2px; }}
    .sd {{ font: 400 12px {FONT_BODY}; fill: {t["text_muted"]}; }}
  </style>
  <defs>
{chr(10).join(defs)}
  </defs>
{chr(10).join(bodies)}
</svg>"""
    write_svg("services", theme_key, svg)


def render_project_card(r: dict, idx: int, theme_key: str, gh_colors: dict) -> None:
    t = THEMES[theme_key]
    is_priv = bool(r.get("private"))
    accent = t["purple"] if is_priv else t["teal"]
    accent_txt = t["purple_sec"] if is_priv else t["teal_sec"]
    badge = "PRIVATE" if is_priv else "PUBLIC"
    gl_op = "0.20" if t["name"] == "dark" else "0.10"
    desc = trunc(r.get("description") or ("Active private build • SaiVortex Lab" if is_priv else "Open-source project on GitHub"), 54)
    lang = r.get("language") or ("Code" if is_priv else "Markdown")
    lcol = lang_color(lang, gh_colors)
    stars = r.get("stargazers_count", 0)
    dt = format_date_plain(r.get("pushed_at", ""))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 160" width="440" height="160" fill="none">
  <style>
    .pname {{ font: 800 18px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.3px; }}
    .pdesc {{ font: 400 12.2px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .pbadge {{ font: 700 9.5px {FONT_HEAD}; fill: {accent_txt}; letter-spacing: 0.9px; }}
    .pstar {{ font: 600 11.5px {FONT_BODY}; fill: {t["star"]}; }}
    .plang {{ font: 600 11px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pdate {{ font: 500 11px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
  <defs>
    <radialGradient id="pc-gl-{idx}-{t["name"]}" cx="0.92" cy="0.14" r="0.62"><stop offset="0%" stop-color="{accent}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{accent}" stop-opacity="0"/></radialGradient>
  </defs>
  {card_rect(t, 1, 1, 438, 154, 22, False)}
  <rect x="2" y="2" width="436" height="152" rx="21" fill="url(#pc-gl-{idx}-{t["name"]})"/>
  <rect x="22" y="20" width="68" height="22" rx="11" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.32" stroke-width="1"/>
  <text x="56" y="34.5" text-anchor="middle" class="pbadge">{badge}</text>
  <text x="416" y="35" text-anchor="end" class="pstar">★ {stars}</text>
  <text x="22" y="72" class="pname">{esc(trunc(r.get("name", "Project"), 26))}</text>
  <text x="22" y="95" class="pdesc">{esc(desc)}</text>
  <line x1="22" y1="114" x2="418" y2="114" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <circle cx="29" cy="134" r="4.5" fill="{lcol}"/>
  <text x="41" y="138" class="plang">{esc(trunc(lang, 16))}</text>
  <text x="418" y="138" text-anchor="end" class="pdate">{esc(dt)}</text>
</svg>"""
    write_svg(f"project-{idx + 1}", theme_key, svg)


def render_tech_categories(theme_key: str) -> None:
    t = THEMES[theme_key]
    cats = [
        ("Frontend", "layout", t["teal"], ("React  •  Next.js", "TypeScript  •  HTML5 & CSS3", "Redux / Zustand")),
        ("Backend", "server", t["purple"], ("Node.js  •  Express", "RESTful APIs  •  GraphQL", "Websockets")),
        ("Database", "database", t["blue"], ("PostgreSQL  •  MongoDB", "Redis  •  SQL Server", "Prisma ORM")),
        ("Cloud & DevOps", "cloud", t["indigo"], ("AWS  •  Azure  •  Vercel", "Docker  •  GitHub Actions", "CI/CD Automation")),
        ("AI & ML", "brain", t["green"], ("Python  •  TensorFlow", "PyTorch  •  scikit-learn", "OpenCV  •  RAG Agents")),
        ("Tools", "wrench", t["pink"], ("Git & GitHub  •  Figma", "Postman  •  VS Code", "Bun / npm  •  Vite")),
    ]
    cw, ch, gx, gy = 288, 136, 18, 16
    bodies = []
    for i, (name, icon, col, items) in enumerate(cats):
        r, c = divmod(i, 3)
        x = c * (cw + gx) + 1
        y = r * (ch + gy) + 1
        cx = x + cw // 2
        bodies.append(
            f'  {card_rect(t, x, y, cw, ch, 20, False)}\n'
            f'  <rect x="{cx - 21}" y="{y + 18}" width="42" height="42" rx="12" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.28" stroke-width="1"/>\n'
            f'  <g transform="translate({cx - 10}, {y + 29})">{icon_svg(icon, col, 20)}</g>\n'
            f'  <text x="{cx}" y="{y + 79}" text-anchor="middle" class="tc-h">{esc(name)}</text>\n'
            f'  <text x="{cx}" y="{y + 98}" text-anchor="middle" class="tc-i">{esc(items[0])}</text>\n'
            f'  <text x="{cx}" y="{y + 114}" text-anchor="middle" class="tc-i">{esc(items[1])}</text>\n'
            f'  <text x="{cx}" y="{y + 128}" text-anchor="middle" class="tc-dim">{esc(items[2])}</text>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 296" width="900" height="296" fill="none">
  <style>
    .tc-h {{ font: 700 14px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .tc-i {{ font: 500 11.2px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .tc-dim {{ font: 500 10.6px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
{chr(10).join(bodies)}
</svg>"""
    write_svg("tech-categories", theme_key, svg)


def render_tech_stack(
    theme_key: str, all_langs: list, lang_repo_counts: Counter, gh_colors: dict, total_repos: int
) -> None:
    t = THEMES[theme_key]
    items = [(n, w) for n, w in all_langs if n not in ("Other", "Code")]
    if not items:
        items = [("Code", 1)]
    total_weight = sum(w for _, w in items) or 1
    top = items[:6]
    rest_w = sum(w for _, w in items[6:])
    bar_data = list(top) + ([("Other", rest_w)] if rest_w > 0 else [])

    bar_w = 844
    bx = 28
    segs = []
    for i, (lname, w) in enumerate(bar_data):
        seg_w = (28 + bar_w - bx) if i == len(bar_data) - 1 else max(10, round((w / total_weight) * bar_w))
        col = t["text_dim"] if lname == "Other" else lang_color(lname, gh_colors)
        segs.append(f'  <rect x="{bx}" y="58" width="{max(4, seg_w - 2)}" height="10" rx="5" fill="{col}"/>')
        bx += seg_w

    legends = []
    for i, (lname, w) in enumerate(top):
        lx = 28 + i * 141
        pct = round((w / total_weight) * 100)
        col = lang_color(lname, gh_colors)
        legends.append(f'  <circle cx="{lx + 4}" cy="86" r="4" fill="{col}"/>')
        legends.append(
            f'  <text x="{lx + 14}" y="90" class="leg">{esc(trunc(lname, 11))} <tspan fill="{t["text_dim"]}">{pct}%</tspan></text>'
        )

    px, py = 28, 114
    pills = []
    for lname, _ in items:
        cnt = str(lang_repo_counts.get(lname, 0))
        pw = max(82, int(len(lname) * 6.8 + len(cnt) * 7 + 44))
        if px + pw > 872:
            px = 28
            py += 34
        col = lang_color(lname, gh_colors)
        pills.append(
            f'  <rect x="{px}" y="{py}" width="{pw}" height="26" rx="13" fill="{t["chip_bg"]}" fill-opacity="{t["chip_bg_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1"/>'
        )
        pills.append(f'  <circle cx="{px + 13}" cy="{py + 13}" r="4" fill="{col}"/>')
        pills.append(f'  <text x="{px + 24}" y="{py + 17}" class="pl">{esc(lname)}</text>')
        pills.append(f'  <text x="{px + pw - 11}" y="{py + 17}" text-anchor="end" class="pc">{esc(cnt)}</text>')
        px += pw + 8

    total_h = py + 50
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">
  <style>
    .ey {{ font: 700 10.5px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1.3px; }}
    .sub {{ font: 500 11.5px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .leg {{ font: 600 11px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pl {{ font: 600 11px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pc {{ font: 600 10.5px {FONT_HEAD}; fill: {t["text_dim"]}; }}
  </style>
  {card_rect(t, 1, 1, 898, total_h - 6, 22, False)}
  <text x="28" y="34" class="ey">LIVE LANGUAGE DISTRIBUTION</text>
  <text x="872" y="34" text-anchor="end" class="sub">{len(items)} languages across {total_repos} repositories</text>
  <rect x="28" y="58" width="{bar_w}" height="10" rx="5" fill="{t["inner_cell"]}"/>
{chr(10).join(segs)}
{chr(10).join(legends)}
  <line x1="28" y1="102" x2="872" y2="102" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
{chr(10).join(pills)}
</svg>"""
    write_svg("tech-stack", theme_key, svg)


def render_dashboard_stats(
    theme_key: str,
    total_repos: int,
    pub_count: int,
    priv_count: int,
    total_stars: int,
    top_langs: list,
    lang_repo_counts: Counter,
) -> None:
    t = THEMES[theme_key]
    top_name = top_langs[0][0] if top_langs else "Code"
    top_n = lang_repo_counts.get(top_name, 0)
    tot = total_repos or 1
    pub_pct = round((pub_count / tot) * 100)
    priv_pct = 100 - pub_pct
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 120" width="900" height="120" fill="none">
  <style>
    .kl {{ font: 700 10px {FONT_HEAD}; fill: {t["text_dim"]}; letter-spacing: 1px; }}
    .kv {{ font: 800 22px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .ks {{ font: 500 11px {FONT_BODY}; fill: {t["text_muted"]}; }}
  </style>
  {card_rect(t, 1, 1, 898, 114, 22, False)}
  <text x="28" y="34" class="kl">TOTAL REPOS</text><text x="28" y="66" class="kv">{total_repos}</text><text x="28" y="88" class="ks">{pub_count} public • {priv_count} private</text>
  <line x1="226" y1="22" x2="226" y2="96" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}"/>
  <text x="252" y="34" class="kl">VISIBILITY SPLIT</text><text x="252" y="66" class="kv">{pub_pct}% / {priv_pct}%</text><text x="252" y="88" class="ks">public vs private</text>
  <line x1="450" y1="22" x2="450" y2="96" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}"/>
  <text x="476" y="34" class="kl">TOTAL STARS</text><text x="476" y="66" class="kv" style="fill:{t["star"]}">★ {total_stars}</text><text x="476" y="88" class="ks">across all repos</text>
  <line x1="674" y1="22" x2="674" y2="96" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}"/>
  <text x="700" y="34" class="kl">TOP LANGUAGE</text><text x="700" y="66" class="kv" style="fill:{t["teal"]}">{esc(trunc(top_name, 12))}</text><text x="700" y="88" class="ks">{top_n} repositories</text>
</svg>"""
    write_svg("dashboard-stats", theme_key, svg)


def render_code_pet(
    theme_key: str, user: str, contrib: dict, all_langs: list, gh_colors: dict
) -> None:
    t = THEMES[theme_key]
    total = contrib["total"]
    active_w = contrib["active_weeks"]
    total_w = contrib["total_weeks"] or 52
    streak = min(13, contrib["streak_weeks"])
    quiet = contrib["quiet_days"]
    stage = "sleeping" if quiet >= 14 else ("vivid" if active_w >= 52 else ("energized" if streak >= 13 else "active"))
    badge_text = f"SLEEPING • {quiet}D QUIET" if quiet >= 14 else f"STREAK {streak}/13 WEEKS"
    pill_langs = [n for n, _ in all_langs if n not in ("Other", "Code")][:7]
    lang_count = len([n for n, _ in all_langs if n not in ("Other", "Code")])
    pur_op = "0.24" if t["name"] == "dark" else "0.12"
    tea_op = "0.22" if t["name"] == "dark" else "0.14"
    pill_op = "0.88" if t["name"] == "dark" else "0.94"
    sh_op = "0.55" if t["name"] == "dark" else "0.24"

    pw, gap = 104, 8
    row_w = len(pill_langs) * pw + max(0, len(pill_langs) - 1) * gap
    px = (900 - row_w) // 2
    pills = []
    for lname in pill_langs:
        col = lang_color(lname, gh_colors)
        pills.append(
            f'  <rect x="{px}" y="236" width="{pw}" height="24" rx="12" fill="{t["card"]}" fill-opacity="{pill_op}" stroke="{col}" stroke-opacity="0.55" stroke-width="1"/>'
        )
        pills.append(f'  <circle cx="{px + 14}" cy="248" r="3.8" fill="{col}"/>')
        pills.append(f'  <text x="{px + 58}" y="252" text-anchor="middle" class="pill">{esc(trunc(lname, 11))}</text>')
        px += pw + gap

    blocks = []
    for i in range(13):
        active = i < streak
        fill = (t["teal"] if i < 7 else t["purple"]) if active else t["pet_slot_off"]
        stroke = (t["teal_sec"] if i < 7 else t["purple_sec"]) if active else t["pet_slot_stroke"]
        blocks.append(
            f'  <rect x="{582 + i * 22}" y="316" width="17" height="14" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        )

    if stage == "sleeping":
        eyes = (
            '<path d="M428 164 Q435 170 442 164" stroke="#0f172a" stroke-width="3" stroke-linecap="round"/>'
            '<path d="M458 164 Q465 170 472 164" stroke="#0f172a" stroke-width="3" stroke-linecap="round"/>'
            '<text x="506" y="130" class="zzz">Zzz</text>'
        )
    else:
        eyes = (
            '<circle cx="435" cy="162" r="8.5" fill="#ffffff"/><circle cx="437" cy="162" r="4.5" fill="#0f172a"/><circle cx="439" cy="160" r="1.6" fill="#ffffff"/>'
            '<circle cx="465" cy="162" r="8.5" fill="#ffffff"/><circle cx="467" cy="162" r="4.5" fill="#0f172a"/><circle cx="469" cy="160" r="1.6" fill="#ffffff"/>'
        )

    total_str = f"{total:,}"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 368" width="900" height="368" fill="none">
  <style>
    .top {{ font: 700 10.5px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1.4px; }}
    .bt {{ font: 700 10px {FONT_HEAD}; fill: {t["teal_sec"]}; letter-spacing: 0.9px; }}
    .pill {{ font: 600 10.5px {FONT_BODY}; fill: {t["text_main"]}; }}
    .big {{ font: 800 30px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.8px; }}
    .sub {{ font: 500 12.5px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .dim {{ font: 500 11px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .sl {{ font: 700 10px {FONT_HEAD}; fill: {t["text_muted"]}; letter-spacing: 1.1px; }}
    .pet {{ animation: bob 3.2s ease-in-out infinite; }}
    .tw {{ animation: twinkle 3s ease-in-out infinite; }}
    .zzz {{ font: 700 13px {FONT_HEAD}; fill: {t["text_muted"]}; }}
    @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 0.3; }} 50% {{ opacity: 0.95; }} }}
  </style>
  <defs>
    <radialGradient id="psky-{t["name"]}" cx="0.5" cy="0.45" r="0.62"><stop offset="0%" stop-color="{t["pet_sky_center"]}"/><stop offset="100%" stop-color="{t["pet_sky_edge"]}"/></radialGradient>
    <radialGradient id="ppur-{t["name"]}" cx="0.82" cy="0.22" r="0.48"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{pur_op}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="ptea-{t["name"]}" cx="0.18" cy="0.25" r="0.45"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{tea_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="pbody-{t["name"]}" cx="440" cy="154" r="76" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#2dd4bf"/><stop offset="58%" stop-color="#14b8a6"/><stop offset="100%" stop-color="#0f766e"/></radialGradient>
    <linearGradient id="pgrad-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
  </defs>
  {card_rect(t, 1, 1, 898, 362, 24, True)}
  <rect x="18" y="18" width="864" height="266" rx="18" fill="url(#psky-{t["name"]})" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <rect x="18" y="18" width="864" height="266" rx="18" fill="url(#ptea-{t["name"]})"/>
  <rect x="18" y="18" width="864" height="266" rx="18" fill="url(#ppur-{t["name"]})"/>
  <circle cx="132" cy="78" r="2.2" fill="{t["teal"]}" class="tw"/>
  <circle cx="242" cy="146" r="2.6" fill="{t["purple_sec"]}" class="tw"/>
  <circle cx="712" cy="82" r="2.2" fill="{t["teal_sec"]}" class="tw"/>
  <circle cx="786" cy="154" r="2.4" fill="{t["purple"]}" class="tw"/>
  <circle cx="192" cy="202" r="1.8" fill="{t["star"]}" class="tw"/>
  <circle cx="654" cy="204" r="2" fill="{t["blue"]}" class="tw"/>
  <text x="38" y="46" class="top">SAIVORTEX TELEMETRY  •  @{esc(user.upper())}</text>
  <rect x="698" y="30" width="166" height="24" rx="12" fill="{t["teal"]}" fill-opacity="0.14" stroke="{t["teal"]}" stroke-opacity="0.34" stroke-width="1"/>
  <text x="781" y="45.5" text-anchor="middle" class="bt">{esc(badge_text)}</text>
  <path d="M18 240 Q450 206 882 240 L882 266 Q882 284 864 284 L36 284 Q18 284 18 266 Z" fill="{t["pet_hill"]}" fill-opacity="0.88"/>
  <ellipse cx="450" cy="216" rx="58" ry="8" fill="{t["pet_shadow"]}" fill-opacity="{sh_op}"/>
  <g transform="translate(0, -14)"><g class="pet">
    <circle cx="450" cy="170" r="66" fill="url(#pgrad-{t["name"]})" fill-opacity="0.14" stroke="{t["teal"]}" stroke-opacity="0.22" stroke-width="1.2"/>
    <path d="M432 118 Q420 90 406 82" stroke="{t["teal"]}" stroke-width="3.6" stroke-linecap="round"/><circle cx="404" cy="80" r="6.5" fill="{t["teal_sec"]}"/>
    <path d="M468 118 Q480 90 494 82" stroke="{t["purple"]}" stroke-width="3.6" stroke-linecap="round"/><circle cx="496" cy="80" r="6.5" fill="{t["purple_sec"]}"/>
    <path d="M504 186 Q532 180 530 156" stroke="#0d9488" stroke-width="10" stroke-linecap="round"/>
    <ellipse cx="414" cy="132" rx="13" ry="18" transform="rotate(-14 414 132)" fill="#0d9488"/>
    <ellipse cx="486" cy="132" rx="13" ry="18" transform="rotate(14 486 132)" fill="#6d28d9"/>
    <ellipse cx="450" cy="172" rx="58" ry="50" fill="url(#pbody-{t["name"]})"/>
    <ellipse cx="450" cy="188" rx="38" ry="26" fill="#ccfbf1" fill-opacity="0.22"/>
    <ellipse cx="429" cy="222" rx="12" ry="6.5" fill="#0f766e"/><ellipse cx="471" cy="222" rx="12" ry="6.5" fill="#0f766e"/>
    <ellipse cx="418" cy="176" rx="7.5" ry="4" fill="#ec4899" fill-opacity="0.45"/><ellipse cx="482" cy="176" rx="7.5" ry="4" fill="#ec4899" fill-opacity="0.45"/>
    <path d="M442 175 Q450 182 458 175" stroke="#0f172a" stroke-width="2.6" stroke-linecap="round"/>
    {eyes}
  </g></g>
{chr(10).join(pills)}
  <text x="34" y="328" class="big">{total_str}</text>
  <text x="{46 + len(total_str) * 14}" y="326" class="sub">contributions this year  •  {esc(stage)}</text>
  <text x="34" y="348" class="dim">{active_w}/{total_w} active weeks  •  {lang_count} languages used</text>
  <text x="582" y="308" class="sl">STREAK {streak}/13 WEEKS</text>
{chr(10).join(blocks)}
  <text x="866" y="348" text-anchor="end" class="dim">Auto-synced via GitHub Actions</text>
</svg>"""
    write_svg("code-pet", theme_key, svg)


def render_process(theme_key: str) -> None:
    t = THEMES[theme_key]
    steps = [
        ("01", "Discover", "Requirements & audit", "search", t["teal"]),
        ("02", "Plan", "Architecture & scope", "file", t["purple"]),
        ("03", "Design", "UI/UX & schematics", "palette", t["pink"]),
        ("04", "Develop", "Code & firmware", "code", t["blue"]),
        ("05", "Test", "UAT & diagnostics", "shield", t["green"]),
        ("06", "Deploy", "Cloud & CI/CD", "cloud", t["indigo"]),
        ("07", "Support", "Monitor & scale", "activity", t["teal"]),
    ]
    cw, gap = 114, 16
    parts = []
    for i, (num, name, desc, icon, col) in enumerate(steps):
        x = 3 + i * (cw + gap)
        cx = x + cw // 2
        arrow = ""
        if i < len(steps) - 1:
            arrow = (
                f'\n  <path d="M{x + cw + 5} 62 L{x + cw + 11} 68 L{x + cw + 5} 74" '
                f'fill="none" stroke="{t["text_dim"]}" stroke-opacity="0.55" '
                f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        parts.append(
            f'  {card_rect(t, x, 2, cw, 134, 18, False)}\n'
            f'  <text x="{x + cw - 12}" y="22" text-anchor="end" class="sn">{num}</text>\n'
            f'  <circle cx="{cx}" cy="52" r="21" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.28" stroke-width="1"/>\n'
            f'  <g transform="translate({cx - 9}, 43)">{icon_svg(icon, col, 18)}</g>\n'
            f'  <text x="{cx}" y="94" text-anchor="middle" class="st">{esc(name)}</text>\n'
            f'  <text x="{cx}" y="114" text-anchor="middle" class="sd">{esc(desc)}</text>{arrow}'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 142" width="900" height="142" fill="none">
  <style>
    .sn {{ font: 800 10px {FONT_HEAD}; fill: {t["text_dim"]}; opacity: 0.65; }}
    .st {{ font: 700 13px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .sd {{ font: 400 10px {FONT_BODY}; fill: {t["text_muted"]}; }}
  </style>
{chr(10).join(parts)}
</svg>"""
    write_svg("process", theme_key, svg)


def render_repo_table(
    items: list, base_name: str, theme_key: str, gh_colors: dict, is_private: bool = False
) -> None:
    t = THEMES[theme_key]
    rows = items or [
        {"name": "None", "description": "No repositories found", "language": "—", "stargazers_count": 0, "pushed_at": ""}
    ]
    header_h, row_h = 46, 38
    total_h = header_h + len(rows) * row_h + 10
    lines = []
    for idx, r in enumerate(rows):
        y = header_h + idx * row_h
        if idx % 2 == 1:
            lines.append(
                f'    <rect x="4" y="{y}" width="892" height="{row_h}" fill="{t["row_alt"]}" fill-opacity="{t["row_alt_op"]}"/>'
            )
        if idx < len(rows) - 1:
            lines.append(
                f'    <line x1="18" y1="{y + row_h}" x2="882" y2="{y + row_h}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="0.9"/>'
            )
        prefix = "🔒 " if is_private else ""
        name = trunc(prefix + (r.get("name") or "repo"), 31)
        desc = trunc(r.get("description") or ("Private project • SaiVortex" if is_private else "—"), 44)
        lang = r.get("language") or ("Code" if is_private else "Markdown")
        lcol = lang_color(lang, gh_colors)
        stars = r.get("stargazers_count", 0)
        dt = format_date_plain(r.get("pushed_at", ""))
        ty = y + 24
        lines.append(f'    <text x="22" y="{ty}" class="rn">{esc(name)}</text>')
        lines.append(f'    <text x="278" y="{ty}" class="rd">{esc(desc)}</text>')
        lines.append(
            f'    <rect x="596" y="{y + 8}" width="106" height="22" rx="11" fill="{t["chip_bg"]}" fill-opacity="{t["chip_bg_op"]}" stroke="{lcol}" stroke-opacity="0.45" stroke-width="1"/>'
        )
        lines.append(f'    <circle cx="609" cy="{y + 19}" r="3.5" fill="{lcol}"/>')
        lines.append(f'    <text x="653" y="{y + 23}" text-anchor="middle" class="rl">{esc(trunc(lang, 12))}</text>')
        lines.append(f'    <text x="752" y="{ty}" text-anchor="middle" class="rs">★ {stars}</text>')
        lines.append(f'    <text x="838" y="{ty}" text-anchor="middle" class="rt">{esc(dt)}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">
  <style>
    .th {{ font: 700 10.5px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1px; }}
    .rn {{ font: 700 12.5px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .rd {{ font: 400 11.8px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .rl {{ font: 600 10.5px {FONT_BODY}; fill: {t["text_main"]}; }}
    .rs {{ font: 600 11.5px {FONT_BODY}; fill: {t["star"]}; }}
    .rt {{ font: 500 11px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
  <defs>
    <linearGradient id="rt-line-{base_name}-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <clipPath id="rt-clip-{base_name}-{t["name"]}"><rect x="1" y="1" width="898" height="{total_h - 2}" rx="20"/></clipPath>
  </defs>
  <g clip-path="url(#rt-clip-{base_name}-{t["name"]})">
    <rect x="1" y="1" width="898" height="{total_h - 2}" rx="20" fill="{t["card_solid"]}"/>
    <rect x="1" y="1" width="898" height="{header_h - 1}" fill="{t["bg_alt"]}"/>
    <line x1="1" y1="{header_h}" x2="899" y2="{header_h}" stroke="url(#rt-line-{base_name}-{t["name"]})" stroke-width="1.5" stroke-opacity="0.7"/>
    <text x="22" y="28" class="th">REPOSITORY</text>
    <text x="278" y="28" class="th">DESCRIPTION</text>
    <text x="649" y="28" text-anchor="middle" class="th">LANGUAGE</text>
    <text x="752" y="28" text-anchor="middle" class="th">STARS</text>
    <text x="838" y="28" text-anchor="middle" class="th">LAST ACTIVE</text>
{chr(10).join(lines)}
  </g>
  <rect x="1" y="1" width="898" height="{total_h - 2}" rx="20" fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
</svg>"""
    write_svg(base_name, theme_key, svg)


def render_cta_banner(theme_key: str) -> None:
    t = THEMES[theme_key]
    gl1 = "0.20" if t["name"] == "dark" else "0.12"
    gl2 = "0.20" if t["name"] == "dark" else "0.11"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 184" width="900" height="184" fill="none">
  <style>
    .ch {{ font: 800 24px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.4px; }}
    .cd {{ font: 400 13px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .bp {{ font: 700 12.5px {FONT_HEAD}; fill: #ffffff; }}
    .bs {{ font: 600 12.5px {FONT_HEAD}; fill: {t["text_main"]}; }}
  </style>
  <defs>
    <clipPath id="cta-clip-{t["name"]}"><rect x="1" y="1" width="898" height="178" rx="24"/></clipPath>
    <linearGradient id="cta-teal-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["teal_sec"]}"/></linearGradient>
    <radialGradient id="cta-gl1-{t["name"]}" cx="0.18" cy="0.5" r="0.45"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{gl1}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="cta-gl2-{t["name"]}" cx="0.82" cy="0.5" r="0.45"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{gl2}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#cta-clip-{t["name"]})">
    <rect x="1" y="1" width="898" height="178" rx="24" fill="{t["card"]}" fill-opacity="{t["card_op"]}"/>
    <rect x="1" y="1" width="898" height="178" fill="url(#cta-gl1-{t["name"]})"/>
    <rect x="1" y="1" width="898" height="178" fill="url(#cta-gl2-{t["name"]})"/>
    <rect x="428" y="20" width="44" height="44" rx="14" fill="{t["teal"]}" fill-opacity="0.13" stroke="{t["teal"]}" stroke-opacity="0.30" stroke-width="1"/>
    <g transform="translate(439, 31)">{icon_svg("sparkles", t["teal"], 22)}</g>
    <text x="450" y="92" text-anchor="middle" class="ch">Have a Tech Project in Mind?</text>
    <text x="450" y="114" text-anchor="middle" class="cd">Let&#39;s bridge creative visual design, cloud software pipelines, and embedded hardware.</text>
    <rect x="284" y="128" width="166" height="38" rx="19" fill="url(#cta-teal-{t["name"]})"/>
    <text x="367" y="151.5" text-anchor="middle" class="bp">Get in Touch  →</text>
    <rect x="462" y="128" width="154" height="38" rx="19" fill="{t["sec_btn_bg"]}" fill-opacity="{t["sec_btn_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1.2"/>
    <text x="539" y="151.5" text-anchor="middle" class="bs">saivortex.web.app ↗</text>
  </g>
  <rect x="1" y="1" width="898" height="178" rx="24" fill="none" stroke="{t["border_glow"]}" stroke-opacity="{t["border_glow_op"]}" stroke-width="1.2"/>
  <line x1="28" y1="1.6" x2="872" y2="1.6" stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.9"/>
</svg>"""
    write_svg("cta-banner", theme_key, svg)


def render_footer(theme_key: str, synced_at: str) -> None:
    t = THEMES[theme_key]
    sai_end = "#14b8a6" if t["name"] == "dark" else "#0f766e"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 108" width="900" height="108" fill="none">
  <style>
    .fw {{ font: 800 14px {FONT_HEAD}; letter-spacing: 1.8px; }}
    .fd {{ font: 400 11.5px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .fc {{ font: 500 11px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
  <defs>
    <linearGradient id="ft-sai-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal_sec"]}"/><stop offset="100%" stop-color="{sai_end}"/></linearGradient>
    <linearGradient id="ft-bar-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
  </defs>
  <rect x="1" y="1" width="898" height="106" rx="22" fill="{t["bg_alt"]}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
  <rect x="28" y="1" width="844" height="2" rx="1" fill="url(#ft-bar-{t["name"]})" fill-opacity="0.75"/>
  {emblem_svg("ft-em-" + t["name"], 28, 24, 0.22)}
  <text x="88" y="42" class="fw"><tspan fill="url(#ft-sai-{t["name"]})">SAI</tspan><tspan fill="{t["wordmark_dark"]}">VORTEX</tspan></text>
  <text x="88" y="60" class="fd">Innovating the future through software, hardware, and creative solutions.</text>
  <text x="872" y="42" text-anchor="end" class="fc">saivortex.dev@gmail.com  •  Hyderabad, IN</text>
  <text x="872" y="60" text-anchor="end" class="fc">Auto-synced via GitHub Actions  •  {esc(synced_at)}</text>
  <line x1="28" y1="74" x2="872" y2="74" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="28" y="92" class="fc">SaiVortex © 2026. All rights reserved.</text>
  <text x="872" y="92" text-anchor="end" class="fc">Innovate  •  Build  •  Design  •  Elevate</text>
</svg>"""
    write_svg("footer", theme_key, svg)


def picture_tag(base: str, alt: str, indent: str = "") -> str:
    return (
        f'{indent}<picture>\n'
        f'{indent}  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/{base}.svg" />\n'
        f'{indent}  <source media="(prefers-color-scheme: light)" srcset=".github/assets/{base}-light.svg" />\n'
        f'{indent}  <img src=".github/assets/{base}.svg" width="100%" alt="{esc(alt)}" />\n'
        f'{indent}</picture>'
    )


def build_header_links_md(user: str, profile: dict) -> str:
    blog = (profile.get("blog") or "").strip()
    href = blog if blog.startswith(("http://", "https://")) else (f"https://{blog}" if blog else f"https://github.com/{user}")
    blog_label = re.sub(r"^https?://", "", href).rstrip("/")
    return (
        "<!-- HEADER_LINKS:START -->\n"
        '<p align="center">\n'
        '  <a href="#about"><b>About</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#capabilities"><b>Capabilities</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#projects"><b>Projects</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#stack"><b>Tech Stack</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#process"><b>Process</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#repositories"><b>Archive</b></a> &nbsp;·&nbsp;\n'
        '  <a href="#contact"><b>Contact</b></a> &nbsp;·&nbsp;\n'
        f'  <a href="{esc(href)}"><b>{esc(blog_label)} ↗</b></a>\n'
        "</p>\n"
        "<!-- HEADER_LINKS:END -->"
    )


def main() -> None:
    token = os.environ["GH_TOKEN"]
    user = os.environ["USERNAME"]
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }

    try:
        profile = fetch_json("https://api.github.com/user", headers)
    except Exception:
        profile = fetch_json(f"https://api.github.com/users/{user}", headers)

    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}&sort=pushed"
        data = fetch_json(url, headers)
        if not data:
            break
        repos.extend(data)
        page += 1

    repos.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    all_owned = [r for r in repos if r["name"] != user]
    public_repos = [r for r in all_owned if not r["private"]]
    private_repos = [r for r in all_owned if r["private"]]
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)

    try:
        byte_totals, lang_repo_counts, gh_colors = fetch_all_repo_languages_graphql(user, headers)
        all_langs_by_bytes = byte_totals.most_common()
    except Exception:
        lang_repo_counts = Counter((r.get("language") or "Other") for r in all_owned)
        all_langs_by_bytes = lang_repo_counts.most_common()
        gh_colors = {}

    top_langs = all_langs_by_bytes or lang_repo_counts.most_common()
    active_langs_count = len([k for k, _ in top_langs if k not in ("Other", "Code")])

    try:
        contrib = fetch_contributions_graphql(user, headers)
    except Exception:
        contrib = {
            "total": len(all_owned),
            "active_weeks": min(52, len(all_owned)),
            "total_weeks": 52,
            "streak_weeks": 1,
            "quiet_days": 0,
        }

    top_all = all_owned[:4]
    while len(top_all) < 4:
        top_all.append(
            {"name": user, "private": False, "description": "", "language": "Markdown", "stargazers_count": 0, "pushed_at": ""}
        )

    synced_at = datetime.now(timezone.utc).strftime("%b %d, %Y %H:%M UTC")
    for theme_key in ("dark", "light"):
        render_header(theme_key, profile)
        render_stats_bar(
            theme_key, len(all_owned), len(public_repos), len(private_repos), total_stars, contrib["total"], active_langs_count
        )
        render_sections(theme_key)
        render_about_bento(theme_key)
        render_services(theme_key)
        for idx, r in enumerate(top_all):
            render_project_card(r, idx, theme_key, gh_colors)
        render_tech_categories(theme_key)
        render_tech_stack(theme_key, top_langs, lang_repo_counts, gh_colors, len(all_owned))
        render_dashboard_stats(
            theme_key, len(all_owned), len(public_repos), len(private_repos), total_stars, top_langs, lang_repo_counts
        )
        render_code_pet(theme_key, user, contrib, top_langs, gh_colors)
        render_process(theme_key)
        render_repo_table(public_repos, "public-repos", theme_key, gh_colors, is_private=False)
        render_repo_table(private_repos, "private-repos", theme_key, gh_colors, is_private=True)
        render_cta_banner(theme_key)
        render_footer(theme_key, synced_at)

    header_links_md = build_header_links_md(user, profile)

    cards = []
    for idx, r in enumerate(top_all):
        name = r["name"]
        pic = picture_tag(f"project-{idx + 1}", name, indent="      ")
        if r.get("private"):
            inner = pic
        else:
            inner = f'      <a href="https://github.com/{user}/{name}">\n{pic}\n      </a>'
        cards.append(f'    <td width="50%" align="center">\n{inner}\n    </td>')

    projects_md = (
        "<!-- PROJECTS:START -->\n"
        '<table width="100%">\n'
        "  <tr>\n"
        f"{cards[0]}\n"
        f"{cards[1]}\n"
        "  </tr>\n"
        "  <tr>\n"
        f"{cards[2]}\n"
        f"{cards[3]}\n"
        "  </tr>\n"
        "</table>\n"
        "<!-- PROJECTS:END -->"
    )

    pub_pic = picture_tag("public-repos", f"Public Repositories ({len(public_repos)})", indent="    ")
    priv_pic = picture_tag("private-repos", f"Private Repositories ({len(private_repos)})", indent="  ")
    repo_list_md = (
        "<!-- REPO_LIST:START -->\n"
        "<details>\n"
        f"  <summary><b>🌐 Public Repositories ({len(public_repos)})</b></summary>\n"
        "  <br />\n"
        f'  <a href="https://github.com/{user}?tab=repositories">\n'
        f"{pub_pic}\n"
        "  </a>\n"
        "</details>\n\n"
        "<br />\n\n"
        "<details>\n"
        f"  <summary><b>🔐 Private Repositories ({len(private_repos)})</b></summary>\n"
        "  <br />\n"
        f"{priv_pic}\n"
        "</details>\n"
        "<!-- REPO_LIST:END -->"
    )

    with open("README.md", "r", encoding="utf-8") as f:
        content = f.read()

    content = re.sub(
        r"<!-- HEADER_LINKS:START -->.*?<!-- HEADER_LINKS:END -->",
        header_links_md,
        content,
        flags=re.S,
    )
    content = re.sub(
        r"<!-- PROJECTS:START -->.*?<!-- PROJECTS:END -->",
        projects_md,
        content,
        flags=re.S,
    )
    content = re.sub(
        r"<!-- REPO_LIST:START -->.*?<!-- REPO_LIST:END -->",
        repo_list_md,
        content,
        flags=re.S,
    )

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    main()
