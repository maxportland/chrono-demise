from land import *
# The middle-distance model keeps each tuft's original silhouette.
for key in ['Tuft','Fir','Spruce']:
 p=np.load(dst/('SM_'+key+'.npz'))
 if key=='Tuft':
  selected=np.r_[np.arange(16),np.arange(16,112).reshape(-1,3)[::4].flatten()]
 else:
  idx=np.arange(16,len(p['f'])-8).reshape(-1,10)
  selected=np.r_[np.arange(16),idx[:,[0,1,2,3,8,9]].flatten(),np.arange(len(p['f'])-8,len(p['f']))]
 used,new=np.unique(p['f'][selected],return_inverse=True)
 save(key+'_LOD1',p['v'][used],new.reshape(-1,3),p['uv'][used],p['col'][used])
