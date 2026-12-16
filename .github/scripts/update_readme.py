import html
import json
import os
import re
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime


LANG_LOGOS = {
    "Python": ("python", "3776AB"),
    "TypeScript": ("typescript", "3178C6"),
    "JavaScript": ("javascript", "F7DF1E"),
    "PHP": ("php", "777BB4"),
    "Svelte": ("svelte", "FF3E00"),
    "HTML": ("html5", "E34F26"),
    "CSS": ("css3", "1572B6"),
    "Markdown": ("markdown", "38BDF8"),
    "Typst": ("typst", "239DAD"),
    "Java": ("openjdk", "ED8B00"),
    "C": ("c", "A8B9CC"),
    "C++": ("cplusplus", "00599C"),
    "Go": ("go", "00ADD8"),
    "Rust": ("rust", "DEA584"),
    "Shell": ("gnubash", "4EAA25"),
    "Dart": ("dart", "0175C2"),
}


def format_date_plain(iso_str: str) -> str:
    if not iso_str:
        return "—"
    return datetime.strptime(iso_str[:10], "%Y-%m-%d").strftime("%b %d, %Y")


def trunc(text: str, max_len: int) -> str:
    text = (text or "").replace("\r", " ").replace("\n", " ").strip()
    return (text[: max_len - 1] + "…") if len(text) > max_len else text


def render_project_card_svg(r: dict, idx: int) -> None:
    is_priv = bool(r.get("private"))
    name = html.escape(trunc(r["name"], 26))
    fallback_desc = "Private repository" if is_priv else "No description provided"
    desc = html.escape(trunc(r.get("description") or fallback_desc, 52))
    lang = r.get("language") or ("Code" if is_priv else "Markdown")
    _, color = LANG_LOGOS.get(lang, ("code", "38BDF8"))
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
        _, color = LANG_LOGOS.get(lang, ("code", "38BDF8"))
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
    all_owned: list, public_repos: list, private_repos: list, total_stars: int
) -> None:
    lang_counts = Counter((r.get("language") or "Other") for r in all_owned)
    top_langs = lang_counts.most_common(5)
    top_lang_name, top_lang_n = top_langs[0] if top_langs else ("Code", 0)
    total_all = len(all_owned) or 1

    bar_w = 852
    bx = 24
    lx = 24
    bar_segs = []
    legend_items = []
    for lang_name, cnt in top_langs:
        _, lcol = LANG_LOGOS.get(lang_name, ("code", "38BDF8"))
        seg_w = max(8, round((cnt / total_all) * bar_w))
        if bx + seg_w > 24 + bar_w:
            seg_w = (24 + bar_w) - bx
        bar_segs.append(
            f'  <rect x="{bx}" y="102" width="{seg_w}" height="8" rx="3" fill="#{lcol}" />'
        )
        bx += seg_w + 2
        pct = round((cnt / total_all) * 100)
        legend_items.append(f'  <circle cx="{lx}" cy="126" r="4" fill="#{lcol}" />')
        legend_items.append(
            f'  <text x="{lx + 10}" y="130" class="leg">{html.escape(lang_name)} {pct}%</text>'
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


def main() -> None:
    token = os.environ["GH_TOKEN"]
    user = os.environ["USERNAME"]
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }

    repos = []
    page = 1
    while True:
        url = f"https://api.github.com/user/repos?affiliation=owner&per_page=100&page={page}&sort=pushed"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            if not data:
                break
            repos.extend(data)
            page += 1

    repos.sort(key=lambda r: r.get("pushed_at") or "", reverse=True)
    all_owned = [r for r in repos if r["name"] != user]
    public_repos = [r for r in all_owned if not r["private"]]
    private_repos = [r for r in all_owned if r["private"]]
    total_stars = sum(r["stargazers_count"] for r in repos)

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
    render_dashboard_svg(all_owned, public_repos, private_repos, total_stars)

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

    with open("README.md", "r", encoding="utf-8") as f:
        content = f.read()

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

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    main()
