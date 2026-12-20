"""Local analytical tests for offset geometry and stop rules. No archive or scans."""
import numpy as np
from geometry import every_offset
from geometry import envelope, tallies, state, combine, Frame, R, SHAPE
from controls import curve, decide
from sampling import comparison

def main():
    rng=np.random.default_rng(20261220)
    for k in range(64):
        ink=rng.random(SHAPE)<.06
        mask=np.zeros(SHAPE,bool)
        mask[60:136,155:240]=rng.random((76,85))<.17
        z=every_offset(mask,ink)
        y,x=np.where(mask)
        exact=np.array([[ink[y+j,x+i].sum() for i in range(-4,5)] for j in range(-6,7)])
        assert np.array_equal(z,exact)
        assert (z.max()==0)==(np.count_nonzero(envelope(mask)&ink)==0)
    mask=np.zeros(SHAPE,bool)
    mask[R-70:R-24,R+20:R+28]=1
    a=np.zeros(SHAPE,'uint8')
    obs=np.zeros(SHAPE,bool)
    f=Frame(None,a,obs,obs)
    empty=tallies(mask,f)
    assert state(empty)=='free'
    obs[R-30,R+31]=True
    marginal=tallies(mask,f)
    assert state(marginal)=='uncertain'
    assert marginal['best']==marginal['nominal']==0<marginal['worst']
    obs[R-90:R-20,R:R+69]=True
    blocked=tallies(mask,f)
    assert state(blocked)=='contact'
    assert combine([empty,blocked])=='uncertain'
    assert combine([])=='excluded'
    for i in range(25):
        paint,l,m,h=curve(mask,'test'+str(i),'cross')
        assert m>0
        paint,l,m,h=curve(mask,'test'+str(i),'near')
        assert h==0
    m=dict(sheets=4,anchors=18,baseline6=12,self0=(17,20),positive=(12,20),
           contacts=(2,20),known_clear=40,challenge_sheets=4,
           challenge_cross_free=(2,40),all_cross_free=(3,60),
           challenge_contact=(20,40),challenge_near_free=(36,40))
    assert all(decide(m).values())
    for key,x in [('positive',(11,20)),('contacts',(3,20)),('baseline6',11),
                  ('challenge_cross_free',(3,40)),('known_clear',29),
                  ('all_cross_free',(4,60)),('self0',(16,20)),('challenge_contact',(19,40)),
                  ('challenge_near_free',(35,40)),('sheets',3)]:
        assert not all(decide({**m,key:x}).values())
    fake=[dict(sheet=i,key=i,role=r,status='contact' if r=='resume' else 'free')
          for i in range(8) for r in ('resume','interior')]
    assert comparison(fake)['direction_screen']
    assert not comparison(fake[:12])['direction_screen']
    assert comparison(fake)['p']==1/256
    print('OK: 64 x 117 direct pixel sums, three states, planted and near strokes, stop rules, paired sign check.')

if __name__=='__main__':
    main()
