module swap #(parameter W=32,D=256, A=D==1?1:$clog2(D))(
 input clk,rst_n,v,input [W-1:0] a,b,output reg vo,output reg [W-1:0] x,y);
 reg [W-1:0] m[0:D-1],n[0:D-1];
 reg [A-1:0] addr;
 reg phase;
 reg [D-1:0] valid;
 always @(posedge clk) begin
  if(!rst_n) begin addr<=0; phase<=0; valid<=0; vo<=0; end
  else begin
   valid<=(valid<<1)|v; vo<=valid[D-1];
   if(v || valid[D-1]) begin
    if(addr==D-1) begin addr<=0;phase<=!phase;end else addr<=addr+1;
    if(!phase) begin x<=n[addr];y<=m[addr];m[addr]<=a;n[addr]<=b;end
    else begin x<=m[addr];y<=a;m[addr]<=b;end
   end else begin addr<=0;phase<=0;end
  end
 end
endmodule
module bf #(parameter S=1,I=16,O=17,R=0,D=512)(
 input clk,rst_n,v,input signed [I-1:0] ar,ai,br,bi,
 output reg vo, output reg signed [O-1:0] xr,xi,yr,yi);
 reg [8:0] cnt;
 wire rot=(S%2==0)&&((cnt&D)!=0);
 wire signed [I:0] u=rot?bi:br,w=rot? -$signed({br[I-1],br}):bi;

 wire signed [I+1:0] p=ar+u,q=ai+w,t=ar-u,h=ai-w;
 always @(posedge clk) begin
  if(!rst_n) begin cnt<=0; vo<=0;end
  else begin vo<=v; if(v) cnt<=cnt+1;end
 end
 generate if(S%2==1 || S==10) begin
  always @(posedge clk) begin xr<=p>>>R;xi<=q>>>R;yr<=t>>>R;yi<=h>>>R;end
 end else begin
  reg [71:0] lut[0:2*D-1];
  initial case(S)
   2:$readmemh("rtl/w2.hex",lut);
   4:$readmemh("rtl/w4.hex",lut);
   6:$readmemh("rtl/w6.hex",lut);
   8:$readmemh("rtl/w8.hex",lut);
  endcase
  wire signed [17:0] c,b,e,f;
  assign {c,b,e,f}=lut[cnt%(2*D)];
  wire signed [I+20:0] re0=p*c-q*b, im0=p*b+q*c,re1=t*e-h*f,im1=t*f+h*e;
  always @(posedge clk) begin
   xr<=re0>>>(15+R); xi<=im0>>>(15+R); yr<=re1>>>(15+R); yi<=im1>>>(15+R);
  end
 end endgenerate
endmodule

