# Reproduce the bounded experiment

The saved dataset is the first complete repaired-artifact collection. Preserve it and its seals. A re-collection must write to a separate directory; never delete first results to make a runner proceed.

## Native prerequisites and source

Original build environment: Apple ARM64, Apple Clang 21, C++20, GLPK 5.0, libfyaml 0.9.6, TBB 2023.2.0, libsodium 1.0.22, LMDB 1.0.4, Catch2 3.16.1, autoconf 2.73, automake 1.20. These are software prerequisites, not measured hardware-throughput results. The original source contains x86 pause instructions and old C++ member syntax; the included small adapters are required on this environment. Other platforms may require different reviewed build configuration.

Clone `https://github.com/scslab/speedex` into `sources/upstream`, check out `e4ca7c5c9a9c1885b0941850387899026d06721f`, and run `git submodule update --init --recursive`. Record all submodule revisions. The original source has its own GPL notices and submodule licenses. Do not treat this repository's license as replacing those.

Create `qa/`. Run `python3 tooling/patch_arm_pause.py`, then `python3 tooling/patch_template_spelling.py`, then `python3 tooling/patch_cycle_parser.py`. Preserve the parser failure/amendment evidence: these repairs are not part of the originally released artifact. The exact eight-file source diff is included in `reproduction/upstream-portability-and-parser.patch` with the original hashes. Verify it against the pinned clean upstream and submodules before relying on a modified build.

Within `sources/upstream`, run `./autogen.sh`, then `./configure`, then `make -C lib/xdrpp -j2`. From this project root run `./tooling/build_test.sh`; its Apple Homebrew include/library paths are explicit. Run `./test '[lp],[orderbook],[filtering],[simplex]' --reporter compact` from within that source directory. The reference pass is 185 assertions in 21 test cases. This is a relevant subset, not the entire 118-case test binary.

`tooling/build_harness.py` reuses the successful upstream link command; the public reproduction link reference is `reproduction/native-test-link.txt`. The native build creates source objects first. Run `python3 tooling/build_harness.py check_cycle_distribution`, then run `../../qa/check_cycle_distribution` from within `sources/upstream`. All 275 stratified checks and the two endpoint checks must pass. Run `python3 tooling/build_harness.py` to build the native exporter. The generator implementation is included unchanged in the harness translation unit because the separate-object Clang build did not emit a late template member.

## Separate replay

For each seed 1001..1016, assets in {8,10}, requested count in {128,1024}, invoke the exporter from within `sources/upstream`:

```
SPEEDEX_EXPORT_ROOT=/absolute/path/to/empty/replay ../../qa/export_native 1001 8 128
```

Repeat the fixed 64 combinations. Each writes its offers and all four price/bounds scenarios. Compare all 576 CSV hashes against `results/collection-status.json`. The source may overshoot requested offer counts to complete a cycle. Do not clip offers or substitute seeds.

## Analysis and checks

`research/analyze.py` refuses to overwrite `results/diagnostic.json`. To independently repeat analysis, use a separate copy of the result inputs in another checkout, retain the original outputs, and run the analyzer with the pinned requirements. It implements the exact prospectively documented cohort, positive-fee coefficients, normalization, objective priorities and cluster bootstrap. Do not change parameters to get a stronger result.

`research/check_certificates.py` independently reconstructs all matrices and checks primal/dual optimality plus native rounding. It does not import the analyzer or call its optimizer. `research/check_source_bounds.py` scans all raw offers with exact integer thresholds. `research/check_exact_fixtures.py` enumerates a tiny separate zero-fee fixture; it is not evidence about the source positive-fee cohort. See the protocol for tolerances, first failures and scope limits.

`research/project_site.py` regenerates the website's checked JSON projection and static index. The exact integer normalization scale is serialized as a decimal string to avoid JavaScript's integer precision limit. It remains unchanged in the scientific record.
