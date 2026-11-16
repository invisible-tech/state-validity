# Ember and Fuse

You are the caretaker of a line of ember modules . Each module has three integer properties: heat H , drift D and a glow sign G. The modules evolve in repeated cycles until the system calms (no module ignites during a cycle). Each cycle proceeds like this: Reorder the modules by G ascending (stable if needed). Process modules in that order, keeping a counter processed = number of modules already processed in this cycle (starts at 0 for the first module of the cycle). For each module in order: If H % (D + 1) == processed , the module ignites : H += D + total_ignited_so_far (where total_ignited_so_far counts modules that have ignited so far — across cycles — including those ignited earlier in this same cycle), D ^= H (bitwise XOR), The module is marked ignited and total_ignited_so_far++ . Whether it ignites or not, we increment processed by 1. After finishing the cycle's per-module processing, merge adjacent modules (in their current order) that share the same D . When two adjacent modules with D equal combine into a single module: H = H1 + H2 D = D1 + cycle_number (cycle numbers start from 1 for the first simulated cycle; see notes below) G = (G1 + G2) % 7 Repeat merging passes until no adjacent pair shares D (a single cycle may trigger multiple sequential merges). Advance to the next cycle. Repeat until a full cycle occurs with no ignitions. Score at the end = (sum of all H values) × (number of modules remaining) . Before simulation starts you are allowed to pre-ignite any S modules. Pre-ignited modules are treated as if they ignited in cycle 0 and are processed (only once) before cycle 1 — they apply their ignition effects during this initial pre-ignition pass in G ascending order, contributing to the total_ignited_so_far used by later ignitions. (Each pre-ignite applies exactly once at simulation start.) Given N modules and an integer S , choose any set of S modules to pre-ignite (you pick which ones) so that after running the evolution described above the final score is maximized . Find the maximum possible score .

## Requirements

- Write a Python 3 solution at **`/app/solution.py`**.
- Expose **`def main() -> None:`** that reads from **stdin** and writes to **stdout**.
- Do not print debug text to stdout.

## Sample tests

### Sample 1

**Input:**
```
3
1
6
14
10
7
6
-2
4
0
6
```

**Output:**
```
132
```

### Sample 2

**Input:**
```
3
3
18
-5
16
9
-2
-1
6
4
0
```

**Output:**
```
75
```

### Sample 3

**Input:**
```
4
0
3
10
14
18
3
8
9
3
3
5
6
4
```

**Output:**
```
135
```
