"""Run MusicMon sample retrigger and end checks on the original 68000 code."""
from pathlib import Path
from unicorn import Uc, UC_ARCH_M68K, UC_MODE_BIG_ENDIAN
from unicorn.m68k_const import (UC_CPU_M68K_M68000, UC_M68K_REG_A1,
    UC_M68K_REG_A2, UC_M68K_REG_A6, UC_M68K_REG_D1, UC_M68K_REG_PC)

data = Path("listing/REPLAY.bin").read_bytes()
base, state, voice, sample = 0x10000, 0x20000, 0x21000, 0x30000
for ch in range(2):
    ptr = 0x200 + ch * 4
    for level in range(16):
        u = Uc(UC_ARCH_M68K, UC_MODE_BIG_ENDIAN)
        u.ctl_set_cpu_model(UC_CPU_M68K_M68000)
        u.mem_map(0, 0x40000)
        u.mem_write(base, data)
        for reg, val in [(UC_M68K_REG_A1,state),(UC_M68K_REG_A2,voice),
                         (UC_M68K_REG_A6,0x22000),(UC_M68K_REG_D1,ch)]:
            u.reg_write(reg,val)
        u.mem_write(voice,sample.to_bytes(4,'big')+bytes([0,16]))
        u.mem_write(voice+0x2c,b'\x01')
        u.mem_write(state+0x2f,bytes([level]))
        u.emu_start(base+0xbfc,base+0xc62,count=100)
        assert u.reg_read(UC_M68K_REG_PC)==base+0xc62
        assert int.from_bytes(u.mem_read(ptr,4),'big')==(sample if level<5 else 0)
        assert u.mem_read(voice+0x3c,1)[0]==(3 if level<5 else 1)
        for delta in (15,16,17):
            u.mem_write(ptr,(sample+delta).to_bytes(4,'big'))
            u.mem_write(voice+0x3c,b'\x03')
            u.emu_start(base+0x1104,base+0x151a,count=100)
            assert u.reg_read(UC_M68K_REG_PC)==base+0x151a
            assert u.mem_read(voice+0x3c,1)[0]==(1 if delta>16 else 3)
            assert int.from_bytes(u.mem_read(ptr,4),'big')==sample+delta
print("32 retrigger and 96 end checks passed")
