#include<bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){assert(argc==3); int latency=stoi(argv[2]);
 string v=argv[1],s; ifstream a(v+".aag"),m(v+".map"),data("/sim/in.hex"),gold("/sim/var.hex");
 int M,I,L,O,A; a>>s>>M>>I>>L>>O>>A; assert(s=="aag"&&I==67&&O==145);
 vector<int> in(I),q(L),d(L),out(O); vector<unsigned char>x(2*M+2),next(L);
 for(auto &b:in)a>>b;
 getline(a,s);
 for(int i=0;i<L;i++){getline(a,s);istringstream z(s);z>>q[i]>>d[i];}
 for(auto &b:out)a>>b;
 struct And{int k,j,l;};vector<And> gates(A);
 for(auto &b:gates)a>>b.k>>b.j>>b.l;
 assert(a);
 map<string,int> io;int p,k; string n;
 while(m>>s>>p>>k>>n){if(s=="input")io[n+to_string(k)]=in.at(p);if(s=="output")io[n+to_string(k)]=out.at(p);getline(m,s);}
 assert(io.size()==212);
 auto put=[&](int b,int t){x[b]=t;x[b^1]=!t;};put(0,0);
 for(int b:q)put(b,0);
 auto bit=[](string &z,int j){return (stoi(z.substr(z.size()-1-j/4,1),nullptr,16)>>(j%4))&1;};
 vector<string> pins(L+I);ifstream mp(v+".map");
 while(mp>>s>>p>>k>>n){
 if(s=="latch"&&n.ends_with(".Q")) pins[p]=n.substr(0,n.size()-2)+"/Q";
 if(s=="input"&&n!="clk")pins[L+p]=(n=="din"?"din["+to_string(k)+"]":n);
 getline(mp,s);
 }
 vector<array<int,4>> stats(L+I);
 vector<int> prev(L+I);
 int count=0;
 for(int t=-3;t<latency+11300;t++){
  bool valid=t>=0&&t<11264;
  if(valid){data>>s;assert(data&&s.size()==16);}
  put(io.at("clk0"),0);put(io.at("rst_n0"),t>=0);put(io.at("in_valid0"),valid);
  for(int j=0;j<64;j++)put(io.at("din"+to_string(j)),valid?bit(s,j):0);
  for(auto b:gates)put(b.k,x[b.j]&x[b.l]);
  // Before this edge the outputs correspond to the preceding rising edge.
  bool expected=t>=(latency+1)&&t<(latency+1)+11264;
  if(x[io.at("out_valid0")]!=expected){cerr<<"valid mismatch "<<t<<endl;return 1;}
  if(expected){
   gold>>s;assert(gold&&s.size()==36);
   for(int j=0;j<144;j++)if(x[io.at("dout"+to_string(j))]!=bit(s,j)){cerr<<"mismatch "<<t-1<<" bit "<<j<<endl;return 1;}
   if(count%512==0)cout<<"frame "<<count/512<<" cycle "<<t-1<<endl;
   count++;
  }
  for(int j=0;j<L;j++)next[j]=x[d[j]];
  for(int j=0;j<L;j++)put(q[j],next[j]);
  if(t<11264+latency)for(int i=0;i<L+I;i++){
    int now=x[i<L?q[i]:in[i-L]];
    if(t>=0){stats[i][0]+=now!=prev[i];stats[i][1]+=now;}
    if(t>=latency&&t<latency+10240){stats[i][2]+=now!=prev[i];stats[i][3]+=now;}
    prev[i]=now;
  }
 }
 assert(count==11264);
 for(int u:{0,2}){
  ofstream f(v+(u?".steady.tcl":".batch.tcl"));
  double window=u?10240:(11264+latency);
  for(int i=0;i<L+I;i++)if(!pins[i].empty())
   f<<"set_power_activity "<<(i<L?"-pins [get_pins {":"-input_ports [get_ports {")<<pins[i]<<"}] -activity "<<stats[i][u]/window<<" -duty "<<stats[i][u+1]/window<<"\n";
 }cout<<"PASS "<<v<<" pairs "<<count<<" FF "<<L<<" AND "<<A<<endl;
}
