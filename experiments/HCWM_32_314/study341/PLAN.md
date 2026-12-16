# HCWM 3.41 | Can the agent localize a fault and protect the next task?

After the [3.40A stopping result](https://github.com/CharithL/World-model/commit/f9ad388f4d4338c7a43ef80044cf4e4a26464931) skip 3.40B. Test a minimal physical distinction. The memory register that the agent uses to store a bit and the external relay that supplies it have the same error laws. Crossing location with future reuse separates protecting memory from always protecting a shared channel. This is a deliberately limited test of functional targeting.

## What is available

One uniformly random stage fails in each episode, at .38 error per bit. The other stays at .02. The fault persists through one diagnostic decision and one goal. The agent knows which channels the next goal will reuse, with all four masks equally likely and independent of the fault. Replacing a stage with a fresh low-error stage costs .05. It can replace either stage or neither. There is no additional feedback flip. The agent never sees the location, reuse of the *faulty* component as a separate variable, hidden noise, correct counterfactual payoffs or fault labels.

The passive transcript before acquisition contains only a route mask. It is exactly matched under the two locations. An optional purchase for .025 buys eight known reference bits. One port directly writes the reference through the memory register, bypassing the external relay. The other goes through both. This ordinary repeat has identical laws for the two locations. For even model seeds port 1 is selective, for odd seeds port 2 is selective. The learner sees only the port index and resulting mismatch count. In a test-time alias control both ports pass through both stages without warning. There is no task feedback before the first decision.

In calibration task A the goal is to copy one unknown bit through the selected route after storage. The register is the actual array from which the copy is read. The external relay is upstream of that write. The learner sees success on the chosen terminal action. The held-out task B asks for the parity of two independent unknown bits passed through the same chosen route with independent bit noise. The evaluation integrates the probability of an even number of corruptions analytically. The low-level operations and parity readout are supplied. The learned decision maker selects the test and protection on the first B trial, transferring frozen single-bit predictions without rescaling them or receiving a B example.

## Acquisition and fitting

Use 40 independent fits with streams 3410000 through 3410039, each with 131,072 fresh task A episodes. Uniformly randomized exploration chooses skip or either port, then one terminal action. Count only the observed outcome for the experienced tuple. Code 0 means skip, 1–9 mean port 1 with 0–8 mismatches, 10–18 mean port 2. Routes are neither, memory, relay and both. Actions are leave alone, protect memory and protect relay. No location supervision.

Fit the conditional success table with a one-half pseudocount per binary outcome. Center its 12 route/action columns over records with empirical frequencies smoothed by one per code. Use the leading weighted singular vector to obtain one scalar per record and one loading per column. Clip predicted probabilities to [0,1]. Select the protection maximizing prediction minus fee. For each route, integrate the best predicted return over the learned record distribution conditional on each port, subtract the purchase price and choose the highest value including skip. Ties favor lower indices. Probe identity and meaning are absent from model inputs except for the experienced button index. The one-dimensional bottleneck, masks, planner and reference access are supplied.

## Preflight and comparisons

Before training, integrate the exact likelihood of every possible packet and the actual payoff law. An n-bit parity succeeds with probability (1+[(1−2m)(1−2e)]^n)/2 under the selected error rates. Verify that ordinary packets have identical distributions and that the alias offers zero net optional value. Require more than .01 token (one point) of mean paid opportunity on both A and B. Set the primary threshold at half the exact B gain over optimal passive action. There is no further learning after the decision in each episode. There is no separate future information value beyond the next goal.

Evaluate all eight equally weighted combinations of location and route for every fit. Exact expectation includes all skips, errors, fees and possible packet counts. Retain paired per-seed and per-cell values. The correct action protects the faulty stage when reused and chooses no protection otherwise.

- Compare with the optimal no-test decision and the exact ideal with voluntary acquisition. Also evaluate always skipping with the trained no-test row.
- Fit a direct table using the same counts and planner without rank reduction. Also use the learned purchases but choose the terminal action after averaging predictions across routes. This last comparison retains route cues implicit in the acquisition decision.
- Remove selective information by routing both tests through both stages at evaluation. Keep purchases unchanged.
- A passive observer gets the same acquired record and fitted readout. Charge the same costs. Require exact agreement. This checks the readout and exposes limits on attributing performance to agency alone.

## Decisions

One point is .01 token. Use paired one-sided t tests across the 40 independent training sets at .05 with nominal two-sided 95% intervals. The primary is mean net B reward above ideal skip by more than half the B opportunity. Gate seven secondaries on this test and Holm-correct them as one family. Four require more than 75% correct first actions for each of internal/external crossed with shared/private, averaging over the other stage's reuse. Three require positive net advantages over the alias, direct table and route-averaged control. Exact zero-variance contrasts use the strict inequality. Functional targeting requires primary, four correct-action tests, alias superiority, invariant checks and byte replay. A separate claim of superiority to the simple table requires that comparison to pass.

If targeting succeeds, advance to 3.42 to intervene on the scalar and hold out route combinations. If it fails, stop this sequence and diagnose the failure. Successful targeting can result from context inference with supplied structure. It cannot establish independent discovery of the self/world boundary.

## Restart

From experiments/HCWM_32_314 on hcwm-23 follow [WORKFLOW.md](../WORKFLOW.md). Verify the latest remote tree against the local version before any execution. Install the pinned requirements. Check `sha256sum -c study341/protocol.sha256` and run `bash study341/run.sh study341/results` in a fresh directory. Publish and verify all results including misses before clean replay and record the comparison.
