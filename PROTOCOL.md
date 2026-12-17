# Fixed-price settlement priorities — prospective protocol v1

This protocol and the native export harness are committed before any selected offerbook is generated or scored. This is a bounded source-connected diagnostic of a standard lexicographic LP, not a new exchange algorithm, equilibrium theorem, throughput reproduction, or production settlement recommendation.

## Question and source

At fixed approximate quotes, how much value covered by the original lower fill bounds can a coverage-first settlement recover relative to a strong volume-first settlement, and how much total trading value does that cost? Pinned SPEEDEX e4ca7c5c9a9c1885b0941850387899026d06721f (NSDI 2023) supplies the actual generator, orderbook manager, supply bounds, GLPK reference and fixed-point rounding. Seven source headers have compilation portability edits only; all original pricing, generator, orderbook and test sources remain unchanged. Relevant unchanged tests passed 185 assertions in 21 cases. Original failures and all edits are retained.

## Finite cohort

Exactly seeds 1001 through 1016, asset counts 8 and 10, requested offer counts 128 and 1024: 64 independently generated books. The native generator may overshoot a requested count to complete a cycle; keep and report every generated offer. For each book, evaluate four proposed quote distortions 0, 1, 10, 50 per mille, alternating positive for even asset IDs and negative for odd IDs. This creates 256 paired price scenarios, not 256 independent samples. All prices and offers are synthetic. No historical market data or actual trades are claimed.

Parse the released cryptocoin_params.yaml and retain its cycle distribution, endowment distribution and bad-offer fraction. Override num_assets to 8/10, num_accounts to 16, reserve_currency false. Reference price for asset a is 1+a/16, converted by the native fixed-point code after distortion. Source fee exponent 15 and smoothing exponent 10 for every case. No parameter tuning, replacement seeds or exclusions following outcomes. The source's cycle support reaches 7, below both chosen asset counts. Do not invoke the published script's 500,000-offer override.

## Policies and mathematical semantics

Export native lower/upper bounds, all offers, exact integer quote encodings, check_feasibility, native solve(...,true) output and returned rounding-adjusted fee. This invokes the source fallback if its lower-bounded solve fails. Keep native exceptions and all status outputs. Do not reinterpret an exception as a zero fill or delete it.

For diagnostic policies, variables x_e are continuous sell-asset units, 0<=x_e<=U_e. Coverage variables 0<=z_e<=L_e and z_e<=x_e. Quote-weighted volume V=sum p_sell*x_e and covered required value C=sum p_sell*z_e. Asset row coefficients must match the native LP exactly: +p_sell on the selling asset and -(p_sell-(p_sell>>15)) on the receiving asset, with raw integer prices divided by 2^24. Per-asset row balance >=0. This is the source's positive-fee relaxation, NOT an epsilon=0/Stellar projection.

Policies: native rounded GLPK baseline; HiGHS volume-only reference; strong volume-first then coverage lexicographic control; coverage-first then volume candidate. Each second stage retains at least (1-1e-9) times the first-stage optimum, with absolute normalized tolerance 1e-10. Normalize volume and coverage by sum p_sell*U_e for solver conditioning; report coverage fraction against sum p_sell*L_e. If this lower-bound denominator is zero, coverage fraction is undefined, with the case retained and reported separately. All eligible cases remain in paired analysis regardless of lower-bound feasibility. Native rounding may adjust fees and change feasibility; show it separately rather than claiming the continuous policy is executable in the full source system.

## Endpoints and uncertainty

Primary: coverage-first minus strong volume-first covered-required fraction, in percentage points, averaged equally over valid 256 scenarios with nonzero lower-bound denominator. Adjacent mandatory cost: relative volume loss against the strong volume-first control; show mean, maximum and each case. Also report gain/tie/loss counts with 1e-6 percentage-point equality tolerance. A coverage gain bought with volume is a tradeoff, not a Pareto improvement. Coverage-first optimizing its own objective is not independent evidence of a better exchange.

Prespecified subgroups: four distortions, two asset counts, two requested counts, lower-bound feasible/infeasible. Include full tables rather than selecting the best subgroup. Bootstrap the 64 generated books (all four distortions retained together), 10,000 replicates, PCG64 seed 318742; percentile 95% intervals are descriptive of this synthetic generator only. Do not generalize to deployed market behaviour.

## Verification and failure gates

Before claiming results: independent reconstruction of coefficients/objectives from the raw exports; independent LP solve or dual optimality certificates; check all primal bounds, conservation, z<=x and first-stage retention. Cross-check the original volume objective against the independently solved volume LP, accounting explicitly for native 1/1024-unit flow rounding and actual returned fee. Independently audit rounded native flows with exact integer/rational arithmetic, separating continuous LP feasibility from rounded source settlement semantics. Re-run the harness once into a separate directory and compare all exported result bodies; original first outcomes remain intact. Tiny hand-authored cycle/cut fixtures may validate the checker, never replace the source cohort or enter its endpoint.

Any missing exports, nonfinite value, solver failure, coefficient mismatch, failed certificate or inconsistent original source hash is a blocker, not an invitation to tune. Retain partial outcomes and failure denominators. Repair only implementation mistakes, document prospective amendments before any new scoring, preserve first files. No run is restarted just because observation yields or times out.

## Application and release

Build an accessible proposal-review application from saved verified outcomes: asset-flow graph, fill/volume comparison, per-asset balance, honest rounding status, case selection and exportable notes. Begin with question, measured finding and a usable example; progressively disclose the paper and protocol. No wallet, live trading UI or fictitious live metrics. Publish a fresh curated GPL-compatible repository with attribution/notices and only reviewed research/runtime files. Private source PDFs, contact history, drafts and QA stay private. Verify native desktop/phone/keyboard/recovery/export interactions and actual hosted bytes before marking published. No email or connected Gmail use.

### Pre-collection compilation clarification

The native harness linked successfully after exposing the pinned external get_bounds_info declaration, retaining the GLPK search path, and compiling the generator's unchanged .cc definitions in the harness translation unit. The original source explicitly instantiates its class before later member definitions; the separate-object Apple Clang link did not emit make_offer_list. The harness includes that unchanged implementation and omits its otherwise duplicate object. No source generator algorithm, cohort, objective or test changed. All four harness build attempts precede collection; failed logs are retained.

### Amendment 1 — original configuration parser blocks collection

First collection at 223ce88 stopped with exit 4 on the first book before make_offer_list and before any CSV/scientific outcome existed. Preserve results/collection-status.json and its log as the failed original attempt. The original YAML supplies scores 1,0.8,0.5,0.3,0.1,0.05 for sizes 2..7, but CycleDistribution::parse_cycle_dist uses unsigned-integer scanf; it rejects the first sub-unit score. In addition, create_acc_probabilities received dist_max=7 even though exactly six scores were initialized. This reads a seventh uninitialized element and can add unintended size 8. Do not treat that as a valid source probability distribution.

Before another collection, repair ONLY that parser source: double score with %lf, positive-score check, and dist_max-1 initialized entries for support 2..7. Explicitly verify the normalized CDF against [100,80,50,30,10,5]/275 using a separate CDF harness before collection. Generator offer construction remains unchanged, but the experiment is now a repaired-artifact study, not execution of an entirely unchanged released generator. Eight upstream files differ: seven compilation headers plus the parser source. No equilibrium/solver/orderbook/test source is changed. The finite cohort, all economic parameters, endpoints and failure rules remain the same. Original first-attempt files must be moved to an immutable failed-attempt directory, not overwritten. Rebuild the repaired object and relevant tests. Any new parser/CDF mismatch remains a blocker.
