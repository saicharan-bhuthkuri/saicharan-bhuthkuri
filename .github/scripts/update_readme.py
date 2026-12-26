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
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "star": '<path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>',
    "sparkles": '<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>',
    "layout": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h6"/>',
    "git": '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M6 21V9a9 9 0 0 0 9 9"/>',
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


def _parse_svg_parts(raw: str) -> tuple:
    m = re.search(r"<svg[^>]*>", raw)
    tag = m.group(0)
    vb = re.search(r'viewBox="([^"]+)"', tag)
    w = re.search(r'width="([^"]+)"', tag)
    h = re.search(r'height="([^"]+)"', tag)
    inner = raw[m.end() :]
    inner = re.sub(r"</svg>\s*$", "", inner)
    styles = []

    def _grab_style(sm):
        styles.append(sm.group(1))
        return ""

    inner = re.sub(r"<style>([\s\S]*?)</style>", _grab_style, inner)
    return (
        vb.group(1) if vb else "0 0 900 100",
        w.group(1) if w else "900",
        h.group(1) if h else "100",
        "\n".join(styles),
        inner.strip(),
    )


def _scope_css(css: str, scope_cls: str) -> str:
    out = []
    for line in css.splitlines():
        t = line.strip()
        if not t or t.startswith("@keyframes"):
            out.append(line)
        elif t.startswith("."):
            out.append(re.sub(r"(^|[\s,])(\.[a-zA-Z][a-zA-Z0-9_-]*)", rf"\1.{scope_cls} \2", line))
        else:
            out.append(line)
    return "\n".join(out)


def build_auto_svgs(bases: list) -> None:
    for base in bases:
        for suf in ("", "-mobile"):
            dk_path = os.path.join(ASSETS_DIR, f"{base}{suf}.svg")
            lt_path = os.path.join(ASSETS_DIR, f"{base}{suf}-light.svg")
            if not (os.path.exists(dk_path) and os.path.exists(lt_path)):
                continue
            with open(dk_path, "r", encoding="utf-8") as f:
                dk_raw = f.read()
            with open(lt_path, "r", encoding="utf-8") as f:
                lt_raw = f.read()
            vb, w, h, d_css, d_body = _parse_svg_parts(dk_raw)
            _, _, _, l_css, l_body = _parse_svg_parts(lt_raw)
            seen = set()
            lines = []
            for line in (_scope_css(d_css, "sv-dark") + "\n" + _scope_css(l_css, "sv-light")).splitlines():
                tr = line.strip()
                if not tr:
                    continue
                if tr.startswith("@keyframes"):
                    if tr in seen:
                        continue
                    seen.add(tr)
                lines.append(line)
            merged = (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}" fill="none">\n'
                f"  <style>\n"
                f"    .sv-dark {{ display: none; }}\n"
                f"    .sv-light {{ display: inline; }}\n"
                f"    @media (prefers-color-scheme: dark) {{\n"
                f"      .sv-dark {{ display: inline; }}\n"
                f"      .sv-light {{ display: none; }}\n"
                f"    }}\n"
                + "\n".join(lines)
                + "\n  </style>\n"
                + '  <g class="sv-light">\n'
                + l_body
                + "\n  </g>\n"
                + '  <g class="sv-dark">\n'
                + d_body
                + "\n  </g>\n</svg>\n"
            )
            with open(os.path.join(ASSETS_DIR, f"{base}-auto{suf}.svg"), "w", encoding="utf-8") as f:
                f.write(merged)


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


