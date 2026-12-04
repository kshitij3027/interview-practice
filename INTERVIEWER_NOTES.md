# CureLine — POST-PRACTICE ONLY

## Underlying structure and intended approach

This is ordered segmentation with a sum-of-maxima objective, a positive-weight sliding feasibility window, forced boundaries, and hierarchical tie-breaking. The straightforward prefix dynamic program is an excellent first step, but enumerating all starts is quadratic in the worst case.

Let dp[i] be the optimal cost for jobs [0,i), count[i] its number of runs, and prev[i] its final run start. For a non-overweight shift, all prefixes are feasible. For each end i (exclusive), possible starts j are exactly the contiguous interval [L,i-1], where L is the larger of the most recent recipe-change/cleaning boundary and the smallest start whose weight sum fits. The candidate tuple is (dp[j] + prep[recipe] + max(minutes[j:i]), count[j]+1, j). Choose the lexicographic minimum tuple. If cost and count tie, the last-run start j is the first element of the reverse-start ordering; if j is equal the already-canonical prefix resolves the rest. No full schedule comparison or copying is needed. Reconstruct backwards using prev, then reverse; recompute each selected run's maximum by scanning its disjoint slice, O(n) total.

Strong optimized design: process each maximal compatible segment separately (a new segment starts on recipe change or new_run=true). For each new job at index k, maintain groups of candidate starts with equal current suffix maximum, using a monotone stack of (maximum, left boundary) with increasing start positions and strictly decreasing maxima. For every group popped because its maximum is <= new duration, add (new duration - old maximum) to the cost component of all its start positions in a range-add/range-min segment tree. Merge the popped groups with the new start; the right endpoint of each popped range is the next group's former left boundary (or k for the rightmost group), exclusive. Insert a new leaf at k containing (dp[k]+prep+duration, count[k]+1,k). Each leaf stores the candidate tuple; lazy range addition changes only its cost. A two-pointer window with positive weights determines L; query the tree over [L,k+1) for the winning tuple. Stale starts outside the window may remain in the tree but must not participate in the query. At a forced boundary reset the stack and window and either use a tree sized to that segment or keep a global tree and restrict queries/updates to the segment. Do not allocate a length-n tree per short segment.

There are O(n) total pushes/pops, each costing O(log n) for a range update; each job also performs a point insertion and a range minimum query. Time O(n log n), auxiliary space O(n), including DP, reconstruction and tree; positive weight window O(n) amortized. The input and output are O(n). Efficient Python implementations can use flat arrays and carefully implemented lazy operations; compiled alternatives are valid. No strict requirement to use this approach: a correctly maintained collection of groups with an efficient per-group minimum and global minimum, or another proven subquadratic exact technique, is defensible. A small quadratic oracle is useful for verification, not production. Heuristics/LLM suggestions are acceptable as aids but cannot replace proof of optimality or exact output.

## Fixture discoveries and concrete expected results

- First NORTH: A alone (3), B+C (31), D alone (3), E alone (5), F+G (7). Total 49, five runs, starts [0,1,3,4,5]. Greedy filling gives 74 and only four runs. Thus minimizing run count or filling every batch is wrong. E starts a mandatory run and F changes recipe.
- Second NORTH: two runs total 18; starts [0,1] rather than [0,2]. Identical shift/job IDs in different snapshots must not share state.
- SOUTH: impossible, first overweight X; no partial schedule.
- EMPTY: ok, zero, empty array.
- BAD: invalid_shift, ID retained.
- WEST: total 4,000,000,000; two runs of 2,000,000,000. Use wide integers in languages with fixed-width arithmetic.

## Hidden checks and traps

1. Compare against a simple independent quadratic recurrence on hundreds of random shifts of 0–20 jobs. Compare the exact run starts, ends, durations, total and status; include random boundaries and recipe changes. Independently verify no missing/duplicate jobs and sum of durations.
2. All 120,000 jobs weight 1, same recipe, capacity 120,000: increasing, decreasing, identical and alternating duration sequences. The optimum is a single run (positive durations); exposes quadratic scans and stack updates. Repeat with capacity 30,000 and uneven weights, where feasible starts move frequently.
3. All equal durations with zero preparation, weights [1,1,1], cap 2: exactly two runs, starts [0,1]. Add many equally optimal prefixes to expose incorrect tie logic and expensive copied arrays.
4. Multiple single-job recipe blocks and consecutive true cleaning flags; flag on first job must not create an empty run. A recipe returning later cannot merge across intervening jobs. Large number of segments exposes repeated full-size allocation.
5. Exact capacity fits; a later overweight job must invalidate the whole plan and return the first such job. Empty and unused recipes. Validate missing/boolean/float fields and unknown recipe through existing CLI.
6. Prefix sums and durations beyond 32-bit; compare mixed 1e9 values. Repeated shift IDs are independent; malformed top-level input must remain a failure with no stdout.
7. Generate skewed 120k workload and measure actual wall time and peak memory. Starter generator is only one distribution. Do not infer scale from tiny fixtures or from the baseline stub.

## Likely AI-agent failure modes and interview walkthrough

Agents frequently propose greedy fill, sorting by duration, minimizing number of batches, quadratic prefix DP disguised by memoization, or binary searching a nonmonotone cost objective. Inspect range endpoints when groups merge, lazy propagation through point insertion, equal-max handling, whether old starts remain incorrectly eligible, and whether the current start is inserted with the previous prefix cost. Check whether the tie-break chooses the smallest *last* start rather than lexicographically smallest forward starts. Avoid reconstructing entire schedules for every DP state.

Suggested pacing: 0–10 minutes inspect the customer message, fixture and constraints; 10–25 formulate/implement a correct baseline and independent tiny oracle; 25–48 optimize the expensive operation; 48–55 verify boundary/tie cases and large data; 55–60 explain invariants and limits. This is an ambitious 9/10; a credible partially optimized solution with clear measurements is preferable to a broken one-shot. Ask why the feasible starts form a contiguous interval, why maxima groups can be merged amortized, how ties compose, and how reconstruction is verified. Inspect candidate changes, tests and actual command output. A candidate should be able to defend the chosen approach without reading every line of generated code.
