# Technical and engineering claims

- State product, version, hardware, operating system, workload, configuration
  and test conditions. Separate specification, implementation, observation,
  anecdote, benchmark, inference and vendor marketing.
- Verify authoritative documentation or actual implementation when available;
  distinguish documented contract from behavior observed on a particular setup.
  Do not present assumed execution, unsupported compatibility or unrun tests as
  verified. Check publication and release dates.
- For performance: units, workload, sampling, variance, warm-up, concurrency,
  caching, bottlenecks, tail distributions, throughput/latency, resource use,
  error rates and comparable hardware. A single benchmark is not universal.
- For security: define threat model, privileges, assets, preconditions and
  reachable surface. Separate vulnerability existence, exploitability, impact,
  mitigation and verification. Distinguish safe conceptual assessment from
  operational actions requiring authorization.
- For systems reasoning: inspect boundaries, invariants, failure modes,
  expected vs observed behavior, reproduction steps, logs and counterexamples.
  Where execution is unavailable, describe test plan rather than claim success.
- Separate tradeoffs from conclusions: architecture may optimize one objective
  at another's expense. State what test or measurement would resolve a dispute.
