# Reproduce E-K

Use Python 3.12 and NumPy. From this directory run `bash run.sh "$PWD/results" 2>&1 | tee results.log` with pipefail enabled and a new directory. Verify the first archive online before repeating with replay as the directory and replay.log as the log file. Compare the directories and logs byte for byte. See [protocol](PLAN.md), [status](../CONTINUE.md) and [workflow](../WORKFLOW.md). The only dependency on E-J is its research finding. Every input state is enumerated from the code.
