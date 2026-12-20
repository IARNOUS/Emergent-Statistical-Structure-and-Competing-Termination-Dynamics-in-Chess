#define main archived_main
#include "../phase_o/src/parse_extended.cpp"
#undef main
#include <random>
#include <sstream>
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 mt19937 rng(stoul(argv[1]));
 string line,moves;Game g;bool active=false,selected=false;
 using Key=tuple<string,int,int>;map<Key,vector<string>> bins;map<Key,ll> count;
 ll total=0,sampled=0,eligible=0,tagged=0;
 auto finish=[&](){
 if(!active)return;
 total++;if(!selected)return;
 sampled++;
 if(g.bot()||g.tournament()||!g.allowed()||!controls.count(g.tc)||!g.ended||!g.plies)return;
 int w=rating(g.wr),b=rating(g.br),r=(w+b)/400*200,gap=w-b;
 if(w<0||b<0||r<800||r>2000||gap< -100||gap>=100||g.result=="*")return;
 if(g.plies<=80)return;
 eligible++;tagged+=moves.find("[%eval ")!=string::npos;
 int outcome=g.result=="1/2-1/2"?4:(g.cause()=="clock"?2:0)+(g.result=="0-1");
 Key k={g.tc,r,floorbin(gap,25)};
 ll seen=++count[k];auto &v=bins[k];
 ll slot=seen<=110?seen-1:uniform_int_distribution<ll>(0,seen-1)(rng);
 if(slot>=110)return;
 ostringstream row; row<<g.tc<<'\t'<<r<<'\t'<<floorbin(gap,25)<<'\t'<<g.plies<<'\t'<<outcome<<'\t'<<moves<<'\n';if(slot==v.size())v.push_back(row.str());else v[slot]=row.str();
 };
 while(getline(cin,line)){
 if(line.rfind("[Event ",0)==0){finish();active=true;selected=true;g=Game{};moves.clear();}
 if(!active||!selected||line.empty())continue;
 if(line[0]=='['){g.tag(line);continue;}
 if(!controls.count(g.tc)||g.bot()||g.tournament()||!g.allowed())continue;
 g.moves(line);moves+=line+" ";
 }
 if(eligible<5000||bins.size()!=336)return 2;
 ofstream f("reduced/design.csv");f<<"tc,r,g,population,drawn\n";
 for(auto &[k,v]:bins){
 auto [t,r,d]=k;f<<t<<','<<r<<','<<d<<','<<count[k]<<','<<v.size()<<'\n';
 for(auto &row:v)cout<<row;
 }
 ofstream z("reduced/sample.csv");z<<"raw,sampled,eligible,tagged\n"<<total<<','<<sampled<<','<<eligible<<','<<tagged<<'\n';
}