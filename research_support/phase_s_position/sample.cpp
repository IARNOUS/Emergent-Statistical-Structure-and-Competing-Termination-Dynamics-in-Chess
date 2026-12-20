#define main archived_main
#include "../phase_o/src/parse_extended.cpp"
#undef main
#include <random>
#include <sstream>
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 mt19937 rng(stoul(argv[1]));
 string line,moves;Game g;bool active=false,selected=false;
 ll total=0,sampled=0,eligible=0,tagged=0;
 auto finish=[&](){
 if(!active)return;
 total++;if(!selected)return;
 sampled++;
 if(g.bot()||g.tournament()||!g.allowed()||!controls.count(g.tc)||!g.ended||!g.plies)return;
 int w=rating(g.wr),b=rating(g.br),r=(w+b)/400*200,gap=w-b;
 if(w<0||b<0||r<800||r>2000||gap< -100||gap>=100||g.result=="*")return;
 eligible++;tagged+=moves.find("[%eval ")!=string::npos;
 int outcome=g.result=="1/2-1/2"?4:(g.cause()=="clock"?2:0)+(g.result=="0-1");
 cout<<g.tc<<'\t'<<r<<'\t'<<floorbin(gap,25)<<'\t'<<g.plies<<'\t'<<outcome<<'\t'<<moves<<'\n';
 };
 while(getline(cin,line)){
 if(line.rfind("[Event ",0)==0){finish();active=true;selected=rng()%40==0;g=Game{};moves.clear();}
 if(!active||!selected||line.empty())continue;
 if(line[0]=='['){g.tag(line);continue;}
 if(!controls.count(g.tc)||g.bot()||g.tournament()||!g.allowed())continue;
 g.moves(line);moves+=line+" ";
 }
 if(eligible<5000)return 2;
 ofstream z("reduced/sample.csv");z<<"raw,sampled,eligible,tagged\n"<<total<<','<<sampled<<','<<eligible<<','<<tagged<<'\n';
}