# RelayReach — Gateway outage impact

**HARD | 60-minute AI-assisted customer interview | Java 17+ starter**

> Our managed integration platform forwards customer messages through a network of gateways, internal brokers and service endpoints. A message can enter at any configured ingress and may travel through several alternative paths. Before taking a component offline, our operations team needs to know exactly which currently reachable service endpoints would lose all access. Today we simulate each outage separately; on our largest network the audit never finishes. Can you deliver a trustworthy impact report from our topology export?

Build ONE outage-impact reporting capability. Choose and defend your approach (deterministic, heuristic, LLM-assisted or hybrid); outputs must meet the exact contract. Use Claude Code, Codex, ChatGPT or similar tools as on the job. Inspect the data, implement incrementally, verify outputs and explain tradeoffs within **60 minutes**.

## Supplied data

`fixtures/network.txt` is a complete snapshot for one customer. Records are whitespace-separated, with no header. Blank lines are ignored. Records can be interleaved in any order:

- `N id ingress endpoint volume`: declares a component. The two flags are literal `0` or `1`, independent of one another. An ingress accepts external traffic; an endpoint is a service the customer cares about. A component can be both, neither, or either; all components may forward traffic. Volume is an integer daily message estimate, 0..10^12. Non-endpoints must have volume 0; zero-volume endpoints still count as endpoints.
- `L from to`: a directed forwarding link. It permits traversal from `from` to `to`, not the reverse. Links may be duplicated (same directed pair counts once), reciprocal, or self-referential. Cycles are normal. All references must exist, even if a link is unreachable from any ingress.

IDs are case-sensitive ASCII letters, digits, underscores and hyphens, 1–48 characters, starting with a letter or digit. Repeated identical node declarations are retries; conflicting declarations invalidate the entire snapshot. No ingress, no endpoints, and an empty snapshot are all legal. The supplied loader validates and deduplicates records. Malformed input fails with a diagnostic on stderr, nonzero exit, and no stdout. Preserve that behavior.

## Primary request

Implement `report(Network network)` in `Main.java` (add helpers/files as needed). Input is validated. Initially a component is reachable if traffic can reach it from at least one ingress following directed links, including an ingress itself without any links. For each declared component X independently, simulate removing X and all its incoming and outgoing links. If X is an ingress, it no longer accepts traffic. All other ingresses and links remain unchanged. An endpoint is impacted if it was initially reachable but is not reachable after removing X, including X itself if it is such an endpoint. Endpoints already unreachable before the outage never count. A reachable endpoint with any surviving path from any surviving ingress is not impacted. Outages are hypothetical and independent; do not accumulate removals.

Return one tab-separated line per component, sorted by component ID in ascending ASCII order, without a header. Fields:

1. Component ID.
2. Number of distinct impacted endpoints.
3. Exact sum of their daily message volumes (64-bit integer).
4. ID of the impacted endpoint with greatest volume; ties go to smallest ASCII ID. Use `-` if there are no impacted endpoints, even when volume is zero; a zero-volume impacted endpoint must still be reported by ID.

Example (illustrative): with ingress A, endpoints B (volume 5) and C (volume 0), and links A->B, B->C, B->A, the lines are `A\t2\t5\tB`, `B\t2\t5\tB`, `C\t1\t0\tC` (the notation `\t` represents actual tabs). A second ingress C would change the impact of A and B. Do not mutate the snapshot. Empty input produces no lines once implemented. The baseline prints `not_implemented` instead of a report.

## Production envelope

Up to 100,000 distinct components and 350,000 link deliveries (including retries); up to 150,000 node deliveries. The topology may be one huge cyclic network, a 100,000-component chain, mostly disconnected islands, or densely shared downstream services with many ingresses. Target 12 seconds including input and output, 512 MiB peak RSS on an ordinary laptop. All total volumes fit signed 64-bit integers. Exact results required; explain complexity and what you have actually measured. A supplied generator creates a reproducible scale sample; it is not representative of every topology.

## Run and deliver

```sh
javac --release 17 Main.java StarterTest.java
java -ea StarterTest
java Main fixtures/network.txt --validate
java Main fixtures/network.txt
```

Optional scale smoke test (Python 3 only needed for generation):

```sh
python3 generate.py > /tmp/relayreach-large.txt
java Main /tmp/relayreach-large.txt --validate
java Main /tmp/relayreach-large.txt > /tmp/relayreach-report.txt
```

Deliver working code, focused tests, and a walkthrough of correctness, performance, tradeoffs and incomplete work. In scope: independent single-component outage impact for all components. Out of scope: simultaneous outages, probabilities, capacity constraints, shortest routes, actual infrastructure changes, UI, live APIs and persistence. No external packages or credentials are needed. The starter tests cover ingestion and CLI foundations, not the full business request.
