# Genetic Research Trait Selection

You run a genetic research lab with N experimental subjects arranged in an inheritance tree (N-1 parent-offspring relationships). Each subject can express T different genetic traits ( 0 to T-1 ). Each subject i has a research value R[i] representing the scientific importance of studying this subject and a trait mask E[i] indicating which genetic traits this subject expresses (bitmask where bit j is 1 if trait j is expressed). You must decide which subjects to include in your study. It is given that subject efficiency= (sum of R[i]) + (number of unique traits observed × T_BONUS) Selected subjects must form an independent set (no two subjects with a direct parent-offspring relationship can both be selected, due to genetic redundancy concerns). You should track which genetic traits are observed across all selected subjects using a bitmask. You receive a trait diversity grant T_BONUS for each unique trait observed in at least one selected subject. Find the maximum value of the total subject efficiency. Note: Each subject selection is independent with only the soft constraint of maximizing trait diversity. No forced inheritance patterns or cascading selections.

## Requirements

- Write a Python 3 solution at **`/app/solution.py`**.
- Expose **`def main() -> None:`** that reads from **stdin** and writes to **stdout**.
- Do not print debug text to stdout.

## Sample tests

### Sample 1

**Input:**
```
1
500
31
0
5
100
```

**Output:**
```
1000
```

### Sample 2

**Input:**
```
3
100
200
300
1
2
3
2
1 2
1 3
2
50
```

**Output:**
```
600
```

### Sample 3

**Input:**
```
23
779
235
943
291
479
341
747
209
664
290
33
144
105
865
569
76
193
650
136
581
361
981
637
2
4
12
6
4
9
13
12
11
14
4
4
10
5
14
8
9
11
4
13
3
14
13
22
1 2
1 3
1 4
1 5
5 6
4 7
1 8
5 9
8 10
5 11
9 12
10 13
13 14
12 15
13 16
2 17
4 18
2 19
16 20
12 21
3 22
3 23
4
19
```

**Output:**
```
7903
```
