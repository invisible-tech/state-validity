import sys
import bisect

def solve(N: int, checkpoints: list) -> int:
    K = 120
    
    C = checkpoints
    h_list = [[] for _ in range(N)]
    sorted_j = [[], []]
    
    ans = 0
    for i in range(N):
        if C[i][9] > ans:
            ans = C[i][9]
            
    for k in range(N):
        Ck = C[k]
        Sk = Ck[0]
        Wk = Ck[9]
        opp = 1 - Sk
        
        found_for_k = []
        
        Ck_7 = Ck[7]
        Ck_5 = Ck[5]
        Ck_6 = Ck[6]
        Ck_8 = Ck[8]
        
        sorted_opp = sorted_j[opp]
        
        for idx in range(len(sorted_opp) - 1, -1, -1):
            max_v_j, j = sorted_opp[idx]
            
            max_possible = max_v_j + Wk
            if len(found_for_k) == K and max_possible <= found_for_k[0][0]:
                break
                
            Cj = C[j]
            best_val_for_j = Cj[9] + Wk
            
            if Cj[2] <= Ck_7:
                hj_list = h_list[j]
                Cj_4 = Cj[4]
                for h_idx in range(len(hj_list) - 1, -1, -1):
                    val_h, h = hj_list[h_idx]
                    
                    if len(found_for_k) == K and val_h + Wk <= found_for_k[0][0]:
                        break
                        
                    Ch = C[h]
                    if Ck_5 <= Ch[1] <= Ck_6 and Ch[3] + Cj_4 <= Ck_8:
                        if val_h + Wk > best_val_for_j:
                            best_val_for_j = val_h + Wk
                        break
                        
            if best_val_for_j > ans:
                ans = best_val_for_j
                
            if len(found_for_k) < K:
                bisect.insort(found_for_k, (best_val_for_j, j))
            else:
                if best_val_for_j > found_for_k[0][0]:
                    bisect.insort(found_for_k, (best_val_for_j, j))
                    found_for_k.pop(0)
                    
        h_list[k] = found_for_k
        
        max_v_k = Wk
        if found_for_k:
            if found_for_k[-1][0] > max_v_k:
                max_v_k = found_for_k[-1][0]
                
        bisect.insort(sorted_j[Sk], (max_v_k, k))
        
    return ans

def main() -> None:
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    N = int(input_data[0])
    checkpoints = []
    idx = 1
    for _ in range(N):
        if idx >= len(input_data): break
        S = int(input_data[idx])
        A = int(input_data[idx+1])
        B = int(input_data[idx+2])
        C_val = int(input_data[idx+3])
        D = int(input_data[idx+4])
        L = int(input_data[idx+5])
        R = int(input_data[idx+6])
        Q = int(input_data[idx+7])
        Z = int(input_data[idx+8])
        W = int(input_data[idx+9])
        checkpoints.append([S, A, B, C_val, D, L, R, Q, Z, W])
        idx += 10
        
    result = solve(N, checkpoints)
    print(result)

if __name__ == "__main__":
    main()
