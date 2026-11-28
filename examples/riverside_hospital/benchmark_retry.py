"""Retry a checksum-rejected bundled benchmark with an exact, verified LF copy."""
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from validation import public_benchmarks as benchmarks

def retry(folder):
    original=benchmarks.DATA
    with tempfile.TemporaryDirectory() as tmp:
        fixed=Path(tmp)
        for case in benchmarks.catalogue()["cases"]:
            report=folder/"results"/"public"/(case["id"]+".json")
            if json.loads(report.read_text(encoding="utf-8"))["software_status"]!="INPUT_CHANGED":
                continue
            for asset in case["artifacts"]:
                source=benchmarks.artifact_path(asset)
                if not asset["redistribute"] or not source.exists():
                    break
                checked=source.read_bytes().replace(b"\r\n",b"\n")
                if benchmarks.sha(checked)!=asset["sha256"]:
                    break
                dest=fixed/source.relative_to(original)
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(checked)
            else:
                with patch.object(benchmarks,"DATA",fixed):
                    result=benchmarks.run_case(case["id"])
                result["initial_software_status"]="INPUT_CHANGED"
                result["retry_note"]="Temporary LF copy matched every pinned SHA-256 before execution."
                report.write_text(json.dumps(result,indent=2),encoding="utf-8")

if __name__=="__main__":
    retry(Path(sys.argv[1]).resolve())

