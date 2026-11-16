# Shift Ledger

Synthetic task written for this template. It is not one of the study's tasks, and no agent was run on it. Its working state is a short run counter (how many night shifts end the chosen sequence), and the defect it is built to illustrate is a transition that applies the wrong update when a shift is skipped.

## Statement

A ledger lists N shifts in order. Shift i has a value v_i, which may be negative, and a type: `D` (day) or `N` (night). You choose any subset of the shifts, kept in ledger order. Among the chosen shifts, taken in that order, no three consecutive chosen shifts may all be night shifts. Shifts between them in the ledger that were not chosen do not count: two chosen night shifts are consecutive whenever no chosen shift lies between them, whatever lies between them in the ledger. Output the largest possible total value of a permitted choice. Choosing no shift is permitted and has value 0.

## Constraints

* 1 <= N <= 2,000
* -10^6 <= v_i <= 10^6
* Each type is `D` or `N`.
* Time limit per test: 2 seconds. Memory limit: 256 MB.

## Input

The first line holds N. Each of the next N lines holds v_i and the type.

## Output

One integer: the largest total value of a permitted choice.

## Samples

**Input:**

```text
3
5 N
6 N
7 N
```

**Output:**

```text
13
```

Any two of the three night shifts; all three in a row are not permitted.

**Input:**

```text
3
3 D
-2 D
4 N
```

**Output:**

```text
7
```

Shifts 1 and 3; the negative day shift is skipped.

**Input:**

```text
4
8 N
8 N
8 N
2 D
```

**Output:**

```text
18
```

Two of the night shifts and the day shift; the three night shifts together are not permitted, and skipping the middle one does not make the first and third non-consecutive.
