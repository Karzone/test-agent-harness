"""Summarises the TRX files from a pilot run into one JSON file.

Usage: python3 collect_suites.py <folder with *.trx> <output.json>
Output: { "<phase>": { "<suite>": { "total", "passed", "failed", "tests": [{name, outcome, message}] } } }
"""
import glob
import json
import os
import sys
import xml.etree.ElementTree as ET

NS = {"t": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}


def summarise(path):
    root = ET.parse(path).getroot()
    definitions = {
        d.get("id"): d.find("t:TestMethod", NS).get("className", "")
        for d in root.findall(".//t:UnitTest", NS)
    }
    tests = []
    for result in root.findall(".//t:UnitTestResult", NS):
        message = result.find(".//t:Message", NS)
        text = (message.text or "") if message is not None else ""
        class_name = definitions.get(result.get("testId"), "").split(".")[-1]
        tests.append({
            "name": f"{class_name}.{result.get('testName')}" if class_name else result.get("testName"),
            "outcome": result.get("outcome"),
            "message": " ".join(text.split())[:240],
        })
    tests.sort(key=lambda t: t["name"])
    passed = sum(1 for t in tests if t["outcome"] == "Passed")
    return {"total": len(tests), "passed": passed, "failed": len(tests) - passed, "tests": tests}


def main(folder, output):
    phases = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.trx"))):
        phase, suite = os.path.basename(path)[:-4].rsplit("-", 1)
        phases.setdefault(phase, {})[suite] = summarise(path)
    with open(output, "w", encoding="utf-8") as f:
        json.dump(phases, f, indent=2)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
