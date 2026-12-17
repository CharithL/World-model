# Reproduce E-Q

Requires Python 3.12. From this directory, enable pipefail and run `bash run.sh "$PWD/results" 2>&1 | tee results.log` into a fresh path. Publish and verify the first archive before repeating with `replay` and `replay.log`. Compare both directories and logs byte for byte. The finite state space, prices and tie rules are contained in the source. The E-P findings file is checked as provenance. See the [protocol](PLAN.md), [workflow](../WORKFLOW.md) and [status](../CONTINUE.md).
