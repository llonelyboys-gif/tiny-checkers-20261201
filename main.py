import os,json,http.client as h
from urllib.parse import urlparse as U
R=[(s//4,2*(s%4)+(s//4)%2)for s in range(32)]
B=[]
for s in range(32):
 r,c=R[s];d=[]
 for a,e in((1,-1),(1,1),(-1,-1),(-1,1)):
  x,y=r+a,c+e;X,Y=r+2*a,c+2*e
  d.append((x*4+y//2,X*4+Y//2 if 0<=X<8 and 0<=Y<8 else None))if 0<=x<8 and 0<=y<8 else d.append(None)
 B.append(d)
A=[0,1,2,3,5,7,10,14]
V=[[0]*32 for _ in range(5)]
for s in range(32):
 r,c=R[s];e=4 if 2<=c<=5 and 2<=r<=5 else 0
 V[3][s]=100+A[r]+e+(6 if r==0 else 0)
 V[1][s]=-(100+A[7-r]+e+(6 if r==7 else 0))
 V[4][s]=300+(3 if e else 0)
 V[0][s]=-(300+(3 if e else 0))
N=0;Y=24000;T={};I=[0]*1024;L=[0]*64
class X(Exception):pass
def C(b,s,p,w,a,t,o):
 for d in(B[s] if abs(p)==2 else B[s][:2] if w>0 else B[s][2:]):
  if d:
   x,y=d
   if y is not None and b[x]*w<0 and b[y]==0:
    q=b[x];b[x]=0;b[s]=0;b[y]=p
    k=abs(p)==1 and((w>0 and R[y][0]==7)or(w<0 and R[y][0]==0))
    if k:o.append((a+(y,),t+(x,)))
    else:
     n=len(o);C(b,y,p,w,a+(y,),t+(x,),o)
     if len(o)==n:o.append((a+(y,),t+(x,)))
    b[y]=0;b[s]=p;b[x]=q
def F(b,w):
 o=[]
 for s in range(32):
  p=b[s]
  if p*w>0:C(b,s,p,w,(s,),(),o)
 return o
def G(b,w):
 o=F(b,w)
 if o:return o
 for s in range(32):
  p=b[s]
  if p*w>0:
   for d in(B[s] if abs(p)==2 else B[s][:2] if w>0 else B[s][2:]):
    if d and b[d[0]]==0:o.append(((s,d[0]),()))
 return o
def D(b,m,w):
 a,t=m;s,e=a[0],a[-1];p=b[s];b[s]=0;c=[]
 for x in t:c.append(b[x]);b[x]=0
 k=abs(p)==1 and((w>0 and R[e][0]==7)or(w<0 and R[e][0]==0))
 b[e]=p*2 if k else p
 return p,c,k
def K(b,m,w,z):
 a,t=m;s,e=a[0],a[-1];p,c,k=z;b[e]=0
 for x,v in zip(t,c):b[x]=v
 b[s]=p
def E(b):
 s=0
 for i,p in enumerate(b):
  if p:s+=V[p+2][i]
 return s
def H(b,w):
 for s,p in enumerate(b):
  if p*w>0:
   for d in(B[s] if abs(p)==2 else B[s][:2] if w>0 else B[s][2:]):
    if d and b[d[0]]==0:return 1
 return 0
def O(m,b,w,t,p):
 def k(x):
  a,y=x;v=I[a[0]*32+a[-1]]//32
  if y:v+=1000+sum(100 if abs(b[q])==1 else 250 for q in y)
  e=a[-1]
  if abs(b[a[0]])==1 and((w>0 and R[e][0]==7)or(w<0 and R[e][0]==0)):v+=500
  if t is not None and x==t:v+=10000
  if L[p]==a[0]*32+e:v+=2000
  return -v
 return sorted(m,key=k)
def Q(b,w,a,e,p):
 global N
 N+=1
 if N>Y:raise X
 c=F(b,w)
 if not c:
  if H(b,w):return w*E(b)
  return -100000+p
 for m in O(c,b,w,None,p):
  z=D(b,m,w);v=-Q(b,-w,-e,-a,p+1);K(b,m,w,z)
  if v>a:
   a=v
   if a>=e:break
 return a
def S(b,w,d,a,e,p):
 global N
 N+=1
 if N>Y:raise X
 k=(tuple(b),w);n=T.get(k);t=n[3] if n else None
 if n and n[0]>=d:
  v,f=n[1],n[2]
  if f==0:return v
  if f==1 and v>=e:return v
  if f==2 and v<=a:return v
 m=G(b,w)
 if not m:return -100000+p
 if d<=0:return Q(b,w,a,e,p)
 m=O(m,b,w,t,p);x=-1000000;j=m[0];a0=a
 for q in m:
  z=D(b,q,w);v=-S(b,-w,d-1,-e,-a,p+1);K(b,q,w,z)
  if v>x:x=v;j=q
  if x>a:a=x
  if a>=e:break
 if a>=e and not q[1]:I[q[0][0]*32+q[0][-1]]+=d*d;L[p]=q[0][0]*32+q[0][-1]
 if len(T)>150000:T.clear()
 T[k]=(d,x,1 if a>=e else 0 if x>a0 else 2,j)
 return x
def M(b,w):
 global N
 m=G(b,w)
 if len(m)==1:return m[0]
 r=m[0];N=0
 for d in range(1,13):
  try:
   s=[];a=-1000000
   for q in O(m,b,w,None,0):
    z=D(b,q,w);v=-S(b,-w,d-1,-1000000,-a,1);K(b,q,w,z);s.append((v,q))
    if v>a:a=v
   s.sort(key=lambda t:-t[0]);r=s[0][1];m=[q for _,q in s]
  except X:break
 return r
def n(s):
 r,c=R[s];return chr(97+c)+str(r+1)
def J(c,p,o):
 c.request('POST',p,json.dumps(o),{'Content-Type':'application/json'})
 r=c.getresponse();return json.loads(r.read())
def main():
 u=U(os.environ['MAKEFUN_ENV_URL'])
 c=h.HTTPConnection(u.hostname,u.port or 80,timeout=9)
 while 1:
  g=J(c,'/game',{})
  if g.get('status')=='done':break
  while g.get('status')=='your_move':
   p=g['position'];w=1 if p.split()[1]=='b' else -1
   b=[{'.':0,'b':1,'B':2,'w':-1,'W':-2}[x] for x in p[:32]]
   m=M(b,w);s=''.join(n(x) for x in m[0]);l=g.get('legal_moves') or []
   if l and s not in l:s=l[0]
   try:g=J(c,'/move',{'game':g['game'],'move':s})
   except Exception:g=J(c,'/game',{})
if __name__=='__main__':main()
