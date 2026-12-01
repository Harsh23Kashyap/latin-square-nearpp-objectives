# SELECTION: candidate papers for Bart Selman

Checked on 2026-12-01.

## Shortlist rule

Speed rule for this package (1 Dec): at most 2 candidate papers, screened in order, stopping at the first that passes the feasibility gate. Candidates come from papers from 2023 on that list Bart Selman as an author in the arXiv API, OpenAlex and Semantic Scholar. No paper was named by the professor. C2 was screened first because it was on the planning shortlist; C1 was screened second and is the first to pass, so screening stopped there. An earlier pass on the same day also screened six more papers from 2023 on; under the two-paper rule they are left out of this file.

Feasibility gate (every item must pass): verified authorship (Cornell affiliation in the paper and known co-authors), open-access text, code that installs with pip or npm (released, or a reimplementation in such a language when nothing is released), public or generated data, a primary experiment under 30 minutes on a CPU-only Apple laptop with free tools, no compile-from-source toolchain, a result that is not a wall-clock timing study, and a scale at which the paper's effect still shows.

Substance scores: each criterion is scored 0 to 10 and weighted (scientific value 30, centrality 25, headroom 20, scale invariance 15, application and fit 10), so the total is out of 100.

## C1. Agentic Neurosymbolic Collaboration for Mathematical Discovery: A Case Study in Combinatorial Design

- Venue and year: 20th Conference on Neurosymbolic Learning and Reasoning (NeSy 2026), as named in the Zenodo supplement record; arXiv 2603.08322, v1 2026-03-09, v2 2026-08-13.
- Authors: Hai Xia (TU Wien), Carla P. Gomes (Cornell), Bart Selman (Cornell), Stefan Szeider (TU Wien). Selman is author 3 of 4.
- Open access: https://arxiv.org/abs/2603.08322v2 (arXiv non-exclusive distribution license 1.0, from the abstract page).
- Code: the search code (simulated annealing in Python with JIT, a Rust enumerator, SageMath scripts) is not released; GitHub repository search for the title words returned 0 results. The Zenodo record https://doi.org/10.5281/zenodo.20530914 holds a Lean 4 proof of the lower bound (`imbalance-proof.zip`, 14 entries, 343-line `Basic.lean`) and two supplementary PDFs.
- Code license: the archive has no LICENSE file and its README states no license. The Zenodo record metadata gives CC-BY-4.0 for the record.
- Data: none needed. Every object (permutations, Latin squares) is generated.
- Gate:
  - Authorship: pass. The footnote "Department of Computer Science, Cornell University, USA" covers Gomes and Selman; the paper cites LeBras, Gomes and Selman (AAAI 2012) on the same problem family.
  - Access: pass (12-page arXiv PDF and LaTeX source).
  - Code: pass by reimplementation (mode R2). Section 4 states the imbalance formula, the circulant construction, the near-perfect permutation definition and the target value exactly, so the search can be rewritten in Python with pip packages. The Lean proof needs the Lean toolchain plus Mathlib, a compile-from-source setup, so it is left out.
  - Data: pass (generated).
  - Primary experiment under 30 minutes on a CPU: pass expected, unrun. The Table 1 search times add to 352 s plus four entries under 1 s on an i7-1260P laptop CPU, about 6 minutes for all 17 orders; the order-4 check covers 576 squares. The time of a reimplementation on this laptop is not known until it runs.
  - Not a timing study: pass. The claims are existence statements; the study will not compare times with Table 1.
  - Scale: pass. The claims are exact at orders 4 to 52, the paper's own sizes.
  - Gate result: PASS.
- What a study can test: Theorem 6 and Table 1 (a near-perfect permutation exists for each n with n mod 3 = 1, 4 <= n <= 52, each giving imbalance 4n(n-1)/9), the order-4 minimum of 16/3 over all 576 squares, and Proposition 5 through an independent imbalance calculator. Out of reach: the LLM agent sessions (paid models), the Lean build, and the Table 1 times.
- Scores: scientific value 7, centrality 9, headroom 8, scale invariance 10, application and fit 6. Total 21 + 22.5 + 16 + 15 + 6 = 80.5.
- Score notes: Selman with his long-time co-author Gomes, on spatially balanced Latin squares, a problem family his group has worked on since at least 2012. Headroom is named in the paper's material: existence is shown only up to n = 52, and the log excerpts record the question "how far? n=100? 1000?". Each found permutation is a certificate that takes O(n^2) steps to check.

## C2. LocalEscaper: A Weakly-supervised Framework with Regional Reconstruction for Scalable Neural TSP Solvers

- Venue and year: arXiv preprint 2502.12484, v1 2025-02-18, v2 2025-09-17; no venue stated on arXiv.
- Authors: Junrui Wen (HUST), Yifei Li (HUST), Bart Selman (Cornell), Kun He (HUST, corresponding). Selman is author 3 of 4.
- Open access: https://arxiv.org/abs/2502.12484v2.
- Code: none found. The paper text has no code link, GitHub repository search for "LocalEscaper" returned 0 results, and the paper-list repository dongjinkun/COPZoo links only the paper. With no repository there is no LICENSE file to read.
- Data: synthetic uniform TSP instances (generated) and TSPLIB (public library; no license file found).
- Gate:
  - Authorship: pass (affiliation "Cornell University, United States").
  - Access: pass.
  - Code: fail. Three neural models would have to be reimplemented and trained from scratch.
  - Data: pass.
  - Primary experiment under 30 minutes on a CPU: fail. "All neural solvers are run on an RTX 3090 GPU for inference", with training before that.
  - Scale: fail. The claims concern TSP1K to TSP100K instances.
  - Gate result: FAIL.
- Scores: scientific value 6, centrality 5, headroom 6, scale invariance 3, application and fit 5. Total 18 + 12.5 + 12 + 4.5 + 5 = 52.

## Chosen paper

Winner: C1, "Agentic Neurosymbolic Collaboration for Mathematical Discovery: A Case Study in Combinatorial Design" (arXiv 2603.08322v2), scored 80.5 of 100.

Why it won:

- It is the first of the two shortlisted papers to pass every gate item; C2 fails on code, CPU compute and scale.
- Its primary computational experiment, the near-perfect permutation search behind Table 1, can be rewritten in Python with pip packages, needs no external data, and the paper reports about 6 minutes for all 17 orders on a laptop CPU.
- The headroom is named in the paper's material: existence is verified only up to n = 52. Each found permutation is a certificate that a second, independent program can check.

The reproduction mode will be R2 (a reimplementation of the search from the paper's definitions). The study will not compare wall-clock times with Table 1 and will not rerun the LLM agent sessions. Neither limit touches the existence claims, which are exact.
