from pathlib import Path
from capstone import *
import re,hashlib
m=Cs(CS_ARCH_M68K,CS_MODE_BIG_ENDIAN|CS_MODE_M68K_000)
out=Path("listing")
out.mkdir(exist_ok=True)
def emit(name,d,b,code):
 (out/(name+'.bin')).write_bytes(d)
 end=b+code
 def decode(a):
  i=a-b
  item=next(m.disasm_lite(d[i:min(code,i+16)],a,1),None)
  if item and item[1]>=2 and item[1]%2==0 and i+item[1]<=code and item[2]!='dc.w':return item[1:]
  return (min(2,len(d)-i),'dc.b',','.join('$%02x'%x for x in d[i:i+2]))
 todo=[b]
 if not b:
  while d[4*len(todo):][:2]==b'\x60\x00':todo.append(4*len(todo))
 flow={}
 while todo:
  a=todo.pop()
  while b<=a<end and a%2==0 and a not in flow:
   n,op,s=decode(a)
   flow[a]=n
   k=op.split('.')[0]
   if re.fullmatch('b(ra|sr|hi|ls|cc|cs|ne|eq|vc|vs|pl|mi|ge|lt|gt|le|hs|lo)|db.*|jmp|jsr',k):
    t=re.fullmatch(r'\$([a-f0-9]+)(?:\(pc\)|\.[wl])?',s.split(', ')[-1])
    if t:todo.append(int(t[1],16))
   if k in ('jmp','bra','rts','rte','rtr','illegal','dc'):break
   a+=n
 rows=[];io=[];a=b
 while a<b+len(d):
  i=a-b
  if a>=end:n,op,s=min(16,len(d)-i),'DATA',''
  else:
   n,op,s=decode(a)
   if a not in flow and any(x in flow for x in range(a+2,a+n,2)):n,op,s=2,'dc.w','$'+d[i:i+2].hex()
  raw=d[i:i+n].hex()
  tag='D' if a>=end else 'F' if a in flow else '?'
  line=f'{a:06X} {raw:32} {tag} {op:10} {s}'
  if re.search(r'\$(?:ffff)?(?:880[02]|fa[012][13579bdf]|89[0-9a-f]{2})\b',s):
   io.append(line)
  rows.append(line)
  a+=n
 assert bytes.fromhex(''.join(r.split()[1] for r in rows))==d
 for suffix,lines in [('.lst',rows),('.io.txt',io)]:
  (out/(name+suffix)).write_text('\n'.join(lines)+'\n',encoding='ascii')
 print(name,len(d),len(flow),len(io),hashlib.sha256(d).hexdigest(),flush=True)
for p in [*Path('max').rglob('MYM_REPL.BIN'),*Path('mm').rglob('*.INL')]:
 d=p.read_bytes()
 emit(p.stem,d,0,len(d))
for p in Path('.').glob('*.dump'):
 n=0x217d0 if p.stem=='MM_25' else 0x1d7b4 if p.stem=='MYM_520' else 0x46d88
 emit(p.stem,p.read_bytes()[:n+(0x28a6 if p.stem=='MM_25' else 0)],65536,n)
 src=next(Path('mm' if p.stem=='MM_25' else 'max').rglob(p.stem+'.PRG')).read_bytes()
 emit(p.stem+'_packed',src[28:28+int.from_bytes(src[2:6],'big')],65536,int.from_bytes(src[2:6],'big'))
for p in sorted(Path('mm').rglob('SYSTEM_*.DAT')):
 d=p.read_bytes()
 emit(p.stem,d,0,len(d))
