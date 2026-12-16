from multi import *
def echo(z,a,b):
 # An image of a single call should leave a consistent set of direct-to-reflected times in the four individual autocorrelations.
 y=fft.rfft(z*signal.windows.tukey(N,.04)[:,None],2*N,axis=0)
 power=abs(y)**2
 from scipy.ndimage import uniform_filter1d
 power/=uniform_filter1d(power,501,axis=0)+1e-10
 power[:3200]=0;power[34001:]=0
 ac=abs(fft.irfft(power,axis=0))
 ac[:80]=0;ac[-80:]=0
 ac/=np.sqrt(np.mean(ac[:12000]**2,axis=0))+1e-12
 ac=maximum_filter1d(ac,17,axis=0,mode='wrap')
 delta=np.r_[0,np.rint((a['lag'][:3]-b['lag'][:3])*20).astype(int)]
 center=np.arange(-24000,24001,2)[:,None]
 shifted=ac[(center+delta)%len(ac),np.arange(4)]
 score=np.sort(shifted,axis=1)[:,1]
 return float(score.max())
