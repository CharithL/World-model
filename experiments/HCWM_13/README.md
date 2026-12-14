# HCWM 1.3 | Survival selection and hidden motion

## Verdict

Selection reliably improved survival. Neither experiment showed an increase in how well independent decoders could recover the hidden location of food from the network. These outcomes leave the general possibility of evolved world-model learning open.

| Main arm | Mean lifespan, cap 100 | Hidden position, linear | Hidden position, quadratic | External direction, linear |
|---|---:|---:|---:|---:|
| Founders | 29.85 | 16.08% | 20.14% | 50.28% |
| Random drift | 29.22 | 15.08% | 18.86% | 50.31% |
| Survival selection | 76.08 | 13.59% | 15.71% | 49.96% |
| Selected with updates disabled from birth at test | 75.90 | 13.41% | 15.40% | 49.92% |
| Separately evolved without updates | 75.79 | 13.53% | 15.50% | 49.99% |

The paired gain over founders was 46.23 steps (95% population bootstrap interval 42.49 to 49.54). Primary position accuracy fell 2.49 percentage points (−3.36 to −1.61). The selected minus separately evolved fixed-weight lifespan difference was 0.29 steps (−4.50 to 5.16). Acute plasticity removal cost 0.19 steps (−0.20 to 0.66). These intervals do not establish equivalence. Resetting all internal state each step cost 6.09 steps (3.22 to 9.14) while retaining the previous action input. This intervention removes neural history and synaptic changes together.

## Protocol

Each experiment used 24 seed blocks with common founders across three arms, 32 individuals and 60 selection rounds. Every individual experienced 16 fresh lifetimes each round, with common starting seeds. The top eight by mean lifespan each had four mutated offspring. The neutral arm used eight randomly drawn parents. Every round includes mutation, with no elite preservation. At the final generation the first eight offspring represent one descendant per last parent. The first eight initial genomes are a random founder sample. For each reported ecological condition we evaluated these genomes on 256 held-out lifetimes per genome. Seeds, rather than offspring or episodes, are the uncertainty units. Intervals are percentile estimates from 20,000 paired resamples, unadjusted across secondary comparisons.

There are nine locations on a ring. One food and one hazard move independently one cell left or right per step until contact, then respawn with a random direction. The agent can move one cell either way or stay. It starts with 30 energy, spends one per step, gains nine on food contact and loses ten on hazard contact. Death occurs at zero or below. Only lifespan enters selection. The visual schedule is four visible and three blank frames with random initial phase. The ecological world is simple enough for effective reflexes. Continuous visibility gave only 56.06 steps for the selected lineages. The visual schedule itself may have become a useful cue.

The networks inherit separate food and hazard receptor banks, a visibility input, previous motor action, bias, ten recurrent units, population inhibition and three action outputs. They lack individual IDs, coordinates supplied as numbers, explicit velocity signals, matching algorithms, motion compensation, prediction targets and physics equations. The category-separated spatial inputs simplify perception substantially. This does not test raw-pixel object discovery.

Each genome has 340 weights and six control parameters. They set activity update rate, plasticity gain, trace decay, inhibition, recurrent gain and plastic offset retention. Dense weights mutate independently with probability 0.12 by Gaussian noise with SD 0.32. A lagged presynaptic trace and current postsynaptic activity drive bounded recurrent weight offsets with decay and a signed inherited gain. Offsets and state reset at birth. A fixed arm has recurrent state but zero plasticity. This tests a supplied family of local rules. Evolution does not invent the rule, neuron count or input organization.

## Independent probes

Each genome receives the same replay within a seed. Four visible steps precede three blank steps. Random motor actions are externally imposed. The two stimuli continue through contact without respawning in this diagnostic task. Labels for food position relative to the observer and direction in the world are used exclusively to fit external ridge decoders on 2,048 scenes and evaluate on 2,048 fresh scenes. The second decoder adds all pairwise products of hidden units. These probes access the ten activities only, excluding synaptic offsets. A shuffled control gave 10.98% for selected position predictions versus 11.11% chance. The last observed position got 3.68% because food keeps moving. Current motor input alone carries no absolute position information under uniform initial locations. A constant position guess got 11.33%.

With a stationary observer, position decoding was 51.27% in selected networks and 61.50% in founders. With six blank steps and moving observers it dropped to 11.27% and 11.51%. High stationary scores can reflect residual sensory traces and periodicity. No decoder is used to make the agent act. The probe differs from on-policy experience and cannot rule out other internal representations. No evidence here establishes causal reasoning or autonomous acquisition of a reusable model during life.

## Exploratory follow-up

The follow-up combines irregular visibility (2–6 visible, 1–5 hidden after a random starting segment) with initially 50% sparse inherited weights and 2% random connection toggling per generation. Zero inherited recurrent weights can still receive temporary plastic offsets. This tests inherited sparsity, not a hard anatomical mask. Both changes occurred together. Their separate contributions cannot be inferred. The original networks were also tested under irregular visibility, falling to 69.50 steps.

Sparse founders lived 30.30 steps, neutral descendants 30.08, selected descendants 69.53 and separately evolved fixed networks 69.53. The selected advantage over founders was 39.23 steps (36.05 to 42.33). Linear position accuracy dropped from 16.38% to 13.55% (change −2.83 points, interval −3.43 to −2.19). Selected networks with neural state reset each step lived 67.35 steps.

## Reproduction

Use Linux, g++ with C++17, Python 3, NumPy 2.3.5 and pandas 2.2.3. Run `bash run.sh` in this directory. The scripts use fork-based multiprocessing and regenerate all outputs. Random distributions can differ across standard libraries. design.md records the original plan. Sampling the final cohort was implemented as balanced sampling across parents. The sparse irregular follow-up was added after the main run.

sim.cpp and evolve.py run selection. assay.py and summary.py evaluate the main arms. follow.py builds the variant C++ source, followup.py runs it, and check.py computes baselines and follow-up contrasts. genomes.npz and sparse.npz hold founder and offspring weights in seed, arm, generation endpoint, individual and gene order. Arm order is selected, drift, fixed. CSV outputs include per-member means and paired contrasts. training.csv is averaged across seeds. Comparisons use left minus right. The code checks shared founders, hidden input blanking, probe kinematics and reproduction of the main selected lifespan in the second simulator.
