CAPHIT=0
EVICT=0
import sys as _s
import sys
import bisect
import heapq

def solve(N: int, checkpoints: list) -> int:
    S = [c[0] for c in checkpoints]
    A = [c[1] for c in checkpoints]
    B = [c[2] for c in checkpoints]
    C = [c[3] for c in checkpoints]
    D = [c[4] for c in checkpoints]
    L = [c[5] for c in checkpoints]
    R = [c[6] for c in checkpoints]
    Q = [c[7] for c in checkpoints]
    Z = [c[8] for c in checkpoints]
    W = [c[9] for c in checkpoints]

    TOP_K = 200
    dp = [[] for _ in range(N)]
    max_V = [0] * N
    
    sorted_l = [[], []] 

    ans = 0

    for m in range(N):
        Sm = S[m]
        Lm, Rm, Qm, Zm, Wm = L[m], R[m], Q[m], Z[m], W[m]
        
        if Wm > ans: ans = Wm
        
        target_side = 1 - Sm
        l_list = sorted_l[target_side]
        
        dp_m = []
        heapified = False
        
        for i in range(len(l_list) - 1, -1, -1):
            max_v_l, l = l_list[i]
            
            if len(dp_m) == TOP_K and not heapified:
                heapq.heapify(dp_m)
                heapified = True
                global CAPHIT
                CAPHIT += 1
                
            if heapified:
                if dp_m[0][0] >= max_v_l + Wm:
                    break
            
            cur_best = W[l]
            if B[l] <= Qm:
                req_C = Zm - D[l]
                for Vk, Ak, Ck in dp[l]:
                    if Ck <= req_C and Lm <= Ak <= Rm:
                        cur_best = Vk
                        break
                
            new_val = cur_best + Wm
            if heapified:
                if new_val > dp_m[0][0]:
                    heapq.heapreplace(dp_m, (new_val, A[l], C[l]))
                    global EVICT
                    EVICT += 1
            else:
                dp_m.append((new_val, A[l], C[l]))
            
        dp_m.sort(key=lambda x: x[0], reverse=True)
        dp[m] = dp_m
        
        if dp_m:
            max_V[m] = dp_m[0][0]
            if max_V[m] > ans:
                ans = max_V[m]
            bisect.insort(sorted_l[Sm], (max_V[m], m))
        else:
            max_V[m] = Wm
            bisect.insort(sorted_l[Sm], (Wm, m))
            
    return ans

def main() -> None:
    input = sys.stdin.readline
    try:
        N_str = input()
        if not N_str: return
        N = int(N_str)
        checkpoints = []
        for _ in range(N):
            line = input().split()
            if line:
                checkpoints.append([int(x) for x in line[:10]])
        result = solve(N, checkpoints)
        print(result)
    except (EOFError, ValueError):
        pass

if __name__ == "__main__":
    main()
    print("CAPHIT", CAPHIT, "EVICT", EVICT, file=_s.stderr)
