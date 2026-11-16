import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family':'Liberation Serif','font.size':12,'axes.spines.top':False,'axes.spines.right':False,
 'axes.edgecolor':'#52514e','axes.labelcolor':'#0b0b0b','xtick.color':'#52514e','ytick.color':'#52514e','svg.fonttype':'none'})
B,O,AQ,Y,M='#2a78d6','#eb6834','#1baf7a','#eda100','#e87ba4'; G='#b9b8b2'
out='paper/fig/'
def grid(ax): ax.yaxis.grid(True,color='#e6e5e0',lw=0.8); ax.set_axisbelow(True)
def save(f,n): f.tight_layout(); f.savefig(out+n,format='svg'); plt.close(f)

# 4.? swap
f,ax=plt.subplots(figsize=(7,3.6))
lab=['A\nLLM–LLM','B\nDev–LLM','C (ReStep)\nLLM–Engine','D\nDev–Engine','Z\nHeuristic–Engine']
v=[4.7,4.4,41.5,6.3,45.9]; col=[G,G,B,G,G]
bs=ax.bar(lab,v,color=col,width=0.6)
for b,x in zip(bs,v): ax.text(b.get_x()+b.get_width()/2,x+1,f'{x:.1f}%'.replace('.',','),ha='center',color='#0b0b0b')
ax.set_ylabel('Tỷ lệ thành công (%)'); ax.set_ylim(0,55); grid(ax); save(f,'swap.svg')

# gates
f,ax=plt.subplots(figsize=(7,3.6))
import numpy as np
x=np.arange(2); w=0.36
a=[10.6,31.7]; c=[25.1,47.7]
b1=ax.bar(x-w/2-0.01,a,w,color=G,label='A: simple prompt (tái lập)')
b2=ax.bar(x+w/2+0.01,c,w,color=B,label='C: ReStep')
for bb in (b1,b2):
  for b in bb: ax.text(b.get_x()+b.get_width()/2,b.get_height()+1,f'{b.get_height():.1f}%'.replace('.',','),ha='center')
ax.axhline(39.9,color=O,lw=2,ls='--'); ax.text(0.5,40.6,'Simple prompt công bố 39,9%',color='#52514e',ha='center',fontsize=10)
ax.axhline(52.7,color=AQ,lw=2,ls='--'); ax.text(0.5,53.4,'Multi-agent công bố 52,7%',color='#52514e',ha='center',fontsize=10)
ax.set_xticks(x,['Cổng strict (build + test)\n1.099 bài','Cổng lenient (bỏ test)\nmẫu 300 bài'])
ax.set_ylabel('Tỷ lệ thành công (%)'); ax.set_ylim(0,60); ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(0.5,1.0),ncol=2); grid(ax); save(f,'gates.svg')

# same-file vs cross-file
f,ax=plt.subplots(figsize=(7,3.6))
arms=['A','CFL','C (ReStep)','Z']; same=[12,47,152,153]; cross=[8,10,26,44]
y=np.arange(len(arms))
ax.barh(y,same,color=O,label='Move cùng file (AS = 0 với mọi nhánh)',height=0.55)
ax.barh(y,cross,left=[s+2 for s in same],color=B,label='Move khác file',height=0.55)
for i,(s,c) in enumerate(zip(same,cross)): ax.text(s+c+5,i,f'{s} + {c}',va='center')
ax.set_yticks(y,arms); ax.invert_yaxis(); ax.set_xlabel('Số bài Move thành công (cổng strict, giao ước gốc)')
ax.set_xlim(0,230); ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(0.5,1.0),ncol=2,fontsize=10); ax.xaxis.grid(True,color='#e6e5e0'); ax.set_axisbelow(True); save(f,'samefile.svg')

# extended contract
f,ax=plt.subplots(1,2,figsize=(7.4,3.6),sharey=True)
arms=['D','Z','C','A']; o1=[27,196,178,20]; o2=[214,201,212,73]; a1=[26,5,12,3]; a2=[214,42,146,46]
x=np.arange(4)
for k,(axx,v1,v2,t) in enumerate([(ax[0],o1,o2,'Thành công chính thức'),(ax[1],a1,a2,'Aligned Success')]):
  bb1=axx.bar(x-0.19,v1,0.36,color=G,label='Giao ước gốc'); bb2=axx.bar(x+0.19,v2,0.36,color=B,label='Giao ước mở rộng')
  for bs in (bb1,bb2):
    for b in bs: axx.text(b.get_x()+b.get_width()/2,b.get_height()+3,str(int(b.get_height())),ha='center',fontsize=10)
  axx.set_xticks(x,['D\nDev–Eng','Z\nHeur–Eng','C\nReStep','A\nSimple']); axx.set_title(t,fontsize=12); grid(axx)
