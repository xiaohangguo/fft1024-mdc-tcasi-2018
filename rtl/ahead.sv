// Two-cycle carry-select. Complete W-bit modulo result, no approximate arithmetic.
module csadd #(parameter W=18,K=8,PRE=0)(input clk, input [W-1:0] a,b,input sub,output reg [W-1:0] z);
 localparam N=(W+K-1)/K;
 wire [N*K-1:0] ax=a,bx=PRE?b:(b^{W{sub}});
 wire [N:0] c;
 reg cin;
 always @(posedge clk) cin<=sub;
 assign c[0]=cin;
 genvar j;
 generate for(j=0;j<N;j=j+1) begin : group
  reg [K:0] lo,hi;
  wire [K:0] sel=c[j]?hi:lo;
  always @(posedge clk) begin
   lo<=ax[j*K+:K]+bx[j*K+:K];
   hi<=ax[j*K+:K]+bx[j*K+:K]+1'b1;
  end
  assign c[j+1]=sel[K];
 end endgenerate
 genvar k;
 generate for(k=0;k<W;k=k+1)begin : result
  always @(posedge clk) z[k]<=group[k/K].sel[k%K];
 end endgenerate
endmodule
module mul #(parameter W=18,P=W+17)(input clk,input signed [W-1:0] a,input signed [16:0] b,output signed [P-1:0] z);
wire signed [P-1:0] ax=a;
wire [P-1:0] u2 = b[0] ? (ax<<0) : 0;
wire [P-1:0] u3 = b[1] ? (ax<<1) : 0;
wire [P-1:0] u4 = b[2] ? (ax<<2) : 0;
wire [P-1:0] u5 = b[3] ? (ax<<3) : 0;
wire [P-1:0] u6 = b[4] ? (ax<<4) : 0;
wire [P-1:0] u7 = b[5] ? (ax<<5) : 0;
wire [P-1:0] u8 = b[6] ? (ax<<6) : 0;
wire [P-1:0] u9 = b[7] ? (ax<<7) : 0;
wire [P-1:0] u10 = b[8] ? (ax<<8) : 0;
wire [P-1:0] u11 = b[9] ? (ax<<9) : 0;
wire [P-1:0] u12 = b[10] ? (ax<<10) : 0;
wire [P-1:0] u13 = b[11] ? (ax<<11) : 0;
wire [P-1:0] u14 = b[12] ? (ax<<12) : 0;
wire [P-1:0] u15 = b[13] ? (ax<<13) : 0;
wire [P-1:0] u16 = b[14] ? (ax<<14) : 0;
wire [P-1:0] u17 = b[15] ? (ax<<15) : 0;
wire [P-1:0] u18 = b[16] ? ((~ax)<<16) : 0;
wire [P-1:0] u19 = b[16] ? 65536 : 0;
wire [P-1:0] u20 = u2^u3^u4;
wire [P-1:0] u21 = ((u2&u3)|(u4&(u2^u3)))<<1;
wire [P-1:0] u22 = u5^u6^u7;
wire [P-1:0] u23 = ((u5&u6)|(u7&(u5^u6)))<<1;
wire [P-1:0] u24 = u8^u9^u10;
wire [P-1:0] u25 = ((u8&u9)|(u10&(u8^u9)))<<1;
wire [P-1:0] u26 = u11^u12^u13;
wire [P-1:0] u27 = ((u11&u12)|(u13&(u11^u12)))<<1;
wire [P-1:0] u28 = u14^u15^u16;
wire [P-1:0] u29 = ((u14&u15)|(u16&(u14^u15)))<<1;
wire [P-1:0] u30 = u17^u18^u19;
wire [P-1:0] u31 = ((u17&u18)|(u19&(u17^u18)))<<1;
wire [P-1:0] u32 = u20^u21^u22;
wire [P-1:0] u33 = ((u20&u21)|(u22&(u20^u21)))<<1;
wire [P-1:0] u34 = u23^u24^u25;
wire [P-1:0] u35 = ((u23&u24)|(u25&(u23^u24)))<<1;
wire [P-1:0] u36 = u26^u27^u28;
wire [P-1:0] u37 = ((u26&u27)|(u28&(u26^u27)))<<1;
wire [P-1:0] u38 = u29^u30^u31;
wire [P-1:0] u39 = ((u29&u30)|(u31&(u29^u30)))<<1;
wire [P-1:0] u40 = u32^u33^u34;
wire [P-1:0] u41 = ((u32&u33)|(u34&(u32^u33)))<<1;
wire [P-1:0] u42 = u35^u36^u37;
wire [P-1:0] u43 = ((u35&u36)|(u37&(u35^u36)))<<1;
reg [P-1:0] u44; always @(posedge clk) u44 <= u40;
reg [P-1:0] u45; always @(posedge clk) u45 <= u41;
reg [P-1:0] u46; always @(posedge clk) u46 <= u42;
reg [P-1:0] u47; always @(posedge clk) u47 <= u43;
reg [P-1:0] u48; always @(posedge clk) u48 <= u38;
reg [P-1:0] u49; always @(posedge clk) u49 <= u39;
wire [P-1:0] u50 = u44^u45^u46;
wire [P-1:0] u51 = ((u44&u45)|(u46&(u44^u45)))<<1;
wire [P-1:0] u52 = u47^u48^u49;
wire [P-1:0] u53 = ((u47&u48)|(u49&(u47^u48)))<<1;
wire [P-1:0] u54 = u50^u51^u52;
wire [P-1:0] u55 = ((u50&u51)|(u52&(u50^u51)))<<1;
wire [P-1:0] u56 = u54^u55^u53;
wire [P-1:0] u57 = ((u54&u55)|(u53&(u54^u55)))<<1;
reg [P-1:0] u58; always @(posedge clk) u58 <= u56;
reg [P-1:0] u59; always @(posedge clk) u59 <= u57;
csadd #(P) finish(clk,u58,u59,1'b0,z);
endmodule
module swap #(parameter W=32,D=256, A=D==1?1:$clog2(D))(
 input clk,rst_n,v,input [W-1:0] a,b,output reg vo,output reg [W-1:0] x,y);
 localparam B=D>16?16:D;
 localparam L=D/B;
 wire [A-1:0] idx=addr&(B-1);
 reg [W-1:0] m[0:D-1],n[0:D-1];
 reg [A-1:0] addr;
 reg phase;
 reg [D-1:0] valid;
 reg [W-1:0] a_q,b_q;
 reg [B-1:0] wr_m,wr_n;
 reg [A-1:0] read_idx;
 reg read_phase,read_valid;
 always @(posedge clk) begin
   a_q<=a; b_q<=b;
   read_idx<=idx;read_phase<=phase;
   if(!rst_n) begin wr_m<=0;wr_n<=0;read_valid<=0;end
   else begin
    wr_m<=(v||valid[D-1])?(1'b1<<idx):0;
    wr_n<=((v||valid[D-1])&&!phase)?(1'b1<<idx):0;
    read_valid<=valid[D-1];
   end
   x<=read_phase?m[read_idx]:n[read_idx];
   y<=read_phase?a_q:m[read_idx];
 end
 genvar r;
 generate for (r=0;r<D;r=r+1) begin : lane
   wire [W-1:0] next_m,next_n;
   if(r<D-B)begin
    assign next_m=m[r+B];assign next_n=n[r+B];
   end else begin
    assign next_m=read_phase?b_q:a_q;assign next_n=b_q;
   end
   always @(posedge clk) begin
     if(wr_m[r%B])m[r]<=next_m;
     if(wr_n[r%B])n[r]<=next_n;
   end
 end endgenerate
 always @(posedge clk) begin
  if(!rst_n) begin addr<=0; phase<=0; valid<=0; vo<=0; end
  else begin
   valid<=(valid<<1)|v; vo<=read_valid;
   if(v || valid[D-1]) begin
    if(addr==D-1) begin addr<=0;phase<=!phase;end else addr<=addr+1;

   end else begin addr<=0;phase<=0;end
  end
 end
endmodule
module bf #(parameter S=1,I=16,O=17,R=0,D=512)(
 input clk,rst_n,v,input signed [I-1:0] ar,ai,br,bi,
 output reg vo, output signed [O-1:0] xr,xi,yr,yi);
 localparam W=I+2, X=W+18;
 localparam L=(S%2)?2:((S==10)?3:9);
 reg [8:0] cnt;
 reg [L-2:0] delays;
 always @(posedge clk) begin
  if(!rst_n)begin cnt<=0;vo<=0;delays<=0;end
  else begin
   if(v)cnt<=cnt+1;
   delays<=(delays<<1)|v;vo<=delays[L-2];
  end
 end
 wire signed [W-1:0] a1,a2,b1,b2,p,q,t,h;
 wire flip;
 generate if(S%2) begin
  assign a1=ar;assign a2=ai;assign b1=br;assign b2=bi;assign flip=0;
 end else begin
  wire rot=((cnt&D)!=0);
  reg signed [I-1:0] ra,rb,rc,rd;
  reg rf;
  always @(posedge clk) begin
   ra<=ar;rb<=ai;rc<=rot?bi:br;rd<=rot?~br:bi;rf<=rot;
  end
  assign a1=ra;assign a2=rb;assign b1=rc;assign b2=rd;assign flip=rf;
 end endgenerate
 csadd #(W) A(clk,a1,b1,1'b0,p); csadd #(W,8,1) Bq(clk,a2,b2,flip,q); csadd #(W) Tq(clk,a1,b1,1'b1,t); csadd #(W,8,1) Hq(clk,a2,~b2,!flip,h);
 generate if(S%2 || S==10)begin
  assign xr=p>>>R;assign xi=q>>>R;assign yr=t>>>R;assign yi=h>>>R;
 end else begin
  reg [71:0] lut[0:2*D-1];
  initial case(S)
   2:$readmemh("rtl/w2.hex",lut);
   4:$readmemh("rtl/w4.hex",lut);
   6:$readmemh("rtl/w6.hex",lut);
   8:$readmemh("rtl/w8.hex",lut);
  endcase

  reg [71:0] rom2;
  if (S==2 || S==4) begin : splitrom
   localparam N=2*D, G=N/32;
   reg [N-1:0] hot;
   reg [71:0] piece[0:G-1];
   genvar g,k;
   for (k=0;k<N;k=k+1)begin : decode
    always @(posedge clk) hot[k]<=(cnt%N)==k;
   end
   for (g=0;g<G;g=g+1) begin : partial
    wire [71:0] sums[0:32];
    assign sums[0]=0;
    for (k=0;k<32;k=k+1)begin : item
     assign sums[k+1]=sums[k]|({72{hot[32*g+k]}} & lut[32*g+k]);
    end
    always @(posedge clk) piece[g]<=sums[32];
   end
   wire [71:0] accum[0:G];
   assign accum[0]=0;
   for (g=0;g<G;g=g+1)begin : merge
    assign accum[g+1]=accum[g]|piece[g];
   end
   always @(posedge clk) rom2<=accum[G];
  end else begin : smaller
   reg [71:0] rom0,rom1;
   always @(posedge clk) begin rom0<=lut[cnt%(2*D)];rom1<=rom0;rom2<=rom1;end
  end
  wire signed [17:0] C,B,E,F;
  assign {C,B,E,F}=rom2;
wire signed [W+16:0] PC; mul #(W) LPC(clk,p,C[16:0],PC);
wire signed [W+16:0] QB; mul #(W) LQB(clk,q,B[16:0],QB);
wire signed [W+16:0] PB; mul #(W) LPB(clk,p,B[16:0],PB);
wire signed [W+16:0] QC; mul #(W) LQC(clk,q,C[16:0],QC);
wire signed [W+16:0] TE; mul #(W) LTE(clk,t,E[16:0],TE);
wire signed [W+16:0] HF; mul #(W) LHF(clk,h,F[16:0],HF);
wire signed [W+16:0] TF; mul #(W) LTF(clk,t,F[16:0],TF);
wire signed [W+16:0] HE; mul #(W) LHE(clk,h,E[16:0],HE);
wire signed [X-1:0] rxr;wire signed [X-1:0] axr=PC,bxr=QB; csadd #(X) Uxr(clk,axr,bxr,1'b1,rxr); assign xr=rxr>>>(15+R);
wire signed [X-1:0] rxi;wire signed [X-1:0] axi=PB,bxi=QC; csadd #(X) Uxi(clk,axi,bxi,1'b0,rxi); assign xi=rxi>>>(15+R);
wire signed [X-1:0] ryr;wire signed [X-1:0] ayr=TE,byr=HF; csadd #(X) Uyr(clk,ayr,byr,1'b1,ryr); assign yr=ryr>>>(15+R);
wire signed [X-1:0] ryi;wire signed [X-1:0] ayi=TF,byi=HE; csadd #(X) Uyi(clk,ayi,byi,1'b0,ryi); assign yi=ryi>>>(15+R);
end endgenerate
endmodule
