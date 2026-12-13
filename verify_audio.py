from pathlib import Path
import zipfile
root=Path(__file__).resolve().parent
d=(root/'listing/MYM_REPL.bin').read_bytes()
mm=(root/'listing/REPLAY.bin').read_bytes()
assert mm==(root/'listing/SYSTEM_B.bin').read_bytes()
for register,count,base in [('0a00dead',16,0x9482),('0d00d0ad',8,0x8cf2)]:
 template=bytes.fromhex('21fc'+register+'880031fcba5501124e73')
 assert d[base:base+16*count]==template*count
 print(hex(base),count,template.hex())
for offset,ptr,reg in [(0x2f94,'0200','08'),(0x2fac,'0204','09')]:
 code=bytes.fromhex('48502078'+ptr+'11fc00'+reg+'880011d8880221c8'+ptr+'205f4e73')
 assert mm[offset:offset+24]==code
 print(hex(offset),code.hex())
# Demonstrate four nodes at a hypothetical aligned RAM address.
ram=0x120000
nodes=bytearray(d[0x9482:0x94c2])
for i,attenuation in enumerate([0,4,9,15]):
 nodes[16*i+4]=max(0,12-attenuation)
 nodes[16*i+10:16*i+12]=((ram+16*((i+1)%4))&65535).to_bytes(2,'big')
pc=ram
levels=[]
for _ in range(8):
 pos=pc-ram
 levels.append(nodes[pos+4])
 pc=(pc&0xffff0000)|int.from_bytes(nodes[pos+10:pos+12],'big')
assert levels==[12,8,3,0]*2 and pc==ram
print(levels)
