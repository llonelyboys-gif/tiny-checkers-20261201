import json,os,sys,urllib.request as u,urllib.error as e
U=os.environ["MAKEFUN_ENV_URL"]
NB=[];JP=[];NA=[];NM={}
for i in range(32):
 r,f=i//4,(i%4)*2+(i//4)%2
 NA.append("abcdefgh"[f]+str(r+1));NM[NA[-1]]=i
 b=[];j=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):
  r2,f2=r+dr,f+df
  if 0<=r2<8 and 0<=f2<8:
   a=r2*4+(f2-r2%2)//2;b.append((a,dr))
   r3,f3=r+2*dr,f+2*df
   if 0<=r3<8 and 0<=f3<8:j.append((a,r3*4+(f3-r3%2)//2,dr))
 NB.append(b);JP.append(j)
MID={(i,l):m for i in range(32) for m,l,dr in JP[i]}
K=175
PT=[[-K]*32,[-(121-3*(i//4)) for i in range(32)],[0]*32,[100+3*(i//4) for i in range(32)],[K]*32]
VV=[-K,-100,0,100,K]
EV=[0];MAT=[0];CNT=[0]
class Z(Exception):pass
def P(p,b):
 q=u.Request(U+p,json.dumps(b).encode(),{"content-type":"application/json"})
 try:
  with u.urlopen(q) as r:return json.load(r)
 except e.HTTPError as x:sys.exit(x.code)
def J(B,i,p,s,path,out):
 a=False
 for m,l,dr in JP[i]:
  if(abs(p)==2 or dr==s)and B[m]*s<0 and B[l]==0:
   a=True;q=B[m];B[m]=0;B[i]=0
   if abs(p)==1 and l//4==7*(s>0):out.append(path+(l,))
   else:B[l]=p;J(B,l,p,s,path+(l,),out);B[l]=0
   B[m]=q;B[i]=p
 if not a and len(path)>1:out.append(path)
def G(B,s):
 c=[]
 for i,p in enumerate(B):
  if p*s>0:J(B,i,p,s,(i,),c)
 if c:return c,True
 return[(i,j) for i,p in enumerate(B) if p*s>0 for j,dr in NB[i] if(abs(p)==2 or dr==s)and B[j]==0],False
E=10**5
D=24000
Y=2
R=1
ND=[0];TT={};KL={};HI={}
def L(s):return s*(EV[0]+R*int(MAT[0]*(24-CNT[0])/96))
def A(B,m,s):
 p=B[m[0]];EV[0]-=PT[p+2][m[0]];caps=[]
 for a,b in zip(m,m[1:]):
  if abs(a//4-b//4)==2:
   k=MID[(a,b)];q=B[k];caps.append((k,q));B[k]=0;EV[0]-=PT[q+2][k];MAT[0]-=VV[q+2];CNT[0]-=1
 B[m[0]]=0
 np=2*s if abs(p)==1 and m[-1]//4==7*(s>0) else p
 if np!=p:MAT[0]+=s*(K-100)
 B[m[-1]]=np;EV[0]+=PT[np+2][m[-1]]
 return p,caps,np
def N(B,m,s,p,caps,np):
 B[m[0]]=p;EV[0]+=PT[p+2][m[0]];B[m[-1]]=0;EV[0]-=PT[np+2][m[-1]]
 if np!=p:MAT[0]-=s*(K-100)
 for k,q in caps:B[k]=q;EV[0]+=PT[q+2][k];MAT[0]+=VV[q+2];CNT[0]+=1
def W(mv,s,ply,bm=None):
 k=KL.get(ply);cr=7*(s>0)
 mv.sort(key=lambda m:-(len(m)*10+(5 if m[-1]//4==cr else 0)+(100 if m==k else 0)+(1000 if m==bm else 0)+HI.get(m,0)//16))
 return mv
def Q(B,s,a,b,ply):
 ND[0]+=1
 if ND[0]>D:raise Z
 st=L(s)
 if st>=b:return b
 if st>a:a=st
 mv,cap=G(B,s)
 if not mv:return -E+ply
 if not cap:return max(st+Y*len(mv),a)
 for m in W(mv,s,ply):
  p,caps,np=A(B,m,s)
  v=-Q(B,-s,-b,-a,ply+1)
  N(B,m,s,p,caps,np)
  if v>=b:return b
  if v>a:a=v
 return a
def S(B,s,d,a,b,ply):
 ND[0]+=1
 if ND[0]>D:raise Z
 key=(tuple(B),s)
 e=TT.get(key)
 bm=None
 if e:
  bm=e[3]
  if e[0]>=d:
   fl,val=e[1],e[2]
   if fl==0:return val
   if fl==1 and val>a:a=val
   elif fl==2 and val<b:b=val
   if a>=b:return val
 mv,cap=G(B,s)
 if not mv:return -E+ply
 if d==0:
  if cap:return Q(B,s,a,b,ply)
  return L(s)+Y*len(mv)
 ao=a;best=-E;bestm=mv[0]
 for m in W(mv,s,ply,bm):
  p,caps,np=A(B,m,s)
  v=-S(B,-s,d-1,-b,-a,ply+1)
  N(B,m,s,p,caps,np)
  if v>best:best=v;bestm=m
  if v>a:a=v
  if a>=b:
   KL[ply]=m;HI[m]=HI.get(m,0)+d*d;break
 fl=0 if ao<best<b else(1 if best>=b else 2)
 TT[key]=(d,fl,best,bestm)
 return best
def T(B,s,legal):
 mv=[tuple(NM[x[k:k+2]] for k in range(0,len(x),2)) for x in legal]
 if len(mv)==1:return mv[0]
 EV[0]=sum(PT[p+2][i] for i,p in enumerate(B) if p)
 MAT[0]=sum(VV[p+2] for p in B if p)
 CNT[0]=sum(1 for p in B if p)
 ND[0]=0
 sc={m:0 for m in mv}
 best=mv[0]
 for d in range(1,13):
  try:
   if len(TT)>400000:TT.clear()
   mv.sort(key=lambda m:-sc.get(m,0))
   a=-E;cur=None
   for m in mv:
    p,caps,np=A(B,m,s)
    v=-S(B,-s,d-1,-E,-a,1)
    N(B,m,s,p,caps,np)
    sc[m]=v
    if v>a:a=v;cur=m
   if cur is None:break
   best=cur
  except Z:break
 return best
while(g:=P("/game",{}))["status"]!="done":
 while g["status"]=="your_move":
  fld=g["position"].split()
  B=[(1,2,-1,-2,0)["bBwW.".index(c)] for c in fld[0]]
  s=1 if fld[1]=="b" else -1
  l=g["legal_moves"]
  m=T(B,s,l)
  ms="".join(NA[i] for i in m)
  try:g=P("/move",{"game":g["game"],"move":ms})
  except SystemExit:g=P("/move",{"game":g["game"],"move":l[0]})
