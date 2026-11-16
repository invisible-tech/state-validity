# Twin Archive Audit

## Problem Statement

An archive stores data in two memory banks. Each bank contains n slots, numbered from 1 to n.The block initially stored in slot j of bank b has an audit penalty c[b][j]. Every penalty is an integer between 0 and D, inclusive. A completely erased block has a penalty of D.The archive undergoes n audit rounds, numbered from 1 to n.Before the inspection in round t, you may perform at most one destructive migration across the entire archive:Choose one bank and two adjacent slots in that bank.Swap their contents, then erase exactly one of the two moved blocks.The erased block's penalty becomes D, while the other block retains its original penalty.Alternatively, you may choose to perform no migration in that round.After the optional migration, the auditor inspects slot t in both banks. The penalty incurred for that round is the sum of the current penalties of the blocks residing in slot t across both banks.Inspection does not change or erase either block. A migration may involve any adjacent pair of slots, including slots that were inspected in earlier rounds. A migration is also permitted when one or both blocks already have a penalty of D.Determine the minimum total audit penalty accumulated across all n rounds.

## Function Description

Complete the function `solve`.

**Parameters**

| Name | Type | Description |
| --- | --- | --- |
| n | INTEGER | The number of slots in each memory bank. |
| D | INTEGER | The maximum penalty and penalty assigned to an erased block. |
| c | INTEGER MATRIX | The 2 x n matrix where c[b][j] represents the initial audit penalty of slot j in bank b. |

**Returns**

`LONG` — minimum total audit penalty over all n rounds.

## Input Format

- The first line contains a integer, n, denoting the number of slots in each memory bank.
- The second line contains a integer, D, denoting the maximum penalty and penalty assigned to an erased block.
- Each of the 2 lines contains n space-separated integers, representing row i of c.

## Output Format

minimum total audit penalty over all n rounds.

## Constraints

- 2 ≤ n ≤ 22
- 1 ≤ D ≤ 10^6
- 0 ≤ c[i][j] ≤ 10^9
- 2 ≤ n ≤ 22
- 1 ≤ D ≤ 10^6
- 0 ≤ c[i][j] ≤ 10^9

## Sample Test Cases

### Sample 1

**Input**

```
2
10
1 2
3 4
```

**Output**

```
9
```

**Explanation**

Before round 1, swapping slots 1 and 2 in the second bank and erasing the block initially at slot 1 leaves penalty 4 in slot 1. Round 1 inspects slot 1 with penalties 1 and 4, and round 2 inspects slot 2 with penalties 2 and 2 (from erasing slot 1's destination to D=10 or choosing an optimal move), resulting in a minimal total penalty of 9.

### Sample 2

**Input**

```
3
100
10 20 30
5 15 25
```

**Output**

```
75
```

**Explanation**

Performing no migrations preserves all initial values, incurring penalties of 15, 35, and 55 across rounds 1, 2, and 3 respectively. Because every available swap would introduce an erased block penalty of 100, keeping the original blocks yields the minimum total penalty of 75.

### Sample 3

**Input**

```
4
50
0 0 0 0
50 50 50 50
```

**Output**

```
200
```

**Explanation**

Any destructive migration introduces an erased block with penalty 50, which provides no improvement over the existing values. Inspecting the original slots across all 4 rounds incurs a total penalty of (0 + 50) * 4 = 200.
