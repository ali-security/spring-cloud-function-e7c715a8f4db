#!/usr/bin/env python3
# Prints a per-module test summary and one line per skipped test (with its
# reason) from the surefire XML reports, so the totals and the skip reasons are
# the last output of the Travis log. Python 3.4 compatible (Travis trusty).
import glob
import os
import sys
import xml.etree.ElementTree as ET

MODULES = [
    "spring-cloud-function-core",
    "spring-cloud-function-context",
    "spring-cloud-function-web",
]


def main():
    grand = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    skipped_lines = []
    for module in MODULES:
        pattern = os.path.join(module, "target", "surefire-reports", "TEST-*.xml")
        files = sorted(glob.glob(pattern))
        counts = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
        for path in files:
            root = ET.parse(path).getroot()
            for key in counts:
                counts[key] += int(root.get(key, "0") or 0)
            for case in root.iter("testcase"):
                skip = case.find("skipped")
                if skip is not None:
                    reason = skip.get("message") or "no message in report"
                    skipped_lines.append(
                        "SKIPPED %s#%s (%s) -- reason: %s"
                        % (case.get("classname"), case.get("name"), module, reason.strip())
                    )
        passed = counts["tests"] - counts["failures"] - counts["errors"] - counts["skipped"]
        print(
            "SEAL TEST SUMMARY %s: report files=%d, tests run=%d, passed=%d, failures=%d, errors=%d, skipped=%d"
            % (module, len(files), counts["tests"], passed, counts["failures"], counts["errors"], counts["skipped"])
        )
        for key in grand:
            grand[key] += counts[key]
    print("")
    print("SEAL SKIPPED TESTS (%d):" % len(skipped_lines))
    for line in skipped_lines:
        print(line)
    print("")
    passed = grand["tests"] - grand["failures"] - grand["errors"] - grand["skipped"]
    print(
        "SEAL TEST SUMMARY TOTAL: tests run=%d, passed=%d, failures=%d, errors=%d, skipped=%d"
        % (grand["tests"], passed, grand["failures"], grand["errors"], grand["skipped"])
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
