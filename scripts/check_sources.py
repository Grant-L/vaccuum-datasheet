"""Source gate for layer 1.

Every row in data/measurements.csv must say where it came from and how well
that source was read. Run from the repository root; exits non-zero on failure.

Source status values:
  opened_quoted    the source was opened and the row carries a verbatim excerpt
  opened_summary   the source was opened but no verbatim excerpt was kept
  via_secondary    the figure is quoted through another paper
  recalled         from memory; not checked against any source
"""

import csv
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATUSES = {"opened_quoted", "opened_summary", "via_secondary", "recalled"}
BIAS_KINDS = {"none", "static_E", "static_B", "radiation", "boost_defined"}
REQUIRED = ("id", "name", "bias_kind", "frequency_hz", "observable", "result", "source", "source_status")


def check():
    problems = []
    with open(ROOT / "data" / "measurements.csv", newline="") as fh:
        rows = list(csv.DictReader(fh))
    seen = set()
    for n, row in enumerate(rows, start=2):
        where = "line %d (%s)" % (n, row.get("id") or "no id")
        for col in REQUIRED:
            if not (row.get(col) or "").strip():
                problems.append("%s: empty %s" % (where, col))
        if row["id"] in seen:
            problems.append("%s: duplicate id" % where)
        seen.add(row["id"])
        if row["bias_kind"] not in BIAS_KINDS:
            problems.append("%s: unknown bias_kind %r" % (where, row["bias_kind"]))
        status = row["source_status"]
        if status not in STATUSES:
            problems.append("%s: unknown source_status %r" % (where, status))
        if status == "opened_quoted" and not row["excerpt"].strip():
            problems.append("%s: opened_quoted needs a verbatim excerpt" % where)
        if status.startswith("opened"):
            try:
                datetime.date.fromisoformat(row["date_read"].strip())
            except ValueError:
                problems.append("%s: opened source needs date_read as YYYY-MM-DD" % where)
        for col in ("frequency_hz", "field_v_per_m", "signal_ratio_limit"):
            value = row[col].strip()
            if value:
                try:
                    float(value)
                except ValueError:
                    problems.append("%s: %s is not a number" % (where, col))
    return rows, problems


if __name__ == "__main__":
    rows, problems = check()
    for line in problems:
        print("FAIL", line)
    if problems:
        sys.exit(1)
    print("sources ok: %d rows" % len(rows))
