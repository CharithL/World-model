# Can an untrained biological-style network acquire object identity, transformation and dynamics representations on its own?

### A focused investigation, December 2026

**Question.** How can an initially untrained, biological-style neural network autonomously acquire internal representations of environmental transformations and dynamics, without being explicitly programmed with object identities, tracking algorithms or physical laws?

**How this memo relates to the earlier review.** The systematic review concluded that predictive and temporal-sequential representation is defensible under local learning, that explicit causal representation is not established, and that the missing mechanism is a locally learnable representation of the difference between what happened and what the agent did. This memo takes the narrower question that conclusion implies: what would it take for object identity, transformation operators and dynamics to be acquired rather than built in, and what does the evidence actually show?

**Evidence standard.** Every named publication below was checked against a Crossref record, an index record, or both. Where the two disagree the disagreement is stated. No numerical result is quoted that was not present in an abstract or metadata record retrieved during this search. Claims are pitched at the level the retrieved record supports: for most items that is the title and abstract, not the methods or the effect sizes. Four items are preprints and are flagged as such. The verification table in section 10 lists what was and was not confirmed.

---

## 1. Decomposing the question

"Acquire representations of environmental transformations and dynamics" bundles six capacities that are learned, in biology and in machines, by different means and at different rates. Treating them as one target is the main source of overclaiming in this literature.

**Table 1.1 — Six capacities, and what each would require.**

| Code | Capacity | What must be represented | Observable signature |
|---|---|---|---|
| P1 | Individuation | A partition of the input into units that persist as units | Same unit continues to be addressed across frames |
| P2 | Identity | A correspondence between units at different times | Correct re-identification after occlusion or crossing |
| P3 | Tracking | Identity under motion, including unseen motion | Prediction of a hidden trajectory |
| P4 | Transformation | An operator that maps one view of a unit to another | Generalisation to unseen compositions of operators |
| P5 | Dynamics | How units change state as a function of state and interaction | Extrapolation to a new dynamical regime |
| P6 | Autonomy | The above without labels, supervision or hand-written rules | Same performance when the named signal is removed |

P1 and P2 are routinely conflated. Individuation can be learned as a clustering problem on a single frame; identity cannot be learned from a single frame at all, because it is a relation across time and the data contain no label saying which relatum is which. This is the crux of the whole question and section 3 makes it precise.

**"Without explicit programming" is not "without constraint".** Every system reviewed here is built from five kinds of constraint, and the interesting empirical question is which kinds are doing the work:

1. a hard-coded algorithm (a tracker, a physics engine);
2. an architectural prior (convolutional locality, a fixed number of slots, recurrence, attractor dynamics);
3. an objective (prediction, temporal coherence, slowness, contrastive discrimination);
4. a data regime (passive video, active movement, occlusion-heavy curricula, paired views);
5. innate wiring (in the biological case).

No system reviewed here reaches P1–P5 with none of 1–5. The defensible claim is therefore conditional: these representations can emerge when the constraint is moved out of the algorithm and into architecture, objective, or data regime, and the evidence is strongest where the constraint is temporal structure rather than labels. Whether a biological network's constraints are of the same kind is a separate, partly open question.

---

## 2. What has actually been demonstrated

The evidence divides sharply by capacity. Nothing below should be read as a demonstration of P1–P5 jointly from raw input under local learning; section 2.6 states that gap explicitly.

### 2.1 Slowness and temporal coherence produce invariance and spatial codes

