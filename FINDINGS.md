# Settlement-priority diagnostic — checked results

Question: at SPEEDEX's fixed approximate quotes, what is the tradeoff between total trading value and value covered by the required lower fill bounds?

The 256 synthetic price scenarios come from 64 native-generator books with the prospectively documented decimal-cycle-parser repair. Required-fill-first increased coverage by a mean **0.05350 percentage points** versus a strong volume-first-then-coverage control (book-cluster 95% percentile interval **0.03723 to 0.07117 pp**). There were **68 gains, 188 ties and zero losses** at the registered equality tolerance. This is a standard priority tradeoff: the mean trading-volume cost was **0.06675%**, with a maximum **1.83263%**. Optimizing the coverage objective is not evidence of a superior exchange algorithm, and buying coverage with volume is not a Pareto improvement.

All 256 native source solves returned outputs; none threw an exception. Separate continuous diagnostic policies are not executable settlements: their flow/rounding/fee semantics must not be silently equated with the source runtime.

An independently written checker reconstructs the LP matrices and bounds from the native CSV exports and verifies **1,024 primal/dual optimality certificates** at normalized tolerance 1e-7. The same checker reconstructs every native 1/1024-unit flow from round-trip binary doubles and verifies all **256** native integer rounding/conservation outcomes at the actual returned fee. The first checker mistakenly treated the 17-digit decimal rendering as an exact decimal rational instead of recovering its binary double; it stopped before a validation pass and was repaired without changing any first outcomes. Both logs are retained.

Upstream relevant tests: 185 assertions in 21 test cases passed before and after the parser repair. The source parser failure preceded every generated/scored case; its failed collection, protocol amendment and CDF checks remain. The repaired six-size distribution matches all 275 stratified checks and both endpoints. This is a repaired-artifact, bounded synthetic study, not a reproduction of the paper's large AWS throughput experiments, a real market experiment or a new optimization method.

All 576 native CSV bodies match a fresh 64-book replay byte-for-byte. Every original lower-bound feasibility check is false: these are fallback cases only, with no claim about feasible-lower-bound markets. The largest normalized native-volume difference from the independently optimized corresponding source reference is 8.50e-10.

Independent integer scans of all 36,943 offers reproduce all 18,688 source bound pairs. A separate exact 243-assignment fixture checks the ordinary priority tradeoff; it is not part of the positive-fee source cohort.

The local proposal-review application is implemented and has native desktop, phone, 200% text, policy/book selection, persistence/export, editor, HTTP404 and checksum recovery checks. Manual spoken-reader, OS motion preference and complete interaction-state/editor contrast checks remain gaps. The research and application are published at https://harsh23kashyap.github.io/settlement-priority-desk/ with code at https://github.com/Harsh23Kashyap/settlement-priority-desk. The final release is checked against its CI Pages artifact and hosted files. No outreach sent.
