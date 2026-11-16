# Twin Echo Relay

## Problem Statement

You are given N checkpoints in chronological order. Each checkpoint belongs to side 0 or side 1. You may accept any subsequence of the checkpoints, but consecutive accepted checkpoints must have different sides.Suppose h, j, and k are three consecutive accepted checkpoints, in that chronological order. Since accepted sides alternate, h and k are on the same side, while j is on the opposite side.Checkpoint k may be accepted only when all three conditions hold:L[k] <= A[h] <= R[k]B[j] <= Q[k]C[h] + D[j] <= Z[k]The first accepted checkpoint is always legal.The second accepted checkpoint is legal whenever its side differs from the first accepted checkpoint. The numeric compatibility conditions are checked only from the third accepted checkpoint onward.Every accepted checkpoint i contributes reward W[i].Determine the maximum total reward obtainable from a valid accepted subsequence.Checkpoint fieldsS is the side of the checkpoint and is either 0 or 1.A is the same-side signature used when this checkpoint is two accepted steps behind a future checkpoint.B is the cross-side signature used when this checkpoint is immediately before a future checkpoint.C is the same-side load.D is the cross-side load.L and R are the inclusive allowed range for the A-value of the checkpoint two accepted steps earlier.Q is the maximum allowed B-value of the immediately previous checkpoint.Z is the maximum allowed value of C[h] + D[j].W is the reward earned by accepting the checkpoint.

## Function Description

Complete the function `solve`.

**Parameters**

| Name | Type | Description |
| --- | --- | --- |
| N | INTEGER | Number of checkpoints |
| checkpoints | INTEGER MATRIX | Checkpoint  : S A B C D L R Q Z W |

**Returns**

`INTEGER` —  the maximum total reward obtainable from a valid accepted subsequence.

## Input Format

- The first line contains a integer, N, denoting the 
- Each of the N lines contains 10 space-separated integers, representing row i of checkpoints.

## Output Format

 the maximum total reward obtainable from a valid accepted subsequence.

## Constraints

- 1 ≤ N ≤ 10^5
- 0 ≤ checkpoints[i][j] ≤ 10^9
- 1 ≤ N ≤ 10^5
- 0 ≤ checkpoints[i][j] ≤ 10^9

## Sample Test Cases

### Sample 1

**Input**

```
4
0 2 0 1 0 0 0 0 0 5
0 8 0 1 0 0 0 0 0 9
1 0 4 0 1 0 0 0 0 1
0 0 0 0 0 1 3 4 10 100

```

**Output**

```
106

```

**Explanation**

Accept checkpoints 1, 3, and 4. Their sides are 0, 1, and 0. For the triple consisting of these checkpoints, A[1] = 2 lies in [1, 3], B[3] = 4 is at most Q[4] = 4, and C[1] + D[3] = 1 + 1 = 2 is at most Z[4] = 10. The earned reward is 5 + 1 + 100 = 106.

### Sample 2

**Input**

```
4
0 4 0 2 0 0 0 0 0 5
0 9 0 8 0 0 0 0 0 20
1 0 3 0 2 0 0 0 0 7
0 0 0 0 0 4 4 3 4 100

```

**Output**

```
112

```

**Explanation**

Accept checkpoints 1, 3, and 4. Checkpoint 1 has A = 4, which exactly matches the required interval [4, 4] of checkpoint 4. Checkpoint 3 also satisfies B = 3 and D = 2 against checkpoint 4's limits. Checkpoint 2 is skipped because its A-value is 9 and would not satisfy the required interval. The total reward is 5 + 7 + 100 = 112.

### Sample 3

**Input**

```
5
0 5 0 4 0 0 0 0 0 10
1 6 7 2 3 0 0 0 0 20
0 8 9 1 4 5 5 7 7 30
1 11 2 6 5 6 6 9 6 40
0 0 0 0 0 8 8 2 6 50

```

**Output**

```
150

```

**Explanation**

Accept all five checkpoints. Their sides alternate as 0, 1, 0, 1, 0. For checkpoint 3, all three conditions hold exactly at their boundaries. The same is true for checkpoint 4 and checkpoint 5. Since every checkpoint can be accepted, the total reward is 10 + 20 + 30 + 40 + 50 = 150.
