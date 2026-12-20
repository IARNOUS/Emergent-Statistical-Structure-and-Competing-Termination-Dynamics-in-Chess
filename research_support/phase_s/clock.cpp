#define main previous_parser_main
#include "../phase_o/src/parse_extended.cpp"
#undef main
#include <vector>
#include <cmath>
#include <cstdio>
#include <cassert>
int state(int a,int b,int base,int bonus,int n){
 // ratio of clock balance to total budget earned so far
 int scarce=(min(a,b)*4<base+n*bonus);
 int lead=abs(a-b)*10<base+n*bonus?1:(a>b?2:0);
 return lead+3*scarce;
}
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 string s;Game g;vector<int> clk;bool active=false;
 // Control, band, gap, step, state, next (6,7 board W,B;8,9 flag W,B;10 draw)
 map<tuple<string,int,int,int,int,int>,ll> hist;
 map<tuple<string,int,int,int>,array<ll,5>> use;
 ll read=0,eligible=0,complete=0,invalid=0;
 auto finish=[&](){
 if(!active)return;
 read++;
 if(g.bot()||g.tournament()||!g.allowed()||!controls.count(g.tc)||!g.ended||!g.plies)return;
 int w=rating(g.wr),b=rating(g.br),r=(w+b)/400*200,gap=w-b;
 if(w<0||b<0||r<800||r>2000||gap< -100||gap>=100||g.result=="*")return;
 eligible++;
 if((int)clk.size()!=g.plies)return;
 int T=stoi(g.tc),I=stoi(g.tc.substr(g.tc.find('+')+1)),a=T,d=T;
 bool valid=true;
 for(int j=0;j<min(100,g.plies);j++){
   int &bal=j%2?d:a;
   if(clk[j]<0||clk[j]>bal+I+1)valid=false;
   bal=clk[j];
 }
 if(!valid){invalid++;return;}
 complete++;a=d=T;int st=1;
 for(int j=0;j<min(100,g.plies);j++){
  int &bal=j%2?d:a;
  auto &v=use[{g.tc,r,j/20,(j%2?-gap:gap)>0?1:0}];
  v[0]++;v[1]+=max(0,bal+I-clk[j]);v[2]+=clk[j];v[3]+=clk[j]*4<T+(j/2+1)*I;v[4]+=bal+I<clk[j];
  bal=clk[j];
  if(j+1==g.plies||(j+1)%20==0){
    int nxt=state(a,d,T,I,(j+1)/2);
    if(j+1==g.plies)nxt=g.result=="1/2-1/2"?10:(g.cause()=="clock"?8:6)+(g.result=="0-1");
    hist[{g.tc,r,floorbin(gap,25),j/20,st,nxt}]++;st=nxt;
  }
 }
 };
 while(getline(cin,s)){
   if(s.rfind("[Event ",0)==0){finish();g=Game{};active=true;clk.clear();}
   if(!active||s.empty())continue;
   if(s[0]=='['){g.tag(s);continue;}
   if(!controls.count(g.tc)||g.bot()||g.tournament()||!g.allowed())continue;
   g.moves(s);
   size_t pos=0;
   while((pos=s.find("[%clk ",pos))!=string::npos){
    pos+=6;int h,m,l;
    if(sscanf(s.c_str()+pos,"%d:%d:%d",&h,&m,&l)==3)clk.push_back(h*3600+m*60+l);
   }
 }
 // Discard the final record at the compressed prefix boundary.
 cerr<<"prefix games "<<read<<" eligible "<<eligible<<" complete "<<complete<<" invalid "<<invalid<<endl;
 if(complete<10000)return 2;
 ofstream out("reduced/transitions.csv"),u("reduced/pace.csv"),z("reduced/coverage.csv");
 out<<"tc,r,g,j,s,t,n\n";
 for(auto &[k,n]:hist){auto [t,r,g,j,s,h]=k;out<<t<<','<<r<<','<<g<<','<<j<<','<<s<<','<<h<<','<<n<<'\n';}
 u<<"tc,r,j,higher,moves,spent,remaining,low,rounding\n";
 for(auto &[k,v]:use){auto [t,r,j,h]=k;u<<t<<','<<r<<','<<j<<','<<h;for(auto n:v)u<<','<<n;u<<'\n';}
 z<<"raw,eligible,complete,invalid\n"<<read<<','<<eligible<<','<<complete<<','<<invalid<<'\n';
 if(!out||!u||!z)return 3;
}