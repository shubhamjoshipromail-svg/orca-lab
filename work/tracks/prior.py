from localize import *
m=np.load('../../outputs/OrcaLab/switches/WhaleSonic.npz')
x=signal.resample_poly(m['pressure_Pa'],1,5,axis=0)
d=run(49,x,m['xyz_m'])
print(d.iloc[:,:12].round(1).to_string(index=False))
