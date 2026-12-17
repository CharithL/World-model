# Reproduce E-R

Requires Python 3.12. From this directory, enable pipefail and run `bash run.sh "$PWD/results" 2>&1 | tee results.log` into a new output directory. Publish and verify the first archive before a separate replay. Compare all output files and logs byte for byte. The state enumeration and held-reader split are fixed in the source. E-Q findings are checked as provenance. See the [protocol](PLAN.md), [workflow](../WORKFLOW.md) and [status](../CONTINUE.md).
