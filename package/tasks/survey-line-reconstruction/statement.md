# Survey Line Reconstruction

## Problem Statement

A restoration workshop is rebuilding two historical survey lines.Each line contains n + 1 numbered markers, from 0 to n. Marker 0 is permanently fixed at position 0.Let x[b][j] be the position of marker j on line b, where b is in {1, 2}. Positions are integers and must always satisfy:0 = x[b][0] <= x[b][1] <= ... <= x[b][n]Different markers may occupy the same position. The distance between any two consecutively numbered markers must not exceed 10^6.A blueprint specifies the required final positions p[b][1], p[b][2], ..., p[b][n] for each line b.You may freely choose the starting positions of every marker except marker 0, provided they satisfy the non-decreasing condition and the maximum consecutive distance condition. Your chosen starting arrangement does not have to match the blueprint.The restoration proceeds for exactly n rounds.InspectionAt the beginning of round t (for t from 1 to n), let r = n - t + 1.The inspector measures the distance between markers r - 1 and r on both lines. Their combined length is added to your score:(x[1][r] - x[1][r-1]) + (x[2][r] - x[2][r-1])Inspection does not change the marker positions.ReconstructionAfter the inspection in round t, you may perform at most one reconstruction operation across the two lines, or do nothing.To perform an operation, choose one line, an index j (1 <= j < n), and an integer expansion length d (0 <= d <= 10^6). You may then apply either of the following operations, provided its condition holds:Operation A (reconstruct a collapsed left interval):Allowed when x[j] = x[j-1].Update the positions as follows:x'[j] = x[j+1]x'[k] = x[k] + d for every k from j + 1 to nAll other positions remain unchanged.Operation B (reconstruct a collapsed right interval):Allowed when x[j] = x[j+1].Update the positions as follows:x'[j] = x[j-1] + dx'[k] = x[k] + d for every k from j + 1 to nAll other positions remain unchanged.All expressions on the right-hand sides use the positions before the operation.After the optional reconstruction operation in round n, every marker must be at its prescribed blueprint position: x[b][j] = p[b][j] for all b in {1, 2} and 1 <= j <= n.Find the maximum total inspection score achievable over all valid choices of the starting arrangements and reconstruction operations.

## Function Description

Complete the function `solve`.

**Parameters**

| Name | Type | Description |
| --- | --- | --- |
| n | INTEGER | The number of intervals on each line. |
| P | INTEGER MATRIX | The 2 x n matrix where row b - 1 contains the blueprint positions for line b. |

**Returns**

`LONG` — maximum total inspection score achievable.

## Input Format

- The first line contains a integer, n, denoting the number of intervals on each line.
- Each of the 2 lines contains n space-separated integers, representing row i of P.

## Output Format

maximum total inspection score achievable.

## Constraints

- 2 ≤ n ≤ 20
- 0 ≤ P[i][1] ≤ 10^6
- 0 ≤ p[b][j] - p[b][j-1] ≤ 10^6
- 0 ≤ p[b][j]  ≤ 2 * 10^7
- 2 ≤ n ≤ 20
- 0 ≤ P[i][1] ≤ 10^6
- 0 ≤ p[b][j] - p[b][j-1] ≤ 10^6
- 0 ≤ p[b][j]  ≤ 2 * 10^7

## Sample Test Cases

### Sample 1

**Input**

```
2
10 20
5 10
```

**Output**

```
30
```

**Explanation**

Starting directly with markers at their final blueprint positions requires no reconstruction operations. The inspection measures interval lengths totaling 20 on the first line and 10 on the second line, reaching the maximum score of 30.

### Sample 2

**Input**

```
3
0 0 0
11 22 33
```

**Output**

```
33
```

**Explanation**

Configuring the markers directly at their blueprint positions yields an inspection sum of 0 on the first line and 33 on the second line, producing the optimal total score of 33.

### Sample 3

**Input**

```
4
100 200 300 400
100 200 300 400
```

**Output**

```
800
```

**Explanation**

Placing all markers at their final positions from the start allows each line to contribute 400 to the score across all four rounds, achieving the maximum total of 800.
