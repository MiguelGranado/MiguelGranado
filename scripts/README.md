# How this profile is built

The profile follows the look of [miguel.ulamander.com](https://miguel.ulamander.com/): black,
white and orange, the same lettering, photo, drawings and texts (`scripts/hero/portfolio/`).

| Block | Generator | Output |
|---|---|---|
| Hero, path, code, systems, cipher, badges, buttons | `scripts/hero/build_profile.py` | `assets/{hero,path,code,systems,cipher,badges}-{dark,light}[-mobile].svg`, `assets/link-*.svg` |
| GitHub activity in 3D | `scripts/hero/build_skyline.py` (CI, hourly, GitHub GraphQL) | `output` branch: `skyline-{dark,light}[-mobile].svg` |

Not shown in the profile any more: the about, expertise, services, credentials, contact,
projects and achievements panels.

```bash
python3 scripts/build_all.py
```

When a figure or a system changes on the portfolio, change it in `build_profile.py` too.
Fonts: Montserrat and Manrope, SIL Open Font License 1.1.

Rules:

- **Real data only.** Figures and systems are the ones published on the portfolio; the
  activity comes from the GitHub API.
- **Desktop + mobile, dark + light.** Desktop canvases are 960 wide, mobile 480 wide.
  Each panel is written twice inside links ending in `#gh-dark-mode-only` /
  `#gh-light-mode-only` (GitHub hides the one that doesn't match the visitor's theme);
  inside each, `<source media="(max-width: 1099px)">` picks the mobile file.
- **Hosting.** Images are served from `raw.githubusercontent.com` (5-minute cache), so a
  merge is visible within minutes — no CDN purge needed.
- **CI check.** `.github/workflows/check-assets.yml` regenerates `assets/` and fails if
  the committed files differ from the generators.
