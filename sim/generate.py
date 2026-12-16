import math
for s in (2,4,6,8):
 d=1024>>s
 with open('rtl/w%d.hex'%s,'w') as f:
  for i in range(2*d):
   word=0
   for lane in range(2):
    a=-math.pi*(i%d)*(i//d+2*lane)/(2*d)
    for z in (math.cos(a),math.sin(a)):word=(word<<18)|(round(z*32768)&0x3ffff)
   print('%018x'%word,file=f)
for name,fs,ws in [('var',[15,15,25,25,34,29,26,24,21,21,21],[16,17,29,30,40,36,34,33,32,33,34]),('uni',[15,14,12,11,10,9,8,7,6,5,4],[16]*11)]:
 with open('rtl/'+name+'.sv','w') as f:
  def emit(line):print(line,file=f)
  emit('module fft(input clk,rst_n,in_valid,input [63:0] din,output out_valid,output [143:0] dout);')
  emit('wire [63:0] a1=din; wire v1=in_valid;')
  for s in range(1,11):
   o=ws[s]; d=1024>>s
   emit(f'wire signed [{o-1}:0] r{s},i{s},t{s},h{s}; wire b{s};')
   inp=','.join('a%d[%d -: %d]'%(s,k*ws[s-1]-1,ws[s-1]) for k in (4,3,2,1))
   emit(f'bf #({s},{ws[s-1]},{o},{fs[s-1]-fs[s]},{d}) B{s}(clk,rst_n,v{s},{inp},b{s},r{s},i{s},t{s},h{s});')
   if s!=10:
    emit(f'wire [{4*o-1}:0] a{s+1}; wire v{s+1};')
    emit(f'swap #({2*o},{d//2}) M{s}(clk,rst_n,b{s},{{r{s},i{s}}},{{t{s},h{s}}},v{s+1},a{s+1}[{4*o-1}:{2*o}],a{s+1}[{2*o-1}:0]);')
  emit('wire signed [35:0] x=r10,y=i10,z=t10,w=h10;assign dout={x,y,z,w};assign out_valid=b10;endmodule')

