# HCWM 3.45E-A | False memories and first-order shortcuts

[Prospective design](PLAN.md) · [World and decision rules](world.py) · [Diagnostic tests](probes.py) · [Scoring](analyze.py) · [Input hashes](sources.sha256) · [Resume](../CONTINUE.md)

This source checkpoint tests whether proposed evidence for representing a possibly false memory can be reproduced by simple policies. It does not train an agent. It preserves the complete finite distribution, control values, codebook witnesses and individual decisions. For the latest execution status see the parent continuation note.

## Run from the verified commit

Use Linux with Python 3.12 (standard library only), Bash, GNU sha256sum and cmp. Set SHA to the 40-character source commit. Use the specified branch and verify that it includes that commit. No project code should run before publication and verification. Do not substitute a later development tip.

```bash
set -euo pipefail
: "${SHA:?Set SHA to the published 3.45E-A source commit}"
git clone --single-branch --branch hcwm-23 https://github.com/CharithL/World-model.git world-345ea
cd world-345ea
git merge-base --is-ancestor "$SHA" origin/hcwm-23
git checkout --detach "$SHA"
test "$(git rev-parse HEAD)" = "$SHA"
cd experiments/HCWM_32_314/study345ea
sha256sum -c sources.sha256
work=$(mktemp -d)
bash run.sh run "$work/first" 0
```

Publish the verified first results before doing the project replay. For a reproduction from the results checkpoint use the existing results directory as the reference. With the same working directory and shell variables the replay commands are

```bash
bash run.sh run "$work/replay" 731
bash run.sh compare "$work/first" "$work/replay"
```

Changing PYTHONHASHSEED varies dictionary key hashing. There is no random simulation. The program refuses an existing output directory. Preserve failed output, publish and verify any source correction before retrying. Check the source manifest before building on these tests.

## Reading the data

CSV values are exact integers or fractions such as 3/5. Net values are tokens per trial on a three-token scale. Look rates and accuracies are probabilities. The engine reads no external data or previous results.

| File | Contents |
|---|---|
| atoms.csv | All elementary cases including intentional multiplicities. HIDDEN = −1 for missing visible cue |
| values.csv | Exact reward, components and actions by panel, cost and policy |
| by_case.csv | Behavior by true mode for policies optimized on the pooled task at fees 1/10 and 59/100 |
| breakpoints.csv | Conditional break-even prices and how much prior probability each has |
| full_policy.csv | Actions by available pre-look inputs. Plain entries give world guess, reader guess, operation. Purchased entries prepend the observation |
| access.csv | Separate conditional upper bounds, including the joint probability of getting both answers right |
| record.csv | Does the earlier snapshot change attribution and reward? |
| never_true.csv | Exact reader success on N with history, equality, a content bit or full memory |
| training_support.csv | Which reader functions are separable by rewards on aligned versus conflicting examples? |
| capacity.csv | Exact frontier and witness codebooks. Two-digit words encode the world and memory answers |
| messages.csv | Restricted encoders with optimal decoders |
| interventions.csv | Actual and target-following responses under changes to the buffers or an unused copy |
| gates.csv and verdict.json | All 13 instrument checks and decision. The JSON includes the source manifest digest |
| manifest.sha256 | Byte hashes for all the preceding result files |
