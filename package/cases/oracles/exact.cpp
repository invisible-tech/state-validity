#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){string mode=argv[1];
if(mode!="land"){cerr<<"modes: land\n";return 2;}
{int n,m;cin>>n>>m;vector<int>a(n),b(m);for(int&i:a)cin>>i;for(int&i:b)cin>>i;vector<vector<int>>F(m,vector<int>(n));for(int j=0;j<m;j++)for(int s=0;s+b[j]<=n;s++){vector<int>w(a.begin()+s,a.begin()+s+b[j]);sort(w.begin(),w.end());int k=set<int>(w.begin(),w.end()).size();F[j][s]=w[k-1];}int S=1<<m;vector<int>dp(S,INT_MIN/2),pos(S),pre(S);dp[0]=0;for(int s=1;s<S;s++){int j=__builtin_ctz(s);pos[s]=pos[s^(1<<j)]+b[j];}for(int s=0;s<S;s++)for(int j=0;j<m;j++)if(!(s>>j&1)){int t=s|1<<j,v=dp[s]+F[j][pos[s]];if(v>dp[t]){dp[t]=v;pre[t]=j;}}cout<<dp.back()<<"\n";vector<int>path;int s=S-1;while(s){int j=pre[s];path.push_back(b[j]);s^=1<<j;}reverse(path.begin(),path.end());for(int j:path)cout<<j<<" ";cout<<"\n";}}