def render_header(
    theme_key: str,
    user: str,
    profile: dict,
    total_repos: int,
    pub_count: int,
    priv_count: int,
    contrib: dict,
    langs_count: int,
    linkedin_followers: str = "4500+",
) -> None:
    t = THEMES[theme_key]
    followers = profile.get("followers", 0)
    blog = re.sub(r"^https?://", "", (profile.get("blog") or "saivortex.web.app").strip()).rstrip("/")
    sai_end = "#14b8a6" if t["name"] == "dark" else "#0f766e"
    glow_op = "0.20" if t["name"] == "dark" else "0.07"
    streak = min(13, contrib["streak_weeks"])
    contrib_str = f'{contrib["total"]:,}'
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 364" width="900" height="364" fill="none">
  <style>
    .nav-id {{ font: 700 12.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: 0.3px; }}
    .nav-sub {{ font: 500 11.5px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .status {{ font: 700 9.6px {FONT_HEAD}; fill: {t["green"]}; letter-spacing: 0.9px; }}
    .badge {{ font: 700 9.6px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1.1px; }}
    .h1 {{ font: 800 38px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -1px; }}
    .role {{ font: 600 14px {FONT_HEAD}; fill: {t["text_muted"]}; }}
    .bio {{ font: 400 12.8px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .btn-pri {{ font: 700 12.5px {FONT_HEAD}; fill: #ffffff; }}
    .btn-sec {{ font: 600 12.5px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .meta {{ font: 500 11.3px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .gc-name {{ font: 800 14px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: 1.2px; }}
    .gc-handle {{ font: 500 11px {FONT_BODY}; fill: {t["teal"]}; }}
    .gk {{ font: 700 9px {FONT_HEAD}; fill: {t["text_dim"]}; letter-spacing: 0.9px; }}
    .gv {{ font: 800 17px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .gs {{ font: 500 9.5px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .pulse {{ animation: blink 2.6s ease-in-out infinite; }}
    .float {{ animation: floatLogo 6s ease-in-out infinite; }}
    @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes floatLogo {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
  </style>
  <defs>
    <clipPath id="hdr-clip-{t["name"]}"><rect x="1" y="1" width="898" height="362" rx="24"/></clipPath>
    <linearGradient id="hdr-teal-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["teal_sec"]}"/></linearGradient>
    <linearGradient id="hdr-hybrid-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <linearGradient id="hdr-sai-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal_sec"]}"/><stop offset="100%" stop-color="{sai_end}"/></linearGradient>
    <radialGradient id="blob-tl-{t["name"]}" cx="0.14" cy="0.16" r="0.48"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{t["blob_teal_op"]}"/><stop offset="55%" stop-color="{t["teal"]}" stop-opacity="0.06"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="blob-br-{t["name"]}" cx="0.86" cy="0.78" r="0.50"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{t["blob_purple_op"]}"/><stop offset="55%" stop-color="{t["purple"]}" stop-opacity="0.07"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="blob-mid-{t["name"]}" cx="0.52" cy="0.52" r="0.44"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{t["blob_center_op"]}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="card-glow-{t["name"]}" cx="0.5" cy="0.30" r="0.58"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{glow_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#hdr-clip-{t["name"]})">
    <rect x="1" y="1" width="898" height="362" rx="24" fill="{t["bg"]}"/>
    <rect x="1" y="1" width="898" height="362" fill="url(#blob-tl-{t["name"]})"/>
    <rect x="1" y="1" width="898" height="362" fill="url(#blob-br-{t["name"]})"/>
    <rect x="1" y="1" width="898" height="362" fill="url(#blob-mid-{t["name"]})"/>
    <rect x="1" y="1" width="898" height="52" fill="{t["bg_header"]}" fill-opacity="0.80"/>
    <line x1="1" y1="53" x2="899" y2="53" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
    {emblem_svg("nav-em-" + t["name"], 26, 12, 0.19)}
    <text x="78" y="32" class="nav-id">@{esc(user)}</text>
    <text x="238" y="32" class="nav-sub">•  He/Him  •  Founder @ <tspan fill="url(#hdr-sai-{t["name"]})" font-weight="700">SaiVortex</tspan></text>
    <rect x="688" y="14" width="188" height="25" rx="12.5" fill="{t["green"]}" fill-opacity="0.12" stroke="{t["green"]}" stroke-opacity="0.35" stroke-width="1"/>
    <circle cx="705" cy="26.5" r="3.5" fill="{t["green"]}" class="pulse"/>
    <text x="790" y="30" text-anchor="middle" class="status">FREELANCE &amp; INTERNSHIPS</text>
  </g>
  <rect x="1" y="1" width="898" height="362" rx="24" fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
  <line x1="28" y1="1.5" x2="872" y2="1.5" stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.9"/>
  <rect x="44" y="82" width="322" height="26" rx="13" fill="{t["teal"]}" fill-opacity="{t["pill_bg_op"]}" stroke="{t["teal"]}" stroke-opacity="{t["pill_stroke_op"]}" stroke-width="1"/>
  <text x="205" y="99" text-anchor="middle" class="badge">WEB DEV  •  GRAPHIC DESIGN  •  FREELANCER  •  AI/ML</text>
  <text x="44" y="156" class="h1">Hi, I&#39;m Saicharan</text>
  <text x="44" y="199" class="h1"><tspan fill="url(#hdr-hybrid-{t["name"]})">Bhuthkuri</tspan></text>
  <text x="44" y="230" class="role">Web Developer  •  Graphic Designer  •  Digital Creator</text>
  <text x="44" y="254" class="bio">Helping startups &amp; businesses turn ideas into high-performance</text>
  <text x="44" y="273" class="bio">websites — combining clean development with thoughtful design.</text>
  <rect x="44" y="294" width="206" height="40" rx="20" fill="url(#hdr-teal-{t["name"]})"/>
  <text x="147" y="318.5" text-anchor="middle" class="btn-pri">Visit {esc(trunc(blog, 17))}  ↗</text>
  <rect x="262" y="294" width="150" height="40" rx="20" fill="{t["sec_btn_bg"]}" fill-opacity="{t["sec_btn_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1.2"/>
  <text x="337" y="318.5" text-anchor="middle" class="btn-sec">Explore Repos  ↓</text>
  <circle cx="49" cy="348" r="2.8" fill="{t["teal"]}"/>
  <text x="58" y="352" class="meta">Hyderabad, India  •  B.Tech AI &amp; ML  •  {esc(linkedin_followers)} LinkedIn  •  {followers} GitHub</text>
  {card_rect(t, 558, 76, 308, 258, 24, True)}
  <rect x="559" y="77" width="306" height="256" rx="23" fill="url(#card-glow-{t["name"]})"/>
  <g class="float">{emblem_svg("hero-em-" + t["name"], 632, 90, 0.67)}</g>
  <text x="712" y="204" text-anchor="middle" class="gc-name"><tspan fill="url(#hdr-sai-{t["name"]})">SAI</tspan><tspan fill="{t["wordmark_dark"]}">VORTEX</tspan></text>
  <text x="712" y="220" text-anchor="middle" class="gc-handle">github.com/{esc(user)}</text>
  <line x1="582" y1="234" x2="842" y2="234" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <line x1="712" y1="244" x2="712" y2="320" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="592" y="258" class="gk">REPOSITORIES</text>
  <text x="592" y="279" class="gv">{total_repos} <tspan class="gs">({pub_count} pub • {priv_count} priv)</tspan></text>
  <text x="728" y="258" class="gk">CONTRIBUTIONS</text>
  <text x="728" y="279" class="gv" style="fill:{t["teal"]}">{contrib_str}</text>
  <text x="592" y="298" class="gk">LANGUAGES</text>
  <text x="592" y="317" class="gv" style="fill:{t["purple_sec"]}">{langs_count}</text>
  <text x="728" y="298" class="gk">STREAK</text>
  <text x="728" y="317" class="gv" style="fill:{t["green"]}">{streak}/13 wks</text>
</svg>"""
    write_svg("header", theme_key, svg)


def render_stats_bar(
    theme_key: str,
    total_repos: int,
    pub_count: int,
    priv_count: int,
    total_stars: int,
    contrib: dict,
) -> None:
    t = THEMES[theme_key]
    fifth = (
        (str(total_stars), "Total Stars", "star", t["star"])
        if total_stars > 0
        else (f'{contrib["active_weeks"]}/{contrib["total_weeks"] or 52}', "Active Weeks", "activity", t["green"])
    )
    items = [
        (str(total_repos), "Total Repos", "folder", t["teal"]),
        (f'{contrib["total"]:,}', "Contributions", "git", t["purple"]),
        (str(pub_count), "Public Repos", "globe", t["blue"]),
        (str(priv_count), "Private Repos", "lock", t["pink"]),
        fifth,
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
    ("section-01", "PROFILE & BIO", "About Me", "Where technology, creativity, and user experience come together."),
    ("section-02", "PROJECTS", "Public & Private Work", "Featured open-source repos, private labs, and the complete synced archive."),
    ("section-03", "STACK & TELEMETRY", "Tech Stack & Git Stats", "Repository totals, real language breakdown, and live contribution activity."),
]


def render_sections(theme_key: str) -> None:
    t = THEMES[theme_key]
    gl_op = "0.10" if t["name"] == "dark" else "0.06"
    for idx, (fname, tag, title, desc) in enumerate(SECTIONS):
        tag_w = max(120, int(len(tag) * 8.4 + 34))
        tag_x = (900 - tag_w) // 2
        glow_col = t["teal"] if idx % 2 == 0 else t["purple"]
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 94" width="900" height="94" fill="none">
  <style>
    .stag {{ font: 700 10px {FONT_HEAD}; letter-spacing: 1.5px; }}
    .stitle {{ font: 800 25px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.5px; }}
    .sdesc {{ font: 400 13px {FONT_BODY}; fill: {t["text_muted"]}; }}
  </style>
  <defs>
    <linearGradient id="sg-{idx}-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <radialGradient id="sgl-{idx}-{t["name"]}" cx="0.5" cy="0.5" r="0.35"><stop offset="0%" stop-color="{glow_col}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <rect x="0" y="0" width="900" height="94" fill="url(#sgl-{idx}-{t["name"]})"/>
  <rect x="{tag_x}" y="8" width="{tag_w}" height="24" rx="12" fill="{t["tag_bg"]}" fill-opacity="{t["tag_bg_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1"/>
  <text x="450" y="23.5" text-anchor="middle" class="stag" fill="url(#sg-{idx}-{t["name"]})">{esc(tag)}</text>
  <text x="450" y="60" text-anchor="middle" class="stitle">{esc(title)}</text>
  <text x="450" y="82" text-anchor="middle" class="sdesc">{esc(desc)}</text>
</svg>"""
        write_svg(fname, theme_key, svg)


def render_about_bento(theme_key: str, user: str, profile: dict) -> None:
    t = THEMES[theme_key]
    gl_l = "0.14" if t["name"] == "dark" else "0.09"
    display_name = profile.get("name") or "Saicharan Bhuthkuri"
    tags = [
        ("Web Development", 108),
        ("UI/UX Design", 88),
        ("Graphic Design", 98),
        ("Branding", 72),
        ("AI & ML", 66),
        ("Content Creation", 108),
        ("Freelancing", 84),
    ]
    tx, ty = 28, 190
    tag_parts = []
    for label, w in tags:
        if tx + w > 448:
            tx = 28
            ty += 29
        tag_parts.append(
            f'  <rect x="{tx}" y="{ty}" width="{w}" height="22" rx="11" fill="{t["inner_cell"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1"/>'
        )
        tag_parts.append(
            f'  <text x="{tx + w / 2:.1f}" y="{ty + 14.5}" text-anchor="middle" class="sk">{esc(label)}</text>'
        )
        tx += w + 7

    focus = [
        (472, 1, "Web Development", t["teal"], "code", "Fast, responsive & scalable", "sites for startups & brands"),
        (694, 1, "Graphic & Branding", t["pink"], "palette", "Brand identities, logos &", "digital content creation"),
        (472, 138, "UI/UX Design", t["purple"], "layout", "User-centered interfaces,", "Figma systems & clean craft"),
        (694, 138, "AI & ML (B.Tech)", t["blue"], "brain", "Applying AI/ML foundations", "to real-world builds"),
    ]
    focus_parts = []
    for x, y, title, col, icon, d1, d2 in focus:
        focus_parts.append(
            f'  {card_rect(t, x, y, 205, 124, 20, False)}\n'
            f'  <rect x="{x + 18}" y="{y + 18}" width="36" height="36" rx="11" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.28" stroke-width="1"/>\n'
            f'  <g transform="translate({x + 27}, {y + 27})">{icon_svg(icon, col, 18)}</g>\n'
            f'  <text x="{x + 64}" y="{y + 41}" class="ct">{esc(title)}</text>\n'
            f'  <text x="{x + 18}" y="{y + 82}" class="cb">{esc(d1)}</text>\n'
            f'  <text x="{x + 18}" y="{y + 100}" class="cb">{esc(d2)}</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 266" width="900" height="266" fill="none">
  <style>
    .eyebrow {{ font: 700 10px {FONT_HEAD}; fill: {t["purple_sec"]}; letter-spacing: 1.2px; }}
    .fname {{ font: 800 18.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.3px; }}
    .frole {{ font: 600 11.2px {FONT_HEAD}; fill: {t["teal"]}; }}
    .fmeta {{ font: 500 10.6px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .quote {{ font: 700 12.2px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .body {{ font: 400 11.8px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .mono {{ font: 800 19px {FONT_HEAD}; fill: #ffffff; letter-spacing: -0.5px; }}
    .sk {{ font: 600 10px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .ct {{ font: 700 12.6px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .cb {{ font: 400 11px {FONT_BODY}; fill: {t["text_muted"]}; }}
  </style>
  <defs>
    <linearGradient id="ab-ring-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <radialGradient id="ab-gl-{t["name"]}" cx="0.12" cy="0.12" r="0.55"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{gl_l}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  {card_rect(t, 1, 1, 455, 261, 24, True)}
  <rect x="2" y="2" width="453" height="259" rx="23" fill="url(#ab-gl-{t["name"]})"/>
  <circle cx="58" cy="54" r="28" fill="url(#ab-ring-{t["name"]})"/>
  <circle cx="58" cy="54" r="25" fill="{t["card_solid"]}"/>
  <circle cx="58" cy="54" r="21.5" fill="url(#ab-ring-{t["name"]})" fill-opacity="0.92"/>
  <text x="58" y="60.5" text-anchor="middle" class="mono">SB</text>
  <text x="100" y="34" class="eyebrow">DEVELOPER &amp; DESIGNER  •  HE/HIM</text>
  <text x="100" y="55" class="fname">{esc(trunc(display_name, 26))}</text>
  <text x="100" y="72" class="frole">Web Dev  •  Graphic Designer  •  Freelancer</text>
  <text x="100" y="88" class="fmeta">B.Tech AI &amp; ML  •  Founder @ SaiVortex</text>
  <line x1="28" y1="100" x2="430" y2="100" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="28" y="122" class="quote">&quot;Most websites look good—or work well. Very few do both.&quot;</text>
  <text x="28" y="143" class="body">I combine clean development with thoughtful design to turn ideas</text>
  <text x="28" y="160" class="body">into fast, scalable, and visually engaging digital products —</text>
  <text x="28" y="177" class="body">while pursuing B.Tech in AI &amp; ML and building real projects.</text>
{chr(10).join(tag_parts)}
{chr(10).join(focus_parts)}
</svg>"""
    write_svg("about-bento", theme_key, svg)


def render_public_card(r: dict, idx: int, theme_key: str, gh_colors: dict) -> None:
    t = THEMES[theme_key]
    gl_op = "0.18" if t["name"] == "dark" else "0.09"
    lang = r.get("language") or "Markdown"
    lcol = lang_color(lang, gh_colors)
    stars = r.get("stargazers_count", 0)
    dt = format_date_plain(r.get("pushed_at", ""))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 130" width="440" height="130" fill="none">
  <style>
    .pname {{ font: 800 19px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.35px; }}
    .pbadge {{ font: 700 9.5px {FONT_HEAD}; fill: {t["teal_sec"]}; letter-spacing: 0.9px; }}
    .pstar {{ font: 600 11.5px {FONT_BODY}; fill: {t["star"]}; }}
    .plang {{ font: 600 11px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pdate {{ font: 500 11px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .pgo {{ font: 700 11px {FONT_HEAD}; fill: {t["teal"]}; }}
  </style>
  <defs>
    <radialGradient id="pub-gl-{idx}-{t["name"]}" cx="0.92" cy="0.14" r="0.62"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  {card_rect(t, 1, 1, 438, 124, 22, False)}
  <rect x="2" y="2" width="436" height="122" rx="21" fill="url(#pub-gl-{idx}-{t["name"]})"/>
  <rect x="22" y="18" width="66" height="22" rx="11" fill="{t["teal"]}" fill-opacity="0.13" stroke="{t["teal"]}" stroke-opacity="0.32" stroke-width="1"/>
  <text x="55" y="32.5" text-anchor="middle" class="pbadge">PUBLIC</text>
  <text x="394" y="33" text-anchor="end" class="pstar">★ {stars}</text>
  <text x="416" y="33" text-anchor="end" class="pgo">↗</text>
  <text x="22" y="72" class="pname">{esc(trunc(r.get("name", "Project"), 26))}</text>
  <line x1="22" y1="88" x2="418" y2="88" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <circle cx="29" cy="107" r="4.5" fill="{lcol}"/>
  <text x="41" y="111" class="plang">{esc(trunc(lang, 18))}</text>
  <text x="418" y="111" text-anchor="end" class="pdate">{esc(dt)}</text>
</svg>"""
    write_svg(f"pub-project-{idx + 1}", theme_key, svg)


def render_private_projects(private_repos: list, theme_key: str, gh_colors: dict) -> None:
    t = THEMES[theme_key]
    items = private_repos[:4]
    if not items:
        items = [{"name": "No private repos", "language": "Code", "stargazers_count": 0, "pushed_at": ""}]
    count = len(items)
    gl_op = "0.20" if t["name"] == "dark" else "0.10"
    gap = 16
    parts = []
    if count <= 3:
        total_h = 132
        cols = max(1, count)
        cw = (896 - (cols - 1) * gap) // cols
        name_max = 28 if cols == 3 else 34
        for i, r in enumerate(items):
            x = 2 + i * (cw + gap)
            rname = r.get("name", "Project")
            name_size = "14.5px" if len(rname) > 20 else "16.5px"
            lang = r.get("language") or "Code"
            lcol = lang_color(lang, gh_colors)
            dt = format_date_plain(r.get("pushed_at", ""))
            stars = r.get("stargazers_count", 0)
            parts.append(
                f'  <defs><radialGradient id="pr-gl-{i}-{t["name"]}" cx="0.90" cy="0.16" r="0.65"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient></defs>\n'
                f'  {card_rect(t, x, 1, cw, 124, 22, False)}\n'
                f'  <rect x="{x + 1}" y="2" width="{cw - 2}" height="122" rx="21" fill="url(#pr-gl-{i}-{t["name"]})"/>\n'
                f'  <rect x="{x + 20}" y="18" width="76" height="22" rx="11" fill="{t["purple"]}" fill-opacity="0.14" stroke="{t["purple"]}" stroke-opacity="0.36" stroke-width="1"/>\n'
                f'  <g transform="translate({x + 29}, 23.5)">{icon_svg("lock", t["purple_sec"], 11)}</g>\n'
                f'  <text x="{x + 64}" y="32.5" text-anchor="middle" class="pbadge">PRIVATE</text>\n'
                f'  <text x="{x + cw - 20}" y="33" text-anchor="end" class="pstar">★ {stars}</text>\n'
                f'  <text x="{x + 20}" y="72" class="pname" style="font-size:{name_size}">{esc(trunc(rname, name_max))}</text>\n'
                f'  <line x1="{x + 20}" y1="88" x2="{x + cw - 20}" y2="88" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>\n'
                f'  <circle cx="{x + 27}" cy="107" r="4.5" fill="{lcol}"/>\n'
                f'  <text x="{x + 39}" y="111" class="plang">{esc(trunc(lang, 14))}</text>\n'
                f'  <text x="{x + cw - 20}" y="111" text-anchor="end" class="pdate">{esc(dt)}</text>'
            )
    else:
        total_h = 268
        cw = 440
        for i, r in enumerate(items):
            row, col = divmod(i, 2)
            x = 2 + col * (cw + gap)
            y = 1 + row * 136
            lang = r.get("language") or "Code"
            lcol = lang_color(lang, gh_colors)
            dt = format_date_plain(r.get("pushed_at", ""))
            stars = r.get("stargazers_count", 0)
            parts.append(
                f'  <defs><radialGradient id="pr-gl-{i}-{t["name"]}" cx="0.90" cy="0.16" r="0.65"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient></defs>\n'
                f'  {card_rect(t, x, y, cw, 124, 22, False)}\n'
                f'  <rect x="{x + 1}" y="{y + 1}" width="{cw - 2}" height="122" rx="21" fill="url(#pr-gl-{i}-{t["name"]})"/>\n'
                f'  <rect x="{x + 20}" y="{y + 17}" width="76" height="22" rx="11" fill="{t["purple"]}" fill-opacity="0.14" stroke="{t["purple"]}" stroke-opacity="0.36" stroke-width="1"/>\n'
                f'  <g transform="translate({x + 29}, {y + 22.5})">{icon_svg("lock", t["purple_sec"], 11)}</g>\n'
                f'  <text x="{x + 64}" y="{y + 31.5}" text-anchor="middle" class="pbadge">PRIVATE</text>\n'
                f'  <text x="{x + cw - 20}" y="{y + 32}" text-anchor="end" class="pstar">★ {stars}</text>\n'
                f'  <text x="{x + 20}" y="{y + 71}" class="pname">{esc(trunc(r.get("name", "Project"), 28))}</text>\n'
                f'  <line x1="{x + 20}" y1="{y + 87}" x2="{x + cw - 20}" y2="{y + 87}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>\n'
                f'  <circle cx="{x + 27}" cy="{y + 106}" r="4.5" fill="{lcol}"/>\n'
                f'  <text x="{x + 39}" y="{y + 110}" class="plang">{esc(trunc(lang, 16))}</text>\n'
                f'  <text x="{x + cw - 20}" y="{y + 110}" text-anchor="end" class="pdate">{esc(dt)}</text>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">
  <style>
    .pname {{ font: 800 16.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.3px; }}
    .pbadge {{ font: 700 9px {FONT_HEAD}; fill: {t["purple_sec"]}; letter-spacing: 0.9px; }}
    .pstar {{ font: 600 11.5px {FONT_BODY}; fill: {t["star"]}; }}
    .plang {{ font: 600 11px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pdate {{ font: 500 10.8px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
{chr(10).join(parts)}
</svg>"""
    write_svg("private-projects", theme_key, svg)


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


def render_repo_table(
    items: list, base_name: str, theme_key: str, gh_colors: dict, is_private: bool = False
) -> None:
    t = THEMES[theme_key]
    rows = items or [
        {"name": "None", "language": "—", "stargazers_count": 0, "pushed_at": ""}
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
                f'    <line x1="20" y1="{y + row_h}" x2="880" y2="{y + row_h}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="0.9"/>'
            )
        prefix = "🔒 " if is_private else ""
        name = trunc(prefix + (r.get("name") or "repo"), 52)
        lang = r.get("language") or ("Code" if is_private else "Markdown")
        lcol = lang_color(lang, gh_colors)
        stars = r.get("stargazers_count", 0)
        dt = format_date_plain(r.get("pushed_at", ""))
        ty = y + 24
        lines.append(f'    <text x="24" y="{ty}" class="rn">{esc(name)}</text>')
        lines.append(
            f'    <rect x="520" y="{y + 8}" width="134" height="22" rx="11" fill="{t["chip_bg"]}" fill-opacity="{t["chip_bg_op"]}" stroke="{lcol}" stroke-opacity="0.45" stroke-width="1"/>'
        )
        lines.append(f'    <circle cx="534" cy="{y + 19}" r="3.5" fill="{lcol}"/>')
        lines.append(f'    <text x="593" y="{y + 23}" text-anchor="middle" class="rl">{esc(trunc(lang, 16))}</text>')
        lines.append(f'    <text x="726" y="{ty}" text-anchor="middle" class="rs">★ {stars}</text>')
        lines.append(f'    <text x="830" y="{ty}" text-anchor="middle" class="rt">{esc(dt)}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">
  <style>
    .th {{ font: 700 10.5px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1px; }}
    .rn {{ font: 700 12.8px {FONT_HEAD}; fill: {t["text_main"]}; }}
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
    <text x="24" y="28" class="th">REPOSITORY</text>
    <text x="587" y="28" text-anchor="middle" class="th">LANGUAGE</text>
    <text x="726" y="28" text-anchor="middle" class="th">STARS</text>
    <text x="830" y="28" text-anchor="middle" class="th">LAST ACTIVE</text>
{chr(10).join(lines)}
  </g>
  <rect x="1" y="1" width="898" height="{total_h - 2}" rx="20" fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
</svg>"""
    write_svg(base_name, theme_key, svg)


def render_summary_bar(
    base: str, theme_key: str, title: str, subtitle: str, badge_text: str, icon_name: str, accent_key: str
) -> None:
    t = THEMES[theme_key]
    accent = t["purple"] if accent_key == "purple" else t["teal"]
    accent_txt = t["purple_sec"] if accent_key == "purple" else t["teal_sec"]
    gl_op = "0.14" if t["name"] == "dark" else "0.08"
    w, h = 868, 54
    badge_w = max(82, int(len(badge_text) * 7.6 + 26))
    badge_x = w - 48 - badge_w
    shadow = (
        f'<rect x="1" y="4" width="{w - 2}" height="{h - 4}" rx="16" fill="#0f172a" fill-opacity="{t["shadow_op"]}"/>\n  '
        if t["name"] == "light"
        else ""
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none">
  <style>
    .st {{ font: 700 13.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.2px; }}
    .ss {{ font: 400 11.2px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .sb {{ font: 700 9.6px {FONT_HEAD}; fill: {accent_txt}; letter-spacing: 0.9px; }}
  </style>
  <defs>
    <clipPath id="sm-cl-{base}-{t["name"]}"><rect x="1" y="1" width="{w - 2}" height="{h - 4}" rx="16"/></clipPath>
    <radialGradient id="sm-gl-{base}-{t["name"]}" cx="0.06" cy="0.5" r="0.34"><stop offset="0%" stop-color="{accent}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{accent}" stop-opacity="0"/></radialGradient>
  </defs>
  {shadow}<g clip-path="url(#sm-cl-{base}-{t["name"]})">
    <rect x="1" y="1" width="{w - 2}" height="{h - 4}" rx="16" fill="{t["card"]}" fill-opacity="{t["card_op"]}"/>
    <rect x="1" y="1" width="{w - 2}" height="{h - 4}" fill="url(#sm-gl-{base}-{t["name"]})"/>
    <rect x="7" y="14" width="3" height="24" rx="1.5" fill="{accent}"/>
    <rect x="20" y="10" width="32" height="32" rx="10" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.30" stroke-width="1"/>
    <g transform="translate(28, 18) scale(0.6667)" fill="none" stroke="{accent_txt}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">{ICON_PATHS.get(icon_name, "")}</g>
    <text x="64" y="25" class="st">{esc(title)}</text>
    <text x="64" y="40" class="ss">{esc(subtitle)}</text>
    <rect x="{badge_x}" y="15" width="{badge_w}" height="22" rx="11" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.30" stroke-width="1"/>
    <text x="{badge_x + badge_w / 2:.1f}" y="29.5" text-anchor="middle" class="sb">{esc(badge_text)}</text>
    <path d="M{w - 30} 23 L{w - 24} 29 L{w - 18} 23" fill="none" stroke="{t["text_muted"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <rect x="1" y="1" width="{w - 2}" height="{h - 4}" rx="16" fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
  <line x1="18" y1="1.6" x2="{w - 18}" y2="1.6" stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.8"/>
</svg>"""
    write_svg(base, theme_key, svg)


def render_social_linkedin_pill(theme_key: str, linkedin_followers: str) -> None:
    t = THEMES[theme_key]
    label = f"LinkedIn  •  {linkedin_followers}"
    w = max(124, int(len(label) * 6.5 + 48))
    h = 34
    fill_op = "0.07" if t["name"] == "dark" else "0.05"
    icon = '<g transform="scale(0.625)" fill="' + t["teal"] + '"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 1 1 0-4.125 2.062 2.062 0 0 1 0 4.125zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></g>'
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none">
  <style>.lbl {{ font: 600 11.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: 0.1px; }}</style>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="17" fill="{t["card"]}" stroke="{t["teal"]}" stroke-opacity="0.32" stroke-width="1.1"/>
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="16" fill="{t["teal"]}" fill-opacity="{fill_op}"/>
  <g transform="translate(13, 9.5)">{icon}</g>
  <text x="35" y="21" class="lbl">{esc(label)}</text>
</svg>"""
    write_svg("social-linkedin", theme_key, svg)


def render_cta_banner(theme_key: str, profile: dict) -> None:
    t = THEMES[theme_key]
    blog = re.sub(r"^https?://", "", (profile.get("blog") or "saivortex.web.app").strip()).rstrip("/")
    gl1 = "0.20" if t["name"] == "dark" else "0.12"
    gl2 = "0.20" if t["name"] == "dark" else "0.11"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 176" width="900" height="176" fill="none">
  <style>
    .ch {{ font: 800 23px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.4px; }}
    .cd {{ font: 400 12.8px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .bp {{ font: 700 12.5px {FONT_HEAD}; fill: #ffffff; }}
    .bs {{ font: 600 12.5px {FONT_HEAD}; fill: {t["text_main"]}; }}
  </style>
  <defs>
    <clipPath id="cta-clip-{t["name"]}"><rect x="1" y="1" width="898" height="170" rx="24"/></clipPath>
    <linearGradient id="cta-teal-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["teal_sec"]}"/></linearGradient>
    <radialGradient id="cta-gl1-{t["name"]}" cx="0.18" cy="0.5" r="0.45"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{gl1}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="cta-gl2-{t["name"]}" cx="0.82" cy="0.5" r="0.45"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{gl2}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#cta-clip-{t["name"]})">
    <rect x="1" y="1" width="898" height="170" rx="24" fill="{t["card"]}" fill-opacity="{t["card_op"]}"/>
    <rect x="1" y="1" width="898" height="170" fill="url(#cta-gl1-{t["name"]})"/>
    <rect x="1" y="1" width="898" height="170" fill="url(#cta-gl2-{t["name"]})"/>
    <rect x="429" y="18" width="42" height="42" rx="13" fill="{t["teal"]}" fill-opacity="0.13" stroke="{t["teal"]}" stroke-opacity="0.30" stroke-width="1"/>
    <g transform="translate(440, 29)">{icon_svg("sparkles", t["teal"], 20)}</g>
    <text x="450" y="88" text-anchor="middle" class="ch">Open to Freelance, Ideas &amp; Internships</text>
    <text x="450" y="109" text-anchor="middle" class="cd">Always excited to collaborate and build something meaningful together — let&#39;s connect.</text>
    <rect x="276" y="124" width="168" height="36" rx="18" fill="url(#cta-teal-{t["name"]})"/>
    <text x="360" y="146.5" text-anchor="middle" class="bp">Connect on LinkedIn ↗</text>
    <rect x="456" y="124" width="168" height="36" rx="18" fill="{t["sec_btn_bg"]}" fill-opacity="{t["sec_btn_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1.2"/>
    <text x="540" y="146.5" text-anchor="middle" class="bs">{esc(trunc(blog, 19))} ↗</text>
  </g>
  <rect x="1" y="1" width="898" height="170" rx="24" fill="none" stroke="{t["border_glow"]}" stroke-opacity="{t["border_glow_op"]}" stroke-width="1.2"/>
  <line x1="28" y1="1.6" x2="872" y2="1.6" stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.9"/>
</svg>"""
    write_svg("cta-banner", theme_key, svg)


def render_footer(theme_key: str, user: str, profile: dict, synced_at: str) -> None:
    t = THEMES[theme_key]
    display_name = profile.get("name") or "Saicharan Bhuthkuri"
    sai_end = "#14b8a6" if t["name"] == "dark" else "#0f766e"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 100" width="900" height="100" fill="none">
  <style>
    .fw {{ font: 800 13.5px {FONT_HEAD}; letter-spacing: 0.6px; fill: {t["text_main"]}; }}
    .fd {{ font: 400 11.2px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .fc {{ font: 500 10.8px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
  <defs>
    <linearGradient id="ft-sai-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal_sec"]}"/><stop offset="100%" stop-color="{sai_end}"/></linearGradient>
    <linearGradient id="ft-bar-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
  </defs>
  <rect x="1" y="1" width="898" height="98" rx="22" fill="{t["bg_alt"]}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
  <rect x="28" y="1" width="844" height="2" rx="1" fill="url(#ft-bar-{t["name"]})" fill-opacity="0.75"/>
  {emblem_svg("ft-em-" + t["name"], 28, 19, 0.21)}
  <text x="84" y="38" class="fw">{esc(trunc(display_name, 26))}  <tspan fill="{t["text_dim"]}" font-weight="500">(He/Him • @{esc(user)})</tspan></text>
  <text x="84" y="55" class="fd">Web Developer  •  Graphic Designer  •  Freelancer  •  Founder @ <tspan fill="url(#ft-sai-{t["name"]})" font-weight="700">SaiVortex</tspan></text>
  <text x="872" y="38" text-anchor="end" class="fc">Hyderabad, IN  •  saivortex.dev@gmail.com</text>
  <text x="872" y="55" text-anchor="end" class="fc">Auto-synced via GitHub Actions  •  {esc(synced_at)}</text>
  <line x1="28" y1="68" x2="872" y2="68" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="28" y="85" class="fc">Innovate  •  Build  •  Design  •  Elevate</text>
  <text x="872" y="85" text-anchor="end" class="fc">linkedin.com/in/saicharan-bhuthkuri</text>
</svg>"""
    write_svg("footer", theme_key, svg)


def picture_tag(base: str, alt: str, indent: str = "") -> str:
    return (
        f'{indent}<picture>\n'
        f'{indent}  <source media="(max-width: 640px)" srcset=".github/assets/{base}-auto-mobile.svg" />\n'
        f'{indent}  <img src=".github/assets/{base}-auto.svg" width="100%" alt="{esc(alt)}" />\n'
        f'{indent}</picture>'
    )


def write_mobile_readme(user: str, desktop_md: str) -> None:
    mobile_md = desktop_md.replace(
        f'<a href="https://github.com/{user}/{user}/blob/main/MOBILE.md"><picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset=".github/assets/nav-mobile.svg" />'
        f'<source media="(prefers-color-scheme: light)" srcset=".github/assets/nav-mobile-light.svg" />'
        f'<img src=".github/assets/nav-mobile.svg" height="30" alt="Mobile View" />'
        f'</picture></a>',
        f'<a href="https://github.com/{user}"><picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset=".github/assets/nav-desktop.svg" />'
        f'<source media="(prefers-color-scheme: light)" srcset=".github/assets/nav-desktop-light.svg" />'
        f'<img src=".github/assets/nav-desktop.svg" height="30" alt="Desktop View" />'
        f'</picture></a>',
    )

    def _swap_to_mobile(m):
        ind1, base, ind2, ind3 = m.group(1), m.group(2), m.group(3), m.group(4)
        if os.path.exists(os.path.join(ASSETS_DIR, f"{base}-mobile.svg")) and os.path.exists(
            os.path.join(ASSETS_DIR, f"{base}-mobile-light.svg")
        ):
            return (
                f"<picture>\n"
                f'{ind1}<source media="(prefers-color-scheme: dark)" srcset=".github/assets/{base}-mobile.svg" />\n'
                f'{ind2}<source media="(prefers-color-scheme: light)" srcset=".github/assets/{base}-mobile-light.svg" />\n'
                f'{ind3}<img src=".github/assets/{base}-mobile.svg"'
            )
        return m.group(0)

    mobile_md = re.sub(
        r'<picture>\r?\n([ \t]*)<source media="\(max-width: 640px\)" srcset="\.github/assets/([a-z0-9-]+)-auto-mobile\.svg" />\r?\n([ \t]*)<img src="\.github/assets/\2-auto\.svg"',
        lambda m: (
            f"<picture>\n"
            f'{m.group(1)}<source media="(prefers-color-scheme: dark)" srcset=".github/assets/{m.group(2)}-mobile.svg" />\n'
            f'{m.group(1)}<source media="(prefers-color-scheme: light)" srcset=".github/assets/{m.group(2)}-mobile-light.svg" />\n'
            f'{m.group(3)}<img src=".github/assets/{m.group(2)}-mobile.svg"'
        ),
        mobile_md,
    )
    with open("MOBILE.md", "w", encoding="utf-8") as f:
        f.write(mobile_md)


def wrap_text(text: str, max_chars: int, max_lines: int = 2) -> list:
    words = str(text or "").split()
    lines = []
    cur = ""
    for i, w in enumerate(words):
        cand = (cur + " " + w).strip()
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            lines.append(cur)
            if len(lines) >= max_lines - 1:
                rest = " ".join(words[i:])
                lines.append(trunc(rest, max_chars + 10) if len(rest) > max_chars + 10 else rest)
                return lines
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def render_header_mobile(
    theme_key: str,
    user: str,
    profile: dict,
    total_repos: int,
    pub_count: int,
    priv_count: int,
    contrib: dict,
    langs_count: int,
    linkedin_followers: str = "4500+",
) -> None:
    t = THEMES[theme_key]
    followers = profile.get("followers", 0)
    blog = re.sub(r"^https?://", "", (profile.get("blog") or "saivortex.web.app").strip()).rstrip("/")
    sai_end = "#14b8a6" if t["name"] == "dark" else "#0f766e"
    glow_op = "0.20" if t["name"] == "dark" else "0.07"
    streak = min(13, contrib["streak_weeks"])
    contrib_str = f'{contrib["total"]:,}'
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 620" width="420" height="620" fill="none">
  <style>
    .nav-id {{ font: 700 13px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: 0.2px; }}
    .status {{ font: 700 9.8px {FONT_HEAD}; fill: {t["green"]}; letter-spacing: 0.9px; }}
    .badge {{ font: 700 10.2px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1px; }}
    .h1 {{ font: 800 34px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.9px; }}
    .role {{ font: 600 13px {FONT_HEAD}; fill: {t["text_muted"]}; }}
    .bio {{ font: 400 12.6px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .btn-pri {{ font: 700 12.6px {FONT_HEAD}; fill: #ffffff; }}
    .btn-sec {{ font: 600 12.6px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .meta {{ font: 500 11.4px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .gc-name {{ font: 800 15.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: 1.2px; }}
    .gc-handle {{ font: 500 11.8px {FONT_BODY}; fill: {t["teal"]}; }}
    .gk {{ font: 700 9.6px {FONT_HEAD}; fill: {t["text_dim"]}; letter-spacing: 0.9px; }}
    .gv {{ font: 800 19px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .gs {{ font: 500 10.5px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .pulse {{ animation: blink 2.6s ease-in-out infinite; }}
    .float {{ animation: floatLogo 6s ease-in-out infinite; }}
    @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes floatLogo {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
  </style>
  <defs>
    <clipPath id="hm-clip-{t["name"]}"><rect x="1" y="1" width="418" height="618" rx="22"/></clipPath>
    <linearGradient id="hm-teal-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["teal_sec"]}"/></linearGradient>
    <linearGradient id="hm-hybrid-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <linearGradient id="hm-sai-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal_sec"]}"/><stop offset="100%" stop-color="{sai_end}"/></linearGradient>
    <radialGradient id="hm-btl-{t["name"]}" cx="0.16" cy="0.12" r="0.52"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{t["blob_teal_op"]}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="hm-bbr-{t["name"]}" cx="0.86" cy="0.82" r="0.52"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{t["blob_purple_op"]}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="hm-cg-{t["name"]}" cx="0.5" cy="0.28" r="0.62"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{glow_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#hm-clip-{t["name"]})">
    <rect x="1" y="1" width="418" height="618" rx="22" fill="{t["bg"]}"/>
    <rect x="1" y="1" width="418" height="618" fill="url(#hm-btl-{t["name"]})"/>
    <rect x="1" y="1" width="418" height="618" fill="url(#hm-bbr-{t["name"]})"/>
    <rect x="1" y="1" width="418" height="50" fill="{t["bg_header"]}" fill-opacity="0.82"/>
    <line x1="1" y1="51" x2="419" y2="51" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
    {emblem_svg("hm-nem-" + t["name"], 16, 12, 0.17)}
    <text x="62" y="31" class="nav-id">@{esc(trunc(user, 20))}</text>
    <rect x="272" y="14" width="132" height="24" rx="12" fill="{t["green"]}" fill-opacity="0.12" stroke="{t["green"]}" stroke-opacity="0.35" stroke-width="1"/>
    <circle cx="287" cy="26" r="3.4" fill="{t["green"]}" class="pulse"/>
    <text x="344" y="29.5" text-anchor="middle" class="status">OPEN FOR WORK</text>
  </g>
  <rect x="1" y="1" width="418" height="618" rx="22" fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
  <line x1="24" y1="1.5" x2="396" y2="1.5" stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.9"/>
  <rect x="44" y="72" width="332" height="26" rx="13" fill="{t["teal"]}" fill-opacity="{t["pill_bg_op"]}" stroke="{t["teal"]}" stroke-opacity="{t["pill_stroke_op"]}" stroke-width="1"/>
  <text x="210" y="89" text-anchor="middle" class="badge">WEB DEV  •  DESIGN  •  FREELANCE  •  AI/ML</text>
  <text x="210" y="140" text-anchor="middle" class="h1">Hi, I&#39;m Saicharan</text>
  <text x="210" y="179" text-anchor="middle" class="h1"><tspan fill="url(#hm-hybrid-{t["name"]})">Bhuthkuri</tspan></text>
  <text x="210" y="208" text-anchor="middle" class="role">Web Dev  •  Graphic Designer  •  Digital Creator</text>
  <text x="210" y="232" text-anchor="middle" class="bio">Helping startups &amp; businesses build fast, high-</text>
  <text x="210" y="250" text-anchor="middle" class="bio">performing sites combining design &amp; clean code.</text>
  <rect x="24" y="270" width="212" height="40" rx="20" fill="url(#hm-teal-{t["name"]})"/>
  <text x="130" y="294.5" text-anchor="middle" class="btn-pri">Visit {esc(trunc(blog, 17))}  ↗</text>
  <rect x="246" y="270" width="150" height="40" rx="20" fill="{t["sec_btn_bg"]}" fill-opacity="{t["sec_btn_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1.2"/>
  <text x="321" y="294.5" text-anchor="middle" class="btn-sec">Explore Repos  ↓</text>
  <text x="210" y="330" text-anchor="middle" class="meta">Hyderabad, India  •  B.Tech AI &amp; ML  •  He/Him</text>
  <text x="210" y="347" text-anchor="middle" class="meta">{esc(linkedin_followers)} LinkedIn  •  {followers} GitHub  •  Founder @ <tspan fill="url(#hm-sai-{t["name"]})" font-weight="700">SaiVortex</tspan></text>
  {card_rect(t, 20, 366, 380, 234, 22, True)}
  <rect x="21" y="367" width="378" height="232" rx="21" fill="url(#hm-cg-{t["name"]})"/>
  <g class="float">{emblem_svg("hm-em-" + t["name"], 144, 378, 0.55)}</g>
  <text x="210" y="476" text-anchor="middle" class="gc-name"><tspan fill="url(#hm-sai-{t["name"]})">SAI</tspan><tspan fill="{t["wordmark_dark"]}">VORTEX</tspan></text>
  <text x="210" y="493" text-anchor="middle" class="gc-handle">github.com/{esc(user)}</text>
  <line x1="42" y1="506" x2="378" y2="506" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <line x1="210" y1="516" x2="210" y2="588" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="48" y="528" class="gk">REPOSITORIES</text>
  <text x="48" y="549" class="gv">{total_repos} <tspan class="gs">({pub_count} pub • {priv_count} priv)</tspan></text>
  <text x="228" y="528" class="gk">CONTRIBUTIONS</text>
  <text x="228" y="549" class="gv" style="fill:{t["teal"]}">{contrib_str}</text>
  <text x="48" y="569" class="gk">LANGUAGES</text>
  <text x="48" y="588" class="gv" style="fill:{t["purple_sec"]}">{langs_count}</text>
  <text x="228" y="569" class="gk">STREAK</text>
  <text x="228" y="588" class="gv" style="fill:{t["green"]}">{streak}/13 wks</text>
</svg>"""
    write_svg("header-mobile", theme_key, svg)


def render_sections_mobile(theme_key: str) -> None:
    t = THEMES[theme_key]
    gl_op = "0.10" if t["name"] == "dark" else "0.06"
    for idx, (fname, tag, title, desc) in enumerate(SECTIONS):
        tag_w = max(130, int(len(tag) * 8.6 + 34))
        tag_x = (420 - tag_w) // 2
        glow_col = t["teal"] if idx % 2 == 0 else t["purple"]
        dlines = wrap_text(desc, 44, 2)
        h = 98 if len(dlines) == 1 else 112
        desc_xml = "\n".join(
            f'  <text x="210" y="{86 + i * 16}" text-anchor="middle" class="sdesc">{esc(ln)}</text>'
            for i, ln in enumerate(dlines)
        )
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 {h}" width="420" height="{h}" fill="none">
  <style>
    .stag {{ font: 700 10.6px {FONT_HEAD}; letter-spacing: 1.4px; }}
    .stitle {{ font: 800 26px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.5px; }}
    .sdesc {{ font: 400 12.6px {FONT_BODY}; fill: {t["text_muted"]}; }}
  </style>
  <defs>
    <linearGradient id="sgm-{idx}-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <radialGradient id="sglm-{idx}-{t["name"]}" cx="0.5" cy="0.5" r="0.45"><stop offset="0%" stop-color="{glow_col}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <rect x="0" y="0" width="420" height="{h}" fill="url(#sglm-{idx}-{t["name"]})"/>
  <rect x="{tag_x}" y="8" width="{tag_w}" height="25" rx="12.5" fill="{t["tag_bg"]}" fill-opacity="{t["tag_bg_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1"/>
  <text x="210" y="24.5" text-anchor="middle" class="stag" fill="url(#sgm-{idx}-{t["name"]})">{esc(tag)}</text>
  <text x="210" y="62" text-anchor="middle" class="stitle">{esc(title)}</text>
{desc_xml}
</svg>"""
        write_svg(f"{fname}-mobile", theme_key, svg)


def render_about_bento_mobile(theme_key: str, user: str, profile: dict) -> None:
    t = THEMES[theme_key]
    gl_l = "0.14" if t["name"] == "dark" else "0.09"
    display_name = profile.get("name") or "Saicharan Bhuthkuri"
    tags = [
        ("Web Dev", 64),
        ("UI/UX Design", 86),
        ("Graphic Design", 96),
        ("Branding", 68),
        ("AI & ML", 60),
        ("Content Creation", 104),
        ("Freelancing", 80),
    ]
    tx, ty = 24, 212
    tag_parts = []
    for label, w in tags:
        if tx + w > 396:
            tx = 24
            ty += 31
        tag_parts.append(
            f'  <rect x="{tx}" y="{ty}" width="{w}" height="24" rx="12" fill="{t["inner_cell"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1"/>'
        )
        tag_parts.append(
            f'  <text x="{tx + w / 2:.1f}" y="{ty + 15.8}" text-anchor="middle" class="sk">{esc(label)}</text>'
        )
        tx += w + 7

    focus = [
        (2, 298, "Web Dev", t["teal"], "code", "Fast & responsive sites", "for startups & brands"),
        (216, 298, "Branding", t["pink"], "palette", "Identities, logos &", "digital content"),
        (2, 434, "UI/UX Design", t["purple"], "layout", "User-centered UI,", "systems & craft"),
        (216, 434, "AI & ML", t["blue"], "brain", "B.Tech foundations &", "real-world builds"),
    ]
    focus_parts = []
    for x, y, title, col, icon, d1, d2 in focus:
        focus_parts.append(
            f'  {card_rect(t, x, y, 202, 124, 20, False)}\n'
            f'  <rect x="{x + 16}" y="{y + 16}" width="36" height="36" rx="11" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.28" stroke-width="1"/>\n'
            f'  <g transform="translate({x + 25}, {y + 25})">{icon_svg(icon, col, 18)}</g>\n'
            f'  <text x="{x + 62}" y="{y + 39}" class="ct">{esc(title)}</text>\n'
            f'  <text x="{x + 16}" y="{y + 82}" class="cb">{esc(d1)}</text>\n'
            f'  <text x="{x + 16}" y="{y + 100}" class="cb">{esc(d2)}</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 564" width="420" height="564" fill="none">
  <style>
    .eyebrow {{ font: 700 10.2px {FONT_HEAD}; fill: {t["purple_sec"]}; letter-spacing: 1.1px; }}
    .fname {{ font: 800 19.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.3px; }}
    .frole {{ font: 600 11.8px {FONT_HEAD}; fill: {t["teal"]}; }}
    .fmeta {{ font: 500 11.2px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .quote {{ font: 700 12.8px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .body {{ font: 400 12.2px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .mono {{ font: 800 19px {FONT_HEAD}; fill: #ffffff; letter-spacing: -0.5px; }}
    .sk {{ font: 600 11px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .ct {{ font: 700 13.5px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .cb {{ font: 400 11.6px {FONT_BODY}; fill: {t["text_muted"]}; }}
  </style>
  <defs>
    <linearGradient id="abm-ring-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <radialGradient id="abm-gl-{t["name"]}" cx="0.14" cy="0.12" r="0.55"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{gl_l}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  {card_rect(t, 2, 2, 416, 282, 22, True)}
  <rect x="3" y="3" width="414" height="280" rx="21" fill="url(#abm-gl-{t["name"]})"/>
  <circle cx="52" cy="54" r="28" fill="url(#abm-ring-{t["name"]})"/>
  <circle cx="52" cy="54" r="25" fill="{t["card_solid"]}"/>
  <circle cx="52" cy="54" r="21.5" fill="url(#abm-ring-{t["name"]})" fill-opacity="0.92"/>
  <text x="52" y="60.5" text-anchor="middle" class="mono">SB</text>
  <text x="94" y="34" class="eyebrow">DEV &amp; DESIGNER  •  HE/HIM</text>
  <text x="94" y="56" class="fname">{esc(trunc(display_name, 22))}</text>
  <text x="94" y="74" class="frole">Web Dev  •  Graphic Designer  •  Freelancer</text>
  <text x="94" y="90" class="fmeta">B.Tech AI &amp; ML  •  Founder @ SaiVortex</text>
  <line x1="24" y1="104" x2="396" y2="104" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="24" y="126" class="quote">&quot;Most websites look good—or work well.</text>
  <text x="24" y="143" class="quote">Very few do both.&quot;</text>
  <text x="24" y="166" class="body">I combine clean code with thoughtful design to turn</text>
  <text x="24" y="183" class="body">ideas into fast, scalable, engaging digital products</text>
  <text x="24" y="200" class="body">while pursuing B.Tech in AI &amp; ML.</text>
{chr(10).join(tag_parts)}
{chr(10).join(focus_parts)}
</svg>"""
    write_svg("about-bento-mobile", theme_key, svg)


def render_public_card_mobile(r: dict, idx: int, theme_key: str, gh_colors: dict) -> None:
    t = THEMES[theme_key]
    gl_op = "0.18" if t["name"] == "dark" else "0.09"
    lang = r.get("language") or "Markdown"
    lcol = lang_color(lang, gh_colors)
    stars = r.get("stargazers_count", 0)
    dt = format_date_plain(r.get("pushed_at", ""))
    lines = wrap_text(r.get("name", "Project"), 18, 2)
    if len(lines) == 1:
        name_xml = f'  <text x="18" y="80" class="pname">{esc(lines[0])}</text>'
    else:
        name_xml = (
            f'  <text x="18" y="68" class="pname">{esc(lines[0])}</text>\n'
            f'  <text x="18" y="89" class="pname">{esc(lines[1])}</text>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 168" width="260" height="168" fill="none">
  <style>
    .pname {{ font: 800 18.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.3px; }}
    .pbadge {{ font: 700 10.5px {FONT_HEAD}; fill: {t["teal_sec"]}; letter-spacing: 0.9px; }}
    .pstar {{ font: 600 12.5px {FONT_BODY}; fill: {t["star"]}; }}
    .plang {{ font: 600 12.5px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pdate {{ font: 500 11.5px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .pgo {{ font: 700 13px {FONT_HEAD}; fill: {t["teal"]}; }}
  </style>
  <defs>
    <radialGradient id="pubm-gl-{idx}-{t["name"]}" cx="0.92" cy="0.14" r="0.65"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
  </defs>
  {card_rect(t, 1, 1, 258, 162, 20, False)}
  <rect x="2" y="2" width="256" height="160" rx="19" fill="url(#pubm-gl-{idx}-{t["name"]})"/>
  <rect x="18" y="16" width="70" height="24" rx="12" fill="{t["teal"]}" fill-opacity="0.13" stroke="{t["teal"]}" stroke-opacity="0.32" stroke-width="1"/>
  <text x="53" y="32" text-anchor="middle" class="pbadge">PUBLIC</text>
  <text x="220" y="33" text-anchor="end" class="pstar">★ {stars}</text>
  <text x="242" y="33" text-anchor="end" class="pgo">↗</text>
{name_xml}
  <line x1="18" y1="102" x2="242" y2="102" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <circle cx="24" cy="121" r="4.5" fill="{lcol}"/>
  <text x="36" y="125" class="plang">{esc(trunc(lang, 16))}</text>
  <text x="18" y="146" class="pdate">{esc(dt)}</text>
</svg>"""
    write_svg(f"pub-project-{idx + 1}-mobile", theme_key, svg)


def render_private_projects_mobile(private_repos: list, theme_key: str, gh_colors: dict) -> None:
    t = THEMES[theme_key]
    items = private_repos[:4]
    if not items:
        items = [{"name": "No private repos", "language": "Code", "stargazers_count": 0, "pushed_at": ""}]
    gl_op = "0.20" if t["name"] == "dark" else "0.10"
    ch, gap = 120, 12
    total_h = len(items) * ch + (len(items) - 1) * gap + 6
    parts = []
    for i, r in enumerate(items):
        y = 2 + i * (ch + gap)
        rname = r.get("name", "Project")
        name_size = "17px" if len(rname) > 24 else "19.5px"
        lang = r.get("language") or "Code"
        lcol = lang_color(lang, gh_colors)
        dt = format_date_plain(r.get("pushed_at", ""))
        stars = r.get("stargazers_count", 0)
        parts.append(
            f'  <defs><radialGradient id="prm-gl-{i}-{t["name"]}" cx="0.92" cy="0.16" r="0.65"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient></defs>\n'
            f'  {card_rect(t, 2, y, 416, ch, 20, False)}\n'
            f'  <rect x="3" y="{y + 1}" width="414" height="{ch - 2}" rx="19" fill="url(#prm-gl-{i}-{t["name"]})"/>\n'
            f'  <rect x="20" y="{y + 16}" width="84" height="24" rx="12" fill="{t["purple"]}" fill-opacity="0.14" stroke="{t["purple"]}" stroke-opacity="0.36" stroke-width="1"/>\n'
            f'  <g transform="translate(30, {y + 22})">{icon_svg("lock", t["purple_sec"], 12)}</g>\n'
            f'  <text x="68" y="{y + 32}" text-anchor="middle" class="pbadge">PRIVATE</text>\n'
            f'  <text x="398" y="{y + 32}" text-anchor="end" class="pstar">★ {stars}</text>\n'
            f'  <text x="20" y="{y + 70}" class="pname" style="font-size:{name_size}">{esc(trunc(rname, 30))}</text>\n'
            f'  <line x1="20" y1="{y + 84}" x2="400" y2="{y + 84}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>\n'
            f'  <circle cx="27" cy="{y + 102}" r="4.5" fill="{lcol}"/>\n'
            f'  <text x="39" y="{y + 106}" class="plang">{esc(trunc(lang, 18))}</text>\n'
            f'  <text x="400" y="{y + 106}" text-anchor="end" class="pdate">{esc(dt)}</text>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 {total_h}" width="420" height="{total_h}" fill="none">
  <style>
    .pname {{ font: 800 19.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.3px; }}
    .pbadge {{ font: 700 10px {FONT_HEAD}; fill: {t["purple_sec"]}; letter-spacing: 0.9px; }}
    .pstar {{ font: 600 12.5px {FONT_BODY}; fill: {t["star"]}; }}
    .plang {{ font: 600 12.5px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pdate {{ font: 500 12px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
{chr(10).join(parts)}
</svg>"""
    write_svg("private-projects-mobile", theme_key, svg)


def render_stats_bar_mobile(
    theme_key: str,
    total_repos: int,
    pub_count: int,
    priv_count: int,
    total_stars: int,
    contrib: dict,
) -> None:
    t = THEMES[theme_key]
    fifth = (
        (str(total_stars), "Total Stars", "star", t["star"])
        if total_stars > 0
        else (f'{contrib["active_weeks"]}/{contrib["total_weeks"] or 52}', "Active Weeks", "activity", t["green"])
    )
    items = [
        (str(total_repos), "Total Repos", "folder", t["teal"]),
        (f'{contrib["total"]:,}', "Contributions", "git", t["purple"]),
        (str(pub_count), "Public Repos", "globe", t["blue"]),
        (str(priv_count), "Private Repos", "lock", t["pink"]),
    ]
    parts = []
    for i, (val, label, icon, col) in enumerate(items):
        row, col_i = divmod(i, 2)
        x = 2 + col_i * 214
        y = 2 + row * 94
        parts.append(f'  {card_rect(t, x, y, 202, 84, 18, False)}')
        parts.append(f'  <rect x="{x + 14}" y="{y + 20}" width="44" height="44" rx="13" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.28" stroke-width="1"/>')
        parts.append(f'  <g transform="translate({x + 26}, {y + 32})">{icon_svg(icon, col, 20)}</g>')
        parts.append(f'  <text x="{x + 70}" y="{y + 40}" class="sv">{esc(val)}</text>')
        parts.append(f'  <text x="{x + 70}" y="{y + 58}" class="sl">{esc(label)}</text>')
    fval, flabel, ficon, fcol = fifth
    parts.append(f'  {card_rect(t, 2, 190, 416, 76, 18, False)}')
    parts.append(f'  <rect x="118" y="206" width="44" height="44" rx="13" fill="{fcol}" fill-opacity="0.12" stroke="{fcol}" stroke-opacity="0.28" stroke-width="1"/>')
    parts.append(f'  <g transform="translate(130, 218)">{icon_svg(ficon, fcol, 20)}</g>')
    parts.append(f'  <text x="176" y="226" class="sv">{esc(fval)}</text>')
    parts.append(f'  <text x="176" y="244" class="sl">{esc(flabel)}</text>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 272" width="420" height="272" fill="none">
  <style>
    .sv {{ font: 800 22px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.4px; }}
    .sl {{ font: 500 12.2px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
{chr(10).join(parts)}
</svg>"""
    write_svg("stats-bar-mobile", theme_key, svg)


def render_tech_stack_mobile(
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

    bar_w = 376
    bx = 22
    segs = []
    for i, (lname, w) in enumerate(bar_data):
        seg_w = (22 + bar_w - bx) if i == len(bar_data) - 1 else max(8, round((w / total_weight) * bar_w))
        col = t["text_dim"] if lname == "Other" else lang_color(lname, gh_colors)
        segs.append(f'  <rect x="{bx}" y="70" width="{max(4, seg_w - 2)}" height="12" rx="6" fill="{col}"/>')
        bx += seg_w

    legends = []
    for i, (lname, w) in enumerate(top):
        row, col_i = divmod(i, 2)
        lx = 22 + col_i * 192
        ly = 104 + row * 22
        pct = round((w / total_weight) * 100)
        col = lang_color(lname, gh_colors)
        legends.append(f'  <circle cx="{lx + 4}" cy="{ly - 4}" r="4.5" fill="{col}"/>')
        legends.append(
            f'  <text x="{lx + 15}" y="{ly}" class="leg">{esc(trunc(lname, 13))} <tspan fill="{t["text_dim"]}">{pct}%</tspan></text>'
        )

    px, py = 22, 174
    pills = []
    for lname, _ in items:
        cnt = str(lang_repo_counts.get(lname, 0))
        pw = max(84, int(len(lname) * 7.4 + len(cnt) * 7.4 + 46))
        if px + pw > 398:
            px = 22
            py += 36
        col = lang_color(lname, gh_colors)
        pills.append(
            f'  <rect x="{px}" y="{py}" width="{pw}" height="28" rx="14" fill="{t["chip_bg"]}" fill-opacity="{t["chip_bg_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1"/>'
        )
        pills.append(f'  <circle cx="{px + 14}" cy="{py + 14}" r="4" fill="{col}"/>')
        pills.append(f'  <text x="{px + 25}" y="{py + 18}" class="pl">{esc(lname)}</text>')
        pills.append(f'  <text x="{px + pw - 11}" y="{py + 18}" text-anchor="end" class="pc">{esc(cnt)}</text>')
        px += pw + 8

    total_h = py + 52
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 {total_h}" width="420" height="{total_h}" fill="none">
  <style>
    .ey {{ font: 700 11.2px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1.3px; }}
    .sub {{ font: 500 12px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .leg {{ font: 600 12.2px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pl {{ font: 600 12px {FONT_BODY}; fill: {t["text_main"]}; }}
    .pc {{ font: 600 11.2px {FONT_HEAD}; fill: {t["text_dim"]}; }}
  </style>
  {card_rect(t, 2, 2, 416, total_h - 8, 22, False)}
  <text x="22" y="34" class="ey">LIVE LANGUAGE DISTRIBUTION</text>
  <text x="22" y="54" class="sub">{len(items)} languages across {total_repos} repositories</text>
  <rect x="22" y="70" width="{bar_w}" height="12" rx="6" fill="{t["inner_cell"]}"/>
{chr(10).join(segs)}
{chr(10).join(legends)}
  <line x1="22" y1="160" x2="398" y2="160" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
{chr(10).join(pills)}
</svg>"""
    write_svg("tech-stack-mobile", theme_key, svg)


def render_code_pet_mobile(
    theme_key: str, user: str, contrib: dict, all_langs: list, gh_colors: dict
) -> None:
    t = THEMES[theme_key]
    total = contrib["total"]
    active_w = contrib["active_weeks"]
    total_w = contrib["total_weeks"] or 52
    streak = min(13, contrib["streak_weeks"])
    quiet = contrib["quiet_days"]
    stage = "sleeping" if quiet >= 14 else ("vivid" if active_w >= 52 else ("energized" if streak >= 13 else "active"))
    badge_text = f"SLEEPING • {quiet}D" if quiet >= 14 else f"STREAK {streak}/13 WKS"
    pill_langs = [n for n, _ in all_langs if n not in ("Other", "Code")][:6]
    lang_count = len([n for n, _ in all_langs if n not in ("Other", "Code")])
    pur_op = "0.24" if t["name"] == "dark" else "0.12"
    tea_op = "0.22" if t["name"] == "dark" else "0.14"
    pill_op = "0.88" if t["name"] == "dark" else "0.94"
    sh_op = "0.55" if t["name"] == "dark" else "0.24"

    pills = []
    for i, lname in enumerate(pill_langs):
        row, col_i = divmod(i, 3)
        pw = 114
        px = 31 + col_i * 122
        py = 236 + row * 32
        col = lang_color(lname, gh_colors)
        pills.append(
            f'  <rect x="{px}" y="{py}" width="{pw}" height="25" rx="12.5" fill="{t["card"]}" fill-opacity="{pill_op}" stroke="{col}" stroke-opacity="0.55" stroke-width="1"/>'
        )
        pills.append(f'  <circle cx="{px + 13}" cy="{py + 12.5}" r="3.8" fill="{col}"/>')
        pills.append(f'  <text x="{px + 62}" y="{py + 16.5}" text-anchor="middle" class="pill">{esc(trunc(lname, 10))}</text>')

    blocks = []
    for i in range(13):
        active = i < streak
        fill = (t["teal"] if i < 7 else t["purple"]) if active else t["pet_slot_off"]
        stroke = (t["teal_sec"] if i < 7 else t["purple_sec"]) if active else t["pet_slot_stroke"]
        blocks.append(
            f'  <rect x="{31 + i * 28}" y="408" width="22" height="16" rx="4.5" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        )

    if stage == "sleeping":
        eyes = (
            '<path d="M188 150 Q195 156 202 150" stroke="#0f172a" stroke-width="3" stroke-linecap="round"/>'
            '<path d="M218 150 Q225 156 232 150" stroke="#0f172a" stroke-width="3" stroke-linecap="round"/>'
            '<text x="266" y="116" class="zzz">Zzz</text>'
        )
    else:
        eyes = (
            '<circle cx="195" cy="148" r="8.5" fill="#ffffff"/><circle cx="197" cy="148" r="4.5" fill="#0f172a"/><circle cx="199" cy="146" r="1.6" fill="#ffffff"/>'
            '<circle cx="225" cy="148" r="8.5" fill="#ffffff"/><circle cx="227" cy="148" r="4.5" fill="#0f172a"/><circle cx="229" cy="146" r="1.6" fill="#ffffff"/>'
        )

    total_str = f"{total:,}"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 462" width="420" height="462" fill="none">
  <style>
    .top {{ font: 700 10.2px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1.2px; }}
    .bt {{ font: 700 9.6px {FONT_HEAD}; fill: {t["teal_sec"]}; letter-spacing: 0.8px; }}
    .pill {{ font: 600 11px {FONT_BODY}; fill: {t["text_main"]}; }}
    .big {{ font: 800 34px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.8px; }}
    .sub {{ font: 500 13px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .dim {{ font: 500 11.8px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .sl {{ font: 700 10.2px {FONT_HEAD}; fill: {t["text_muted"]}; letter-spacing: 1.1px; }}
    .pet {{ animation: bob 3.2s ease-in-out infinite; }}
    .tw {{ animation: twinkle 3s ease-in-out infinite; }}
    .zzz {{ font: 700 13px {FONT_HEAD}; fill: {t["text_muted"]}; }}
    @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 0.3; }} 50% {{ opacity: 0.95; }} }}
  </style>
  <defs>
    <radialGradient id="pskm-{t["name"]}" cx="0.5" cy="0.42" r="0.62"><stop offset="0%" stop-color="{t["pet_sky_center"]}"/><stop offset="100%" stop-color="{t["pet_sky_edge"]}"/></radialGradient>
    <radialGradient id="ppurm-{t["name"]}" cx="0.82" cy="0.20" r="0.50"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{pur_op}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="pteam-{t["name"]}" cx="0.18" cy="0.25" r="0.45"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{tea_op}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="pbm-{t["name"]}" cx="200" cy="140" r="76" gradientUnits="userSpaceOnUse"><stop offset="0%" stop-color="#2dd4bf"/><stop offset="58%" stop-color="#14b8a6"/><stop offset="100%" stop-color="#0f766e"/></radialGradient>
    <linearGradient id="pgradm-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
  </defs>
  {card_rect(t, 2, 2, 416, 456, 22, True)}
  <rect x="16" y="16" width="388" height="292" rx="18" fill="url(#pskm-{t["name"]})" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <rect x="16" y="16" width="388" height="292" rx="18" fill="url(#pteam-{t["name"]})"/>
  <rect x="16" y="16" width="388" height="292" rx="18" fill="url(#ppurm-{t["name"]})"/>
  <circle cx="56" cy="92" r="2.2" fill="{t["teal"]}" class="tw"/>
  <circle cx="352" cy="84" r="2.4" fill="{t["purple_sec"]}" class="tw"/>
  <circle cx="88" cy="176" r="1.9" fill="{t["star"]}" class="tw"/>
  <circle cx="346" cy="186" r="2.1" fill="{t["blue"]}" class="tw"/>
  <text x="32" y="42" class="top">SAIVORTEX TELEMETRY</text>
  <rect x="248" y="26" width="142" height="24" rx="12" fill="{t["teal"]}" fill-opacity="0.14" stroke="{t["teal"]}" stroke-opacity="0.34" stroke-width="1"/>
  <text x="319" y="41.5" text-anchor="middle" class="bt">{esc(badge_text)}</text>
  <path d="M16 254 Q210 218 404 254 L404 290 Q404 308 386 308 L34 308 Q16 308 16 290 Z" fill="{t["pet_hill"]}" fill-opacity="0.88"/>
  <ellipse cx="210" cy="208" rx="56" ry="8" fill="{t["pet_shadow"]}" fill-opacity="{sh_op}"/>
  <g class="pet">
    <circle cx="210" cy="156" r="64" fill="url(#pgradm-{t["name"]})" fill-opacity="0.14" stroke="{t["teal"]}" stroke-opacity="0.22" stroke-width="1.2"/>
    <path d="M192 104 Q180 76 166 68" stroke="{t["teal"]}" stroke-width="3.6" stroke-linecap="round"/><circle cx="164" cy="66" r="6.5" fill="{t["teal_sec"]}"/>
    <path d="M228 104 Q240 76 254 68" stroke="{t["purple"]}" stroke-width="3.6" stroke-linecap="round"/><circle cx="256" cy="66" r="6.5" fill="{t["purple_sec"]}"/>
    <path d="M264 172 Q290 166 288 142" stroke="#0d9488" stroke-width="10" stroke-linecap="round"/>
    <ellipse cx="174" cy="118" rx="13" ry="18" transform="rotate(-14 174 118)" fill="#0d9488"/>
    <ellipse cx="246" cy="118" rx="13" ry="18" transform="rotate(14 246 118)" fill="#6d28d9"/>
    <ellipse cx="210" cy="158" rx="58" ry="50" fill="url(#pbm-{t["name"]})"/>
    <ellipse cx="210" cy="174" rx="38" ry="26" fill="#ccfbf1" fill-opacity="0.22"/>
    <ellipse cx="189" cy="208" rx="12" ry="6.5" fill="#0f766e"/><ellipse cx="231" cy="208" rx="12" ry="6.5" fill="#0f766e"/>
    <ellipse cx="178" cy="162" rx="7.5" ry="4" fill="#ec4899" fill-opacity="0.45"/><ellipse cx="242" cy="162" rx="7.5" ry="4" fill="#ec4899" fill-opacity="0.45"/>
    <path d="M202 161 Q210 168 218 161" stroke="#0f172a" stroke-width="2.6" stroke-linecap="round"/>
    {eyes}
  </g>
{chr(10).join(pills)}
  <text x="210" y="348" text-anchor="middle" class="big">{total_str} <tspan class="sub">contributions  •  {esc(stage)}</tspan></text>
  <text x="210" y="370" text-anchor="middle" class="dim">{active_w}/{total_w} active weeks  •  {lang_count} languages used</text>
  <text x="210" y="396" text-anchor="middle" class="sl">STREAK {streak}/13 WEEKS</text>
{chr(10).join(blocks)}
  <text x="210" y="446" text-anchor="middle" class="dim">Auto-synced via GitHub Actions  •  @{esc(trunc(user, 20))}</text>
</svg>"""
    write_svg("code-pet-mobile", theme_key, svg)


def render_repo_table_mobile(
    items: list, base_name: str, theme_key: str, gh_colors: dict, is_private: bool = False
) -> None:
    t = THEMES[theme_key]
    rows = items or [{"name": "None", "language": "—", "stargazers_count": 0, "pushed_at": ""}]
    header_h, row_h = 42, 62
    total_h = header_h + len(rows) * row_h + 8
    lines = []
    for idx, r in enumerate(rows):
        y = header_h + idx * row_h
        if idx % 2 == 1:
            lines.append(
                f'    <rect x="4" y="{y}" width="412" height="{row_h}" fill="{t["row_alt"]}" fill-opacity="{t["row_alt_op"]}"/>'
            )
        if idx < len(rows) - 1:
            lines.append(
                f'    <line x1="18" y1="{y + row_h}" x2="402" y2="{y + row_h}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="0.9"/>'
            )
        prefix = "🔒 " if is_private else ""
        name = trunc(prefix + (r.get("name") or "repo"), 34)
        lang = r.get("language") or ("Code" if is_private else "Markdown")
        lcol = lang_color(lang, gh_colors)
        stars = r.get("stargazers_count", 0)
        dt = format_date_plain(r.get("pushed_at", ""))
        pill_w = max(84, int(len(lang) * 6.8 + 30))
        lines.append(f'    <text x="18" y="{y + 24}" class="rn">{esc(name)}</text>')
        lines.append(f'    <text x="402" y="{y + 24}" text-anchor="end" class="rs">★ {stars}</text>')
        lines.append(
            f'    <rect x="18" y="{y + 33}" width="{pill_w}" height="21" rx="10.5" fill="{t["chip_bg"]}" fill-opacity="{t["chip_bg_op"]}" stroke="{lcol}" stroke-opacity="0.45" stroke-width="1"/>'
        )
        lines.append(f'    <circle cx="31" cy="{y + 43.5}" r="3.5" fill="{lcol}"/>')
        lines.append(f'    <text x="41" y="{y + 47}" class="rl">{esc(trunc(lang, 18))}</text>')
        lines.append(f'    <text x="402" y="{y + 47}" text-anchor="end" class="rt">{esc(dt)}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 {total_h}" width="420" height="{total_h}" fill="none">
  <style>
    .th {{ font: 700 10.6px {FONT_HEAD}; fill: {t["teal"]}; letter-spacing: 1px; }}
    .rn {{ font: 700 14px {FONT_HEAD}; fill: {t["text_main"]}; }}
    .rl {{ font: 600 10.8px {FONT_BODY}; fill: {t["text_main"]}; }}
    .rs {{ font: 600 12px {FONT_BODY}; fill: {t["star"]}; }}
    .rt {{ font: 500 11.4px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
  <defs>
    <linearGradient id="rtm-ln-{base_name}-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
    <clipPath id="rtm-cl-{base_name}-{t["name"]}"><rect x="2" y="2" width="416" height="{total_h - 4}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#rtm-cl-{base_name}-{t["name"]})">
    <rect x="2" y="2" width="416" height="{total_h - 4}" rx="18" fill="{t["card_solid"]}"/>
    <rect x="2" y="2" width="416" height="{header_h - 2}" fill="{t["bg_alt"]}"/>
    <line x1="2" y1="{header_h}" x2="418" y2="{header_h}" stroke="url(#rtm-ln-{base_name}-{t["name"]})" stroke-width="1.5" stroke-opacity="0.7"/>
    <text x="18" y="27" class="th">REPOSITORY</text>
    <text x="402" y="27" text-anchor="end" class="th">STARS  •  ACTIVE</text>
{chr(10).join(lines)}
  </g>
  <rect x="2" y="2" width="416" height="{total_h - 4}" rx="18" fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
</svg>"""
    write_svg(f"{base_name}-mobile", theme_key, svg)


def render_summary_bar_mobile(
    base: str, theme_key: str, title: str, subtitle: str, badge_text: str, icon_name: str, accent_key: str
) -> None:
    t = THEMES[theme_key]
    accent = t["purple"] if accent_key == "purple" else t["teal"]
    accent_txt = t["purple_sec"] if accent_key == "purple" else t["teal_sec"]
    gl_op = "0.14" if t["name"] == "dark" else "0.08"
    w, h = 404, 62
    badge_w = max(78, int(len(badge_text) * 7.6 + 24))
    badge_x = w - 38 - badge_w
    shadow = (
        f'<rect x="1" y="4" width="{w - 2}" height="{h - 4}" rx="16" fill="#0f172a" fill-opacity="{t["shadow_op"]}"/>\n  '
        if t["name"] == "light"
        else ""
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none">
  <style>
    .st {{ font: 700 14.5px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.2px; }}
    .ss {{ font: 400 11.4px {FONT_BODY}; fill: {t["text_dim"]}; }}
    .sb {{ font: 700 9.8px {FONT_HEAD}; fill: {accent_txt}; letter-spacing: 0.8px; }}
  </style>
  <defs>
    <clipPath id="smm-cl-{base}-{t["name"]}"><rect x="1" y="1" width="{w - 2}" height="{h - 4}" rx="16"/></clipPath>
    <radialGradient id="smm-gl-{base}-{t["name"]}" cx="0.08" cy="0.5" r="0.38"><stop offset="0%" stop-color="{accent}" stop-opacity="{gl_op}"/><stop offset="100%" stop-color="{accent}" stop-opacity="0"/></radialGradient>
  </defs>
  {shadow}<g clip-path="url(#smm-cl-{base}-{t["name"]})">
    <rect x="1" y="1" width="{w - 2}" height="{h - 4}" rx="16" fill="{t["card"]}" fill-opacity="{t["card_op"]}"/>
    <rect x="1" y="1" width="{w - 2}" height="{h - 4}" fill="url(#smm-gl-{base}-{t["name"]})"/>
    <rect x="7" y="15" width="3.5" height="30" rx="1.75" fill="{accent}"/>
    <rect x="19" y="13" width="34" height="34" rx="10" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.30" stroke-width="1"/>
    <g transform="translate(27, 21) scale(0.75)" fill="none" stroke="{accent_txt}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">{ICON_PATHS.get(icon_name, "")}</g>
    <text x="64" y="28" class="st">{esc(title)}</text>
    <text x="64" y="45" class="ss">{esc(trunc(subtitle, 32))}</text>
    <rect x="{badge_x}" y="19" width="{badge_w}" height="22" rx="11" fill="{accent}" fill-opacity="0.13" stroke="{accent}" stroke-opacity="0.30" stroke-width="1"/>
    <text x="{badge_x + badge_w / 2:.1f}" y="33.5" text-anchor="middle" class="sb">{esc(badge_text)}</text>
    <path d="M{w - 26} 27 L{w - 20} 33 L{w - 14} 27" fill="none" stroke="{t["text_muted"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <rect x="1" y="1" width="{w - 2}" height="{h - 4}" rx="16" fill="none" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
  <line x1="18" y1="1.6" x2="{w - 18}" y2="1.6" stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.8"/>
</svg>"""
    write_svg(f"{base}-mobile", theme_key, svg)


def render_cta_banner_mobile(theme_key: str, profile: dict) -> None:
    t = THEMES[theme_key]
    blog = re.sub(r"^https?://", "", (profile.get("blog") or "saivortex.web.app").strip()).rstrip("/")
    gl1 = "0.20" if t["name"] == "dark" else "0.12"
    gl2 = "0.20" if t["name"] == "dark" else "0.11"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 250" width="420" height="250" fill="none">
  <style>
    .ch {{ font: 800 22px {FONT_HEAD}; fill: {t["text_main"]}; letter-spacing: -0.4px; }}
    .cd {{ font: 400 12.6px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .bp {{ font: 700 12.8px {FONT_HEAD}; fill: #ffffff; }}
    .bs {{ font: 600 12.8px {FONT_HEAD}; fill: {t["text_main"]}; }}
  </style>
  <defs>
    <clipPath id="ctam-clip-{t["name"]}"><rect x="2" y="2" width="416" height="244" rx="22"/></clipPath>
    <linearGradient id="ctam-teal-{t["name"]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["teal_sec"]}"/></linearGradient>
    <radialGradient id="ctam-gl1-{t["name"]}" cx="0.18" cy="0.3" r="0.55"><stop offset="0%" stop-color="{t["teal"]}" stop-opacity="{gl1}"/><stop offset="100%" stop-color="{t["teal"]}" stop-opacity="0"/></radialGradient>
    <radialGradient id="ctam-gl2-{t["name"]}" cx="0.82" cy="0.8" r="0.55"><stop offset="0%" stop-color="{t["purple"]}" stop-opacity="{gl2}"/><stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#ctam-clip-{t["name"]})">
    <rect x="2" y="2" width="416" height="244" rx="22" fill="{t["card"]}" fill-opacity="{t["card_op"]}"/>
    <rect x="2" y="2" width="416" height="244" fill="url(#ctam-gl1-{t["name"]})"/>
    <rect x="2" y="2" width="416" height="244" fill="url(#ctam-gl2-{t["name"]})"/>
    <rect x="189" y="18" width="42" height="42" rx="13" fill="{t["teal"]}" fill-opacity="0.13" stroke="{t["teal"]}" stroke-opacity="0.30" stroke-width="1"/>
    <g transform="translate(200, 29)">{icon_svg("sparkles", t["teal"], 20)}</g>
    <text x="210" y="88" text-anchor="middle" class="ch">Open to Freelance,</text>
    <text x="210" y="113" text-anchor="middle" class="ch">Ideas &amp; Internships</text>
    <text x="210" y="137" text-anchor="middle" class="cd">Always excited to collaborate and build</text>
    <text x="210" y="155" text-anchor="middle" class="cd">something meaningful together.</text>
    <rect x="34" y="176" width="170" height="40" rx="20" fill="url(#ctam-teal-{t["name"]})"/>
    <text x="119" y="200.5" text-anchor="middle" class="bp">LinkedIn ↗</text>
    <rect x="216" y="176" width="170" height="40" rx="20" fill="{t["sec_btn_bg"]}" fill-opacity="{t["sec_btn_op"]}" stroke="{t["border"]}" stroke-opacity="{t["border_strong_op"]}" stroke-width="1.2"/>
    <text x="301" y="200.5" text-anchor="middle" class="bs">{esc(trunc(blog, 18))} ↗</text>
  </g>
  <rect x="2" y="2" width="416" height="244" rx="22" fill="none" stroke="{t["border_glow"]}" stroke-opacity="{t["border_glow_op"]}" stroke-width="1.2"/>
  <line x1="24" y1="2.6" x2="396" y2="2.6" stroke="#ffffff" stroke-opacity="{t["specular_op"]}" stroke-width="0.9"/>
</svg>"""
    write_svg("cta-banner-mobile", theme_key, svg)


def render_footer_mobile(theme_key: str, user: str, profile: dict, synced_at: str) -> None:
    t = THEMES[theme_key]
    display_name = profile.get("name") or "Saicharan Bhuthkuri"
    sai_end = "#14b8a6" if t["name"] == "dark" else "#0f766e"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 158" width="420" height="158" fill="none">
  <style>
    .fw {{ font: 800 14.5px {FONT_HEAD}; letter-spacing: 0.3px; fill: {t["text_main"]}; }}
    .fd {{ font: 400 11.8px {FONT_BODY}; fill: {t["text_muted"]}; }}
    .fc {{ font: 500 11px {FONT_BODY}; fill: {t["text_dim"]}; }}
  </style>
  <defs>
    <linearGradient id="ftm-sai-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal_sec"]}"/><stop offset="100%" stop-color="{sai_end}"/></linearGradient>
    <linearGradient id="ftm-bar-{t["name"]}" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t["teal"]}"/><stop offset="100%" stop-color="{t["purple"]}"/></linearGradient>
  </defs>
  <rect x="2" y="2" width="416" height="154" rx="22" fill="{t["bg_alt"]}" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1.2"/>
  <rect x="28" y="2" width="364" height="2.2" rx="1" fill="url(#ftm-bar-{t["name"]})" fill-opacity="0.75"/>
  {emblem_svg("ftm-em-" + t["name"], 184, 16, 0.22)}
  <text x="210" y="68" text-anchor="middle" class="fw">{esc(trunc(display_name, 26))}</text>
  <text x="210" y="86" text-anchor="middle" class="fd">Web Dev  •  Graphic Designer  •  Founder @ <tspan fill="url(#ftm-sai-{t["name"]})" font-weight="700">SaiVortex</tspan></text>
  <text x="210" y="104" text-anchor="middle" class="fc">Hyderabad, IN  •  saivortex.dev@gmail.com</text>
  <line x1="28" y1="117" x2="392" y2="117" stroke="{t["border"]}" stroke-opacity="{t["border_op"]}" stroke-width="1"/>
  <text x="210" y="133" text-anchor="middle" class="fc">Auto-synced  •  {esc(synced_at)}</text>
  <text x="210" y="148" text-anchor="middle" class="fc">Innovate  •  Build  •  Design  •  Elevate</text>
</svg>"""
    write_svg("footer-mobile", theme_key, svg)


def nav_pill_link(href: str, base: str, alt: str) -> str:
    return (
        f'  <a href="{esc(href)}"><picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset=".github/assets/{base}.svg" />'
        f'<source media="(prefers-color-scheme: light)" srcset=".github/assets/{base}-light.svg" />'
        f'<img src=".github/assets/{base}.svg" height="30" alt="{esc(alt)}" />'
        f'</picture></a>'
    )


def build_header_links_md(user: str, profile: dict) -> str:
    blog = (profile.get("blog") or "").strip()
    href = blog if blog.startswith(("http://", "https://")) else (f"https://{blog}" if blog else f"https://github.com/{user}")
    blog_label = re.sub(r"^https?://", "", href).rstrip("/")
    return (
        "<!-- HEADER_LINKS:START -->\n"
        '<p align="center">\n'
        + nav_pill_link("#about", "nav-about", "About") + "&nbsp;\n"
        + nav_pill_link("#projects", "nav-projects", "Projects") + "&nbsp;\n"
        + nav_pill_link("#archive", "nav-archive", "Archive") + "&nbsp;\n"
        + nav_pill_link("#stack", "nav-stack", "Tech Stack") + "&nbsp;\n"
        + nav_pill_link("#connect", "nav-connect", "Connect") + "&nbsp;\n"
        + nav_pill_link(f"https://github.com/{user}/{user}/blob/main/MOBILE.md", "nav-mobile", "Mobile View") + "&nbsp;\n"
        + nav_pill_link(href, "nav-site", blog_label) + "\n"
        "</p>\n"
        "<!-- HEADER_LINKS:END -->"
    )


def write_pages_data(
    user: str,
    profile: dict,
    all_owned: list,
    public_repos: list,
    private_repos: list,
    total_stars: int,
    all_langs: list,
    lang_repo_counts: Counter,
    gh_colors: dict,
    contrib: dict,
    linkedin_followers: str,
    synced_at: str,
) -> None:
    os.makedirs("docs", exist_ok=True)
    items = [(n, w) for n, w in all_langs if n not in ("Other", "Code")]
    total_weight = sum(w for _, w in items) or 1
    pct_map = {n: round((w / total_weight) * 100) for n, w in items}
    top_languages = [
        {"name": n, "color": lang_color(n, gh_colors), "pct": pct_map[n]}
        for n, _ in items[:6]
    ]
    languages = [
        {
            "name": n,
            "color": lang_color(n, gh_colors),
            "repos": lang_repo_counts.get(n, 0),
            "pct": pct_map[n],
        }
        for n, _ in items
    ]
    fmt_repo = lambda r, is_priv: {
        "name": r.get("name") or "repo",
        "language": r.get("language") or ("Code" if is_priv else "Markdown"),
        "color": lang_color(r.get("language") or ("Code" if is_priv else "Markdown"), gh_colors),
        "stars": r.get("stargazers_count", 0),
        "updated": format_date_plain(r.get("pushed_at", "")),
        "url": "" if is_priv else f"https://github.com/{user}/{r.get('name', '')}",
        "private": is_priv,
    }
    pub_list = [fmt_repo(r, False) for r in public_repos]
    priv_list = [fmt_repo(r, True) for r in private_repos]
    quiet = contrib["quiet_days"]
    active_w = contrib["active_weeks"]
    streak = min(13, contrib["streak_weeks"])
    stage = "sleeping" if quiet >= 14 else ("vivid" if active_w >= 52 else ("energized" if streak >= 13 else "active"))
    blog_url = (profile.get("blog") or "https://saivortex.web.app").strip()
    if not blog_url.startswith(("http://", "https://")):
        blog_url = "https://" + blog_url
    blog_host = re.sub(r"^https?://", "", blog_url).rstrip("/")
    data = {
        "username": user,
        "displayName": profile.get("name") or "Saicharan Bhuthkuri",
        "pronouns": "He/Him",
        "location": profile.get("location") or "Hyderabad, India",
        "education": "B.Tech AI & ML",
        "blog": blog_host,
        "blogUrl": blog_url,
        "linkedinUrl": "https://www.linkedin.com/in/saicharan-bhuthkuri/",
        "linkedinFollowers": linkedin_followers,
        "portfolioUrl": "https://saicharan-portfolio-v-2.vercel.app",
        "instagramUrl": "https://www.instagram.com/itz.charan_9",
        "email": "saivortex.dev@gmail.com",
        "githubFollowers": profile.get("followers", 0),
        "syncedAt": synced_at,
        "stats": {
            "totalRepos": len(all_owned),
            "publicRepos": len(public_repos),
            "privateRepos": len(private_repos),
            "totalStars": total_stars,
            "contributions": contrib["total"],
            "languagesCount": len(items),
            "activeWeeks": active_w,
            "totalWeeks": contrib["total_weeks"] or 52,
            "streakWeeks": streak,
            "quietDays": quiet,
            "stage": stage,
        },
        "topLanguages": top_languages,
        "languages": languages,
        "featuredPublic": pub_list[:4],
        "featuredPrivate": priv_list[:4],
        "publicRepos": pub_list,
        "privateRepos": priv_list,
    }
    raw = json.dumps(data, indent=2)
    with open(os.path.join("docs", "data.json"), "w", encoding="utf-8") as f:
        f.write(raw + "\n")
    with open(os.path.join("docs", "data.js"), "w", encoding="utf-8") as f:
        f.write("window.__PROFILE_DATA__ = " + json.dumps(data) + ";\n")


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

    pub_top = list(public_repos[:4])
    while len(pub_top) < 4:
        pub_top.append(
            {"name": user, "private": False, "description": "Explore more repositories on GitHub", "language": "Markdown", "stargazers_count": 0, "pushed_at": ""}
        )

    linkedin_followers = (os.environ.get("LINKEDIN_FOLLOWERS") or "4500+").strip()
    synced_at = datetime.now(timezone.utc).strftime("%b %d, %Y %H:%M UTC")
    for theme_key in ("dark", "light"):
        render_header(
            theme_key, user, profile, len(all_owned), len(public_repos), len(private_repos), contrib, active_langs_count, linkedin_followers
        )
        render_social_linkedin_pill(theme_key, linkedin_followers)
        render_stats_bar(theme_key, len(all_owned), len(public_repos), len(private_repos), total_stars, contrib)
        render_sections(theme_key)
        render_about_bento(theme_key, user, profile)
        for idx, r in enumerate(pub_top):
            render_public_card(r, idx, theme_key, gh_colors)
        render_private_projects(private_repos, theme_key, gh_colors)
        render_tech_stack(theme_key, top_langs, lang_repo_counts, gh_colors, len(all_owned))
        render_code_pet(theme_key, user, contrib, top_langs, gh_colors)
        render_repo_table(public_repos, "public-repos", theme_key, gh_colors, is_private=False)
        render_repo_table(private_repos, "private-repos", theme_key, gh_colors, is_private=True)
        render_summary_bar(
            "summary-public",
            theme_key,
            "Public Repositories",
            "Click to show or hide • Open-source repos synced live",
            f"{len(public_repos)} REPOS",
            "globe",
            "teal",
        )
        render_summary_bar(
            "summary-private",
            theme_key,
            "Private Repositories",
            "Click to show or hide • Private builds & active labs",
            f"{len(private_repos)} REPOS",
            "lock",
            "purple",
        )
        render_cta_banner(theme_key, profile)
        render_footer(theme_key, user, profile, synced_at)
        render_header_mobile(
            theme_key, user, profile, len(all_owned), len(public_repos), len(private_repos), contrib, active_langs_count, linkedin_followers
        )
        render_stats_bar_mobile(theme_key, len(all_owned), len(public_repos), len(private_repos), total_stars, contrib)
        render_sections_mobile(theme_key)
        render_about_bento_mobile(theme_key, user, profile)
        for idx, r in enumerate(pub_top):
            render_public_card_mobile(r, idx, theme_key, gh_colors)
        render_private_projects_mobile(private_repos, theme_key, gh_colors)
        render_tech_stack_mobile(theme_key, top_langs, lang_repo_counts, gh_colors, len(all_owned))
        render_code_pet_mobile(theme_key, user, contrib, top_langs, gh_colors)
        render_repo_table_mobile(public_repos, "public-repos", theme_key, gh_colors, is_private=False)
        render_repo_table_mobile(private_repos, "private-repos", theme_key, gh_colors, is_private=True)
        render_summary_bar_mobile(
            "summary-public",
            theme_key,
            "Public Repositories",
            "Tap to show or hide",
            f"{len(public_repos)} REPOS",
            "globe",
            "teal",
        )
        render_summary_bar_mobile(
            "summary-private",
            theme_key,
            "Private Repositories",
            "Tap to show or hide",
            f"{len(private_repos)} REPOS",
            "lock",
            "purple",
        )
        render_cta_banner_mobile(theme_key, profile)
        render_footer_mobile(theme_key, user, profile, synced_at)

    build_auto_svgs([
        "header",
        "section-01", "section-02", "section-03",
        "about-bento", "summary-bio", "full-bio",
        "label-public", "label-private",
        "pub-project-1", "pub-project-2", "pub-project-3", "pub-project-4",
        "private-projects",
        "summary-public", "public-repos",
        "summary-private", "private-repos",
        "stats-bar", "tech-stack", "code-pet",
        "cta-banner", "footer",
    ])

    header_links_md = build_header_links_md(user, profile)

    pub_cards = []
    for idx, r in enumerate(pub_top):
        name = r["name"]
        pic = picture_tag(f"pub-project-{idx + 1}", name, indent="        ")
        href = f"https://github.com/{user}" if name == user else f"https://github.com/{user}/{name}"
        pub_cards.append(f'    <td width="50%" align="center">\n      <a href="{href}">\n{pic}\n      </a>\n    </td>')

    pub_projects_md = (
        "<!-- PUBLIC_PROJECTS:START -->\n"
        '<table width="100%">\n'
        "  <tr>\n"
        f"{pub_cards[0]}\n"
        f"{pub_cards[1]}\n"
        "  </tr>\n"
        "  <tr>\n"
        f"{pub_cards[2]}\n"
        f"{pub_cards[3]}\n"
        "  </tr>\n"
        "</table>\n"
        "<!-- PUBLIC_PROJECTS:END -->"
    )

    priv_pic = picture_tag("private-projects", f"Private Projects ({len(private_repos)})", indent="  ")
    priv_projects_md = (
        "<!-- PRIVATE_PROJECTS:START -->\n"
        '<div align="center">\n'
        f"{priv_pic}\n"
        "</div>\n"
        "<!-- PRIVATE_PROJECTS:END -->"
    )

    pub_sum_pic = picture_tag("summary-public", f"Public Repositories ({len(public_repos)})", indent="    ").replace('width="100%"', 'width="96%" align="middle"')
    priv_sum_pic = picture_tag("summary-private", f"Private Repositories ({len(private_repos)})", indent="    ").replace('width="100%"', 'width="96%" align="middle"')
    pub_table_pic = picture_tag("public-repos", f"Public Repositories ({len(public_repos)})", indent="  ")
    priv_table_pic = picture_tag("private-repos", f"Private Repositories ({len(private_repos)})", indent="  ")
    repo_list_md = (
        "<!-- REPO_LIST:START -->\n"
        "<details>\n"
        "  <summary>\n"
        f"{pub_sum_pic}\n"
        "  </summary>\n"
        "  <br />\n"
        f"{pub_table_pic}\n"
        "</details>\n\n"
        "<br />\n\n"
        "<details>\n"
        "  <summary>\n"
        f"{priv_sum_pic}\n"
        "  </summary>\n"
        "  <br />\n"
        f"{priv_table_pic}\n"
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
        r"<!-- PUBLIC_PROJECTS:START -->.*?<!-- PUBLIC_PROJECTS:END -->",
        pub_projects_md,
        content,
        flags=re.S,
    )
    content = re.sub(
        r"<!-- PRIVATE_PROJECTS:START -->.*?<!-- PRIVATE_PROJECTS:END -->",
        priv_projects_md,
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
    write_mobile_readme(user, content)
    write_pages_data(
        user,
        profile,
        all_owned,
        public_repos,
        private_repos,
        total_stars,
        top_langs,
        lang_repo_counts,
        gh_colors,
        contrib,
        linkedin_followers,
        synced_at,
    )


if __name__ == "__main__":
    main()
