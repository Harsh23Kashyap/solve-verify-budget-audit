# Solve–Verify Budget Audit

A held-out allocation extension to Singhi et al., **When To Solve, When To Verify: Compute-Optimal Problem Solving and Generative Verification for LLM Reasoning**, COLM2025. It replays the official released MATH128 solutions and verifier outputs. No new model inference, training or live-cost measurement.

[Interactive allocation desk](https://harsh23kashyap.github.io/solve-verify-budget-audit/) · [Paper](https://arxiv.org/abs/2504.01005v2) · [Official code](https://github.com/nishadsinghi/sc-genrm-scaling/tree/2889bce7893e6b9b71b7fd0c7ed2d2c3b94b178c)

## Finding and study status

The **original probability-score primary study stopped** before accuracy evaluation because required saved probabilities were unavailable. Its protocol and failure log remain. The displayed results belong to a **separately registered complete-evidence text-verdict study**, which falls back to same-S majority voting if any requested source text verdict is unrecognized, while charging all requested verification compute. No cases are dropped.

Under the primarycostlambda2assumption, six of seven budgets tie full-budget self-consistency in held-out accuracy. Budget256gainsone of64problems:6fixes,5regressions,1.5625ppdifference,95%pairedinterval−7.8125to+10.9375pp. Every primary interval includes zero. No allocation advantage is established. The chosen32-solution/1-verification policy falls back on50of64held-out problems; that coverage limit is part of the result, not hidden.

See `FINDINGS.md` for all scope limits. The website exposes all21budget/cost rows,64held-out problems, paired intervals, regressions and source-bound JSON exports.

## Reproduce or check

Lightweight saved-evidence check:

```sh
python3 study/check_public.py
python3 -m http.server 4412 --directory website
```

This checks public arithmetic, bootstrap bounds and the projection. It does not reconstruct candidate selection from private source archives. For the full source reconstruction, first create a local environment with `requirements.txt`, then:

```sh
python study/acquire.py
python study/prepare.py --text-verdict
python study/analyze.py --text-verdict
python study/validate.py --text-verdict
python study/project_site.py --text-verdict
```

The acquisition downloads~1.65GBof pinned public archives and checks sourceSHA256values. The runner refuses to overwrite first outcomes: use a fresh checkout/output directory for reproduction rather than deleting evidence. Source archives and full prepared solution text are ignored. `results/` preserves first analysis, coverage, structural proof, source-member hashes, original failed preparation and validation. The full local checker reconstructed5120decisions,21allocationrows and paired bootstrap intervals. Correctness uses a documented source-derived metric, not independent mathematical adjudication.

## Sources and limits

Read the full30-page paper text; figure values were not digitized. Source code2889bce, released solution revision21cfa2fband verifier revisione4183b8are pinned.64/64split is fixed by hashed problemID. Source prefixes, capped verifier candidates and the omitted Hendrycks fallback differ from the paper's evaluation. The finite benchmark cannot establish cross-domain generalization or global compute optimality.

Original code/data: Apache2.0, attributed to the source authors. Selected Minerva functions: EleutherAI lm-evaluation-harnessv0.4.3,MIT. Local math rendering: KaTeX0.16.22,MIT. Licenses are retained under`study/vendor/`and`website/vendor/`. The paper PDF and full downloaded archives are not republished. Independent study and interface:HarshKashyap.
