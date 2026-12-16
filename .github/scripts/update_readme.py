import html
import json
import os
import re
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone


# Only irregular SimpleIcons slugs/colors that don't match lowercase(lang)
SLUG_OVERRIDES = {
    "HTML": ("html5", "E34F26"),
    "CSS": ("css3", "1572B6"),
    "Shell": ("gnubash", "4EAA25"),
    "C#": ("csharp", "239120"),
    "C++": ("cplusplus", "00599C"),
    "Java": ("openjdk", "ED8B00"),
    "Vue": ("vuedotjs", "4FC08D"),
    "Jupyter Notebook": ("jupyter", "F37626"),
    "Python": ("python", "3776AB"),
    "TypeScript": ("typescript", "3178C6"),
    "JavaScript": ("javascript", "F7DF1E"),
    "PHP": ("php", "777BB4"),
    "Svelte": ("svelte", "FF3E00"),
    "Markdown": ("markdown", "38BDF8"),
    "Typst": ("typst", "239DAD"),
    "Go": ("go", "00ADD8"),
    "Rust": ("rust", "DEA584"),
    "Dart": ("dart", "0175C2"),
}


def get_lang_style(lang: str) -> tuple[str, str]:
    if lang in SLUG_OVERRIDES:
        return SLUG_OVERRIDES[lang]
    slug = re.sub(r"[^a-z0-9]", "", lang.lower()) or "code"
    return (slug, "38BDF8")


def format_date_plain(iso_str: str) -> str:
    if not iso_str:
        return "—"
    return datetime.strptime(iso_str[:10], "%Y-%m-%d").strftime("%b %d, %Y")


def trunc(text: str, max_len: int) -> str:
    text = (text or "").replace("\r", " ").replace("\n", " ").strip()
    return (text[: max_len - 1] + "…") if len(text) > max_len else text


def fetch_json(url: str, headers: dict):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read().decode())


