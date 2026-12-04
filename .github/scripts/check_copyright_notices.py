# Copyright © 2026 Geospatial Research Institute Toi Hangarau
# LICENSE: https://github.com/GeospatialResearch/Digital-Twins/blob/master/LICENSE
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

"""
Check copyright notices in source files tracked by git.

Without arguments, checks that every source file has a correctly formatted notice, whatever its end year.
With --changed-since BASE, checks that every source file changed since BASE has the current year as its end year.
The current year is taken in New Zealand time, so the check moves to the new year at midnight in Auckland.
Exits with status 1 and lists the offending files if any check fails.
"""
import argparse
import datetime
import os
import re
import subprocess
import sys
import zoneinfo

NOTICE = re.compile(r"^# Copyright © (\d{4})(?:-(\d{4}))? Geospatial Research Institute Toi Hangarau$")
SOURCE_SUFFIXES = (".py", ".yml", ".yaml", ".sh", "Dockerfile")
EXCLUDED_DIRS = ("autodoc/", "docs/")
TIME_ZONE = "Pacific/Auckland"
HEADER_LINES = 10


def git_files(*args: str) -> list[str]:
    """
    List source files reported by a git command.

    Parameters
    ----------
    *args : str
        Arguments to git that make it print file paths separated by NUL characters (its -z option).

    Returns
    -------
    list[str]
        The paths that are source files outside the excluded directories.
    """
    output = subprocess.run(["git", *args], check=True, capture_output=True).stdout
    paths = [os.fsdecode(path) for path in output.split(b"\0") if path]
    return [path for path in paths if path.endswith(SOURCE_SUFFIXES) and not path.startswith(EXCLUDED_DIRS)]


def current_year() -> int:
    """
    Find the current year in New Zealand time.

    Returns
    -------
    int
        The current year in Auckland.
    """
    try:
        time_zone = zoneinfo.ZoneInfo(TIME_ZONE)
    except zoneinfo.ZoneInfoNotFoundError:
        sys.exit(f"Time zone data for {TIME_ZONE} is not available, so the current year cannot be checked. "
                 "Install the tzdata package and run the check again.")
    return datetime.datetime.now(time_zone).year


def notice_end_year(path: str) -> int | None:
    """
    Find the end year of the copyright notice near the top of a file.

    Parameters
    ----------
    path : str
        Path to the file.

    Returns
    -------
    int | None
        The end year of the notice, or None if the file has no correctly formatted notice.
        A range that ends before it starts is not correctly formatted.
    """
    with open(path, encoding="utf-8", errors="replace") as file:
        for _ in range(HEADER_LINES):
            match = NOTICE.match(file.readline().rstrip("\r\n "))
            if match:
                start, end = int(match.group(1)), int(match.group(2) or match.group(1))
                return end if end >= start else None
    return None


def main() -> int:
    """
    Run the check selected by the command line arguments.

    Returns
    -------
    int
        0 if every checked file passes, 1 otherwise.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--changed-since", metavar="BASE",
                        help="only check files changed since this git ref, and require the current end year")
    args = parser.parse_args()

    if args.changed_since:
        year = current_year()
        paths = git_files("diff", "-z", "--name-only", "--diff-filter=d", f"{args.changed_since}...HEAD")
        failures = [path for path in paths if notice_end_year(path) != year]
        problem = f"copyright notice missing or not ending in {year}"
    else:
        paths = git_files("ls-files", "-z")
        failures = [path for path in paths if notice_end_year(path) is None]
        problem = "copyright notice missing or incorrectly formatted"

    for path in failures:
        print(f"{path}: {problem}")
    print(f"{len(failures)} of {len(paths)} files failed the copyright notice check")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
