#!/usr/bin/env bash
# For an authenticated clone of CharithL/World-model. Run after committing each research step.
set -euo pipefail
cd "$(dirname "$0")"
case "$(git remote get-url --push origin)" in
    https://github.com/CharithL/World-model|https://github.com/CharithL/World-model.git|git@github.com:CharithL/World-model.git) ;;
    *) echo "Check the origin push URL first." >&2; exit 1;;
esac
branch=$(git branch --show-current)
test -n "$branch"
test -z "$(git status --porcelain)" || { echo 'Commit the research files first.' >&2; exit 1; }
git push origin "HEAD:refs/heads/$branch"
upstream=$(git ls-remote origin "refs/heads/$branch" | cut -f1)
test "$upstream" = "$(git rev-parse HEAD)" || { echo 'Remote verification failed.' >&2; exit 1; }
echo "Verified $branch at $upstream"
