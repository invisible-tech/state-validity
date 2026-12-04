# Pass Ledger

Synthetic task written for this template. It is not one of the study's tasks, and no agent was run on it. Its working state is the last chosen colour together with a one-time allowance, and the defect it is built to illustrate is a representation that drops the allowance from the state: two histories with different permitted futures share one program state.

## Statement

A ledger has N entries. Entry i has a value v_i and a colour c_i, which is 1 or 2. You choose a subsequence of the entries (any subset, kept in ledger order). Consecutive chosen entries must have different colours, except that at most once in the whole subsequence you may choose an entry with the same colour as the chosen entry immediately before it (the pass). Output the largest possible total value of a permitted subsequence. Choosing no entry is permitted and has value 0.

## Constraints

* 1 <= N <= 2,000
* 1 <= v_i <= 10^6
* c_i is 1 or 2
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
3 1
```

**Output:**

```text
12
```

Two entries of the same colour, using the pass once; all three would need it twice.

**Input:**

```text
4
4 1
6 2
9 2
2 1
```

**Output:**

```text
21
```

All four entries; the pass is used between entries 2 and 3.

**Input:**

```text
5
10 2
1 1
10 2
1 1
10 2
```

**Output:**

```text
32
```

All five entries; the colours alternate, so the pass is not needed.