def render_header_svg(user: str, profile: dict, top_langs: list) -> None:
    display_name = html.escape(trunc(profile.get("name") or user, 32))
    bio = trunc(profile.get("bio") or f"@{user}", 60)
    bio_esc = html.escape(bio.upper())
    top_names = " • ".join(name for name, _ in top_langs[:3]) or "Code"
    followers = profile.get("followers", 0)
    location = (profile.get("location") or "").strip()
    loc_part = f" • {location}" if location else ""
    tagline = html.escape(f">_ {len(top_langs)} stacks ({top_names}) • {followers} followers{loc_part}")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 210" width="900" height="210" fill="none">
  <style>
    .term {{ font: 600 11px "Fira Code", Consolas, monospace; fill: #64748B; letter-spacing: 0.5px; }}
    .status {{ font: 700 10.5px "Fira Code", Consolas, monospace; fill: #22C55E; letter-spacing: 0.8px; }}
    .name {{ font: 800 36px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; letter-spacing: 0.6px; }}
    .role {{ font: 600 13.5px "Fira Code", Consolas, monospace; fill: #38BDF8; letter-spacing: 1.5px; }}
    .sub {{ font: 500 12.5px "Fira Code", Consolas, monospace; fill: #94A3B8; }}
    .pulse {{ animation: glow 2.6s ease-in-out infinite; }}
    @keyframes glow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
  </style>
  <defs>
    <linearGradient id="hdr-bg" x1="0" y1="0" x2="900" y2="210" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0B1120" />
      <stop offset="50%" stop-color="#1E293B" />
      <stop offset="100%" stop-color="#0F172A" />
    </linearGradient>
    <linearGradient id="hdr-accent" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" />
      <stop offset="50%" stop-color="#A855F7" />
      <stop offset="100%" stop-color="#38BDF8" />
    </linearGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <circle cx="14" cy="14" r="1" fill="#334155" fill-opacity="0.45" />
    </pattern>
  </defs>

  <rect x="1" y="1" width="898" height="208" rx="14" fill="url(#hdr-bg)" stroke="#334155" stroke-width="1.5" />
  <rect x="2" y="2" width="896" height="206" rx="13" fill="url(#grid)" />
  <rect x="2" y="2" width="896" height="34" rx="13" fill="#0F172A" fill-opacity="0.9" />
  <line x1="2" y1="36" x2="898" y2="36" stroke="#334155" stroke-width="1" />

  <circle cx="22" cy="19" r="5" fill="#EF4444" />
  <circle cx="38" cy="19" r="5" fill="#F59E0B" />
  <circle cx="54" cy="19" r="5" fill="#22C55E" />
  <text x="74" y="23" class="term">{html.escape(user)}@github:~/profile</text>

  <rect x="744" y="8" width="138" height="22" rx="11" fill="#22C55E" fill-opacity="0.12" stroke="#22C55E" stroke-opacity="0.45" />
  <circle cx="759" cy="19" r="3.5" fill="#22C55E" class="pulse" />
  <text x="818" y="23" text-anchor="middle" class="status">LIVE SYNCED</text>

  <text x="450" y="92" text-anchor="middle" class="name">{display_name}</text>
  <text x="450" y="122" text-anchor="middle" class="role">{bio_esc}</text>
  <rect x="240" y="140" width="420" height="2" rx="1" fill="url(#hdr-accent)" fill-opacity="0.55" />
  <text x="450" y="172" text-anchor="middle" class="sub">{tagline}</text>
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/header.svg", "w", encoding="utf-8") as f:
        f.write(svg)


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
    req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers=gql_headers, method="POST")
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode())
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    active_weeks = sum(1 for w in weeks if any(d["contributionCount"] > 0 for d in w["contributionDays"]))
    streak_weeks = 0
    for w in reversed(weeks):
        if any(d["contributionCount"] > 0 for d in w["contributionDays"]):
            streak_weeks += 1
        else:
            break
    all_days = [d for w in weeks for d in w["contributionDays"]]
    last_active_date = next((d["date"] for d in reversed(all_days) if d["contributionCount"] > 0), "")
    quiet_days = 0
    if last_active_date:
        quiet_days = (datetime.now(timezone.utc).date() - datetime.strptime(last_active_date, "%Y-%m-%d").date()).days
    return {
        "total": cal["totalContributions"],
        "active_weeks": active_weeks,
        "total_weeks": len(weeks),
        "streak_weeks": min(streak_weeks, 13),
        "quiet_days": quiet_days,
    }


def fetch_all_repo_languages_graphql(user: str, headers: dict) -> tuple[Counter, Counter, dict]:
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
    gh_colors: dict[str, str] = {}
    gql_headers = {**headers, "Content-Type": "application/json"}
    cursor = None

    while True:
        payload = json.dumps({"query": query, "variables": {"login": user, "cursor": cursor}}).encode("utf-8")
        req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers=gql_headers, method="POST")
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
                    gh_colors[lname] = lcolor
        if not repo_conn["pageInfo"]["hasNextPage"]:
            break
        cursor = repo_conn["pageInfo"]["endCursor"]

    return byte_totals, repo_counts, gh_colors


def render_code_pet_svg(user: str, contrib: dict, all_langs: list, gh_colors: dict) -> None:
    total = contrib["total"]
    active_w = contrib["active_weeks"]
    total_w = contrib["total_weeks"] or 52
    streak = contrib["streak_weeks"]
    quiet = contrib["quiet_days"]

    if quiet >= 14:
        stage = "sleeping"
        aura_col = "#64748B"
        badge_bg, badge_txt = "#334155", "#94A3B8"
        status_label = f"SLEEPING • {quiet}D QUIET"
    elif active_w >= 52:
        stage = "vivid"
        aura_col = "#FACC15"
        badge_bg, badge_txt = "#422006", "#FACC15"
        status_label = f"VIVID • {streak}/13 STREAK"
    elif streak >= 13:
        stage = "energized"
        aura_col = "#38BDF8"
        badge_bg, badge_txt = "#082F49", "#38BDF8"
        status_label = f"ENERGIZED • {streak}/13"
    else:
        stage = "adult"
        aura_col = "#6366F1"
        badge_bg, badge_txt = "#14532D", "#4ADE80"
        status_label = f"STREAK {streak}/13"

    # Render ALL detected languages across public + private repos in wrapped rows (up to 7 per row)
    pill_langs = [l for l, _ in all_langs if l not in ("Other", "Code")]
    per_row = 7
    rows_of_pills = [pill_langs[i : i + per_row] for i in range(0, len(pill_langs), per_row)] or [[]]
    extra_rows = max(0, len(rows_of_pills) - 1)
    sky_h = 332 + extra_rows * 32
    total_h = 440 + extra_rows * 32

    pills = []
    for r_idx, row_langs in enumerate(rows_of_pills):
        py = 304 + r_idx * 32
        pw = 108
        gap = 8
        row_w = len(row_langs) * pw + max(0, len(row_langs) - 1) * gap
        px = (900 - row_w) // 2
        for lang_name in row_langs:
            _, fallback_col = get_lang_style(lang_name)
            lcol = gh_colors.get(lang_name, fallback_col)
            pills.append(
                f'  <rect x="{px}" y="{py}" width="{pw}" height="24" rx="12" fill="#0F172A" fill-opacity="0.9" stroke="#{lcol}" stroke-opacity="0.75" stroke-width="1.2" />'
            )
            pills.append(f'  <circle cx="{px + 14}" cy="{py + 12}" r="4" fill="#{lcol}" />')
            pills.append(
                f'  <text x="{px + 60}" y="{py + 16}" text-anchor="middle" class="pill">{html.escape(trunc(lang_name, 11))}</text>'
            )
            px += pw + gap

    bottom_y = sky_h + 26
    blocks = []
    bx = 584
    for i in range(13):
        fill = "#6366F1" if i < streak else "#1E293B"
        stroke = "#818CF8" if i < streak else "#334155"
        blocks.append(f'  <rect x="{bx}" y="{bottom_y + 16}" width="18" height="14" rx="3.5" fill="{fill}" stroke="{stroke}" stroke-width="1" />')
        bx += 22

    eyes = (
        '    <path d="M428 206 Q435 212 442 206" stroke="#0F172A" stroke-width="3" stroke-linecap="round" />\n'
        '    <path d="M458 206 Q465 212 472 206" stroke="#0F172A" stroke-width="3" stroke-linecap="round" />\n'
        '    <text x="504" y="166" class="zzz">Zzz</text>'
        if stage == "sleeping"
        else '    <circle cx="435" cy="204" r="9" fill="#FFFFFF" /><circle cx="437" cy="204" r="5" fill="#0F172A" /><circle cx="439" cy="202" r="1.8" fill="#FFFFFF" />\n'
        '    <circle cx="465" cy="204" r="9" fill="#FFFFFF" /><circle cx="467" cy="204" r="5" fill="#0F172A" /><circle cx="469" cy="202" r="1.8" fill="#FFFFFF" />'
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">
  <style>
    .top-lbl {{ font: 600 12px "Fira Code", Consolas, monospace; fill: #38BDF8; letter-spacing: 1.4px; }}
    .badge-txt {{ font: 700 11px "Fira Code", Consolas, monospace; fill: {badge_txt}; letter-spacing: 0.8px; }}
    .pill {{ font: 600 11px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #E2E8F0; }}
    .big-num {{ font: 800 30px Georgia, "Times New Roman", serif; font-style: italic; fill: #F8FAFC; }}
    .sub-txt {{ font: 500 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }}
    .dim-txt {{ font: 500 12px "Fira Code", Consolas, monospace; fill: #64748B; }}
    .stk-lbl {{ font: 600 11px "Fira Code", Consolas, monospace; fill: #94A3B8; letter-spacing: 1.1px; }}
    .zzz {{ font: 700 14px "Fira Code", Consolas, monospace; fill: #94A3B8; animation: float 2.4s ease-in-out infinite; }}
    .pet {{ animation: bob 3s ease-in-out infinite; }}
    .star {{ animation: twinkle 3.2s ease-in-out infinite; }}
    @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-6px); }} }}
    @keyframes float {{ 0%, 100% {{ opacity: 0.35; transform: translateY(0px); }} 50% {{ opacity: 1; transform: translateY(-6px); }} }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: 0.3; }} 50% {{ opacity: 1; }} }}
  </style>
  <defs>
    <linearGradient id="pet-outer" x1="0" y1="0" x2="900" y2="{total_h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#090D16" />
      <stop offset="100%" stop-color="#0F172A" />
    </linearGradient>
    <radialGradient id="pet-sky" cx="450" cy="180" r="420" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#132A3E" />
      <stop offset="100%" stop-color="#070B12" />
    </radialGradient>
    <radialGradient id="pet-body" cx="440" cy="194" r="85" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#818CF8" />
      <stop offset="60%" stop-color="#4F46E5" />
      <stop offset="100%" stop-color="#312E81" />
    </radialGradient>
  </defs>

  <rect x="1" y="1" width="898" height="{total_h - 2}" rx="18" fill="url(#pet-outer)" stroke="#1E293B" stroke-width="1.5" />
  <rect x="18" y="18" width="864" height="{sky_h}" rx="14" fill="url(#pet-sky)" stroke="#1E293B" stroke-width="1" />

  <!-- Ambient stars -->
  <circle cx="140" cy="90" r="2" fill="#38BDF8" class="star" />
  <circle cx="240" cy="145" r="2.5" fill="#FACC15" class="star" />
  <circle cx="710" cy="95" r="2.2" fill="#4ADE80" class="star" />
  <circle cx="770" cy="175" r="1.8" fill="#F472B6" class="star" />
  <circle cx="185" cy="240" r="1.8" fill="#A855F7" class="star" />
  <circle cx="660" cy="260" r="2.2" fill="#FACC15" class="star" />

  <!-- Top bar -->
  <text x="40" y="50" class="top-lbl">CODE PET  •  @{html.escape(user.upper())}</text>
  <rect x="706" y="32" width="154" height="24" rx="12" fill="{badge_bg}" stroke="{badge_txt}" stroke-opacity="0.45" />
  <text x="783" y="48" text-anchor="middle" class="badge-txt">{html.escape(status_label)}</text>

  <!-- Ground horizon -->
  <path d="M18 {sky_h - 32} Q450 {sky_h - 76} 882 {sky_h - 32} L882 {sky_h + 4} Q882 {sky_h + 18} 868 {sky_h + 18} L32 {sky_h + 18} Q18 {sky_h + 18} 18 {sky_h + 4} Z" fill="#0B1220" fill-opacity="0.85" />
  <ellipse cx="450" cy="276" rx="68" ry="12" fill="#020617" fill-opacity="0.7" />

  <!-- Animated Pet -->
  <g class="pet">
    <circle cx="450" cy="212" r="70" fill="{aura_col}" fill-opacity="0.16" stroke="{aura_col}" stroke-opacity="0.22" stroke-width="1.5" />
    <path d="M432 156 Q420 126 406 116" stroke="#4F46E5" stroke-width="4" stroke-linecap="round" />
    <circle cx="404" cy="114" r="7" fill="#F97316" />
    <path d="M468 156 Q480 126 494 116" stroke="#4F46E5" stroke-width="4" stroke-linecap="round" />
    <circle cx="496" cy="114" r="7" fill="#EA580C" />
    <path d="M506 226 Q536 220 534 196" stroke="#6366F1" stroke-width="11" stroke-linecap="round" />
    <ellipse cx="412" cy="170" rx="14" ry="20" transform="rotate(-15 412 170)" fill="#6366F1" />
    <ellipse cx="488" cy="170" rx="14" ry="20" transform="rotate(15 488 170)" fill="#6366F1" />
    <ellipse cx="450" cy="214" rx="60" ry="54" fill="url(#pet-body)" />
    <ellipse cx="450" cy="230" rx="40" ry="30" fill="#A5B4FC" fill-opacity="0.28" />
    <ellipse cx="428" cy="268" rx="13" ry="7" fill="#312E81" />
    <ellipse cx="472" cy="268" rx="13" ry="7" fill="#312E81" />
    <ellipse cx="416" cy="219" rx="8" ry="4.5" fill="#F472B6" fill-opacity="0.6" />
    <ellipse cx="484" cy="219" rx="8" ry="4.5" fill="#F472B6" fill-opacity="0.6" />
    <path d="M442 218 Q450 226 458 218" stroke="#0F172A" stroke-width="3" stroke-linecap="round" />
{eyes}
  </g>

  <!-- ALL Languages Used Across Public & Private Repos -->
{chr(10).join(pills)}

  <!-- Bottom Telemetry -->
  <text x="34" y="{bottom_y + 20}" class="big-num">{total:,}</text>
  <text x="128" y="{bottom_y + 19}" class="sub-txt">contributions this year • {stage}</text>
  <text x="34" y="{bottom_y + 44}" class="dim-txt">{active_w}/{total_w} active weeks • {len(pill_langs)} languages used</text>

  <text x="584" y="{bottom_y + 6}" class="stk-lbl">STREAK {streak}/13 WEEKS</text>
{chr(10).join(blocks)}
  <text x="866" y="{bottom_y + 46}" text-anchor="end" class="dim-txt">github-actions • live</text>
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/code-pet.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def render_section_headers(total_repos: int, top_count: int, stack_count: int) -> None:
    sections = [
        ("section-01.svg", "01", "// ABOUT ME", "BIO", "#38BDF8"),
        ("section-02.svg", "02", "// LATEST ACTIVE PROJECTS", f"{top_count} LIVE", "#22C55E"),
        ("section-03.svg", "03", "// COMPLETE REPOSITORY INDEX", f"{total_repos} REPOS", "#A855F7"),
        ("section-04.svg", "04", "// TECH STACK & TELEMETRY", f"{stack_count} STACKS", "#FACC15"),
    ]
    os.makedirs(".github/assets", exist_ok=True)
    for idx, (fname, num, title, tag, accent) in enumerate(sections, start=1):
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 54" width="900" height="54" fill="none">
  <style>
    .title {{ font: 700 16px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; letter-spacing: 1.2px; }}
    .num {{ font: 700 13px "Fira Code", Consolas, monospace; fill: {accent}; }}
    .tag {{ font: 600 11px "Fira Code", Consolas, monospace; fill: #94A3B8; letter-spacing: 0.8px; }}
    .pulse {{ animation: glow 2.8s ease-in-out infinite; }}
    @keyframes glow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
  </style>
  <defs>
    <linearGradient id="sbg{idx}" x1="0" y1="0" x2="900" y2="54" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="65%" stop-color="#1E293B" />
      <stop offset="100%" stop-color="#0F172A" />
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="898" height="52" rx="10" fill="url(#sbg{idx})" stroke="#334155" stroke-width="1.5" />
  <rect x="1" y="8" width="4" height="38" rx="2" fill="{accent}" class="pulse" />
  <rect x="20" y="14" width="34" height="26" rx="6" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.45" />
  <text x="37" y="32" text-anchor="middle" class="num">{num}</text>
  <text x="68" y="33" class="title">{html.escape(title)}</text>
  <circle cx="806" cy="27" r="4" fill="{accent}" class="pulse" />
  <text x="818" y="31" class="tag">{html.escape(tag)}</text>
</svg>
"""
        with open(f".github/assets/{fname}", "w", encoding="utf-8") as f:
            f.write(svg)


def render_streak_cards_svg(all_owned: list, profile: dict) -> None:
    latest = all_owned[0] if all_owned else {"name": "—", "pushed_at": ""}
    most_starred = max(all_owned, key=lambda r: r.get("stargazers_count", 0)) if all_owned else {"name": "—", "stargazers_count": 0}
    followers = profile.get("followers", 0)
    following = profile.get("following", 0)

    c1_title = html.escape(trunc(f"⚡ {latest['name']}", 24))
    c1_sub = html.escape(f"Latest push • {format_date_plain(latest.get('pushed_at', ''))}")
    c2_title = html.escape(trunc(f"★ {most_starred['name']}", 24))
    c2_sub = html.escape(f"Most starred • {most_starred.get('stargazers_count', 0)} stars")
    c3_title = html.escape(f"👥 {followers} Followers")
    c3_sub = html.escape(f"Following {following} • {len(all_owned)} repos")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 76" width="900" height="76" fill="none">
  <style>
    .title {{ font: 700 14px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }}
    .sub {{ font: 500 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }}
  </style>
  <defs>
    <linearGradient id="card-bg" x1="0" y1="0" x2="290" y2="74" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="100%" stop-color="#1E293B" />
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="288" height="74" rx="10" fill="url(#card-bg)" stroke="#334155" stroke-width="1.5" />
  <rect x="1" y="12" width="3.5" height="52" rx="1.75" fill="#38BDF8" />
  <text x="145" y="32" text-anchor="middle" class="title">{c1_title}</text>
  <text x="145" y="54" text-anchor="middle" class="sub">{c1_sub}</text>

  <rect x="306" y="1" width="288" height="74" rx="10" fill="url(#card-bg)" stroke="#334155" stroke-width="1.5" />
  <rect x="306" y="12" width="3.5" height="52" rx="1.75" fill="#FACC15" />
  <text x="450" y="32" text-anchor="middle" class="title">{c2_title}</text>
  <text x="450" y="54" text-anchor="middle" class="sub">{c2_sub}</text>

  <rect x="611" y="1" width="288" height="74" rx="10" fill="url(#card-bg)" stroke="#334155" stroke-width="1.5" />
  <rect x="611" y="12" width="3.5" height="52" rx="1.75" fill="#A855F7" />
  <text x="755" y="32" text-anchor="middle" class="title">{c3_title}</text>
  <text x="755" y="54" text-anchor="middle" class="sub">{c3_sub}</text>
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/streak-cards.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def render_footer_svg(synced_at: str) -> None:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 72" width="900" height="72" fill="none">
  <style>
    .ft {{ font: 500 12px "Fira Code", Consolas, monospace; fill: #94A3B8; letter-spacing: 0.6px; }}
    .dot {{ fill: #38BDF8; animation: pulse 2.6s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
  </style>
  <defs>
    <linearGradient id="ftr-bg" x1="0" y1="0" x2="900" y2="72" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="50%" stop-color="#1E293B" />
      <stop offset="100%" stop-color="#0F172A" />
    </linearGradient>
    <linearGradient id="ftr-wave" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.22" />
      <stop offset="50%" stop-color="#A855F7" stop-opacity="0.2" />
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.22" />
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="898" height="70" rx="12" fill="url(#ftr-bg)" stroke="#334155" stroke-width="1.5" />
  <path d="M1 46 Q 225 66 450 46 T 899 46 L 899 59 Q 899 71 887 71 L 13 71 Q 1 71 1 59 Z" fill="url(#ftr-wave)" />
  <circle cx="155" cy="34" r="3.5" class="dot" />
  <text x="458" y="38" text-anchor="middle" class="ft">Auto-synced via GitHub Actions  •  Last updated: {html.escape(synced_at)}</text>
</svg>
"""
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/footer.svg", "w", encoding="utf-8") as f:
        f.write(svg)


def render_project_card_svg(r: dict, idx: int) -> None:
    is_priv = bool(r.get("private"))
    name = html.escape(trunc(r["name"], 26))
    fallback_desc = "Private repository" if is_priv else "No description provided"
    desc = html.escape(trunc(r.get("description") or fallback_desc, 52))
    lang = r.get("language") or ("Code" if is_priv else "Markdown")
    _, color = get_lang_style(lang)
    lang_esc = html.escape(trunc(lang, 14))
    stars = r.get("stargazers_count", 0)
    dt = html.escape(format_date_plain(r.get("pushed_at", "")))
    vis_text = "PRIVATE" if is_priv else "PUBLIC"
    vis_color = "#A855F7" if is_priv else "#38BDF8"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 144" width="440" height="144" fill="none">
  <style>
    .name {{ font: 700 17px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }}
    .desc {{ font: 400 12.5px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }}
    .vis {{ font: 700 10px "Fira Code", Consolas, monospace; fill: {vis_color}; letter-spacing: 0.8px; }}
    .meta {{ font: 600 11.5px "Fira Code", Consolas, monospace; fill: #E2E8F0; }}
    .star {{ font: 600 12px "Fira Code", Consolas, monospace; fill: #FACC15; }}
    .date {{ font: 500 11.5px "Fira Code", Consolas, monospace; fill: #94A3B8; }}
  </style>
  <defs>
    <linearGradient id="pbg{idx}" x1="0" y1="0" x2="440" y2="144" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0F172A" />
      <stop offset="100%" stop-color="#1E293B" />
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="438" height="142" rx="12" fill="url(#pbg{idx})" stroke="#334155" stroke-width="1.5" />
  <rect x="1" y="16" width="4" height="112" rx="2" fill="{vis_color}" />
  <text x="22" y="38" class="name">{name}</text>
  <rect x="348" y="21" width="74" height="22" rx="6" fill="{vis_color}" fill-opacity="0.14" stroke="{vis_color}" stroke-opacity="0.45" />
  <text x="385" y="36" text-anchor="middle" class="vis">{vis_text}</text>
  <text x="22" y="68" class="desc">{desc}</text>
  <line x1="22" y1="94" x2="418" y2="94" stroke="#334155" stroke-width="1" />
  <circle cx="28" cy="118" r="4.5" fill="#{color}" />
  <text x="40" y="122" class="meta">{lang_esc}</text>
  <text x="200" y="122" class="star">★ {stars}</text>
  <text x="418" y="122" text-anchor="end" class="date">{dt}</text>
</svg>
"""
    out_path = f".github/assets/project-{idx + 1}.svg"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)


def render_repo_table_svg(items: list, out_path: str, is_private: bool = False) -> None:
    row_h = 36
    header_h = 42
    rows = items or [
        {
            "name": "None",
            "description": "No repositories found",
            "language": "—",
            "stargazers_count": 0,
            "pushed_at": "",
        }
    ]
    total_h = header_h + len(rows) * row_h + 6

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" fill="none">',
        "  <style>",
        '    .th { font: 700 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #38BDF8; letter-spacing: 0.6px; }',
        '    .repo { font: 700 13px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }',
        '    .desc { font: 400 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #94A3B8; }',
        '    .lang { font: 600 11px "Fira Code", Consolas, monospace; fill: #E2E8F0; }',
        '    .star { font: 600 12px "Fira Code", Consolas, monospace; fill: #FACC15; }',
        '    .date { font: 500 11.5px "Fira Code", Consolas, monospace; fill: #94A3B8; }',
        "  </style>",
        f'  <rect x="1" y="1" width="898" height="{total_h - 2}" rx="12" fill="#0F172A" stroke="#334155" stroke-width="1.5" />',
        f'  <rect x="2" y="2" width="896" height="{header_h - 2}" rx="10" fill="#1E293B" />',
        '  <line x1="2" y1="42" x2="898" y2="42" stroke="#334155" stroke-width="1" />',
        '  <text x="20" y="26" class="th">REPOSITORY</text>',
        '  <text x="255" y="26" class="th">DESCRIPTION</text>',
        '  <text x="645" y="26" text-anchor="middle" class="th">LANGUAGE</text>',
        '  <text x="750" y="26" text-anchor="middle" class="th">STARS</text>',
        '  <text x="840" y="26" text-anchor="middle" class="th">LAST ACTIVE</text>',
    ]

    for idx, r in enumerate(rows):
        y = header_h + idx * row_h
        if idx % 2 == 1:
            lines.append(
                f'  <rect x="4" y="{y}" width="892" height="{row_h}" fill="#1E293B" fill-opacity="0.45" />'
            )
        if idx < len(rows) - 1:
            lines.append(
                f'  <line x1="12" y1="{y + row_h}" x2="888" y2="{y + row_h}" stroke="#1E293B" stroke-width="1" />'
            )

        prefix = "🔒 " if is_private else ""
        name = html.escape(trunc(prefix + r["name"], 28))
        fallback_desc = "Private project" if is_private else "—"
        desc = html.escape(trunc(r.get("description") or fallback_desc, 48))
        lang = r.get("language") or ("Code" if is_private else "Markdown")
        _, color = get_lang_style(lang)
        lang_esc = html.escape(trunc(lang, 12))
        stars = r.get("stargazers_count", 0)
        dt = html.escape(format_date_plain(r.get("pushed_at", "")))

        ty = y + 23
        lines.append(f'  <text x="20" y="{ty}" class="repo">{name}</text>')
        lines.append(f'  <text x="255" y="{ty}" class="desc">{desc}</text>')
        lines.append(
            f'  <rect x="595" y="{y + 8}" width="100" height="20" rx="5" fill="#1E293B" stroke="#{color}" stroke-opacity="0.6" stroke-width="1" />'
        )
        lines.append(f'  <circle cx="607" cy="{y + 18}" r="3.5" fill="#{color}" />')
        lines.append(
            f'  <text x="650" y="{y + 22}" text-anchor="middle" class="lang">{lang_esc}</text>'
        )
        lines.append(
            f'  <text x="750" y="{ty}" text-anchor="middle" class="star">★ {stars}</text>'
        )
        lines.append(
            f'  <text x="840" y="{ty}" text-anchor="middle" class="date">{dt}</text>'
        )

    lines.append("</svg>")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def render_dashboard_svg(
    all_owned: list,
    public_repos: list,
    private_repos: list,
    total_stars: int,
    top_langs: list,
    lang_repo_counts: Counter,
    gh_colors: dict,
) -> None:
    top_lang_name, _ = top_langs[0] if top_langs else ("Code", 0)
    top_lang_n = lang_repo_counts.get(top_lang_name, 0)
    total_all = len(all_owned) or 1
    total_lang_weight = sum(cnt for _, cnt in top_langs) or 1

    bar_w = 852
    bx = 24
    lx = 24
    bar_segs = []
    legend_items = []
    for lang_name, cnt in top_langs[:5]:
        _, fallback_col = get_lang_style(lang_name)
        lcol = gh_colors.get(lang_name, fallback_col)
        seg_w = max(8, round((cnt / total_lang_weight) * bar_w))
        if bx + seg_w > 24 + bar_w:
            seg_w = (24 + bar_w) - bx
        bar_segs.append(
            f'  <rect x="{bx}" y="102" width="{seg_w}" height="8" rx="3" fill="#{lcol}" />'
        )
        bx += seg_w + 2
        pct = round((cnt / total_lang_weight) * 100)
        legend_items.append(f'  <circle cx="{lx}" cy="126" r="4" fill="#{lcol}" />')
        legend_items.append(
            f'  <text x="{lx + 10}" y="130" class="leg">{html.escape(trunc(lang_name, 12))} {pct}%</text>'
        )
        lx += 165

    dash_svg = "\n".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 148" width="900" height="148" fill="none">',
            "  <style>",
            '    .k-lbl { font: 600 11px "Fira Code", Consolas, monospace; fill: #94A3B8; letter-spacing: 0.7px; }',
            '    .k-val { font: 800 24px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #F8FAFC; }',
            '    .k-sub { font: 500 11px "Fira Code", Consolas, monospace; fill: #64748B; }',
            '    .leg { font: 600 11px "Fira Code", Consolas, monospace; fill: #CBD5E1; }',
            "  </style>",
            '  <rect x="1" y="1" width="898" height="146" rx="12" fill="#0F172A" stroke="#334155" stroke-width="1.5" />',
            '  <rect x="16" y="14" width="206" height="72" rx="9" fill="#1E293B" stroke="#334155" stroke-width="1" />',
            '  <text x="32" y="34" class="k-lbl">TOTAL REPOS</text>',
            f'  <text x="32" y="64" class="k-val">{len(all_owned)}</text>',
            f'  <text x="32" y="79" class="k-sub">{len(public_repos)} pub • {len(private_repos)} priv</text>',
            '  <rect x="236" y="14" width="206" height="72" rx="9" fill="#1E293B" stroke="#334155" stroke-width="1" />',
            '  <text x="252" y="34" class="k-lbl">VISIBILITY SPLIT</text>',
            f'  <text x="252" y="64" class="k-val">{round((len(public_repos) / total_all) * 100)}% / {round((len(private_repos) / total_all) * 100)}%</text>',
            '  <text x="252" y="79" class="k-sub">public vs private</text>',
            '  <rect x="456" y="14" width="206" height="72" rx="9" fill="#1E293B" stroke="#334155" stroke-width="1" />',
            '  <text x="472" y="34" class="k-lbl">TOTAL STARS</text>',
            f'  <text x="472" y="64" class="k-val" style="fill:#FACC15">★ {total_stars}</text>',
            '  <text x="472" y="79" class="k-sub">across all repos</text>',
            '  <rect x="676" y="14" width="208" height="72" rx="9" fill="#1E293B" stroke="#334155" stroke-width="1" />',
            '  <text x="692" y="34" class="k-lbl">TOP LANGUAGE</text>',
            f'  <text x="692" y="64" class="k-val" style="fill:#38BDF8">{html.escape(trunc(top_lang_name, 11))}</text>',
            f'  <text x="692" y="79" class="k-sub">{top_lang_n} repositories</text>',
            '  <rect x="24" y="102" width="852" height="8" rx="4" fill="#1E293B" />',
            *bar_segs,
            *legend_items,
            "</svg>",
        ]
    )
    os.makedirs(".github/assets", exist_ok=True)
    with open(".github/assets/dashboard-stats.svg", "w", encoding="utf-8") as f:
        f.write(dash_svg + "\n")


def build_tech_stack_md(lang_counts: Counter) -> str:
    badges = []
    for lang_name, cnt in lang_counts.most_common():
        if lang_name in ("Other", "Markdown"):
            continue
        logo, color = get_lang_style(lang_name)
        encoded = urllib.parse.quote(f"{lang_name} ({cnt})", safe="")
        badges.append(
            f'  <img src="https://img.shields.io/badge/{encoded}-0F172A?style=for-the-badge&logo={logo}&logoColor={color}" alt="{html.escape(lang_name)}" />'
        )
    if not badges:
        badges.append(
            '  <img src="https://img.shields.io/badge/Code-0F172A?style=for-the-badge&logo=github&logoColor=38BDF8" alt="Code" />'
        )
    return '<!-- TECH_STACK:START -->\n<p align="center">\n' + "\n".join(badges) + "\n</p>\n<!-- TECH_STACK:END -->"


def build_header_links_md(user: str, profile: dict) -> str:
    links = []
    blog = (profile.get("blog") or "").strip()
    if blog:
        href = blog if blog.startswith(("http://", "https://")) else f"https://{blog}"
        label = urllib.parse.quote(re.sub(r"^https?://", "", href).rstrip("/"), safe="")
        links.append(
            f'  <a href="{html.escape(href)}">\n'
            f'    <img src="https://img.shields.io/badge/Portfolio-{label}-0F172A?style=for-the-badge&logo=googlechrome&logoColor=38BDF8" alt="Portfolio" />\n'
            f"  </a>"
        )
    links.append(
        f'  <a href="https://github.com/{user}?tab=repositories">\n'
        f'    <img src="https://img.shields.io/badge/Repositories-Explore%20Code-1E293B?style=for-the-badge&logo=github&logoColor=white" alt="Repositories" />\n'
        f"  </a>"
    )
    followers = profile.get("followers", 0)
    links.append(
        f'  <a href="https://github.com/{user}?tab=followers">\n'
        f'    <img src="https://img.shields.io/badge/Followers-{followers}-0F172A?style=for-the-badge&logo=github&logoColor=22C55E" alt="Followers" />\n'
        f"  </a>"
    )
    return "<!-- HEADER_LINKS:START -->\n<p align=\"center\">\n" + "\n".join(links) + "\n</p>\n<!-- HEADER_LINKS:END -->"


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
    total_stars = sum(r["stargazers_count"] for r in repos)

    try:
        byte_totals, lang_repo_counts, gh_colors = fetch_all_repo_languages_graphql(user, headers)
        all_langs_by_bytes = byte_totals.most_common()
    except Exception:
        lang_repo_counts = Counter((r.get("language") or "Other") for r in all_owned)
        all_langs_by_bytes = lang_repo_counts.most_common()
        gh_colors = {}

    top_langs = all_langs_by_bytes or lang_repo_counts.most_common()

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

    synced_at = datetime.now(timezone.utc).strftime("%b %d, %Y %H:%M UTC")
    render_header_svg(user, profile, top_langs)
    render_footer_svg(synced_at)
    active_stacks = len([k for k, _ in top_langs if k not in ("Other", "Markdown")])
    render_section_headers(len(all_owned), min(4, len(all_owned)), active_stacks)
    render_streak_cards_svg(all_owned, profile)
    render_code_pet_svg(user, contrib, top_langs, gh_colors)

    header_links_md = build_header_links_md(user, profile)

    badges_md = f"""<!-- STATS:START -->
<p align="center">
  <img src="https://img.shields.io/badge/Public%20Repos-{len(public_repos)}-0F172A?style=for-the-badge&logo=github&logoColor=38BDF8" />
  <img src="https://img.shields.io/badge/Private%20Repos-{len(private_repos)}-0F172A?style=for-the-badge&logo=git&logoColor=A855F7" />
  <img src="https://img.shields.io/badge/Total%20Stars-{total_stars}-0F172A?style=for-the-badge&logo=starship&logoColor=FACC15" />
</p>
<!-- STATS:END -->"""

    top_all = all_owned[:4]
    while len(top_all) < 4:
        top_all.append(
            {
                "name": user,
                "private": False,
                "description": "",
                "language": "Markdown",
                "stargazers_count": 0,
                "pushed_at": "",
            }
        )

    cards = []
    for idx, r in enumerate(top_all):
        render_project_card_svg(r, idx)
        name = r["name"]
        img_tag = f'<img src=".github/assets/project-{idx + 1}.svg" width="100%" alt="{html.escape(name)}" />'
        inner = (
            img_tag
            if r.get("private")
            else f'<a href="https://github.com/{user}/{name}">{img_tag}</a>'
        )
        cards.append(f'    <td width="50%" align="center">\n      {inner}\n    </td>')

    projects_md = f"""<!-- PROJECTS:START -->
<table width="100%">
  <tr>
{cards[0]}
{cards[1]}
  </tr>
  <tr>
{cards[2]}
{cards[3]}
  </tr>
</table>
<!-- PROJECTS:END -->"""

    render_repo_table_svg(public_repos, ".github/assets/public-repos.svg", is_private=False)
    render_repo_table_svg(private_repos, ".github/assets/private-repos.svg", is_private=True)
    render_dashboard_svg(all_owned, public_repos, private_repos, total_stars, top_langs, lang_repo_counts, gh_colors)
    tech_stack_md = build_tech_stack_md(lang_repo_counts)

    repo_list_md = f"""<!-- REPO_LIST:START -->
<details open>
  <summary><b>🌐 Public Repositories ({len(public_repos)})</b></summary>
  <br />
  <a href="https://github.com/{user}?tab=repositories">
    <img src=".github/assets/public-repos.svg" width="100%" alt="Public Repositories ({len(public_repos)})" />
  </a>
</details>

<br />

<details>
  <summary><b>🔐 Private Repositories ({len(private_repos)})</b></summary>
  <br />
  <img src=".github/assets/private-repos.svg" width="100%" alt="Private Repositories ({len(private_repos)})" />
</details>
<!-- REPO_LIST:END -->"""

    pet_hero_md = f"""<!-- PET_HERO:START -->
<div align="center">
  <img src=".github/assets/code-pet.svg" width="96%" alt="{html.escape(user)}'s live code pet" />

  <br />

  <img src=".github/assets/streak-cards.svg" width="96%" alt="Latest Push • Most Starred • Followers" />
</div>
<!-- PET_HERO:END -->"""

    pet_about_md = f"""<!-- PET_ABOUT:START -->
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="https://www.gitskins.com/api/section/pet-about?username={user}&mode=light" />
    <img src="https://www.gitskins.com/api/section/pet-about?username={user}&mode=dark" width="100%" alt="About {html.escape(user)}" />
  </picture>
</div>
<!-- PET_ABOUT:END -->"""

    pet_telemetry_md = f"""<!-- PET_TELEMETRY:START -->
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="https://www.gitskins.com/api/section/pet-stack?username={user}&mode=light" />
    <img src="https://www.gitskins.com/api/section/pet-stack?username={user}&mode=dark" width="100%" alt="Tech Stack" />
  </picture>

  <br /><br />

  <picture>
    <source media="(prefers-color-scheme: light)" srcset="https://www.gitskins.com/api/section/pet-log?username={user}&mode=light" />
    <img src="https://www.gitskins.com/api/section/pet-log?username={user}&mode=dark" width="100%" alt="Contribution Log" />
  </picture>
</div>
<!-- PET_TELEMETRY:END -->"""

    with open("README.md", "r", encoding="utf-8") as f:
        content = f.read()

    content = re.sub(
        r"<!-- PET_HERO:START -->.*?<!-- PET_HERO:END -->",
        pet_hero_md,
        content,
        flags=re.S,
    )
    content = re.sub(
        r"<!-- PET_ABOUT:START -->.*?<!-- PET_ABOUT:END -->",
        pet_about_md,
        content,
        flags=re.S,
    )
    content = re.sub(
        r"<!-- PET_TELEMETRY:START -->.*?<!-- PET_TELEMETRY:END -->",
        pet_telemetry_md,
        content,
        flags=re.S,
    )

    content = re.sub(
        r"<!-- HEADER_LINKS:START -->.*?<!-- HEADER_LINKS:END -->",
        header_links_md,
        content,
        flags=re.S,
    )
    content = re.sub(
        r"<!-- STATS:START -->.*?<!-- STATS:END -->", badges_md, content, flags=re.S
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
    content = re.sub(
        r"<!-- TECH_STACK:START -->.*?<!-- TECH_STACK:END -->",
        tech_stack_md,
        content,
        flags=re.S,
    )

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    main()
