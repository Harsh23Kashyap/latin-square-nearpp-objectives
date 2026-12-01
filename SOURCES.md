# SOURCES

All sources were accessed on 2026-12-01. Downloads for the chosen paper sit in the shared cache folder `cache/study-012-papers/`, outside this package; nothing from them is copied into public files.

## Chosen paper and its released material

| Source | URL | Version or hash | License | Used for |
|---|---|---|---|---|
| Paper PDF | https://arxiv.org/pdf/2603.08322v2 | arXiv v2, 12 pages, sha256 94b0f6eb66802c7cbf43652df6d6ba8897f4eb23c5de35a08d4300a4611c897a | arXiv non-exclusive distribution license 1.0 | Full read of all 12 pages; Figure 1, Table 1 and Table 2 inspected as page images |
| Paper LaTeX source | https://arxiv.org/src/2603.08322v2 | gzip tar, sha256 1cec12ffe300c48c416724c8a267674a1ae26b2eb31a8524ae7d4a5487cb6e81 (`main.tex`, 1,347 lines; `main.bbl`) | same as the paper | Exact definitions, theorem statements and Table 1 values; parts switched off with `\iffalse` read for context |
| arXiv abstract page | https://arxiv.org/abs/2603.08322v2 | v2 | arXiv page | License link and version dates |
| Zenodo supplement record | https://doi.org/10.5281/zenodo.20530914 (version record 20530915, published 2026-06-03) | record metadata via https://zenodo.org/api/records/20530914 | CC-BY-4.0 | Venue name (NeSy 2026), file list, license |
| Lean 4 proof archive | https://zenodo.org/api/records/20530915/files/imbalance-proof.zip/content | md5 7a633adc920cba1ffb2c4d65e041e580, sha256 a2c4fde7ef54ccb306172eacf5a501602afa98cf602300db6325b2b96e6ed7c6 | CC-BY-4.0 from the Zenodo record metadata; the archive has no LICENSE file and its README states no license | Formal definition of `imbalance3` and the proved statement; read in full, not built |
| Supplement: session timeline | https://zenodo.org/api/records/20530915/files/supplementary-timeline.pdf/content | 2 pages, sha256 f32195fe211f595e8cb6cbf1c9378259d27a6053518cf1bbb3a22887c13ad949 | CC-BY-4.0 | Session counts and dates, process numbers |
| Supplement: log excerpts | https://zenodo.org/api/records/20530915/files/supplementary-excerpts.pdf/content | 3 pages, sha256 6bb0be63c25b77d3d44e2229ca59e3b8ed883c5ad1ca165ba5b54648711d2cb1 | CC-BY-4.0 | Order-4 output, inversion-map numbers, near-PP definition as first logged |
| Lean dependency pins | https://github.com/leanprover-community/mathlib4 | commit 891dd961017425184bf9499bdcf6c88a68076667 (tag v4.29.0-rc4), from `lake-manifest.json` | Apache-2.0 (LICENSE file read at that commit through raw.githubusercontent.com) | Recorded only; the library was not downloaded |

## Candidate screening

The shortlist in SELECTION.md has 2 papers (C1 and C2). The last six rows below are papers an earlier pass on the same day screened before the two-paper rule; they are not shortlisted, and one of them is still used for a date check.

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| arXiv API author query | https://export.arxiv.org/api/query?search_query=au:%22Bart+Selman%22 | 36 entries returned | arXiv API terms | Finding candidates from 2023 on |
| OpenAlex author A5105461279 works | https://api.openalex.org/works?filter=author.id:A5105461279,from_publication_date:2023-01-01 | 11 works | OpenAlex data, CC0 | Finding candidates, venues, author positions, the date of the ACM TKDD record (DOI 10.1145/3706111) |
| Semantic Scholar author 1744679 papers | https://api.semanticscholar.org/graph/v1/author/1744679/papers | 299 entries | Semantic Scholar API terms | Cross-check of the candidate list |
| GitHub repository search | https://api.github.com/search/repositories | 5 queries, each 0 results | GitHub API terms | Code availability for C1 and C2 (the other three queries covered papers not shortlisted) |
| C2 LocalEscaper | https://arxiv.org/abs/2502.12484v2 | v2 | not checked | Authorship, hardware, test sizes, code link search |
| Paper-list repository | https://github.com/dongjinkun/COPZoo | page as indexed by web search | not checked | Confirms LocalEscaper is listed with a paper link and no code |
| Position paper on multimodal LLMs | https://arxiv.org/abs/2502.02871v2 | v2 | not checked | Earlier screening only |
| SKI-SAT | https://arxiv.org/abs/2411.01028v1 | v1 | not checked | Earlier screening only |
| Policy-value alignment | https://arxiv.org/abs/2301.11857v2 | v2 | not checked | Earlier screening only |
| Structure amplification | https://arxiv.org/abs/2108.00127v1 | v1 | not checked | Earlier screening; author count of the 2021 preprint for the date check |
| WSWR top-k loss | https://proceedings.mlr.press/v202/feng23a/feng23a.pdf | PMLR volume 202 | not checked | Earlier screening only |
| AIMe preprint | https://doi.org/10.64898/2026.08.05.743095 | bioRxiv 2026-08-06 | not checked (page returned HTTP 429) | Earlier screening only, abstract through OpenAlex |

## Professor identity and policy

| Source | URL | Version | License | Used for |
|---|---|---|---|---|
| Cornell CS people page | https://www.cs.cornell.edu/people/bart-selman | live page | none stated | Title, department, email, office |
| Cornell Bowers people page | https://bowers.cornell.edu/people/bart-selman | live page | none stated | Title, location, email |
| Personal home page | https://www.cs.cornell.edu/selman/ | live page (Word-generated HTML, metadata dated 2009) | none stated | Email, link to research page |
| Research page | https://www.cs.cornell.edu/selman/research.html | live page | none stated | Listed research projects |
| CS M.Eng. application page | https://www.cs.cornell.edu/master-engineering-computer-science/apply | live page | none stated | Faculty-contact FAQ and statement guidance |
| CS M.Eng. program page | https://www.cs.cornell.edu/masters-engineering-computer-science | live page | none stated | Capstone project categories |
