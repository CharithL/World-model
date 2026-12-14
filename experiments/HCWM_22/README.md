# HCWM 2.2 | Can an agent locate a fault from how its errors look?

## Verdict

No evolved controller learned to locate the fault from its error pattern. The fault's signature was made observable, and a Bayesian ideal observer used it strongly. The evolved agents scored close to zero on the test that isolates this ability, even when the per-delay error statistics were given to them as inputs. Four times more evolution changed nothing. The best evolved arm was the one without recurrence, which behaves like a simple bandit. The repaired ecology did stop the agents paying for a remedy on almost every step, as they did in 2.1.

## What changed from 2.1

HCWM 2.1 could not separate "knows where the fault is" from "knows which remedy pays", because the two faults differed only in which remedy worked. This version fixes three things (see plan.md, written before any run).

1. **Observable signature.** Each trial shows a retention delay d from 0 to 3. An input fault flips the signal with probability .40 at every delay. A retention fault flips it with probability 0, .27, .53 and .80 at delays 0 to 3, the same mean. Both states have a 3% background flip. So the fault site can be inferred from errors after plain acceptance, without trying any remedy.
2. **Ecology that pays for discrimination.** A correct answer earns .6, an error costs 3.5 and a remedy costs .8. Accepting is best when healthy, and also when a retention fault meets delay 0. The matching remedy is best otherwise, and the wrong remedy never is. The states are healthy, input fault and retention fault. Each life starts in a uniformly chosen state, switches with probability .05 per step, and lasts at most 96 steps.
3. **Larger search.** 96 genomes, 24 parents, 150 generations, 12 lifetimes per genome, 16 recurrent units, 24 seeds. The top 8 of each final population, chosen on 64 separate validation lifetimes, go to testing on 256 fresh lifetimes.

The "held-out computation" of 2.0 and 2.1 is dropped. The agent never computed the task there, so it tested nothing. Generalization is instead tested with fault probabilities scaled by .75.

**Arms**, all on shared scenes:
- **Full:** recurrence plus per-action outcome traces, as in 2.1.
- **Signature:** the full arm plus supplied per-delay error traces from accept trials. This asks whether that structure has to be given.
- **Bandit:** per-action traces and last-step inputs only, with no recurrence.

All arms see the current delay, the previous action, the previous outcome and the previous delay.

## Results (150 generations, 24 seeds, 95% intervals over seed means)

| Policy | Lifespan (cap 96) | Remedy bought when healthy | Correct remedy when one is needed |
|---|---:|---:|---:|
| Oracle (sees the state) | 91.8 | 0% | 100% |
| Bayesian ideal observer (outcomes only) | 61.0 | 46% | 68% |
| Evolved bandit (no recurrence) | 53.9 | 60% | 58% |
| Evolved full | 50.9 | 52% | 47% |
| Evolved signature | 50.5 | 53% | 48% |
| Cycle on error (hand-coded) | 48.7 | 71% | 75% |
| Stay/switch from 2.1 (hand-coded) | 45.2 | 100% | 86% |
| Always accept | 41.7 | 0% | 0% |

- Full beat stay/switch by 5.7 steps (4.9 to 6.5) and always-accept by about 9, but trailed the ideal observer by 10.1 (9.2 to 10.9).
- Full minus bandit was −3.0 (−4.2 to −1.7). Recurrence did not pay.
- The supplied signature traces added nothing to lifespan: −0.4 (−1.4 to 0.5).
- Switching off the outcome traces cost 3.9 steps (2.8 to 5.0). Wiping the recurrent state every step cost 1.1 (0.5 to 1.7).

**Primary outcome: the passive signature test.** Each pair of histories has 12 forced acceptances with identical delays and exactly 4 errors in both branches. In the retention branch the errors sit on the longest delays, and in the input branch they are placed at random. The test is the first free choice at delay 3. The score is +1 for the matching remedy, −1 for the opposite one and 0 for accepting, averaged over branches. Rules driven by remedy outcomes score exactly 0 here by construction.

| Net score (percentage points) | Right after the history | After 3 delay-0 successes |
|---|---:|---:|
| Ideal observer | 67.2 (66.7 to 67.8) | 19.7 (19.2 to 20.2) |
| Evolved full | 3.0 (1.6 to 4.4) | 0.2 (0.0 to 0.4) |
| Evolved signature | 4.3 (1.4 to 7.0) | −2.4 (−7.3 to 0.9) |
| Evolved bandit | 2.0 (0.2 to 3.7) | 0.0 |
| Stay/switch, cycle, delay-blind observer | 0 | 0 |

Wiping recurrent state did not lower the full arm's immediate score (−0.5, −1.9 to 0.8). The small positive scores therefore come from the last-step inputs, not from accumulated history.

**Exploratory follow-up, 600 generations** (`*_600.csv`):
- Lifespans rose about 2 steps: full 53.0, bandit 56.2.
- Bandit still beat full, by 3.2 steps (1.7 to 4.7).
- Immediate passive scores stayed small: full 1.5 (−0.9 to 3.8), signature 5.5 (3.3 to 7.6), bandit 6.3 (3.4 to 8.8).

The longer search did not produce signature use that lasts beyond one step.

**How much the signature is worth.** A delay-blind version of the ideal observer is the same model except that it treats the retention fault as delay-independent. Being myopic, it never pays to explore, so it simply always accepts (41.7). The 19-step gap to the full ideal observer therefore overstates the signature's value. A fairer estimate is the gap from the ideal observer to the best delay-blind policy that does explore, the evolved bandit: about 7 steps. That is a real selection pressure, and evolution did not exploit it.

## Interpretation

- The ecology repair worked: unnecessary remedies fell from 99.6% in 2.1 to about 52%.
- The capability did not appear. Under this search, evolved controllers of this size settled on outcome-driven action selection and did not integrate error-by-delay evidence. This held even when the per-delay error rates were supplied as inputs.
- This matches the pattern across HCWM 1.2, 1.3, 1.5 and 2.1: built-in structure works, and structure that has to emerge from evolution or local learning does not.
- Failure may reflect architecture, mutation-only search or the fitness landscape. It does not show that such inference cannot evolve.
- No concept of self or world is claimed in either direction.

## Files and replication

Run `bash run.sh` on Linux with g++, Python 3, NumPy and pandas. It takes about 3 minutes on 4 cores. `sim.cpp` evolves and audits one seed per process. `report.py` writes `lifetimes*.csv`, `passive*.csv` and `intervals*.csv` from 20,000 bootstrap resamples over the 24 seed means. `plan.md` is the pre-run plan. The delay-blind observer was added after the first run, as a diagnostic.

**Column codes:**
- `lifetimes.csv`:
  - arm: 0 full, 1 signature, 2 bandit; −1 marks a baseline, with the member column naming it.
  - Baselines: 0 oracle, 1 ideal, 2 stay/switch, 3 cycle, 4 to 6 always accept/resample/rehearse, 7 delay-blind ideal.
  - test: 0 normal, 1 faults ×.75, 2 traces off, 3 recurrent state wiped every step.
  - healthy_remedy is the share of healthy steps with a remedy. match is the share of steps needing a remedy that got the right one. Both come from a full replay that continues after depletion.
- `passive.csv`: gap is the number of delay-0 successes before the test, and wipe marks recurrent state wiped every step.
