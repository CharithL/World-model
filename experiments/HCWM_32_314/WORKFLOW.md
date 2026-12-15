# HCWM experiment workflow

Use the branch requested by the researcher. The current checkpoint series is on hcwm-23. Every code revision must be on GitHub before execution. Every result must be saved there, including failed tests.

1. Write the executable sources and experiment note with the question, controls, samples, seeds, decision criteria, limitations, input hashes and reproduction command. Add a restart note describing what to do if this is the last available commit.
2. Push that revision to GitHub. Check the remote branch head and the files against the local copy before compiling, testing or running any new experimental code. If the source changes, publish and verify the correction before rerunning. Never force-push over other work.
3. Run the published version into a fresh directory. Preserve the original plan. Keep all parameter sets, per-seed or per-pair measurements, controls, failures and output hashes. Push the resulting files and verify the remote commit before replaying or advancing to another study. For a failed run, preserve available partial results, the failure and the reason for the fix before retrying.
4. Replay in a separate directory. Compare with the original manifest. Record the replay outcome, interpretation, limitations and exact restart steps on the branch. If a replay differs, preserve both sets of outputs. Identical files can be referenced by their shared hashes.
5. After an interruption, check the remote head, CONTINUE.md and the latest study folder before starting work. A source-only checkpoint is ready for execution. An outputs checkpoint without a run record is ready for verification and a separate replay. A completed study with its run record can be extended from the next unused version.
