# Relay Ledger

Synthetic task written for this template. It is not one of the study's tasks, and no agent was run on it. It is small enough that an exhaustive oracle settles every instance up to N = 16, and its working state (the colours of the last two chosen entries) is of the kind the paper calls retained history.

## Statement

A ledger has N entries. Entry i has a value v_i and a colour c_i. You choose a subsequence of the entries (any subset, kept in ledger order) so that the colour of every chosen entry differs from the colours of the two chosen entries immediately before it (one entry, if only one precedes it; no condition on the first). Output the largest possible total value of a chosen subsequence. Choosing no entry is permitted and has value 0.

## Constraints

* 1 <= N <= 2,000
* 1 <= v_i <= 10^6
* 1 <= c_i <= 3
* Time limit per test: 2 seconds. Memory limit: 256 MB.

## Input

The first line holds N. Each of the next N lines holds v_i and c_i.

## Output

One integer: the largest total value of a permitted subsequence.

## Samples

**Input:**

```text
3
5 1
7 1
3 2
```

**Output:**

```text
10
```

Entries 2 and 3 (colours 1 and 2) are permitted together; entries 1 and 2 share a colour and are not.

**Input:**

```text
4
4 1
6 2
9 3
2 1
```

**Output:**

```text
21
```

All four entries: the colours 1, 2, 3, 1 each differ from the two before them.

**Input:**

```text
6
3 1
8 2
5 3
4 1
6 2
2 3
```

**Output:**

```text
28
```

All six entries (colours 1, 2, 3, 1, 2, 3).
