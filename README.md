# Fill & Flow

A proposal-review desk for a small fixed-price SPEEDEX settlement study. Examine what coverage-first priorities buy, what trading volume they cost, and which source bounds support the comparison.

The 256 synthetic scenarios show +0.05350 percentage points of required-fill coverage versus a strong volume-first/coverage-tie-break control, at a 0.06675% mean trading-value cost. 68 gains, 188 ties, no losses at the registered tolerance. All scenarios fail the original full lower bounds. This is a fallback diagnostic and a standard optimization tradeoff, not a better exchange algorithm or production financial guarantee.

## Inspect

- [Interactive desk](https://harsh23kashyap.github.io/settlement-priority-desk/)
- [Protocol and prospective parser amendment](PROTOCOL.md)
- [Findings and limits](FINDINGS.md)
- `results/diagnostic.json`: all policies and scenarios
- `results/native/`: source offers, bounds, quote encodings and native rounded outcomes
- `results/lp-certificates.json.gz`: all 1,024 floating primal/dual certificates, losslessly compressed from the first retained body
- `science-seals.json`: hashes of first scientific records, including the uncompressed certificate body

## Source and scope

Ramseyer, Goel and Mazières, [SPEEDEX](https://www.usenix.org/conference/nsdi23/presentation/ramseyer), NSDI 2023. Upstream commit `e4ca7c5c9a9c1885b0941850387899026d06721f`, GPL-3.0-or-later. This repository does not distribute the upstream binary. Seven header edits allow compilation on this Apple ARM/Clang environment. A documented eighth-file parser repair accepts the released decimal cycle weights and excludes an uninitialized extra cycle score. The failed original collection is retained. This is a repaired-artifact experiment.

The paper's large AWS throughput experiment, consensus execution, individual-order settlement of the continuous alternatives, live market data and exchange transactions are outside this study. All quote prices are synthetic. The application displays saved proposals, not executed trades.

## Verify saved evidence

Use Python 3. Run `python3 research/unpack_certificates.py` once after cloning, then `python3 research/verify.py`. The latter checks every scientific seal and every projected case. For full LP validation, install the pinned requirements in a virtual environment and run `python research/check_certificates.py`, `python research/check_source_bounds.py` and `python research/check_exact_fixtures.py`. The checker writes its report but does not edit first collection/analysis records. Do not overwrite a failed first run or tune the cohort after outcomes.

A fresh native replay matched all 576 CSV bodies. Independent checks reconstruct all 18,688 source bound pairs from 36,943 offers, verify 1,024 primal/dual certificates, and audit 256 exact integer native rounding outcomes. These establish numerical consistency, not production safety. Full build and re-collection instructions are in [REPRODUCE.md](REPRODUCE.md).

## Run the website

`python3 -m http.server 4800 --bind 127.0.0.1 --directory site`

Open `http://127.0.0.1:4800/`. Notes stay in local storage until exported. The exported case contains checked saved evidence, the selected policy and the current note. Presentation editing is local; it does not rewrite the scientific files.

Independent work by Harsh Kashyap. No university or author affiliation/endorsement implied. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for source and font licenses.
