# Third-party notices

## Unslop (design review checklist)

The site's visual review used the Unslop checklist and passes by Damir Sokolovsky (https://heydamir.design/unslop), commit 620163e, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text or code is copied into the site; website/UNSLOP_REVIEW.md records the review against its signs list.

## DATS paper and code

The study reimplements methods described in Toloubidokhti et al., "DATS: Difficulty-Aware Task Sampler for Meta-Learning Physics-Informed Neural Networks", ICLR 2024. The authors' repository (github.com/maryamTolou/DATS_ICLR2024 at af2b641) has no license file, so none of its code is included in this package's public files.

## Site build tools

The site is built with Vite (MIT) and TypeScript (Apache 2.0), installed from npm as development dependencies; neither is shipped in the built pages beyond Vite's generated module loader.

## Python dependencies

The study code runs on torch 2.5.1 (BSD 3-Clause), numpy 2.1.3 (BSD 3-Clause) and pytest 8.3.4 (MIT), installed from environment/uv.lock. None of their source is included in this package.
