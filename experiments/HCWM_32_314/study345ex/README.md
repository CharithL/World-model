# E-X recovery

Linux, Python 3.12.16, NumPy 2.3.5. Verify GitHub sources, head, E-W archive, ownership and workflow first. From study345ex:

    set -eo pipefail
    bash run.sh results 2>&1 | tee results.log

Publish and verify first results including log and manifest before replay:

    dir=$(mktemp -d)
    bash run.sh "$dir/replay" 2>&1 | tee replay.log
    diff -qr results "$dir/replay"
    cmp results.log replay.log
    (cd "$dir/replay" && sha256sum -c "$OLDPWD/results/manifest.sha256")

No new parameters. E-W manifest pins inputs. seeds.json checkpoints after each fit pair. Preserve all partials, logs and mismatches. Publish and verify any fixes or missing-seed recovery driver before use. From a completed first archive replay only. Publish and verify comparison, conclusions and next checkpoint before advancing.
