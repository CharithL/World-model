# HCWM 1.2 | What did experience actually teach?

The supplied report separates predicting a sensory pattern from identifying what persists and what caused the change. This exploratory implementation tests individual mechanisms from its section 7. The initial design is in plan.md. The background, ongoing motor compensation and raw recurrent network are follow-ups. No prior HCWM scores enter these calculations.

## Key result

In the same noisy episodes the simple recurrent network retained observer information, but we could not recover object displacement with a linear probe after local learning. A structured learner could use action feedback to separate the two. These architectures differ in representation, training and readout. The gap cannot be assigned to any single component.

| Eight-step forecast | Correct position | Mean circular error in cells |
|---|---:|---:|
| Last seen position | 19.0% | — |
| Fixed random recurrence, trained sensory readout, B | 22.85% | 6.24 |
| Locally trained recurrence and readout, B | 15.95% | 6.29 |
| Structured passive A | 33.94% | 6.29 |
| Structured motor and pairs B | 83.53% | 1.09 |
| Structured shuffled C | 33.94% | 6.29 |
| Structured pairs only D | 33.94% | 6.29 |
| Structured motor only E | 83.53% | 1.09 |
| Structured B with compensation disabled at test L | 28.63% | 7.48 |

Recurrent learning changed B accuracy by −6.91 percentage points (paired 99% bootstrap interval −7.11 to −6.70). Mean error changed little. This is one rule and one timescale. A poor linear probe leaves nonlinear codes possible.

## Procedure

Each of 100 seeds supplied 4,096 calibration episodes, 4,096 readout episodes and 2,048 independent tests for motion. Conditions and horizons reuse tests. Reported intervals resample 100 paired seeds 10,000 times, without adjustment for exploration. Labels for displacement enter only evaluation probes and scoring. The simulator supplies sensory return frames for learning. Actions are sampled externally. There is no policy optimization.

The world is a 31-cell ring with one noisy spot. Object and camera independently step uniformly from −2 to 2 cells. During calibration 32% of examples hold the object still and supply a pairing flag to B and D. C shuffles command and flag jointly within blocks of 32. After the second frame the observer stops and the object continues for 1, 4 or 8 steps. The learner gets no intervening images. The test measures forecasting across a gap. It neither requires maintaining recurrent activity through the gap nor distinguishes multiple identities.

### Raw recurrent control

recurrent.py uses 128 random tanh units with population mean inhibition, a two-frame recurrent update and random motor projections. During calibration a local lagged delta rule predicts the next sensory population from the first with a fixed motor contribution. B and D gate updates to paired trials. Both frozen and plastic versions learn an eight-step retinal readout via a local output error rule. No shift detector or coordinate input enters this network. B's plastic hidden state yielded object R² −0.019 and observer R² 0.975. Negative held-out R² means the probe did worse than predicting the test mean. Calibration on stationary targets may bias learning toward static features. E also performed poorly (16.8%). Test longer unrolls, joint sensory and motor plasticity, and multiple lags with a common readout before inferring a general limitation.

### Structured motion control and primary contrast

study.py compares whole frames at nine fixed offsets. Normalized motor–shift coactivity estimates the expected retinal shift by motor command. Subtraction, rounding, winner selection and a separate displacement association table per horizon are supplied. The table counts coactivation of the residual bin and the sensed change in peak position. No trajectory matching or true speed labels are used. E can average away independent, zero-mean object motion here. D lacks a motor index to condition on. These results depend on those choices.

T4 fits linear probes to the one-dimensional residual. A recovered object and observer R² of 0.479 and 0.477. B recovered 0.923 and −0.001. C recovered 0.478 and 0.476. B minus C on object R² less observer R² was 0.921 (99% interval 0.917–0.925). This measures the selected residual only. A separate stationary visual strip with explicit reference subtraction gave object R² 0.854 without motor signals (critical.py). This changes the visual inputs.

### Changing dynamics

A frozen B forecast under an unexpected object reversal worsened from 1.09 to 6.37 cells. A new table trained on reversal episodes reached 1.07. Identical histories give no warning of reversal. This is an adaptation comparison, with no test of inferring a new law online.

When trained for continuing camera motion then tested with the camera stopped, B without ongoing commands had error 9.14 versus C 8.97. In transfer.py an explicit additive correction uses ongoing motor commands and the known gap length. B then reached 1.09 for continued, stopped and reversed camera motion. The correction formula was supplied. The motor-to-shift mapping was learned.

### Transformation and identity controls

The separate 8×8 operator test has 4,096 training and 2,048 test images per seed. On 45% of training pairs the second image is a translated, rotated or scaled first image. Other targets are unrelated. B receives the valid pair flag and action channel. Three zero-initialized matrices learn by local output error updates. Testing applies them in a supplied order on novel Gaussian textures after training on binary textures. Normalized RMS error was A 0.992, B 0.012, C 0.993, D 0.954 and E 0.912. A zero prediction scores 1. The auxiliary closer score can reward tiny improvements over poor individual outputs. The learner was given action routing and sequence order.

In critical.py two constructed cues agree on ordinary trials and disagree on every color swap. This illustrates an ambiguity built into the test. Neither identity criterion was autonomously discovered.

## Reproduction and scope

Install requirements.txt in a fresh Python environment and run `bash run.sh` here. The scripts regenerate the CSV files. validate.py checks sample counts, finite numbers, common sensory data and shift calculations. motion.csv and recurrent.csv hold per-seed results. contrasts.csv gives paired intervals and exploratory unadjusted t tests. Seed means in averages.csv are bookkeeping only.

This is a reduced simulation. Independent episodes, a one-dimensional motion task and separate texture operators replace a continuous embodied environment. There is no spiking or slot model, deep backpropagation comparator, learned hierarchy, olfaction, metabolic selection, autonomous exploration, collision physics or demonstrated causal reasoning. The results do not establish a mechanism in animals.
