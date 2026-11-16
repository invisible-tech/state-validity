import sys
import heapq

def solve(n: int, P: list) -> int:
    D1 = [0] + [P[0][j] - P[0][j-1] if j > 0 else P[0][0] for j in range(n)]
    D2 = [0] + [P[1][j] - P[1][j-1] if j > 0 else P[1][0] for j in range(n)]
    
    beam_size = 20000
    
    initial_state = (tuple(range(1, n + 1)), tuple(range(1, n + 1)))
    states = {initial_state: 0}
    
    trans_cache = {}
    
    def get_trans(arr):
        if arr in trans_cache:
            return trans_cache[arr]
        res = []
        for i in range(n - 1):
            if arr[i] != 0:
                ns = list(arr); ns[i+1] = ns[i]; ns[i] = 0
                res.append(tuple(ns))
            if arr[i+1] != 0:
                ns = list(arr); ns[i] = ns[i+1]; ns[i+1] = 0
                res.append(tuple(ns))
        
        # Deduplicate, though the moves won't create duplicates in a single step
        trans_cache[arr] = res
        return res

    for step in range(1, n + 1):
        next_states = {}
        
        for (a1, a2), score in states.items():
            s1 = D1[a1[step - 1]]
            s2 = D2[a2[step - 1]]
            
            # 1. No op
            base = score + s1 + s2
            if base > next_states.get((a1, a2), -1):
                next_states[(a1, a2)] = base
                
            # 2. Op on line 1
            for n_a1 in get_trans(a1):
                new_score = score + D1[n_a1[step - 1]] + s2
                if new_score > next_states.get((n_a1, a2), -1):
                    next_states[(n_a1, a2)] = new_score
                    
            # 3. Op on line 2
            for n_a2 in get_trans(a2):
                new_score = score + s1 + D2[n_a2[step - 1]]
                if new_score > next_states.get((a1, n_a2), -1):
                    next_states[(a1, n_a2)] = new_score
                    
        if len(next_states) > beam_size:
            states = dict(heapq.nlargest(beam_size, next_states.items(), key=lambda x: x[1]))
        else:
            states = next_states
            
    return max(states.values())

def main() -> None:
    input = sys.stdin.readline
    try:
        n_str = input().strip()
        if not n_str: return
        n = int(n_str)
        P = []
        for _ in range(2):
            line = input().split()
            P.append([int(x) for x in line[:n]] if line else [])
        result = solve(n, P)
        print(result)
    except (EOFError, ValueError):
        pass

if __name__ == "__main__":
    main()
