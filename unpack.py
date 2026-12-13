from unicorn import *
from unicorn.m68k_const import *
from pathlib import Path
from struct import pack,unpack
B=0x10000
for p in [*Path('max').rglob('*.PRG'),Path('mm/MM25e.FIN/MM_25.PRG')]:
 u=Uc(UC_ARCH_M68K,UC_MODE_BIG_ENDIAN)
 u.ctl_set_cpu_model(UC_CPU_M68K_M68000)
 u.mem_map(0,0x400000)
 raw=p.read_bytes()
 d=raw[28:28+int.from_bytes(raw[2:6],"big")]
 u.mem_write(B,d)
 u.mem_write(B-256,pack('>7I',B-256,0x300000,B,len(d),B+len(d),0,B+len(d)))
 u.mem_write(0x2fff04,pack('>I',B-256))
 u.reg_write(UC_M68K_REG_A7,0x2fff00)
 if p.name.startswith('MYM'):u.mem_write(B+d.index(bytes.fromhex("4e414fef")),b'\x70\x00')
 try:
  u.emu_start(B,B+14,count=1000) if p.stem.startswith("MYM") else u.emu_start(B,B+10,count=1)
  u.emu_start(B+14 if p.stem.startswith("MYM") else B+10,B,count=20000000)
 except Exception as e:print(e)
 pc=u.reg_read(UC_M68K_REG_PC)
 print(p,hex(pc),u.mem_read(pc,10).hex(),u.mem_read(B,30).hex(),u.mem_read(B-248,20).hex())
 Path(p.stem+'.dump').write_bytes(u.mem_read(B,0x80000))
