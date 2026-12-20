import json
import re
import urllib.error
import urllib.request
from datetime import date, datetime
from typing import NamedTuple

API_URL = "https://endoflife.date/api/python.json"
README_PATH = "README.md"
TABLE_START = "<!-- PYTHON_VERSIONS_START -->"
TABLE_END = "<!-- PYTHON_VERSIONS_END -->"
MIN_VERSION = (3, 11)
UPCOMING_EOL_MONTHS = 12

BADGE_URL = "https://img.shields.io/badge/Status-{}-{}?style=for-the-badge"


class ParsedDates(NamedTuple):
    eol_date: date | None
    is_eol: bool
    support_end: date | None


class NotableVersions(NamedTuple):
    recommended_cycle: str
    latest_cycle: str
    upcoming_eol_entry: dict | None


def version_key(entry):
    try:
        return tuple(int(x) for x in entry["cycle"].split("."))
    except Exception:
        return (0,)


def parse_date(value):
    if not value or isinstance(value, bool):
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def parse_entry_dates(entry, today):
    eol_raw = entry.get("eol")
    if isinstance(eol_raw, bool):
        eol_date = None
        is_eol = eol_raw
    else:
        eol_date = parse_date(eol_raw)
        is_eol = eol_date is not None and eol_date <= today

    support_end = parse_date(entry.get("support"))
    return ParsedDates(eol_date, is_eol, support_end)


def months_between(from_date, to_date):
    months = (to_date.year - from_date.year) * 12 + (to_date.month - from_date.month)
    if to_date.day < from_date.day:
        months -= 1
    return max(0, months)


def age_display(release_date, today):
    if release_date is None:
        return "?"
    total_months = months_between(release_date, today)
    years = total_months // 12
    months = total_months % 12
    if years and months:
        return f"📅 {years}y {months}mo"
    if years:
        return f"📅 {years}y"
    return f"📅 {months}mo"


def latest_patch_display(latest_patch, latest_release_date, today):
    if latest_patch is None:
        return "?"
    if latest_release_date is None:
        return latest_patch
    total_months = months_between(latest_release_date, today)
    if total_months == 0:
        ago = "this month"
    elif total_months == 1:
        ago = "1mo ago"
    else:
        ago = f"{total_months}mo ago"
    return f"{latest_patch} ({ago})"


def months_until_eol_display(eol_date, is_eol, today):
    if is_eol:
        return "—"
    if eol_date is None:
        return "?"
    return f"⏳ {months_between(today, eol_date)}mo"


def badge(label, colour):
    return f"![Status]({BADGE_URL.format(label, colour)})"


def status_badge(is_eol, is_recommended, is_latest, eol_date, support_end, today):
    if is_eol:
        return badge("Stop_Using", "red")
    if is_recommended:
        return badge("Recommended", "brightgreen")
    if is_latest:
        return badge("Latest", "blue")
    if eol_date is not None and months_between(today, eol_date) <= UPCOMING_EOL_MONTHS:
        return badge("Migrate_Soon", "orange")
    if support_end is not None and support_end <= today:
        return badge("Security_Only", "yellow")
    return badge("Supported", "brightgreen")


def bugfix_display(support_end, is_eol):
    if is_eol:
        return "—"
    if support_end is None:
        return "?"
    return str(support_end)


def format_row(entry, recommended_cycle, latest_cycle, today, parsed):
    cycle = entry.get("cycle", "?")
    release_date = parse_date(entry.get("releaseDate"))
    latest_patch = entry.get("latest")
    latest_release_date = parse_date(entry.get("latestReleaseDate"))

    is_recommended = cycle == recommended_cycle
    is_latest = cycle == latest_cycle and cycle != recommended_cycle

    age_col = age_display(release_date, today)
    bugfix_col = bugfix_display(parsed.support_end, parsed.is_eol)
    patch_col = latest_patch_display(latest_patch, latest_release_date, today)
    months_col = months_until_eol_display(parsed.eol_date, parsed.is_eol, today)
    status_col = status_badge(
        parsed.is_eol,
        is_recommended,
        is_latest,
        parsed.eol_date,
        parsed.support_end,
        today,
    )

    return f"| {cycle} | {age_col} | {bugfix_col} | {patch_col} | {months_col} | {status_col} |"


