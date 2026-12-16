`timescale 1ns/1ps
module timedtb;
 reg clk=0,rst_n=0,in_valid=0;
 reg [63:0] din=0;
 wire out_valid;
 wire [143:0] dout;
 fft dut(.*);
 localparam N=22*512, LAT=`LAT;
 localparam real T=`PERIOD;
 reg [63:0] stim[0:N-1];reg [143:0] refdata[0:N-1];
 integer k,n=0;
 initial begin
  $readmemh("build/in.hex",stim); $readmemh("build/var.hex",refdata);
  #(T);
  // Drive 0.2 ns after the external edge, capture 0.2 ns before next edge.
  for(k=-5;k<N+LAT+10;k=k+1)begin
   clk=1; #0.200;
   rst_n=k>=-1; in_valid=k>=-1 && k<N-1; din=in_valid?stim[k+1]:0;
   #(T*0.5-0.200);clk=0; #(T*0.5-0.200);
   if(k>=0 && out_valid!==((k>=LAT)&&(k<LAT+N))) $fatal(1,"valid k=%d val=%b",k,out_valid);
   if(k>=LAT && k<LAT+N)begin
    if(dout!==refdata[n]) $fatal(1,"cycle %d pair %d got %h expected %h",k,n,dout,refdata[n]);
    if(n%512==0)begin $display("frame %d first %d",n/512,k);$fflush();end
    n=n+1;
   end
   #0.200;
  end
  if(n!=N)$fatal(1,"lost data %d",n);
  $display("PASS pairs=%d T=%f LAT=%d",n,T,LAT);$finish;
 end
endmodule
