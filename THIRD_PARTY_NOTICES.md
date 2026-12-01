# Third-party notices

## Unslop (design review method)

The site's design review followed Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Version used: commit 620163eedb3529d9cd23a3994ed8d287d06f760d, files `skills/unslop/SKILL.md` and `skills/unslop/references/signs.md`. No Unslop text or code is copied into the site; `website/UNSLOP_REVIEW.md` records the review in our words and names the signs it checked.

## Build tools for website/

Used to build `website/dist/` and not edited: Vite 7.3.8 (MIT), Rollup 4.69.1 (MIT), esbuild 0.28.2 (MIT) and TypeScript 5.9.3 (Apache-2.0). The built page carries Vite's small module preload helper (MIT). Exact versions are in `website/package-lock.json`.

## Python dependencies

Installed from PyPI wheels by `uv sync` and not edited: numpy 2.2.6 (BSD License per its metadata), numba 0.68.1 (BSD per its metadata), llvmlite 0.50.0 (BSD-2-Clause AND Apache-2.0 WITH LLVM-exception), pytest 8.3.4, pluggy 1.7.0 and iniconfig 2.3.1 (MIT), packaging 26.4 (Apache-2.0 OR BSD-2-Clause). None is copied into this package. Exact versions are in `environment/uv.lock`.

## The paper and its supplement

Definitions and results of arXiv 2603.08322v2 (Hai Xia, Carla P. Gomes, Bart Selman, Stefan Szeider) are described in our own words. The Zenodo Lean proof archive (record 20530914, CC BY 4.0 per the record metadata; the archive itself has no LICENSE file) was read and not copied or built. See SOURCES.md for hashes and URLs.
