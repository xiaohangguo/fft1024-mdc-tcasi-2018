`timescale 1ns/1ps
primitive qedge(q,d,clk);
 output q; reg q; input d,clk;
 table
  0 (01) : ? : 0;
  1 (01) : ? : 1;
  ? (1?) : ? : -;
  ? (?0) : ? : -;
  *  ?   : ? : -;
 endtable
endprimitive
primitive qlatch(q,d,clk);
 output q; reg q; input d,clk;
 table
  0 0 : ? : 0;
  1 0 : ? : 1;
  ? 1 : ? : -;
 endtable
endprimitive
