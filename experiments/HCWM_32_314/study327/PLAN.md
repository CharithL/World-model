# HCWM 3.27 | Does selection for survival favor tracking the active controller?

3.26 improved with additional historical records. Test the different hypothesis that ordinary survival gives too little incentive to learn which body controls the consequences. Use a matched evolutionary experiment. Publish and verify the plan and code first. Preserve all results before starting a replay.

## Design and boundary

Keep the same 24 frozen bodies with four training and eight held-out pairs, fresh episodes, the transfer tasks, mask split and .25 and .04 switching rates. Reuse only the base payoff regression from 3.26. No fitted selector or known route enters the inherited policy. Give each population the same two channel predictions. Selection evolves a linear comparison of 414 inherited coefficients. Its sign selects a channel. The final command follows the higher predicted value in that channel. This is selection over one part of a supplied architecture. It does not evolve the underlying nervous system or give the agent persistent internal memory.

Use two information conditions. In the first, use the original 3.26 comparison features with the last 90 record coefficients masked. In the second, use all long-record features. Scale each coordinate by its training root mean square. All genomes start from new independent standard normal draws shared across matched conditions. No training target, controller identity, counterfactual outcome or hazard indicator is available to a genome.

## Selection pressure

Each life is a sequence of up to 32 independent simulated decision episodes. Each has 16 observations and a query. The state that carries across episodes is energy. Start at 24 units. A random incentive requests a positive or negative answer or check. A match earns one unit, a miss costs three. Depletion ends the life, counting the last decision. The only fitness is mean lifespan over 64 shared lives per generation.

- Ordinary survival uses the basic costs.
- Targeted survival adds eight units of loss for a miss on an episode where the two bodies favor opposite interventions for that event.
- Placebo survival uses the same number of high-cost flags permuted within each sampled task and event. A flag affects survival only on a miss. This matches hazard prevalence, not necessarily realized energy loss.

The environment uses hidden outcomes to place extra pressure deliberately. This is an experimental intervention, not a spontaneous ecology. Within each of eight evolution seeds match every population's initial genes, fitness streams, mutation draws and tie breakers. Run 48 generations with 32 genomes per population. Eight elites each produce a copy and three descendants with independent probability .15 of mutation per coefficient, additive normal SD .40. Choose the top genome in the final generation using that generation's fitness only. No test-based selection. Preserve all terminal genomes, all fitness scores, selected weights and seed means.

## Evaluation

Use the same eight held-out pairs and 65,536 fresh decision episodes across policies. Compare opposite-order intervention accuracy for all four task and event combinations, balanced across both stake signs. Also measure channel identification and mean lifespan on 512 common 32-decision draws per test pair under ordinary and targeted costs. Use identical draws across conditions, including an unselected initial genome, the fixed 3.26 counter and a known-route diagnostic. Training identities never enter the policy. The known-route comparator is scored separately.

Average the four opposite-order endpoints equally within each seed and pair. For each memory condition compare targeted selection to ordinary and placebo selection and to the initial genome. For both baselines require lower bounds over +.02 on opposite-order accuracy and above zero for lifespan under targeted test costs. Require a positive gain over the initial genome in opposite-order accuracy too. Use nominal 95% paired t intervals separately over the eight pair averages and the eight seed averages. Require both sets of bounds, positive mean targeted-minus-placebo gains on all four endpoints, and no pooling of the two memory conditions for a claim of a general selection benefit. The two views share data. They are robustness checks, not independent experiments. Absolute performance and individual event scores are descriptive. Report all failures. These tests cannot establish independent reflection.

Run from experiments/HCWM_32_314 with 'JOBS=4 bash study327/run.sh study327/results'. Replay with JOBS=3 into study327/replay. Compare all saved hashes. The protocol lists the inputs including the archived 3.26 base regression.
