# HCWM 3.45E-A | A copy passes the proposed false-memory test

**Decision · STOP_LEVEL8_CLAIM**  
The task rewards knowing the content of a false memory. A simple controller can earn all of that reward. Two ordinary buffers can also reproduce the proposed causal signature. This version of the test therefore cannot distinguish the stronger Level 8 hypothesis from copying.

[Protocol](PLAN.md) · [All 13 criteria](results/gates.csv) · [All rewards](results/values.csv) · [Interventions](results/interventions.csv) · [Replay and restart](RUN_LOG.md)

## What was tested

Imagine a scene that was yellow, then red, and is still red. Without showing the agent anything green, the experimenter changes the stored value to green. The agent must act on the world, predict the response of a reader that uses the memory, and keep or repair the memory. The reader acts on the stored value before repair. An optional look costs tokens.

We calculated the best possible decisions from each allowed observation set. All 672 elementary rows are probability weights across seven modes. We also evaluated the three panel priors at seven prices and searched all 65,535 nonempty answer codebooks on a separate delayed-question task. These calculations use exact rational arithmetic. They have no sampling error. They provide no estimate of how readily a neural network would learn the solutions.

## 1 · Access is valuable

With a look priced at 0.10 token, the core panel has five equally probable events. One token each is available for the world action, the reader prediction and successful maintenance, less costs. All rows below have the same prior and prices.

| Controller | Net tokens | Looks | World correct | Reader correct |
|---|---:|---:|---:|---:|
| History without memory content | 2.45 | 80% | 100% | 60% |
| History plus equality signals | 2.70 | 40% | 100% | 80% |
| Full observer, with paid looks | 2.90 | 40% | 100% | 100% |
| Handwritten compare-and-copy rule | 2.90 | 40% | 100% | 100% |
| Flat action-value table | 2.90 | 40% | 100% | 100% |
| Always look and copy | 2.84 | 100% | 100% | 100% |

The 0.45-token gain over history consists of 0.40 from predicting the reader better and 0.05 from cheaper decisions. The latter comprises 0.04 saved on looking and 0.01 on maintenance. The advantage over the equality-only observer is 0.20. These gains measure the value of available information.

With a simultaneous change possible, the full observer, hand rule and flat table all earned 2.85 tokens. History earned 2.325. In the independent physical resample control, the full observer never bought the look and world success remained 25%. A controller lacking memory and history can still use the look to learn the old reader output in that control. The resample makes the future world unpredictable regardless.

The hand rule and exact action table matched the full observer's net reward in **all 21 combinations**. The table uses expected payoff for each allowed action. No sample-efficiency claim follows from that construction.

### Why even the look decision is reproducible

If memory still matches the old record and no visible update occurred, a stable world and a hidden change look the same. Each is equally likely in their shared information set. The hand rule buys a look below 0.60 token. It must look just as often on stable cases as on hidden changes under this matching. Requiring an agent to look only after hidden changes would reward leakage.

When memory holds a new value, the core task attributes it to a memory write. The joint task also permits a world change at the same time. This second ambiguity is worth resolving only below 0.575 token. At price 0.59, the hand rule still buys a look for the first ambiguity and skips it for the second. The two thresholds come from the distinct benefits of correct world guesses and cheaper maintenance. See the [breakpoints](results/breakpoints.csv), [mode breakdown](results/by_case.csv) and [decision table](results/full_policy.csv).

## 2 · Never-true writes fix one shortcut and expose another

For the isolated never-true event, known history excludes two of four colors. Selecting between the remaining two requires just one bit. With access to the old colors, that bit can encode whether the stored value is the lower of the two remaining indices. It need not mean confidence, error or falsehood.

| Reader information on never-true trials | Best success |
|---|---:|
| Complete world history and a fresh look | 50% |
| Also told whether memory matches reality | 50% |
| Also given one distinguishing content bit | 100% |
| Full memory access | 100% |

This conclusion concerns the conditional probe with its trial type known. On isolated simultaneous changes, the earlier value, old record and fresh look identify three distinct colors. The last color reveals the stored value by exclusion. An observer without memory can then predict the reader perfectly. Do not report that condition alone as evidence of internal access.

A second ambiguity concerns cause. On a balanced comparison of hidden world change versus a never-true memory write, the same unequal world and memory pair is possible under either event. Their distributions coincide. Cause accuracy is 50% given those two contents alone and 100% with the protected old record. The record raises optimal reward from 2.800 to 2.875 tokens by identifying when restoration is cheaper. [Memory bit](results/never_true.csv) · [Conditional ceilings](results/access.csv) · [Record comparison](results/record.csv)

## 3 · A delayed question measures information capacity

After the original inputs disappear, a fair query asks for either world or memory. The button permutation is also revealed late. Under the specified single-channel constraint the exact success ceiling with b messages is

    (16 + b − max(4 − b, 0)²) / 32, for 1 ≤ b ≤ 16.

| Distinguishable messages | Best accuracy |
|---:|---:|
| 1 | 25.00% |
| 2 | 43.75% |
| 4 | 62.50% |
| 8 | 75.00% |
| 15 | 96.875% |
| 16 | 100.00% |

The one-bit result above concerned two remaining possibilities in a single known condition. Here both inputs independently range over all four colors. Perfect performance requires all 16 combinations. Two ordinary four-valued copies achieve the bound. A world value plus an agreement bit achieves exactly 75%. The exhaustive search matched the formula at every size. [Optimal counts and sample codebooks](results/capacity.csv) · [Restricted messages](results/messages.csv)

## 4 · The proposed causal evidence has a counterexample

The null controller copies the world into Q, memory into R, and also memory into an unused duplicate. The copies carry symbols. The output simply selects a copy and applies the current button permutation. During interventions W and M stay fixed. Accuracy below is scored against their unchanged contents.

| Intervention | World accuracy | Reader accuracy |
|---|---:|---:|
| None | 100% | 100% |
| Change R to another value | 100% | 0% |
| Change Q to another value | 0% | 100% |
| Erase R to a constant | 100% | 25% |
| Erase Q to a constant | 25% | 100% |
| Change the unused duplicate | 100% | 100% |

The relevant answer followed each replacement exactly. The unused copy was perfectly decodable before manipulation and had no effect on decisions. The double dissociation identifies a causal route for each content. The result remains compatible with ordinary storage, including under all 24 response permutations. If Level 8 is defined as merely keeping separately usable copies, the null qualifies by construction. A stronger claim about treating memory as a fallible representation needs additional evidence.

## 5 · Decision and implications

All eight information and learning-support checks passed. All five criteria requiring rejection of simpler alternatives failed. They are logical checks, not 13 independent observations of cognition. Several counterexamples were predicted in the protocol. The decision concerns this measurement design. It does not rule out the emergence of the target capacity.

The [training-support calculation](results/training_support.csv) explains an important risk. When W=M, a reader rule that follows W and one that follows M give identical payoffs for all actions and all button permutations. On conflicting pairs, they predict opposite outcomes for reader correctness, 0% versus 100%. Aligned-only training cannot select the right rule from reward evidence alone.

### Proposed next question, pending review

Can a generic learner discover how a particular reader uses a possibly outdated representation, and reuse that knowledge when the reader or action mapping changes? Give both controls and learner the same input stream. Include disagreements in training, reserve new combinations for transfer, and compare against a raw copy, a reader-conditioned controller and a matched recurrent policy. Keep the delayed probe as a capacity measure. To study emergence, measure which internal information is acquired and used when the need for that information is manipulated. Define the resources and predictions of each competing mechanism before training. An unrestricted table can always reproduce finite input-output behavior.

No neural training or follow-up experiment was started.
