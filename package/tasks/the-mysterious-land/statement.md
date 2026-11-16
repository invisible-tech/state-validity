# The Mysterious Land

Once upon a time, there was a magical land with n artifacts. Each artifact has a mysterious power of a[i] . These artifacts are protected by a spell such that they can only be used in groups of a particular size. The spell is encoded in an array b of length m and with values, indicating the length of each group . You should divide the artifacts into m non-overlapping contiguous subarrays , with the first subarray having a length of b[1] , the second subarray having a length of b[2] , and so on, and use each group of artifacts independently. It is guaranteed that the sum of all the elements in b is exactly n . Let's say that you sort the powers of a group of artifacts a[L, R] in ascending order. Then, the power of the artifact with the the k-th smallest value where k is the number of distinct powers in that group of artifacts is considered to be its magic value . You are told that a group of artifacts provide you with a level up factor equivalent to the sum of magic value of all m subarray's of artifacts. You are allowed to reorder the elements in b in any way you want. Find the maximum possible value of level up factor .

## Requirements

- Write a Python 3 solution at **`/app/solution.py`**.
- Expose **`def main() -> None:`** that reads from **stdin** and writes to **stdout**.
- Do not print debug text to stdout.

## Sample tests

### Sample 1

**Input:**
```
5
2
1
1
2
2
2
2
3
```

**Output:**
```
3
```

### Sample 2

**Input:**
```
7
3
2
2
3
4
4
5
5
2
2
3
```

**Output:**
```
11
```

### Sample 3

**Input:**
```
10
4
1
2
3
3
3
3
3
3
3
3
3
3
3
1
```

**Output:**
```
12
```