Slow feature analysis is the cleanest existence proof that an unsupervised objective can extract invariant and selectively tuned representations from temporal structure alone. The original formulation learns functions whose outputs vary as slowly as possible over time and recovers invariance to transformations present in the input ([Wiskott & Sejnowski 2002](https://doi.org/10.1162/089976602317318938)). Applied to simulated navigation, slowness plus sparseness yields place-, head-direction- and spatial-view-like cells ([Franzius et al. 2007](https://doi.org/10.1371/journal.pcbi.0030166)), and hierarchical slowness models reproduce place-field properties ([Schönfeld et al. 2015](https://doi.org/10.3389/fncom.2015.00051)).

Two things follow. First, P4-type invariance is achievable without labels. Second, and less often noticed, the theory has been worked out for input signals generated by a transformation group acting on a template, which is exactly the mathematical object P4 asks for ([Sprekeler & Wiskott 2011](https://doi.org/10.1162/NECO_a_00072)). That is a theory of when a transformation-based representation is recoverable, not a demonstration that a spiking network recovers it. SFA itself is an eigendecomposition, not a local rule; the biologically plausible versions are approximations whose equivalence to the batch solution is not established by these papers.

### 2.2 Temporal contiguity reshapes invariance in cortex

The strongest biological evidence that unsupervised temporal structure drives transformation tolerance comes from inferior temporal cortex. Altering the temporal contiguity of visual experience produced specific changes in position tolerance in IT neurons, an effect the authors call unsupervised temporal slowness learning ([Li & DiCarlo 2008](https://doi.org/10.1126/science.1160028)). The same laboratory reported rapid reshaping of size-invariant object representation ([Li & DiCarlo 2010](https://doi.org/10.1016/j.neuron.2010.08.029)), and a single-neuron plasticity model driven by temporal continuity predicted human behavioural changes from unsupervised visual experience ([Jia et al. 2021](https://doi.org/10.7554/eLife.60830)).

This is evidence for P4 in a biological network, with two limits. The transformation manipulated is a small set of image-plane changes, not an arbitrary group. And the readout is neuronal tolerance plus behaviour, not a representation of the operator that could be composed with a new one. A network can become tolerant to a transformation without representing it.

A hierarchical network trained on temporal correlation, rather than on labels, learns invariant object recognition ([Lessmann & Würtz 2014](https://doi.org/10.1016/j.neunet.2014.02.011)), which shows the same principle in a model built for the purpose. It does not show that the invariant is a transformation representation.

### 2.3 Object permanence can emerge from a temporal objective

Two in-silico results are directly relevant to P2 and P3. A self-supervised objective defined on temporal coherence of a memory, fitted as a Markov walk over a space-time graph of memories and requiring neither annotation nor assumptions about object dynamics, produced representations that localise objects under occlusion ([Tokmakov et al. 2022](https://doi.org/10.48550/arXiv.2204.01784), preprint). This is the closest existing result to "object permanence without being programmed with object permanence", and it is a preprint whose claims have not been independently replicated to my knowledge.

More striking for the present question, a comparison of architectures trained to predict masked regions in natural videos found that models predicting in a learned representation space showed sensitivity to object permanence and shape consistency under a violation-of-expectation test, whereas pixel-space video prediction and multimodal language models performed closer to chance ([Garrido et al. 2025](https://doi.org/10.48550/arXiv.2502.11831), preprint). If that holds, the locus of the prior is the metric in which prediction is scored, not only the architecture. It also means "a video-prediction model learns physics" is false as stated: which video-prediction model matters.

A robot study trained a convolutional model during self-exploration to learn the visual consequences of its own movements, and reported both discrimination of self-generated from other-generated change and an enhanced internal visual representation where objects were hidden by the robot's own body ([Lang et al. 2018](https://doi.org/10.1109/DEVLRN.2018.8761015)). That is P2-like persistence and a self/other distinction acquired through action, in a developmental-robotics setting with a small domain.

### 2.4 Object-centric and intuitive-physics systems learn structure, with help

Self-supervised location-and-identity tracking systems built on dorsal/ventral-inspired architectures handle object tracking and permanence benchmarks better than prior vision systems ([Traub et al. 2022](https://doi.org/10.48550/arXiv.2205.13349), preprint). The architectural debt is explicit in the design: separate what/where pathways and an object slot structure.

Intuitive-physics learning in a deep model inspired by developmental psychology, evaluated with a violation-of-expectation dataset, is the clearest demonstration that a network can acquire prediction-relevant physical regularities without a physics engine ([Piloto et al. 2022](https://doi.org/10.1038/s41562-022-01394-8)). Predictive learning has also been reported to yield three-dimensional object perception ([Day et al. 2026](https://doi.org/10.1111/desc.70218)); the published title differs from the indexed earlier title "Learning 3D object-centric representation through prediction", and the record should be read under its published title.

World models learned from pixels now solve over 150 control tasks with one configuration ([Hafner et al. 2025](https://doi.org/10.1038/s41586-025-08744-2)). This is the strongest engineering evidence that a learned dynamics model can substitute for a programmed one. It is not evidence for autonomy in the present sense: the model is trained with a reward signal in an interactive loop and by backpropagation through time, and the evaluation is task return, not the structure of the learned representation.

### 2.5 Biological priors are not a blank slate

The developmental and comparative literature constrains how much of P1–P5 can be attributed to learning. Infants discriminate physical events at ages well before extensive experience ([Baillargeon 1987](https://doi.org/10.1037/0012-1649.23.5.655)), pupillometric evidence extends object-permanence sensitivity into the first year ([Mayer & Liszkowski 2025](https://doi.org/10.1016/j.jecp.2024.106060)), and the core-knowledge framework treats object representation as an early-emerging system rather than an induction from data ([Spelke & Kinzler 2006](https://doi.org/10.1111/j.1467-7687.2007.00569.x)). Reviews of infant physics argue that object, substance and number knowledge have distinct early signatures ([Hespos & vanMarle 2011](https://doi.org/10.1002/wcs.157)).

Controlled rearing in chicks, which removes much of the visual diet, still finds object permanence ([Prasad et al. 2019](https://doi.org/10.1111/desc.12796)), one-shot view-invariant object representations ([Wood & Wood 2020](https://doi.org/10.1016/j.cognition.2020.104192)), and one-shot object parsing ([Wood & Wood 2021](https://doi.org/10.1037/xge0001043)). Deep networks trained on the same chick rearing data have been compared with the chicks' recognition development ([Pandey et al. 2024](https://doi.org/10.1371/journal.pcbi.1012600)), which is the right kind of comparison and does not by itself settle whether the chicks' capacity is learned or innate.

The interpretation that survives is not "everything is innate" or "everything is learned". It is that a network with no object prior at all is the wrong model of the biological case, so a demonstration that a prior-free network fails would not show that biological networks cannot do it, and a demonstration that a richly structured network succeeds would not show that the structure was acquired.

### 2.6 The joint gap

No study located here trains a single initially untrained network, under biologically plausible local learning, to acquire P1–P5 jointly from raw sensory input without hand-specified object slots, tracking rules or physical laws, and then tests all five on held-out compositional cases. The nearest approaches each hold one capacity fixed: slowness models fix the objective and test invariance; object-centric models fix slot structure and test tracking; world models fix the task and test return; developmental models fix the paradigm and test looking-time signatures.

Two further results sharpen the gap rather than filling it. A violation-of-expectation benchmark for explanatory physical events exists and is used to test models on physical understanding rather than prediction accuracy alone ([Dai et al. 2023](https://doi.org/10.1109/ICCV51070.2023.00369)), which matters because a model can predict well while representing the wrong physical variables. And predictive-coding models have been shown to detect novelty at different levels of a representation hierarchy ([Li & Tang 2025](https://doi.org/10.1162/neco_a_01769)) and to benefit from feedback under noise and adversarial attack ([Alamia et al. 2023](https://doi.org/10.1016/j.neunet.2022.10.020)); both are components a permanence mechanism could use, neither is a permanence mechanism.

---

## 3. Why identity and dynamics are not in the data

The gap in 2.6 is not only an engineering shortfall. There is a formal reason why "autonomously acquire representations of object identity and dynamics" cannot mean "recover the true objects and laws from observations", and stating it changes what counts as success.

### 3.1 Setup

Let observations be \(o_t \in \mathbb{R}^n\), a latent set \(z_t = \{z_t^1,\dots,z_t^K\} \cup \{c_t\}\) of object states plus context, an observation map \(g\), per-object dynamics \(f_k\), interactions \(h_{jk}\), and an agent-induced frame change \(T^{self}_{\alpha_t}\):

\[
o_t = g\big(T^{self}_{\alpha_t} z_t\big) + \varepsilon_t, \qquad
z_{t+1}^k = f_k(z_t^k, a_t) + \sum_{j \neq k} h_{jk}(z_t^k, z_t^j).
\]

An unsupervised learner minimises a prediction or coherence loss \(L\) over \(g, f, h\) and the inferred \(z_{1:T}\). Nothing in \(L\) refers to objects.

### 3.2 Identity is a relation, not a latent coordinate

Object identity is not a property of a slot; it is an equivalence relation over time slices. Any labelling of slots is an equally good solution of the same loss, because the loss depends on \(z_t\) only through \(g\), and relabelling slots together with the corresponding permutation of \(f\) and \(h\) leaves \(L\) unchanged. Formally, for any permutation \(\pi\) of slot indices, \((z, f, h)\) and \((\pi z, \pi f \pi^{-1}, \pi h \pi^{-1})\) are observationally equivalent.

So a network cannot discover that slot 3 at time \(t\) "is the same object" as slot 1 at time \(t+1\). It can only discover a grouping under a persistence criterion it already applies. The criterion can be temporal continuity, feature similarity, spatiotemporal smoothness, or predicted-trajectory coherence. Each criterion induces a different identity relation, and the training loss typically cannot distinguish them, because the criteria agree on the training distribution and disagree only on critical cases such as crossing trajectories, feature swaps and long occlusions.

This reframes the target. What can be learned autonomously is a grouping that is predictive. Whether that grouping coincides with object identity as biology uses the term is an empirical question, answerable only with critical trials designed so that competing persistence criteria diverge.

The developmental literature is consistent with this reading rather than with a single stored object concept: graded-representation accounts explain infant successes and failures in permanence tasks as a function of the strength of an active representation rather than as presence or absence of a concept ([Munakata et al. 1997](https://doi.org/10.1037/0033-295X.104.4.686)), and reviews of infants' object knowledge argue that object-file and tracking accounts leave important cases unexplained ([Carey & Xu 2001](https://doi.org/10.1016/S0010-0277(00)00154-2)).

### 3.3 Transformation is confounded with self-motion

The second obstruction is specific to transformations and dynamics. What is observed between two frames is a composite:

\[
T^{obs}_{t \to t+1} \;=\; T^{self}_{\alpha_t} \circ T^{obj}_{\theta_t} \circ T^{world}_{\psi_t},
\]

the product of the agent's own frame change, the object's change, and world-level change. The learner sees only the product. The map from the triple to the product is not injective: a scene in which the world moves and the agent is still is observationally equivalent, given passive vision, to one in which the world is still and the agent moves. Decomposing the composite therefore requires an independent estimate of at least one factor, or a statistical asymmetry between factors.

Biology supplies exactly such independent estimates. Efference copy and proprioception give the agent a measurement of its own movement; saccades move the whole retinal image coherently while object motion does not; pursuit keeps an object stable while the background slips. These are not labels for object identity, but they are labels for one factor of the composite, which is enough to break the symmetry.

This is the sharpened version of the missing mechanism identified in the earlier review. There, the gap was an action-relative prediction error. Here it is the more specific requirement: a signal that identifies which part of an observed change is due to the observer, because without it the object's transformation and the world's dynamics are not separately identifiable from passive input.

### 3.4 When the gauge can be reduced

Four constraints appear in the literature under different names and each removes part of the ambiguity:

- **C1 temporal nonstationarity.** Time-contrastive learning identifies the mixing in nonlinear ICA when the distribution of latent variables changes across time segments ([Hyvärinen & Morioka 2016](https://doi.org/10.48550/arXiv.1605.06336), preprint). This identifies the coordinate system, not the objects.
- **C2 sparsity of dependence.** If each latent depends on few others and few actions, the graph of dependences is identifiable in some settings. This is a condition on the world, not something the learner can verify from the inside.
- **C3 observed action or efference copy.** Anchor one factor of the composite in 3.3. This is the only constraint that addresses the transformation confounding directly.
- **C4 objectness prior.** Locality, common fate, and a bounded number of spatially compact slots restrict the hypothesis class so that the surviving permutation group is small and aligned with image structure.

C1–C4 do not remove the permutation symmetry of 3.2; they shrink the set of admissible \(g\). The residual symmetry is benign for permutation-invariant readouts and fatal for identity claims, which is why the identity question has to be tested behaviourally with critical trials rather than by probing a slot index.

```mermaid
flowchart LR
  A[untrained network] --> B[objective: prediction or temporal coherence]
  A --> C[architecture: locality, slots, recurrence]
  A --> D[data regime: passive, active, occluded]
  B --> E[invariant features]
  C --> F[individuation]
  D --> G[paired views and self-motion]
  E --> H[transformation tolerance]
  F --> I[tracking candidates]
  G --> J[factored operators]
  I --> K[identity only up to a persistence criterion]
  J --> L[dynamics separable from self-motion]
  H --> M[P4 partial]
  K --> N[P2/P3 conditional]
  L --> O[P5 conditional]
```

The diagram is the argument: every arrow into P2, P4 and P5 passes through a constraint that is not in the raw data.

---

## 4. Candidate mechanisms and their status

**Table 4.1 — Mechanisms that could supply the missing constraints.**

| Mechanism | Capacity targeted | Closest verified evidence | Status |
|---|---|---|---|
| Slowness / temporal coherence | P4, P1 | [Wiskott & Sejnowski 2002](https://doi.org/10.1162/089976602317318938); [Franzius et al. 2007](https://doi.org/10.1371/journal.pcbi.0030166) | Model-level, batch solution, not local |
| Temporal contiguity in sensory cortex | P4 | [Li & DiCarlo 2008](https://doi.org/10.1126/science.1160028); [Jia et al. 2021](https://doi.org/10.7554/eLife.60830) | Biological experiment, narrow transformation set |
| Memory coherence | P2 | [Tokmakov et al. 2022](https://doi.org/10.48550/arXiv.2204.01784) | Preprint, unreplicated |
| Representation-space prediction | P2, P5 | [Garrido et al. 2025](https://doi.org/10.48550/arXiv.2502.11831) | Preprint, comparison of architectures |
| Object slots plus pathways | P1, P2, P3 | [Traub et al. 2022](https://doi.org/10.48550/arXiv.2205.13349) | Preprint, architecture carries the prior |
| Violation-of-expectation training and testing | P5 | [Piloto et al. 2022](https://doi.org/10.1038/s41562-022-01394-8); [Dai et al. 2023](https://doi.org/10.1109/ICCV51070.2023.00369) | Model plus benchmark |
| Self-generated movement | P2, P6 | [Lang et al. 2018](https://doi.org/10.1109/DEVLRN.2018.8761015) | Single robot study, small domain |
| Learned world model | P5 | [Hafner et al. 2025](https://doi.org/10.1038/s41586-025-08744-2) | Strong engineering, not autonomous in the required sense |
| Predictive position coding | P3, P4 | [Hogendoorn et al. 2018](https://doi.org/10.1016/j.neuroimage.2017.12.063) | Human EEG, not learning |
| Simulation-based physical inference | P5 | [Battaglia et al. 2013](https://doi.org/10.1073/pnas.1306572110); [Fischer et al. 2016](https://doi.org/10.1073/pnas.1610344113); [Schwettmann et al. 2019](https://doi.org/10.7554/eLife.46619) | Human behavioural and neural evidence for physical variables, not for their acquisition |

Three entries deserve comment because they are often cited as if they settled the acquisition question.

Simulation-based accounts of physical scene understanding ([Battaglia et al. 2013](https://doi.org/10.1073/pnas.1306572110)) posit an engine, learned or innate, whose parameters are inferred. Neural evidence for mass representations invariant across scenes ([Schwettmann et al. 2019](https://doi.org/10.7554/eLife.46619)) and for a network engaged by physical inference ([Fischer et al. 2016](https://doi.org/10.1073/pnas.1610344113)) shows that physical variables are represented. Neither shows how a network that lacks them would acquire them, and the engine hypothesis is compatible with the variables being innate.

Predictive coding of object position ahead of moving objects ([Hogendoorn et al. 2018](https://doi.org/10.1016/j.neuroimage.2017.12.063)) shows extrapolation in human vision. Extrapolation is consistent with a learned dynamics model and with a fixed motion prior; the study does not discriminate.

World models ([Hafner et al. 2025](https://doi.org/10.1038/s41586-025-08744-2)) demonstrate that learned dynamics can be good enough to plan with. They do not demonstrate identification of objects or of transformation operators, and the training signal includes reward.

---

## 5. Counter-evidence and the confounds that matter

**Nativist constraint.** If object representation is early-emerging and survives impoverished rearing ([Spelke & Kinzler 2006](https://doi.org/10.1111/j.1467-7687.2007.00569.x); [Prasad et al. 2019](https://doi.org/10.1111/desc.12796); [Wood & Wood 2020](https://doi.org/10.1016/j.cognition.2020.104192)), then the biological case may not be one of acquisition at all. A model that requires no object prior is then not a model of the chick or the infant. This cuts against using biological competence as evidence for learnability, and it cuts equally against using a structured network's success as evidence that structure was learned.

**Behaviour is not representation.** A network can pass a permanence test by predicting the next frame well without representing an occluded object. The violation-of-expectation paradigm is a partial remedy, which is why the benchmark work matters ([Dai et al. 2023](https://doi.org/10.1109/ICCV51070.2023.00369)), but violation of expectation is itself a behavioural signature compatible with several internal mechanisms.

**Prediction accuracy is not physical understanding.** The architecture comparison in [Garrido et al. 2025](https://doi.org/10.48550/arXiv.2502.11831) is the most useful negative result available: pixel-space predictors and text-reasoning models did not show the effect that representation-space predictors did. A single architecture family producing the signature is a warning that the signature depends on the predictor's metric, not that physics has been acquired.

**Tolerance is not transformation.** The IT results ([Li & DiCarlo 2008](https://doi.org/10.1126/science.1160028); [Li & DiCarlo 2010](https://doi.org/10.1016/j.neuron.2010.08.029)) show invariance developing from temporal statistics. Invariance is the observable consequence of a transformation representation, not the representation: a unit can be invariant without the system being able to apply the transformation to a new object.

**Local learning remains unshown at this scale.** SFA is not a local rule; predictive-coding networks trained with local errors exist but the object-permanence and intuitive-physics results above come from backpropagation-trained models. So even where P1–P5 are approached, the biologically plausible learning requirement is usually dropped.

**Underdetermination is not refuted by success.** A model that tracks objects under occlusion on a benchmark may be applying a continuity criterion that fails on crossing trajectories or feature swaps. Benchmark success constrains the criterion weakly. Only critical trials that separate criteria do.

---

## 6. A minimal formal proposal

The following is a specification of what a network would have to compute for the question to have an affirmative answer, not a claim that any existing network does.

**State and binding.** A set of slots \(s_t^k\), an assignment matrix \(A_t \in [0,1]^{N \times K}\) mapping input locations to slots, and a per-slot content \(c_t^k\). Individuation is the map \(o_t \mapsto (A_t, c_t)\).

**Transformation operators.** A learned operator \(T_\theta\) acting on slot content, with composition \(T_{\theta_1} T_{\theta_2}\) required to be approximated by some \(T_{\theta_3}\) in the same family (closure), and identity element approximated by zero displacement. Closure and invertibility are the properties that make a set of learned operators a representation of transformations rather than a set of unrelated predictors.

**Dynamics.** \(c_{t+1}^k = f_\phi(c_t^k, a_t) + \sum_j h_{\psi}(c_t^k, c_t^j)\), with \(f\) shared across slots. Sharing is what forces a slot to carry object-intrinsic state rather than object-specific quirks.

**Objective.** A composite of prediction in representation space, temporal coherence of slot content, and a sparsity penalty on \(A_t\) and on the interaction terms:

\[
L = \mathbb{E}\Big[ \big\| \phi(o_{t+1}) - \hat\phi_{t+1} \big\|^2 + \lambda_1 \sum_k \| c_{t+1}^k - c_t^k \|^2 + \lambda_2 \|A_t\|_1 + \lambda_3 \sum_{j \neq k} \| h_{jk} \| \Big].
\]

**What each term buys, and what it cannot buy.** The first term fits the composite operator of 3.3 and therefore cannot separate its factors. The second implements a continuity criterion and therefore fixes one identity relation among several. The third and fourth reduce the admissible hypothesis class but do not identify objects. Nothing in \(L\) supplies an estimate of \(T^{self}\). That has to enter as an observed variable \(a_t\) or an efference-copy channel \(e_t\), or as an architectural asymmetry in which one factor is constrained to act globally on the frame.

**Prediction of the framework.** If the argument is right, adding an efference-copy channel should improve transfer of transformation composition and dynamics to new self-motion regimes, while leaving performance on the training distribution nearly unchanged. If added channels improve training-distribution performance but not transfer, the channel is acting as extra capacity rather than as an identifying constraint.

---

## 7. A falsifiable experiment

The design manipulates the identifying signal, not the pixels.

### 7.1 Conditions

All four conditions see byte-identical frame sequences in the same order, generated by replaying a fixed corpus of environments. Only the auxiliary channel differs.

**Table 7.1 — Conditions.**

| Condition | Frames | Action channel | Pairing channel | Purpose |
|---|---|---|---|---|
| A passive | corpus | none | none | baseline autonomy claim |
| B efference | corpus | true self-motion | saccade-like paired views | full constraint set |
| C scrambled efference | corpus | time-shuffled within episode | saccade-like pairs, shuffled | isolates the identifying content of the signal |
| D paired only | corpus | none | true saccade-like pairs | separates pairing from action |

The frame-level observational distribution is identical across A–D by construction, so any difference is attributable to the auxiliary structure. C is the critical control: it has the same channel dimensionality and the same marginal statistics as B but no longer identifies which change is self-caused.

### 7.2 Agents

Two implementations, parameter- and compute-matched within each pair.

Minimal: a slowness objective over a convolutional hierarchy with competitive normalisation, a predictive-coding layer for the prediction term, and a recurrent attractor module for persistence. Trainable with local Hebbian and error-driven updates only.

Research-grade: a rate or spiking network with three-factor plasticity, separate dorsal-like and ventral-like streams, and a slot bottleneck; same losses, same data, matched parameter count and wall-clock budget.

A backpropagation-trained reference of the same capacity is included as a ceiling, not as a claim about biology.

### 7.3 Tests

**T1 identity through occlusion.** Objects disappear behind an occluder for a variable gap. Metric: area under the curve of a linear decoder for the occluded object's position as a function of gap, with a permutation control in which the representation is shuffled across trials.

**T2 transformation composition.** Train on single transformations, test on held-out compositions (translate then rotate then scale). Metric: normalised error of applying the composed operator to a held-out object, and the rate at which the composed operator is closer to the true composition than to either constituent.

**T3 dynamics transfer.** Train in a dynamical regime, test in a regime changed only while the object is occluded (for example a changed effective gravity or mass). Metric: transfer ratio, defined as test error in the changed regime divided by test error in the original regime, relative to the same ratio for a model retrained in the changed regime.

**T4 operator factorisation probe.** Linear probe from slot content to the true transformation parameters and to the true self-motion parameters. Metric: difference in \(R^2\) between the two probes, which should be near zero if the composite is represented but positive if factors are separated.

**T5 criterion dissociation.** Two networks trained with different persistence criteria (continuity versus feature similarity) but equal training loss. Test on crossing trajectories and feature swaps. Metric: dissociation index, the difference in identity judgements on critical trials, conditional on equal in-distribution loss.

### 7.4 Predictions and what would refute the framework

Predictions: B exceeds C on T2, T3 and T4; B and C are similar on T1, because continuity suffices for persistence; A fails T2–T4; D is intermediate on T2; T5 shows a dissociation with equal in-distribution loss.

Refutation conditions, stated in advance. If C matches B on T2–T4, the efference-copy claim is false and the identification must come from data statistics alone. If A matches B on all tests, the auxiliary channel is unnecessary and the autonomy claim is stronger than argued here. If all conditions fail on T1 even with recurrence, the failure is in the training signal or the architecture rather than in identifiability, and the framework's diagnosis is unsupported rather than refuted.

### 7.5 Power, ablations and reproducibility

Ten seeds per condition, pre-registered primary endpoint T4 with alpha 0.05 and Bonferroni correction across the five tests, and a target effect size of 0.8 standard deviations, which for ten seeds gives adequate power for the predicted direction. Ablations: remove the slowness term; remove competitive normalisation; remove recurrence; shuffle temporal order within episodes; remove the occlusion curriculum; and lesion the efference channel at test only, which separates learning from use.

Release the frame corpus, the exact episode order, code for both agent families, seeds, and a compute log. The frame corpus sharing across conditions is the reproducibility-critical element: without it the conditions are not matched.

---

## 8. Ranked open problems

1. **Identify a persistence criterion from data.** Is there a self-supervised signal that selects among continuity, feature similarity and trajectory coherence, rather than presupposing one? No study located here tests this.
2. **Learn transformation operators with closure.** Existing work learns invariance or a predictor. Whether a network can learn a closed, composable family of operators under local rules is untested.
3. **Efference-gated factorisation.** The experiment in section 7 has not been run in the form specified, to my knowledge, in any species of model.
4. **Local-rule object permanence.** The permanence results are from backpropagation-trained models. A local-rule demonstration is missing.
5. **Object identity without slot indices.** A readout that is invariant to slot permutation yet supports identity judgements across occlusion.
6. **Dynamics identification under partial observation.** Current world models are evaluated on return, not on recovery of the interaction structure.
7. **Distinguishing innate priors from acquired ones in animals.** Controlled rearing constrains the diet but not the wiring; the two are confounded in every study reviewed.
8. **Critical-trial benchmarks for identity.** Benchmarks measure tracking accuracy; they rarely include trials on which competing persistence criteria diverge.

---

## 9. Verdict

An initially untrained network can acquire transformation tolerance and a good deal of apparent permanence from temporal structure alone; that much is supported by slowness models and by the IT plasticity results. It can acquire predictive sensitivity to physical regularities well enough to pass violation-of-expectation tests, at least when prediction is scored in a learned representation space. What it has not been shown to do, under local learning and without slot or pathway priors, is acquire object identity, tracking and dynamics jointly in a form that transfers compositionally.

The reason is not only engineering. Identity is a relation fixed by a persistence criterion, and prediction error does not select among criteria; transformation and dynamics are confounded with self-motion in passive observation, and only an independent estimate of one factor separates them. The missing mechanism is therefore narrower and more specific than "more data" or "better architecture": it is an efference-copy or action channel that identifies the observer's contribution to observed change, together with a persistence criterion whose consequences are tested on critical trials. Both are biologically available. Neither has been shown to be sufficient.

---

## 10. Verification table

**Table 10.1 — Core records checked.**

| Record | Checked against | Result |
|---|---|---|
| Wiskott & Sejnowski 2002 | Crossref | title, year, journal confirmed |
| Franzius et al. 2007 | Crossref | title, year, journal confirmed |
| Sprekeler & Wiskott 2011 | Crossref | title, year, journal confirmed |
| Schönfeld et al. 2015 | Crossref | title, year, journal confirmed |
| Metka et al. 2018 | Crossref | title, year, journal confirmed |
| Li & DiCarlo 2008 | Crossref plus abstract | confirmed; abstract retrieved |
| Li & DiCarlo 2010 | Crossref | title, year, journal confirmed |
| Jia et al. 2021 | Crossref | title, year, journal confirmed |
| Lessmann & Würtz 2014 | Crossref | title, year, journal confirmed |
| Munakata et al. 1997 | Crossref | title, year, journal confirmed |
| Carey & Xu 2001 | Crossref | title, year, journal confirmed |
| Baillargeon 1987 | Crossref | title, year, journal confirmed |
| Mayer & Liszkowski 2025 | Crossref | year recorded as 2025 by Crossref, 2024 in the DOI string |
| Hespos & vanMarle 2011 | Crossref | title, year, journal confirmed |
| Spelke & Kinzler 2006 | Crossref | Crossref issue year 2006; often cited as 2007 |
| Prasad et al. 2019 | Crossref | title, year, journal confirmed |
| Wood & Wood 2020, 2021 | Crossref | both confirmed |
| Pandey et al. 2024 | Crossref | title, year, journal confirmed |
| Battaglia et al. 2013 | Crossref | title, year, journal confirmed |
| Fischer et al. 2016 | Crossref | title, year, journal confirmed |
| Schwettmann et al. 2019 | Crossref | title, year, journal confirmed |
| Piloto et al. 2022 | Crossref plus abstract | confirmed; abstract retrieved |
| Day et al. 2026 | Crossref plus index | published title differs from indexed earlier title; both recorded |
| Lang et al. 2018 | Crossref plus abstract | confirmed; abstract retrieved |
| Hafner et al. 2025 | Crossref plus abstract | confirmed; abstract retrieved |
| Dai et al. 2023 | Crossref | title, year, venue confirmed |
| Li & Tang 2025 | Crossref | title, year, journal confirmed |
| Hogendoorn et al. 2018 | Crossref | title, year, journal confirmed |
| Alamia et al. 2023 | Crossref | title, year, journal confirmed |
| Tokmakov et al. 2022 | Index record plus abstract | preprint; title, authors, year, abstract retrieved |
| Garrido et al. 2025 | Index record plus abstract | preprint; title, authors, year, abstract retrieved |
| Traub et al. 2022 | Index record plus abstract | preprint; title, authors, year, abstract retrieved |
| Hyvärinen & Morioka 2016 | Index record | preprint; title, authors, year confirmed |

What this table does not establish: that the abstracts describe the analyses I attribute to them beyond the sentences quoted or paraphrased; that any effect size is correct; that the preprints have passed peer review; or that the search was exhaustive. Full texts were not read for most entries, so mechanistic details attributed to a paper are limited to what its title and abstract state.

**Search limitations.** Searches ran through an academic index and publisher records. No access to Scopus or Web of Science from this environment, so citation-graph coverage is partial. Preprint servers were reachable only through index records, not by direct retrieval of the preprint pages. Four initially retrieved DOIs failed metadata retrieval and were dropped rather than cited from memory: a predictive-coding object-recognition paper, a nonlinear-ICA review in Patterns, an adaptive-resonance review, and an object-centric prediction paper whose DOI resolved to a different title.

---

## 11. Annotated bibliography

**Slowness, temporal coherence and invariance**

- **Wiskott & Sejnowski (2002). Slow Feature Analysis: Unsupervised Learning of Invariances.** Neural Computation. Type: computational model. [doi:10.1162/089976602317318938](https://doi.org/10.1162/089976602317318938) — Defines the slowness objective and shows that invariance to transformations present in the input can be learned without labels. The batch eigenvector solution, not a local rule.
- **Franzius, Sprekeler & Wiskott (2007). Slowness and Sparseness Lead to Place, Head-Direction, and Spatial-View Cells.** PLoS Computational Biology. Type: computational model. [doi:10.1371/journal.pcbi.0030166](https://doi.org/10.1371/journal.pcbi.0030166) — Slowness plus sparseness on simulated navigation yields spatial cell types, linking the objective to hippocampal-formation phenomenology.
- **Sprekeler & Wiskott (2011). A Theory of Slow Feature Analysis for Transformation-Based Input Signals with an Application to Complex Cells.** Neural Computation. Type: theory. [doi:10.1162/NECO_a_00072](https://doi.org/10.1162/NECO_a_00072) — The relevant theory for the present question: what is recoverable when inputs are generated by a transformation group acting on a template.
- **Schönfeld et al. (2015). Modeling place field activity with hierarchical slow feature analysis.** Frontiers in Computational Neuroscience. Type: computational model. [doi:10.3389/fncom.2015.00051](https://doi.org/10.3389/fncom.2015.00051) — Hierarchical slowness reproduces place-field properties.
- **Metka et al. (2018). Bio-inspired visual self-localization in real world scenarios using Slow Feature Analysis.** PLoS ONE. Type: computational model. [doi:10.1371/journal.pone.0203994](https://doi.org/10.1371/journal.pone.0203994) — Applies slowness-based representations to real-world localisation, evidence that the objective scales past toy input.

**Temporal contiguity and invariance in cortex**

- **Li & DiCarlo (2008). Unsupervised Natural Experience Rapidly Alters Invariant Object Representation in Visual Cortex.** Science. Type: biological experiment. [doi:10.1126/science.1160028](https://doi.org/10.1126/science.1160028) — Altering the temporal contiguity of visual experience changed position tolerance of IT neurons; the authors describe unsupervised temporal slowness learning. The central biological result for P4.
- **Li & DiCarlo (2010). Unsupervised Natural Visual Experience Rapidly Reshapes Size-Invariant Object Representation in Inferior Temporal Cortex.** Neuron. Type: biological experiment. [doi:10.1016/j.neuron.2010.08.029](https://doi.org/10.1016/j.neuron.2010.08.029) — Extends the effect to size invariance.
- **Jia et al. (2021). Unsupervised changes in core object recognition behavior are predicted by neural plasticity in inferior temporal cortex.** eLife. Type: biological experiment with model. [doi:10.7554/eLife.60830](https://doi.org/10.7554/eLife.60830) — A single-neuron plasticity model driven by temporal continuity predicts human behavioural changes from unsupervised experience.

**Model systems for invariance from temporal correlation**

- **Lessmann & Würtz (2014). Learning invariant object recognition from temporal correlation in a hierarchical network.** Neural Networks. Type: computational model. [doi:10.1016/j.neunet.2014.02.011](https://doi.org/10.1016/j.neunet.2014.02.011) — Hierarchical network learns invariant recognition from temporal correlation rather than labels.

**Object permanence, identity and tracking in silico**

- **Tokmakov et al. (2022). Object Permanence Emerges in a Random Walk along Memory.** Preprint. [arXiv:2204.01784](https://arxiv.org/abs/2204.01784) — Self-supervised objective on temporal coherence of memory localises objects under occlusion without annotation or dynamics assumptions. Not independently replicated here.
- **Garrido et al. (2025). Intuitive physics understanding emerges from self-supervised pretraining on natural videos.** Preprint. [arXiv:2502.11831](https://arxiv.org/abs/2502.11831) — Representation-space video prediction shows object permanence and shape consistency under violation of expectation; pixel-space prediction and multimodal language models near chance. The key negative result about where the prior lives.
- **Traub et al. (2022). Learning What and Where: Disentangling Location and Identity Tracking Without Supervision.** Preprint. [arXiv:2205.13349](https://arxiv.org/abs/2205.13349) — Self-supervised location-and-identity tracking with dorsal/ventral-inspired architecture; architecture carries much of the object prior.
- **Lang et al. (2018). A Deep Convolutional Neural Network Model for Sense of Agency and Object Permanence in Robots.** IEEE ICDL-EpiRob. Type: AI experiment. [doi:10.1109/DEVLRN.2018.8761015](https://doi.org/10.1109/DEVLRN.2018.8761015) — Robot learns visual consequences of self-generated movement; reports self-versus-other discrimination and enhanced representation for self-occluded objects.
- **Piloto et al. (2022). Intuitive physics learning in a deep-learning model inspired by developmental psychology.** Nature Human Behaviour. Type: AI experiment. [doi:10.1038/s41562-022-01394-8](https://doi.org/10.1038/s41562-022-01394-8) — Violation-of-expectation dataset plus a model that learns intuitive physics; the clearest in-silico physical-regularity result.
- **Day et al. (2026). Three-Dimensional Object Perception Can Emerge From Predictive Learning.** Developmental Science. Type: computational model. [doi:10.1111/desc.70218](https://doi.org/10.1111/desc.70218) — Published title given; the indexed earlier title is "Learning 3D object-centric representation through prediction".
- **Hafner et al. (2025). Mastering diverse control tasks through world models.** Nature. Type: AI experiment. [doi:10.1038/s41586-025-08744-2](https://doi.org/10.1038/s41586-025-08744-2) — Learned world model, one configuration, over 150 tasks. Strong evidence for learned dynamics; not autonomy in the required sense.

**Benchmarks and evaluation**

- **Dai et al. (2023). X-VoE: Measuring eXplanatory Violation of Expectation in Physical Events.** IEEE/CVF ICCV. Type: benchmark. [doi:10.1109/ICCV51070.2023.00369](https://doi.org/10.1109/ICCV51070.2023.00369) — Evaluates explanatory physical understanding, not only prediction accuracy.

**Mechanistic components**

- **Li & Tang (2025). Predictive Coding Model Detects Novelty on Different Levels of Representation Hierarchy.** Neural Computation. Type: computational model. [doi:10.1162/neco_a_01769](https://doi.org/10.1162/neco_a_01769) — Novelty detection across hierarchy levels; a component, not a permanence mechanism.
- **Alamia et al. (2023). On the role of feedback in image recognition under noise and adversarial attacks: A predictive coding account.** Neural Networks. Type: computational model. [doi:10.1016/j.neunet.2022.10.020](https://doi.org/10.1016/j.neunet.2022.10.020) — Feedback in predictive coding improves robustness; relevant to whether top-down prediction can carry persistence.
- **Hogendoorn et al. (2018). Predictive coding of visual object position ahead of moving objects revealed by time-resolved EEG decoding.** NeuroImage. Type: human neuroscience. [doi:10.1016/j.neuroimage.2017.12.063](https://doi.org/10.1016/j.neuroimage.2017.12.063) — Extrapolation of object position in human vision; compatible with several mechanisms.

**Physical variables in human cognition and brain**

- **Battaglia et al. (2013). Simulation as an engine of physical scene understanding.** PNAS. Type: human behavioural plus model. [doi:10.1073/pnas.1306572110](https://doi.org/10.1073/pnas.1306572110) — Physical scene understanding as inference over a simulation; a framework that presupposes an engine.
- **Fischer et al. (2016). Functional neuroanatomy of intuitive physical inference.** PNAS. Type: human neuroscience. [doi:10.1073/pnas.1610344113](https://doi.org/10.1073/pnas.1610344113) — Dissociates a network engaged by physical inference.
- **Schwettmann et al. (2019). Invariant representations of mass in the human brain.** eLife. Type: human neuroscience. [doi:10.7554/eLife.46619](https://doi.org/10.7554/eLife.46619) — Mass represented invariantly across scenes; evidence for physical variables, not for their acquisition.

**Development and comparative evidence**

- **Baillargeon (1987). Object permanence in 3½- and 4½-month-old infants.** Developmental Psychology. Type: human behavioural. [doi:10.1037/0012-1649.23.5.655](https://doi.org/10.1037/0012-1649.23.5.655) — Early sensitivity to occlusion events.
- **Mayer & Liszkowski (2025). Out of sight, not out of mind: New pupillometric evidence on object permanence in a sample of 10- and 12-month-old infants.** Journal of Experimental Child Psychology. Type: human behavioural. [doi:10.1016/j.jecp.2024.106060](https://doi.org/10.1016/j.jecp.2024.106060) — Pupillometric evidence extending permanence sensitivity in the first year.
- **Spelke & Kinzler (2006). Core knowledge.** Developmental Science. Type: theory/review. [doi:10.1111/j.1467-7687.2007.00569.x](https://doi.org/10.1111/j.1467-7687.2007.00569.x) — Object representation as an early-emerging system; the nativist constraint on learnability claims.
- **Hespos & vanMarle (2011). Physics for infants: characterizing the origins of knowledge about objects, substances, and number.** WIREs Cognitive Science. Type: review. [doi:10.1002/wcs.157](https://doi.org/10.1002/wcs.157) — Distinct early signatures for objects, substances and number.
- **Carey & Xu (2001). Infants' knowledge of objects: beyond object files and object tracking.** Cognition. Type: theory/review. [doi:10.1016/S0010-0277(00)00154-2](https://doi.org/10.1016/S0010-0277(00)00154-2) — Argues object-file and tracking accounts leave important infant cases unexplained.
- **Munakata et al. (1997). Rethinking infant knowledge: Toward an adaptive process account of successes and failures in object permanence tasks.** Psychological Review. Type: theory plus model. [doi:10.1037/0033-295X.104.4.686](https://doi.org/10.1037/0033-295X.104.4.686) — Graded representations explain permanence successes and failures without a presence-or-absence concept.
- **Prasad et al. (2019). Using automated controlled rearing to explore the origins of object permanence.** Developmental Science. Type: biological experiment (method plus results). [doi:10.1111/desc.12796](https://doi.org/10.1111/desc.12796) — Controlled rearing in chicks constrains the visual diet.
- **Wood & Wood (2020). One-shot learning of view-invariant object representations in newborn chicks.** Cognition. Type: biological experiment. [doi:10.1016/j.cognition.2020.104192](https://doi.org/10.1016/j.cognition.2020.104192) — View-invariant representation from minimal experience.
- **Wood & Wood (2021). One-shot object parsing in newborn chicks.** Journal of Experimental Psychology: General. Type: biological experiment. [doi:10.1037/xge0001043](https://doi.org/10.1037/xge0001043) — Parsing of objects from minimal experience.
- **Pandey et al. (2024). Parallel development of object recognition in newborn chicks and deep neural networks.** PLOS Computational Biology. Type: biological experiment plus model. [doi:10.1371/journal.pcbi.1012600](https://doi.org/10.1371/journal.pcbi.1012600) — Compares chicks' recognition development with networks trained on the same rearing data.

**Identifiability**

- **Hyvärinen & Morioka (2016). Unsupervised Feature Extraction by Time-Contrastive Learning and Nonlinear ICA.** Preprint. [arXiv:1605.06336](https://arxiv.org/abs/1605.06336) — Temporal nonstationarity makes the mixing identifiable in nonlinear ICA; identifies coordinates, not objects.
