# Welcome to **PythonPrograms**! A collection of Python scripts and experiments.

### Tech Stack & Tools
![Linter: Ruff](https://img.shields.io/badge/linter-ruff-purple)
![Spellcheck: Codespell](https://img.shields.io/badge/spellcheck-codespell-green)
![CI](https://github.com/TheM1ddleM1n/PythonPrograms/actions/workflows/ci.yml/badge.svg)
![Dependabot](https://img.shields.io/badge/dependabot-enabled-025E8C?logo=dependabot)

---

### Repository Stats

![GitHub Stars](https://img.shields.io/github/stars/TheM1ddleM1n/PythonPrograms?style=social)
![GitHub Forks](https://img.shields.io/github/forks/TheM1ddleM1n/PythonPrograms?style=social)
![GitHub Repo Size](https://img.shields.io/github/repo-size/TheM1ddleM1n/PythonPrograms?color=blueviolet&label=Repo%20Size)
![GitHub Commit Activity](https://img.shields.io/github/commit-activity/m/TheM1ddleM1n/PythonPrograms?color=gold)

## Python Version Lifecycle

<!-- PYTHON_VERSIONS_START -->
> **Recommended: Python 3.14** — stable, fully supported, and widely compatible with modern libraries. **3.15** is available if you want the latest, but it may have rough edges in some packages and might not work on all computers.

Each Python version gets ~2 years of full bug-fix releases, then ~3 years of security-only patches, for a total of 5 years of support. After that it's EOL — no more patches, ever.

| Version | Age | Bug-fix Until | Latest Patch | Months Until EOL | Status |
|---------|-----|---------------|--------------|------------------|--------|
| 3.11 | 📅 4y 1mo | 2024-04-01 | 3.11.18 (1mo ago) | ⏳ 10mo | ![Status](https://img.shields.io/badge/Status-Migrate_Soon-orange?style=for-the-badge) |
| 3.12 | 📅 3y 2mo | 2025-04-02 | 3.12.16 (1mo ago) | ⏳ 22mo | ![Status](https://img.shields.io/badge/Status-Security_Only-yellow?style=for-the-badge) |
| 3.13 | 📅 2y 2mo | 2026-10-01 | 3.13.18 (1mo ago) | ⏳ 34mo | ![Status](https://img.shields.io/badge/Status-Security_Only-yellow?style=for-the-badge) |
| 3.14 | 📅 1y 2mo | 2027-10-01 | 3.14.11 (this month) | ⏳ 46mo | ![Status](https://img.shields.io/badge/Status-Recommended-brightgreen?style=for-the-badge) |
| 3.15 | 📅 2mo | 2028-10-09 | 3.15.3 (this month) | ⏳ 58mo | ![Status](https://img.shields.io/badge/Status-Latest-blue?style=for-the-badge) |

If your project still targets 3.11, start planning a migration — it reaches end of life in just 10 months. Check your version with:

```bash
python --version
```

Full schedule: [devguide.python.org/versions](https://devguide.python.org/versions/) · [endoflife.date/python](https://endoflife.date/python)
<!-- PYTHON_VERSIONS_END -->

---

## Project Structure

| Folder | Contents |
|--------|----------|
| `Number/` | Number games, calculators, dice, date and time scripts |
| `Other Programs/` | Finance tracker, loops, strings, dictionaries, birthday and country games |
| `system/` | File sorter, weather, web scraper, password tool, encryption tool, Snake and more |
| `scripts/` | Automation used by the repository (Python version table updater) |
| `.github/` | CI workflows and Dependabot config |

---

## Quick Start Guide

### Run Locally via command line
```bash
# Clone the repository
git clone https://github.com/TheM1ddleM1n/PythonPrograms.git
cd PythonPrograms

# Run Programs
python Number/numbergame.py
python Other\ Programs/Loops.py
python system/SnakeyGame.py
```

### Dependencies
Most scripts only use the standard library. A few need extra packages:

| Script | Package | Notes |
|--------|---------|-------|
| `system/SnakeyGame.py` | `pygame` | Saves high scores to `snake_highscores.json` next to the script |
| `system/passchecker.py` | `requests` | Also needs `tkinter` |

`tkinter` ships with Python on Windows and macOS. On Debian and Ubuntu, install it with:

```bash
sudo apt install python3-tk
```

Install the packages with:

```bash
pip install pygame requests
```

### Run in Browser
No Python installed? Or having problems running Python? No problem!

Use [**Coddy**](https://coddy.tech/playground/python) to run any script directly in your browser.
You can also use [Tkinter](https://www.online-python.com/tkinter) for running those with dependencies.

---

## Contributors

| Name | Role | Description |
|------|------|-------------|
| [**TheM1ddleM1n**](https://github.com/TheM1ddleM1n) | Creator & Owner | The mastermind behind `PythonPrograms` |
| [**cclauss**](https://github.com/cclauss) | PR Contributor | Python 3 wizardry & linting expertise |
| [**XXXDark303**](https://github.com/XXXDark303) | PR Contributor | Improved programs |
| [**KevinSpek**](https://github.com/KevinSpek) | PR Contributor | Made Coddy for a run in browser experience |

---

## Code Quality Metrics

| Metric | Status | Details |
|--------|--------|---------|
| **Linting** | Ruff | Error checking (syntax and undefined names) |
| **Spell Check** | Codespell | Documentation accuracy |
| **Dependencies** | Dependabot | Auto-updates GitHub Actions weekly |

---

## Feedback & Contributions

Got ideas, issues, or improvements?

Feel free to open a **PR** or **issue**, and I'll get back to you as soon as possible.

### How to Contribute
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-program`)
3. Commit your changes (`git commit -m 'Add amazing program'`)
4. Push to the branch (`git push origin feature/amazing-program`)
5. Open a Pull Request

---

## License

This project is open source and available under MIT.

---

> _"Code. Test. Improve. Repeat."_
> — **TheM1ddleM1n**