def fetch_versions():
    try:
        with urllib.request.urlopen(API_URL) as response:
            data = json.loads(response.read())
    except urllib.error.URLError as e:
        raise RuntimeError(f"Failed to fetch version data: {e}")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse version data: {e}")

    if not isinstance(data, list) or len(data) == 0:
        raise RuntimeError("Version data is empty or malformed")

    return data


def select_notable_versions(all_sorted, parsed, today):
    active = [e for e in all_sorted if not parsed[e["cycle"]].is_eol]

    if not active:
        raise RuntimeError("No active (non-EOL) Python versions found")

    recommended = active[-2] if len(active) >= 2 else active[-1]
    latest = active[-1]

    upcoming_eol = next(
        (
            e
            for e in all_sorted
            if not parsed[e["cycle"]].is_eol
            and parsed[e["cycle"]].eol_date is not None
            and months_between(today, parsed[e["cycle"]].eol_date)
            <= UPCOMING_EOL_MONTHS
        ),
        None,
    )

    return NotableVersions(
        recommended_cycle=recommended["cycle"],
        latest_cycle=latest["cycle"],
        upcoming_eol_entry=upcoming_eol,
    )


def build_table(versions):
    today = date.today()

    all_sorted = sorted(
        (e for e in versions if version_key(e) >= MIN_VERSION), key=version_key
    )

    if not all_sorted:
        raise RuntimeError("No versions matched the minimum version filter")

    parsed = {e["cycle"]: parse_entry_dates(e, today) for e in all_sorted}
    notable = select_notable_versions(all_sorted, parsed, today)

    lines = [
        f"> **Recommended: Python {notable.recommended_cycle}** — stable, fully supported, and widely compatible with modern libraries. "
        f"**{notable.latest_cycle}** is available if you want the latest, but it may have rough edges in some packages and might not work on all computers.",
        "",
        "Each Python version gets ~2 years of full bug-fix releases, then ~3 years of security-only patches, for a total of 5 years of support. After that it's EOL — no more patches, ever.",
        "",
        "| Version | Age | Bug-fix Until | Latest Patch | Months Until EOL | Status |",
        "|---------|-----|---------------|--------------|------------------|--------|",
        *[
            format_row(
                e,
                notable.recommended_cycle,
                notable.latest_cycle,
                today,
                parsed[e["cycle"]],
            )
            for e in all_sorted
        ],
        "",
    ]

    if notable.upcoming_eol_entry:
        eol_entry_parsed = parsed[notable.upcoming_eol_entry["cycle"]]
        months_left = months_between(today, eol_entry_parsed.eol_date)
        lines.append(
            f"If your project still targets {notable.upcoming_eol_entry['cycle']}, start planning a migration — "
            f"it reaches end of life in just {months_left} month{'s' if months_left != 1 else ''}. "
            f"Check your version with:"
        )
    else:
        lines.append("Check your version with the command:")

    lines += [
        "",
        "```bash",
        "python --version",
        "```",
        "",
        "Full schedule: [devguide.python.org/versions](https://devguide.python.org/versions/) · [endoflife.date/python](https://endoflife.date/python)",
    ]

    return "\n".join(lines)


def update_readme(table_content):
    try:
        with open(README_PATH, "r", encoding="utf-8") as f:
            content = f.read()
    except OSError as e:
        raise RuntimeError(f"Failed to read {README_PATH}: {e}")

    pattern = re.compile(
        re.escape(TABLE_START) + r".*?" + re.escape(TABLE_END), re.DOTALL
    )

    if not re.search(pattern, content):
        raise ValueError(f"Could not find version markers in {README_PATH}")

    updated = re.sub(
        pattern, TABLE_START + "\n" + table_content + "\n" + TABLE_END, content
    )

    try:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(updated)
    except OSError as e:
        raise RuntimeError(f"Failed to write {README_PATH}: {e}")

    print(f"✓ {README_PATH} updated successfully")


def main():
    print("Fetching Python version data...")
    versions = fetch_versions()
    print(f"✓ Retrieved {len(versions)} versions")

    print("Building version table...")
    table = build_table(versions)
    print("✓ Table was successfully built")

    print(f"Updating {README_PATH}...")
    update_readme(table)


if __name__ == "__main__":
    main()
