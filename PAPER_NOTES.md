# Paper reading and research direction

Singhi et al., *When To Solve, When To Verify*, COLM2025, arXiv2504.01005v2. Complete30-page extracted text read through EOF; figures have not been digitized. Upstream code revision2889bce is archived privately.

The paper compares self-consistency and generative verification using a normalized solution/verification cost model, then chooses configurations on the evaluated grid. Our extension tests a calibration-selected allocation on a separate problem group. It is a held-out replay of the released Llama8B MATH128 outputs, not new model inference.

The paper’s normalized cost proxy is S(1+lambda V). It omits hardware-dependent latency and does not make realized token-length variation disappear. Our primary uses lambda2, with registered sensitivity at1and4. A held-out winner must be selected without test correctness labels. Hindsight allocation is shown only as a non-deployable diagnostic.

Source implementation audit: released evaluation normalizes model answers with lm-evaluation-harness and supports both parsed verdicts and probability scores. Our probability-based prefix replay differs from its random-subset estimators and default Boolean-verdict configuration. Those differences must be explicit. The source parser/equivalence dependencies are not yet installed; no outcomes have been scored.

Next: acquire/hash the two pinned public archives, validate expected coverage, install or vendor the exact public answer-normalization dependencies with attribution, freeze the parser and analyzer, then run the held-out audit. Do not silently weaken math equivalence.
