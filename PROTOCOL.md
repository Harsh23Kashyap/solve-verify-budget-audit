# Solve–verify allocation: held-out replay protocol

Frozen before acquisition and inspection of released outcome files, 12 December 2026.

## Question and relation to the paper

Can a budget allocation selected on one group of problems retain its advantage on different problems? The COLM2025 paper studies solution/verification compute trade-offs and fits an envelope to evaluated configurations. This project adds a held-out allocation audit to released saved outputs. It does not generate new model answers, retrain a verifier, reproduce all paper figures or measure live inference latency.

## Sources and fixed scope

Official code nishadsinghi/sc-genrm-scaling at2889bce7893e6b9b71b7fd0c7ed2d2c3b94b178c. Released Llama-3.1-8B MATH128 solutions at Hugging Face21cfa2fb707061993898048fadec733443b76f81; released GenRM-FT verifications at e4183b8ebdf85ec0edec747d8554816c36c087da. Both dataset cards declare Apache2.0; preserve license and original author attribution. Download archives privately and stream their contents; do not republish the paper PDF or the entire archives.

Use every problem ID present in both releases, expected128. Retain the first32 saved solutions for each problem and the first16 saved verifier outputs for each retained solution, in source order. If the expected coverage is not present, stop and report the exact mismatch before scoring. No post-outcome replacement or sample expansion. Source-order dependence is a limitation.

## Split and fixed policies

Sort IDs by SHA256('solve-verify-heldout-v1:' + problem ID). First64 are calibration, remaining64 are held out. IDs only determine the split; neither correctness nor verifier scores may affect it.

Configurations: solution counts S∈{1,2,4,8,16,32}; verifier counts V∈{1,2,4,8,16}. For Self-Consistency, V=0. Primary normalized budget C=S(1+2V), using the paper's lambda2 cost proxy. Budgets B∈{8,16,32,64,128,256,512}. Include all configurations at or below B. Exact source-normalized answer strings determine majority vote; earliest source index breaks ties. The verifier policy averages normalized p(yes)/(p(yes)+p(no)) over the firstV valid recorded outputs. Missing/malformed probabilities cause a stopped audit rather than silent dropping. Highest mean score wins; earliest index breaks ties.

At each budget choose the highest calibration-accuracy configuration among both SC and verifier policies. Tie-break by lower cost, then lowerV, then lowerS. Freeze that configuration for held-out reporting. Comparator: largest allowed SC count from the saved grid. Also report a verifier-only calibration winner and a held-out hindsight oracle, labelled diagnostic/non-deployable. Ground truth is used only for calibration selection and final evaluation, never for choosing a held-out solution or deployment configuration.

## Outcomes

Primary: held-out paired accuracy difference between calibration-selected policy and the SC comparator at each registered budget. Show all seven budgets, fixes/losses/ties and chosenS/V, without selecting one positive budget for the headline. Descriptive paired problem bootstrap10000 draws, seed20261212. Secondary: calibration-to-test gap, hindsight-oracle optimism, realized source coverage, tie counts and budget utilization. Sensitivity: repeat the already-frozen configurations with lambda1 and4; label this cost-model sensitivity, not new inference or measuredFLOPs.

Answer parsing: audit source extraction code before implementing a source-compatible parser. Preserve raw extraction strings and explicit equivalence rules. If reliable math equivalence requires unavailable dependencies, keep acquisition separate and prospectively amend the parser before scoring; do not substitute arbitrary string matching silently. Report parsing gaps and stop rather than call them model errors.

## Integrity

Commit protocol before downloading/scoring outcome archives. Hash every acquired file and retain source revision/URL/license metadata. A structural preflight checks coverage without inspecting aggregate accuracy. Commit parser, policy and analyzer before producing outcome summaries. Retain all failures and amendments. Independent checks must reconstruct selected answers, budgets, splits and summary arithmetic. Website/application results must be generated from checked outputs. No email sending.
