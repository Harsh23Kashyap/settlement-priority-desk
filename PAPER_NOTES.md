# Reading SPEEDEX

**Paper:** Geoffrey Ramseyer, Ashish Goel and David Mazières, [SPEEDEX](https://www.usenix.org/conference/nsdi23/presentation/ramseyer), NSDI 2023, pp. 849–875. The downloaded PDF has 28 pages including the cover. SHA-256: `9d46d2559d34c96a3e8da06266be0ebe8b804a0751dc30f4f15c1b3c41bb577b`.

The complete extracted text was read, including Appendices A–L and the bibliography. All ten numbered figures were visually inspected, along with the LP and utility equations. The bibliography was read as part of the paper; this does not mean every referenced paper was independently studied. Implementation reading focused on configuration, offer generation, manager loading, supply bounds, the LP, fixed-point rounding and relevant tests. The complete artifact and its dependencies were not audited.

## What the system changes

A block shares a common set of asset valuations. Limit offers execute at ratios of those values. This makes processing more amenable to parallelism and avoids an internal price-ratio arbitrage opportunity. It does not eliminate every form of MEV or front-running. The equilibrium uniqueness argument requires the stated connectivity assumptions; an empty or disconnected trading graph is not a universal uniqueness result.

Price finding combines tâtonnement with normalized demand information and LP checks. Smoothing offers makes the search more workable. At a set of proposed prices, the LP maximizes quote-weighted trading volume subject to per-orderbook lower and upper fill bounds and per-asset conservation. Approximation and rounding matter: the implementation uses fixed-point quotes and can adjust the returned fee exponent when checking rounded settlement.

The fallback is central to this study. If the lower-bounded LP cannot be solved, the source removes lower bounds and maximizes volume while retaining upper bounds and conservation. The paper already describes this fallback. The extension here asks how an alternative fill priority trades required-fill coverage against volume after that relaxation. It does not replace price finding or claim a new optimization algorithm.

## Why these controls

An arbitrary volume-maximizing solution can have an unhelpful tie choice. The main control therefore maximizes volume first and uses coverage to break ties. The candidate reverses those priorities. This exposes a genuine objective tradeoff rather than counting an arbitrary solver choice as a gain. An unchanged native GLPK solve is retained separately, including fixed-point rounding and returned fee. The continuous alternatives are not silently described as executed native settlements.

## What has not been reproduced

The paper's large AWS throughput evaluation, multi-node consensus, very large account populations and hardware/storage configuration are outside this bounded experiment. The original historically calibrated order generator is not evidence that the saved orders are real exchange trades. This study supplies synthetic reference prices and a fixed small cohort. All selected scenarios fail the full lower bounds, limiting the interpretation to fallback diagnostics.

The original decimal-cycle configuration did not pass its released parser in the local build. The first failure and a prospective repair are documented in the protocol. The offer-construction logic, orderbook code and LP were not altered. A useful next step would integrate rounding and individual-order execution for the alternative policies, then study workloads beyond this fixed synthetic cohort.
