// Exact Phase N replay. Raw player identifiers and records remain ephemeral.
#define main archive_histogram_main
#include "src/parse_extended.cpp"
#undef main
#include <unordered_map>
#include <unordered_set>
#include <cstdint>
#include <vector>
#include <limits>
const vector<string> ctrls={"60+0","180+0","180+2","300+0","600+0","600+5"};
string tagval(const string& l){auto q=l.find('"'),r=l.rfind('"');return q==string::npos||r<=q?"":l.substr(q+1,r-q-1);}
// Lossless exact keys for both archived site formats. The literal /game/
// route is the conventional alias for the bare eight-character ID.
// Other four-character namespaces are retained, not discarded or hashed
// into a shorter identity. Hash collisions are resolved by exact equality.
struct GameId {
 uint64_t tail;
 uint32_t ns;
 bool operator==(const GameId& other)const{return tail==other.tail&&ns==other.ns;}
};
struct GameIdHash {
 size_t operator()(const GameId& id)const noexcept {
  uint64_t h=id.tail^(uint64_t(id.ns)*0x9e3779b97f4a7c15ULL);
  h=(h^(h>>30))*0xbf58476d1ce4e5b9ULL;
  h=(h^(h>>27))*0x94d049bb133111ebULL;
  return size_t(h^(h>>31));
 }
};
uint64_t base62(const string& s){
 uint64_t n=0;
 for(char c:s){
  int x=c>='0'&&c<='9'?c-'0':c>='A'&&c<='Z'?c-'A'+10:c>='a'&&c<='z'?c-'a'+36:-1;
  if(x<0)throw runtime_error("invalid game id");
  n=n*62+x;
 }
 return n;
}
GameId gid(const string& s){
 const string p="https://lichess.org/";
 if(s.rfind(p,0)!=0)throw runtime_error("malformed selected site");
 string path=s.substr(p.size());
 if(path.size()==8)return {base62(path),UINT32_MAX};
 if(path.size()==13&&path[4]=='/'){
  string ns=path.substr(0,4);
  uint32_t code=uint32_t(base62(ns));
  if(ns=="game")code=UINT32_MAX;
  return {base62(path.substr(5)),code};
 }
 throw runtime_error("malformed selected site");
}
void test_sites(){
 const string p="https://lichess.org/";
 unordered_set<GameId,GameIdHash> ids;
 if(!ids.insert(gid(p+"Ab01cDe2")).second||
    ids.insert(gid(p+"game/Ab01cDe2")).second||
    !ids.insert(gid(p+"aB09/Ab01cDe2")).second||
    ids.insert(gid(p+"aB09/Ab01cDe2")).second||
    !ids.insert(gid(p+"aB08/Ab01cDe2")).second||
    !ids.insert(gid(p+"aB09/ab01cDe2")).second)
  throw runtime_error("site identity or duplicate test failed");
 for(const string s:{"https://example.org/Ab01cDe2","https://lichess.org/game/Ab01cD!2","https://lichess.org/game/Ab01cDe2/white","https://lichess.org/aB0/Ab01cDe2"}){
  bool rejected=false;try{(void)gid(s);}catch(const runtime_error&){rejected=true;}
  if(!rejected)throw runtime_error("malformed site accepted");
 }
 cerr<<"Exact site identity tests: PASS\n";
}
// Fixed FNV-1a then SplitMix avalanche; hash only for diagnostic disjoint halves.
unsigned half(const string& name){
 uint64_t h=14695981039346656037ULL;
 for(unsigned char c:name){h^=c;h*=1099511628211ULL;}
 h=(h^(h>>30))*0xbf58476d1ce4e5b9ULL;h=(h^(h>>27))*0x94d049bb133111ebULL;h^=h>>31;
 return h&1ULL;
}
#include <cstdio>
struct History {
 unsigned char days[3][32]={};
 int prior(int pool,int day){
  int n=0;for(int i=1;i<day;i++) n+=days[pool][i];
  if(day>=1&&day<=30&&days[pool][day]<255)days[pool][day]++;
  return min(n,255);
 }
};
// Clock bins are observed reserves, never inferred reasons for leaving.
int adjusted=0;
int reserve_bin(const string& moves,int plies,bool whiteLost,int base,int inc){
 size_t pos=0;int n=0,sec=-1;
 while((pos=moves.find("[%clk ",pos))!=string::npos){
  pos+=6;int h,m,s;char end;
  if(sscanf(moves.c_str()+pos,"%d:%d:%d%c",&h,&m,&s,&end)!=4||end!=']'||h<0||m<0||m>=60||s<0||s>=60)return 0;
  if((n%2==0)==whiteLost)sec=h*3600+m*60+s;
  ++n;
 }
 if(n!=plies||sec<0)return 0;
 int budget=base+inc*((plies+int(whiteLost))/2);
 adjusted=10*sec<=budget?1:4*sec<=budget?2:2*sec<=budget?3:4;
 return 10*sec<=base?1:4*sec<=base?2:2*sec<=base?3:4;
}
struct Rec{uint32_t a,b;uint16_t cell;uint8_t y,reserve,day,prior;uint16_t extra;};
static_assert(sizeof(Rec)==16,"binary file layout mismatch");
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 if(argc==2&&string(argv[1])=="--test-site-ids"){test_sites();return 0;}
 if(argc!=2)throw runtime_error("usage: gradient_extract EPHEMERAL_DIR");
 string dir=argv[1];ofstream out[6];
 for(int i=0;i<6;++i){out[i].open(dir+"/control-"+to_string(i)+".bin",ios::binary);if(!out[i])throw runtime_error("cannot open");}
 unordered_map<string,uint32_t> players;unordered_set<GameId,GameIdHash> seen;
 auto code=[&](const string& s){if(players.size()>=UINT32_MAX-1)throw runtime_error("too many players");return players.emplace(s,uint32_t(players.size()+1)).first->second;};
 // Separate descriptive player-half checks for board-odds fit; same event eligibility and all-duration denominators.
 static ll denom[6][8][8][2]={},counts[6][8][8][2][10][2]={};
 unordered_map<string,History> hist;string date,moves; Game g;bool active=false;string line,white,black,site;ll raw=0,selected=0,half_games=0;
 auto finish=[&](){
  if(!active)return;
  ++raw;if(raw%5000000==0)cerr<<"Games: "<<raw<<'\n';
  if(g.bot()||g.tournament()||!g.allowed()||g.plies<=0)return;
  auto it=find(ctrls.begin(),ctrls.end(),g.tc);if(it==ctrls.end())return;int c=it-ctrls.begin();
  if(g.result!="1-0"&&g.result!="0-1"&&g.result!="1/2-1/2")return;
  int w=rating(g.wr),b=rating(g.br);if(w<0||b<0)return;
  int day=date.size()==10&&date.substr(0,8)=="2025.09."?stoi(date.substr(8)):0;
  if(day<1||day>30)day=0;
  int pool=c==0?0:c<4?1:2;
  int pw=hist[lower(white)].prior(pool,day),pb=hist[lower(black)].prior(pool,day);
  int d=w-b,band=floorbin(w+b,400)/2;if(d< -100||d>=100||band<600||band>2000)return;
  int gap=(floorbin(d,25)+100)/25,t=(g.plies+1)/2;
  string a=lower(white),z=lower(black);if(a.empty()||z.empty()||a==z){cerr<<"Invalid players at raw game "<<raw<<", selected prior="<<selected<<"\n";throw runtime_error("invalid players");}
  string cause=g.cause();int board=cause=="checkmate"?0:cause=="normal_decisive_nonmate"?1:-1;
  unsigned h=half(a);if(h==half(z)){
   int r=(band-600)/200;denom[c][r][gap][h]++;half_games++;
   if(board>=0&&t>=6&&t<=55)counts[c][r][gap][h][(t-6)/5][board]++;
  }
  if(band<800)return;
  int points=g.result=="1-0"?2:g.result=="0-1"?0:1;
  int index=(band-800)/200*8+gap;
  auto emit=[&](int k,int reserve){
   Rec r{code(a),code(z),uint16_t(k),uint8_t(points),uint8_t(reserve),uint8_t(day),uint8_t(min(pw,pb)),uint16_t(reserve?adjusted:board==0?1:0)};
   out[c].write(reinterpret_cast<const char*>(&r),sizeof(r));
  };
  if(points==1){emit(224+index,0);return;}
  int j=t>=11&&t<=20?0:t>=41&&t<=50?1:-1;if(j<0){emit(224+index,0);return;}
  int causeid=board>=0?0:cause=="clock"?1:-1;if(causeid<0){emit(224+index,0);return;}
  if(!g.ended){cerr<<"Selected record without final result token at raw game "<<raw<<", selected prior="<<selected<<", plies="<<g.plies<<"\n";throw runtime_error("unfinished selected game");}
  GameId id;
  try{id=gid(site);}catch(const exception&){cerr<<"Invalid selected site at raw game "<<raw<<", selected prior="<<selected<<"\n";throw;}
  if(!seen.insert(id).second){cerr<<"Duplicate at raw game "<<raw<<", selected prior="<<selected<<"\n";throw runtime_error("duplicated selected game");}
  int k=(((band-800)/200*8+gap)*2+j)*2+causeid;
  emit(k,causeid?reserve_bin(moves,g.plies,points==0,stoi(g.tc),c==2?2:c==5?5:0):0);selected++;
 };
 while(getline(cin,line)){
  if(!line.empty()&&line.back()=='\r')line.pop_back();
  if(line.rfind("[Event ",0)==0){finish();g=Game{};white.clear();black.clear();site.clear();date.clear();moves.clear();active=true;}
  if(!active)continue;
  if(!line.empty()&&line[0]=='['){g.tag(line);if(line.rfind("[UTCDate ",0)==0)date=tagval(line);if(line.rfind("[White ",0)==0)white=tagval(line);if(line.rfind("[Black ",0)==0)black=tagval(line);if(line.rfind("[Site ",0)==0)site=tagval(line);}
  else if(!line.empty()&&!g.bot()&&!g.tournament()&&g.allowed()&&controls.count(g.tc)){g.moves(line);if(g.term=="Time forfeit"){moves+=line;moves+=" ";}}
 }
 if(cin.bad())throw runtime_error("bad input");finish();
 for(auto& s:out){s.flush();if(!s)throw runtime_error("write error");}
 ofstream h(dir+"/halves.csv");h<<"control,band,gap_index,half,window,n,checkmate,nonmate\n";
 for(int c=0;c<6;++c)for(int r=0;r<8;++r)for(int g=0;g<8;++g)for(int a=0;a<2;++a)for(int t=0;t<10;++t)
  h<<ctrls[c]<<','<<600+200*r<<','<<g<<','<<a<<','<<t+1<<','<<denom[c][r][g][a]<<','<<counts[c][r][g][a][t][0]<<','<<counts[c][r][g][a][t][1]<<'\n';
 h.flush();if(!h||!raw||!selected)throw runtime_error("empty extraction or failed write");
 cerr<<"REPLAY_RECEIPT {\"raw\":"<<raw<<",\"selected\":"<<selected<<",\"players\":"<<players.size()<<",\"same_half_games\":"<<half_games<<"}\n";
}
