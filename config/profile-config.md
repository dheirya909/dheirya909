# Customise

1. Create a public repository named exactly your GitHub username and upload everything here, including `.github/`.
2. Edit `config/profile.json`: links, email, projects (name, category, description, url), skills, current interest. `github_username` can stay empty; the workflow uses the repository owner.
3. Rebuild: `python scripts/build.py`. Needs Python, `fonttools`, `Pillow`, and the Inter, Noto CJK and DejaVu fonts (Linux, or WSL). Text is drawn as paths, so a rebuild is required after edits.
4. On GitHub: Actions → Refresh profile statistics → Run workflow. It then runs daily.

Statistics cover public, non-fork repositories you own. Streaks are limited to the last 12 months. A failed run keeps the last good images.

Type: Inter and Noto (SIL OFL), DejaVu (DejaVu Fonts License).
