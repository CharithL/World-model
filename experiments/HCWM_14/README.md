# HCWM 1.4 | When does learning pay?

This new experiment isolates associative learning. The moving ring in HCWM 1.3 is replaced by paired foraging choices. Direct cross-version score comparisons are invalid. No prediction, representation or learning metric affects reproduction.

## Main results

| Environment | Fixed synapses | Unmodulated plasticity | Outcome-modulated plasticity |
|---|---:|---:|---:|
| Stable mapping | 63.28 | 63.47 | 63.65 |
| One pair reassigned per life | 33.65 | 53.17 | 63.44 |
| Six pairs reassigned per life | 17.89 | 18.54 | 61.58 |
| Six reassigned pairs reversed halfway | 15.36 | 15.83 | 55.60 |

Mean lifespan is capped at 64. In stable environments a ceiling limits the observable benefit. The planned difference in differences is +43.32 steps (95% paired population bootstrap interval 42.72–43.78). All 24 paired comparisons had the same sign. On six random pairs the first choice per pair averaged 50.1% and subsequent choices 98.3% during the first half. Turning off synaptic updates from birth reduced lifespan to 15.71. Replacing feedback with random signs gave 13.57. Clearing recurrent state and previous action/outcome while preserving synaptic traces yielded 61.73. These are interventions on the same genotypes. Fixed controls evolved separately and can still use recurrent memory.

The six-pair reversal arm averaged 96.3% in encounters 25–32, 40.4% in 33–40, and 95.8% in 57–64. Changing the reversal to after encounter 16, 24, 40 or 48 in fresh tests yielded 82.7–84.7% accuracy in the second eight encounters after the switch. Diagnostic choices continue after simulated death to avoid survivor bias. Lifespan always stops at first energy depletion.

## Task and inheritance

Two complementary food-like cues appear at random left/right positions. One side is good. The agent receives a signed, one-hot vector indicating which pair appeared and which way around it was displayed. Pair identity and opposition are supplied. Stable worlds always reward the same cue orientation relative to the choice. In random worlds each pair receives a fresh independent sign at birth. The sign is constant during a life except for reversal. The single-pair condition uses only the first channel. Each step starts with a choice followed by feedback. Energy starts at 12, increases by one for a correct choice, drops by two otherwise, and loses an additional independent zero or one. No energy signal is fed to the network. Sensory inputs, last action and last feedback reach six recurrent units. A motor threshold combines their outputs, a bias and six direct sensory weights.

Each seed has 32 genomes, 60 rounds, 16 lifetimes per genome per round, and four mutated children per top-eight parent. Each of 108 genes has a 15% chance of Gaussian mutation with SD 0.35. Fresh lifetimes start with zero synaptic offsets and activity. Main arms share initial genomes, scenes and mutation draws within a seed. Final evaluations sample one offspring per last parent over 256 fresh scenes per seed. The 24 matched populations are the statistical units. Intervals use 20,000 paired population resamples. Conditions share scenes, so these are not independent observations. Main evolution used 8,847,360 training lifetimes. Four delayed arms and one immediate timing control added 3,686,400.

## What was built in

For cue vector x, chosen action a in {-1,+1}, feedback r in {-1,+1}, and synaptic offset d, the supplied local rule is

    e[t] = trace * e[t-1] + x[t] * a[t]
    d[t] = clip(retention * d[t-1] + (base + modulation * r[t]) * e[t], -4, 4)

Only the direct cue-to-action synapses change during a lifetime. Evolution tunes signed gains, decay, retention, neural leak, bias and inherited connections. Unmodulated sets modulation to zero. Fixed sets both gains to zero. All three receive last outcome in their recurrent inputs. The multiplication is a strong inductive bias. With immediate deterministic feedback, the active component of x times a times r equals the correct hidden sign for that pair. A positive update can therefore solve the mapping after one encounter. This is not discovery of Hebbian learning from scratch. The recurrent control was small and evolution had a finite budget. Other controllers may solve this without synaptic plasticity.

## Timing follow-up

Feedback is delayed by one choice while physical energy accounting is unchanged. The first delayed signal is zero. Direct transfer from immediate learning in the six-pair arm yielded 16.89 steps. Evolving the same rule under delay reached 28.61. A follow-up supplied a second trace and replaced the base gain with a mixing coefficient. Effective eligibility is (1 − mix) times the current trace plus mix times the previous trace. The matched single-trace control with no base reached 28.70. With the mixture, delayed survival reached 57.77, a gain of 29.07 steps (95% interval 28.44–29.74). Mean mix was 0.953. The identical mixture architecture evolved for immediate feedback had mix 0.038. Mean lifespans in immediate and delayed tests were 61.48 and 16.95 for immediate selection, 17.01 and 57.77 for delayed selection. This is inherited timing specialization. No online inference of feedback delay was demonstrated.

## Reproduce

On Linux with g++, Python, NumPy, pandas and Matplotlib run `bash run.sh` in this directory. The C++17 random distribution implementations may vary by toolchain. main.cpp implements the primary arms. extra.py and control.py generate timing variants from it. analysis.py, report.py and figure.py produce summaries, checks and the chart. plan.md records the initial plan. Results and means use t0 to t63, first and repeat refer to the first half, early/pre/post/last are eight-choice windows starting at indices 0, 24, 32 and 56. Test new always uses the six random mappings. Test noise uses independent random signs. Test reset preserves synaptic offsets and eligibility. timing.csv uses offsets from the first switched choice. delay.csv arm IDs 0, 2, 3, 4 mean original modulated, fixed, two traces and one trace without base respectively. immediate.csv contains the extra immediate-selected mixture control. Its first and repeat columns score delayed testing, as in delay.csv. Genomes are ordered seed, environment (stable, one, six, reversal), arm (modulated, unmodulated, fixed), offspring and gene. Lag genomes omit environment and use the four timing arms in the order above. immediate.npy omits environment and arm. No claim is made about autonomous object discovery, causal reasoning, or biological necessity.
