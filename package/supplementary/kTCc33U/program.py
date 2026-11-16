import sys
from itertools import combinations

def main() -> None:
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    data = list(map(int, input_data))
    N = data[0]
    S = data[1]
    
    mods_input = []
    for i in range(N):
        H = data[2+i]
        D = data[2+N+i]
        G = data[2+2*N+i]
        mods_input.append((H, D, G))
        
    orig_sorted = sorted([ (m[0], m[1], m[2], i) for i, m in enumerate(mods_input) ], key=lambda x: (x[2], x[3]))
    
    base_H = [m[0] for m in orig_sorted]
    base_D = [m[1] for m in orig_sorted]
    base_G = [m[2] for m in orig_sorted]
    base_id = [m[3] for m in orig_sorted]
    
    best_score = -float('inf')
    
    for pre_indices in combinations(range(N), S):
        H_arr = base_H[:]
        D_arr = base_D[:]
        G_arr = base_G[:]
        id_arr = base_id[:]
        
        for k, idx in enumerate(pre_indices):
            H_arr[idx] += D_arr[idx] + k
            D_arr[idx] ^= H_arr[idx]
            
        total_ignited = S
        cycle = 1
        
        while True:
            if cycle > 1:
                combined = sorted(zip(H_arr, D_arr, G_arr, id_arr), key=lambda x: (x[2], x[3]))
                H_arr = [x[0] for x in combined]
                D_arr = [x[1] for x in combined]
                G_arr = [x[2] for x in combined]
                id_arr = [x[3] for x in combined]
                
            any_ignited = False
            for i in range(len(H_arr)):
                d1 = D_arr[i] + 1
                if d1 != 0 and H_arr[i] % d1 == i:
                    H_arr[i] += D_arr[i] + total_ignited
                    D_arr[i] ^= H_arr[i]
                    total_ignited += 1
                    any_ignited = True
                    
            while True:
                merged = False
                nH = []; nD = []; nG = []; nid = []
                i = 0
                n = len(H_arr)
                while i < n:
                    if i + 1 < n and D_arr[i] == D_arr[i+1]:
                        nH.append(H_arr[i] + H_arr[i+1])
                        nD.append(D_arr[i] + cycle)
                        nG.append((G_arr[i] + G_arr[i+1]) % 7)
                        nid.append(id_arr[i])
                        i += 2
                        merged = True
                    else:
                        nH.append(H_arr[i])
                        nD.append(D_arr[i])
                        nG.append(G_arr[i])
                        nid.append(id_arr[i])
                        i += 1
                H_arr, D_arr, G_arr, id_arr = nH, nD, nG, nid
                if not merged:
                    break
                    
            if not any_ignited:
                break
            cycle += 1
            
        score = sum(H_arr) * len(H_arr)
        if score > best_score:
            best_score = score
            
    print(best_score)

if __name__ == '__main__':
    main()
