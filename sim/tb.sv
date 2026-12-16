`timescale 1ns/1ps
module tb;
 reg clk=0,rst_n=0,in_valid=0;
 reg [63:0] din;
 wire out_valid;
 wire [143:0] dout;
 fft dut(.*);
 localparam N=22*512;
 reg [63:0] stim[0:N-1];reg [143:0] refdata[0:N-1];
 integer k,n=0,first=-1;
 always #5 clk=~clk;
 initial begin
  $readmemh("build/in.hex",stim);
  $readmemh(`GOLD,refdata);
  $dumpfile(`VCD);$dumpvars(1,dut);
  repeat(3) @(negedge clk);
  rst_n=1;
  for(k=0;k<N+600;k=k+1)begin
   in_valid=k<N;din=in_valid?stim[k]:0;
   @(negedge clk);
   if (out_valid !== (k>=`LAT && k<`LAT+N)) $fatal(1,"valid mismatch cycle=%d",k);
   if(out_valid===1)begin
    if(first<0)first=k;
    if(n>=N || k!=first+n || dout!==refdata[n])$fatal(1,"cycle=%d pair=%d got=%h expected=%h",k,n,dout,refdata[n]);
    if(n%512==0)$display("frame %d first %d",n/512,k);
    n=n+1;
   end
  end
  if(n!=N)$fatal(1,"lost data %d",n);
  $display("PASS pairs=%d first=%d drain=%d",n,first,first+n-N);$finish;
 end
endmodule
