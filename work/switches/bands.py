exec(open('spatial.py').read().split('np.savez_compressed')[0])
r=signal.resample_poly(x,1,5,axis=0)
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(13,2.4));f,t,z=signal.spectrogram(r[:,2],20000,nperseg=512,noverlap=440)
v=10*np.log10(z+1e-15);v-=np.median(v,axis=1,keepdims=True)
ax.imshow(v,extent=[0,30,0,10],origin='lower',aspect='auto',cmap='magma',vmin=-5,vmax=28);ax.axis('off')
plt.savefig(out/'spectrum.png',bbox_inches='tight',pad_inches=0,dpi=125)
src=open('spatial.py').read()
for lo,hi in [(800,3000),(3000,8500)]:
 exec(src[src.index('pairs=list'):src.index(';print(s[')].replace('freq<800','freq<'+str(lo)).replace('freq>8500','freq>'+str(hi)))
 print(lo,s[s[:,-1]<2][:,[0,1,3,-1]].round(2))
