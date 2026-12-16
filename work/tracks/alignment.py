exec(open('screen.py').read().split('for _ in range(1400)')[0])
x=sig.resample_poly(np.load('31B.npz')['x'],1,2)
s=np.load('31B.npz.npy')
print('pred',s[:8])
for n in [39124,40000,49124,50000,90000,180000]:
 v=screen(x[:n]);print('length',n,'first few',v[:7], 'errs',abs(v[:7]-s[:min(7,len(v))]))
