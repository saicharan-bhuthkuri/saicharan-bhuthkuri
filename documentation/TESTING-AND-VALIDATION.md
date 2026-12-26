# Testing, Validation & Visual QA Guide

Because this project generates SVG assets, Markdown files, Python scripts, and a static HTML/CSS/JS site, testing combines **static checks**, **headless Chrome screenshots**, **responsive viewport testing**, and **live GitHub HTML inspection**.

---

## 1. Static Validation Checks

Every change should pass these checks before pushing:

1. **Missing SVG references:** Parse every `src="...svg"` and `srcset="...svg"` in `README.md` and `MOBILE.md` and confirm each file exists on disk.
2. **XML well-formedness:** Confirm every SVG starts with `<svg ` and ends with `</svg>`.
3. **Unescaped `&` detection:** Strip XML comments (`<!-- ... -->`) first, then fail if any `&` is not a valid XML entity (`&amp;`, `&lt;`, `&gt;`, `&quot;`, `&apos;`, `&#123;`, `&#xAB;`).
4. **Incompatible `<picture>` check:** Ensure `README.md` never contains `max-width: 640px) and (prefers-color-scheme`, which triggers the `<themed-picture>` bug on PC.
5. **Python f-string safety:**
   - Ensure CSS classes (`.cls {`) and `@keyframes name {` inside Python f-strings use double braces (`{{` / `}}`).
   - Ensure no single-brace `{expr}` inside multi-line `f"""..."""` blocks contains backslashes (preserves Python 3.11 compatibility).
6. **Documentation link check:** Parse all relative links `](../...)` and `](./...)` inside `documentation/*.md` and verify every target file exists.

> **Windows note:** If Python is unavailable locally (e.g., WindowsApps stub errors), Node.js validation checks cover all XML, reference, and f-string rules, and pushing to `main` validates live execution in GitHub Actions on Ubuntu Python 3.

---

## 2. Visual Verification in Headless Chrome

On Windows PowerShell 5.1, headless Chrome renders local HTML previews straight to PNG:

```powershell
Start-Process -FilePath "C:\Program Files\Google\Chrome\Application\chrome.exe" `
  -ArgumentList '--headless=new','--disable-gpu','--no-sandbox',`
  '--window-size=1400,1000',`
  '--screenshot=C:\path\to\output.png',`
  'file:///C:/path/to/preview.html' `
  -Wait -PassThru -NoNewWindow
```

### Testing True `390px` Mobile Width on Windows
Windows Chrome enforces a minimum OS window width (~500px), so passing `--window-size=390,2600` directly clips a ~500px layout viewport instead of triggering `@media (max-width: 560px)` or `(max-width: 640px)`.

**Reliable workaround:** Embed the target HTML inside an `<iframe width="390" height="2000">` on a wider wrapper page (`--window-size=900,2200`). Inside an iframe, Chrome evaluates CSS media queries and `<picture><source media="(max-width: 640px)">` against the **true `390px` viewport**!

---

## 3. Verifying Auto PC ↔ Mobile Switching

Load the **exact same HTML snippet** in two side-by-side iframes on a single preview page:
- Left iframe: `width="920"` → must show wide `*-auto.svg` desktop cards (3-col private grid, 5-col stats bar).
- Right iframe: `width="390"` → must show stacked `*-auto-mobile.svg` cards (1-col private grid, 2×2+1 stats bar).

---

## 4. Verifying Live GitHub Rendering

After pushing changes to `main`, inspect the actual HTML served by GitHub:

```powershell
curl.exe -sL https://github.com/saicharan-bhuthkuri |
  Select-String -Pattern "header-auto" -Context 3,3 |
  Select-Object -First 3
```

Confirm:
- `<source media="(max-width: 640px)" srcset=".../header-auto-mobile.svg">` is preserved verbatim.
- No `prefers-color-scheme` attribute appears inside those auto-switching `<picture>` blocks.
- Check the **Actions** tab on GitHub to verify the push-triggered `Dynamic README Updater` run succeeded with a green checkmark.

---

## 5. Pre-Push Checklist

- [ ] No broken SVG references in `README.md` or `MOBILE.md`
- [ ] No unescaped `&` or stray quotes inside SVG attributes
- [ ] No unescaped `{` / `}` or backslashes inside Python f-string expressions
- [ ] Dark & light previews inspected visually (zero text overlap, clipping, or broken seams)
- [ ] Mobile `390px` iframe preview checked (zero horizontal overflow)
- [ ] `git pull --rebase origin main` run before `git push origin main` (avoids conflicts with the 30-minute bot)
- [ ] Hard-refresh PC (`Ctrl+Shift+R`) and mobile after pushing
