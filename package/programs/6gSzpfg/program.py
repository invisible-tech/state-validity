import sys
from itertools import combinations
import math

def sim(H, D, G, pre_indices):
    # m = [H, D, G, id]
    mods = [[H[i], D[i], G[i], i] for i in range(len(H))]
    
    total_ignited = 0
    p_mods = [m for m in mods if m[3] in pre_indices]
    p_mods.sort(key=lambda x: x[2])
    
    for pm in p_mods:
        pm[0] += pm[1] + total_ignited
        pm[1] ^= pm[0]
        total_ignited += 1
        
    cycle = 1
    while cycle < 10000:
        mods.sort(key=lambda x: x[2])
        ignitions = 0
        processed = 0
        
        for m in mods:
            div = m[1] + 1
            if div != 0 and m[0] % div == processed:
                m[0] += m[1] + total_ignited
                m[1] ^= m[0]
                total_ignited += 1
                ignitions += 1
            processed += 1
            
        while True:
            merged = False
            new_mods = []
            i = 0
            n_mods = len(mods)
            while i < n_mods:
                if i < n_mods - 1 and mods[i][1] == mods[i+1][1]:
                    new_mods.append([
                        mods[i][0] + mods[i+1][0],
                        mods[i][1] + cycle,
                        (mods[i][2] + mods[i+1][2]) % 7,
                        mods[i][3]
                    ])
                    merged = True
                    i += 2
                else:
                    new_mods.append(mods[i])
                    i += 1
            mods = new_mods
            if not merged:
                break
                
        if ignitions == 0:
            break
        cycle += 1
        
    return sum(m[0] for m in mods) * len(mods)

def main() -> None:
    data = sys.stdin.read().split()
    if not data:
        return
    N = int(data[0])
    S = int(data[1])
    H = [int(x) for x in data[2 : 2+N]]
    D = [int(x) for x in data[2+N : 2+2*N]]
    G = [int(x) for x in data[2+2*N : 2+3*N]]
    
    max_score = -float('inf')
    
    # If the number of combinations is extremely large, we limit it to avoid TLE
    # but normally this is an NP-hard chaotic simulation where N is small.
    if math.comb(N, S) > 200000:
        # Fallback greedy/heuristic approach just in case
        # We will pick the modules with largest H or largest D
        # Just score them individually and pick top S
        individual_scores = []
        for i in range(N):
            individual_scores.append((sim(H, D, G, {i}), i))
        individual_scores.sort(reverse=True, key=lambda x: x[0])
        best_indices = set(x[1] for x in individual_scores[:S])
        print(sim(H, D, G, best_indices))
        return

    for combo in combinations(range(N), S):
        score = sim(H, D, G, set(combo))
        if score > max_score:
            max_score = score
            
    print(max_score)

if __name__ == '__main__':
    main()
