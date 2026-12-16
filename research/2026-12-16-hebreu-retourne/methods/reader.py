"""Convolutional CTC model. Input: normalized black background 32px line, visual order.
Outputs are indexed in reading order, right to left. No lexicon or external model.
"""
from prepare import *
import os,time,torch,random
import torch.nn as nn
import torch.nn.functional as F
torch.set_num_threads(4)
torch.set_num_interop_threads(1)
alphabet='_ '+''.join(map(chr,range(ord('א'),ord('ת')+1)))
seed=881227
def seedall():
    random.seed(seed);torch.manual_seed(seed);np.random.seed(seed);cv2.setRNGSeed(seed)
def conv(i,j,k=3,stride=1):
    return nn.Sequential(nn.Conv2d(i,j,k,stride,k//2,bias=False),nn.BatchNorm2d(j),nn.ReLU())
class Block(nn.Module):
    def __init__(self,n,k,d):
        super().__init__()
        self.f=nn.Sequential(nn.Conv1d(n,n,k,padding=k//2*d,dilation=d,bias=False),
                nn.BatchNorm1d(n),nn.ReLU(),nn.Dropout1d(.08),nn.Conv1d(n,n,1,bias=False),nn.BatchNorm1d(n))
    def forward(self,x):
        return F.relu(x+self.f(x))
class HTR(nn.Module):
    def __init__(self):
        super().__init__()
        self.local=nn.Sequential(conv(1,16,3,2),conv(16,24),nn.MaxPool2d((2,2)),conv(24,40),conv(40,40),nn.MaxPool2d((2,1)),conv(40,64),conv(64,64),nn.MaxPool2d((2,1)))
        self.temporal=nn.Sequential(nn.Conv1d(128,96,1,bias=False),nn.BatchNorm1d(96),nn.ReLU(),
                        Block(96,5,1),Block(96,5,1),Block(96,5,2),Block(96,5,2),
                        nn.Dropout(.12),nn.Conv1d(96,len(alphabet),1))
    def forward(self,X):
        t=self.local(X)
        return self.temporal(t.flatten(1,2)).permute(2,0,1).log_softmax(2)
def distort(im,aug=False,stretch=1.62):
    w=im.shape[1]
    if aug:
        dx=random.uniform(.87,1.18)
        if random.random()<.4:
            k=np.ones((2,2),np.uint8)
            if random.random()<.45:b=cv2.erode(im,k)
            else:b=cv2.dilate(im,k)
            p=random.uniform(.15,.7)
            im=cv2.addWeighted(im,1-p,b,p,0)
        dy=random.uniform(.88,1.08)
        sh=random.uniform(-.12,.12);ty=random.uniform(-1.7,1.7)
        mat=np.float32([[stretch*dx,sh,-sh*16],[0,dy,16*(1-dy)+ty]])
        im=cv2.warpAffine(im,mat,(round(w*stretch*dx),32),flags=cv2.INTER_LINEAR)
    else:im=cv2.resize(im,(round(w*stretch),32),interpolation=cv2.INTER_LINEAR)
    return im[:,::-1]
def batch(items,aug=False):
    seqs=[distort(i[-1],aug) for i in items]
    w=[(len(a.T)+3)//4 for a in seqs]
    x=np.zeros((len(items),1,H,4*(max(w)+2)),np.uint8)
    for j,a in enumerate(seqs):x[j,0,:,:a.shape[1]]=a
    return torch.from_numpy(x).float()/255,torch.tensor(w)
def predict(model,items,N=32):
    model.eval()
    out=[None]*len(items)
    order=sorted(range(len(items)),key=lambda i:items[i][-1].shape[1])
    with torch.inference_mode():
        for start in range(0,len(items),N):
            idx=order[start:start+N]
            x,w=batch([items[i] for i in idx])
            z=model(x).transpose(0,1).numpy()
            for j,i in enumerate(idx):out[i]=z[j,:w[j]].copy()
    return out
def decode(logs):
    idx=logs.argmax(1)
    seq=idx[np.r_[True,idx[1:]!=idx[:-1]]]
    return ''.join(alphabet[i] for i in seq if i).strip()
def ed(a,b):
    # Myers's bit-vector distance (unit edit costs).
    if not a:return len(b)
    masks=collections.defaultdict(int)
    for i,c in enumerate(a):masks[c]|=1<<i
    vp,vm=-1,0
    hi=1<<(len(a)-1);s=len(a)
    for c in b:
        eq=masks[c]
        x=eq|vm
        d=(((x&vp)+vp)^vp)|x
        hp=vm|~(vp|d)
        hn=d&vp
        if hp&hi:s+=1
        if hn&hi:s-=1
        hp=(hp<<1)|1
        vm=hp&d;vp=(hn<<1)|~(hp|d)
    return s
def batches(items,bs=24):
    order=list(range(len(items)));random.shuffle(order)
    blocks=[]
    for i in range(0,len(order),10*bs):
        sub=sorted(order[i:i+10*bs],key=lambda j:items[j][-1].shape[1])
        blocks+=[sub[k:k+bs] for k in range(0,len(sub),bs) if len(sub[k:k+bs])>1]
    random.shuffle(blocks)
    return blocks
def train(epochs,exp):
    seedall()
    model=HTR()
    tr=list(read('train'));dev=list(read('dev'))
    opt=torch.optim.AdamW(model.parameters(),lr=.0025,weight_decay=.0003)
    top=1.0
    print('seed',seed,'threads',torch.get_num_threads(),'letters',alphabet,'count',sum(p.numel() for p in model.parameters()),flush=True)
    for epoch in range(1,epochs+1):
        start=time.time();model.train();tot=[]
        rate=.0025 if epoch<12 else .0014 if epoch<23 else .0006 if epoch<32 else .00025
        for group in opt.param_groups:group['lr']=rate
        for step,ix in enumerate(batches(tr)):
            items=[tr[j] for j in ix]
            x,w=batch(items,True)
            tg=torch.tensor([alphabet.index(c) for r in items for c in r[3]],dtype=torch.long)
            lens=torch.tensor([len(r[3]) for r in items])
            opt.zero_grad(set_to_none=True)
            p=model(x)
            loss=F.ctc_loss(p,tg,w,lens,zero_infinity=True)
            loss.backward();nn.utils.clip_grad_norm_(model.parameters(),3.)
            opt.step()
            tot.append(float(loss.detach()))
            if epoch==1 and step in (1,9,60):print('step',step,'time',round(time.time()-start,2),'loss',np.mean(tot),flush=True)
        p=predict(model,dev)
        y=[decode(q) for q in p]
        cer=sum(ed(k[3],s) for k,s in zip(dev,y))/sum(len(k[3]) for k in dev)
        hit=sum(k[3]==s for k,s in zip(dev,y))
        print('epoch',epoch,'sec',round(time.time()-start,1),'loss',round(np.mean(tot),5),'dev',round(cer,5),'exact',hit,'line 6',dev[5][3],'/ ',y[5],flush=True)
        if cer<top:
            torch.save(dict(params=model.state_dict(),epoch=epoch,cer=cer),work/(exp+'.pt'))
            top=cer
def load(exp='reader'):
    ck=torch.load(work/(exp+'.pt'),map_location='cpu',weights_only=True)
    m=HTR();m.load_state_dict(ck['params']);m.eval()
    return m
if __name__=='__main__':train(int(sys.argv[1]),sys.argv[2])