ax[0].set_ylabel('Số bài (trên 431 Move)'); h,l=ax[0].get_legend_handles_labels(); f.legend(h,l,frameon=False,ncol=2,loc='upper center'); f.tight_layout(rect=(0,0,1,0.92)); f.savefig(out+'extended.svg'); plt.close(f)

# failure stage
f,ax=plt.subplots(figsize=(7,3.2))
arms=['A','CFL','C (ReStep)']
st=[('Parse',[61,54,36],'#c3c2b7'),('Cấu trúc',[365,283,87],Y),('RefactoringMiner',[139,130,139],M),('Build + test',[418,475,561],O),('Thành công',[116,157,276],B)]
left=np.zeros(3)
for n,v,c in st:
  ax.barh(arms,v,left=left,color=c,label=n,height=0.55,edgecolor='white',linewidth=1.5)
  for i,(l,x) in enumerate(zip(left,v)):
    if x>45: ax.text(l+x/2,i,str(x),ha='center',va='center',fontsize=10,color='#0b0b0b')
  left+=v
ax.invert_yaxis(); ax.set_xlim(0,1099); ax.set_xlabel('Số bài (1.099)')
ax.legend(frameon=False,ncol=5,fontsize=9,loc='upper center',bbox_to_anchor=(0.5,1.2)); save(f,'stages.svg')

# per-project
f,ax=plt.subplots(figsize=(7,3.8))
pj=['guava','commons-io','hibernate-search','javaparser','junit4','gson','hibernate-orm','jadx']
n=[300,93,89,56,18,21,63,18]; A=[25,22,21,21,9,10,3,3]; C=[170,26,26,24,11,10,4,3]; CF=[63,24,22,21,9,10,3,3]
x=np.arange(len(pj)); w=0.27
for off,v,c,l in [(-w,A,G,'A'),(0,CF,Y,'CFL'),(w,C,B,'C (ReStep)')]:
  ax.bar(x+off,[100*a/b for a,b in zip(v,n)],w-0.02,color=c,label=l)
ax.set_xticks(x,[f'{p}\n(n={k})' for p,k in zip(pj,n)],fontsize=9,rotation=30,ha='right')
ax.set_ylabel('Tỷ lệ thành công (%)'); ax.legend(frameon=False); grid(ax); save(f,'projects.svg')

# architecture
f,ax=plt.subplots(figsize=(7.4,2.6)); ax.axis('off'); ax.set_xlim(0,10); ax.set_ylim(0,3)
boxes=[(0.1,'Instance\n(mã trước,\nloại refactoring)','#f0efec'),(2.05,'Sinh ứng viên\n+ precondition\n+ xếp hạng','#f0efec'),
 (4.0,'LLM quyết định\n(JSON: ranking,\nnew_name)','#cde2fb'),(5.95,'Engine tất định\nthực thi\n(static-delegate)','#cde2fb'),(7.9,'Thang kiểm tra\nparse→cấu trúc\n→RM→build+test','#f0efec')]
for x0,t,c in boxes:
  ax.add_patch(FancyBboxPatch((x0,0.9),1.75,1.4,boxstyle='round,pad=0.03,rounding_size=0.12',fc=c,ec='#52514e',lw=1))
  ax.text(x0+0.875,1.6,t,ha='center',va='center',fontsize=9.5)
for x0 in [1.85,3.8,5.75,7.7]: ax.annotate('',xy=(x0+0.2,1.6),xytext=(x0,1.6),arrowprops=dict(arrowstyle='->',color='#52514e',lw=1.3))
ax.annotate('',xy=(4.9,0.85),xytext=(8.8,0.85),arrowprops=dict(arrowstyle='->',color=O,lw=1.3,connectionstyle='arc3,rad=-0.25'))
ax.text(6.85,0.12,'trượt → thử ứng viên kế tiếp (≤ 3 lần xác minh); engine không áp dụng được → dự phòng mã LLM',ha='center',fontsize=9,color='#52514e')
save(f,'arch.svg')
