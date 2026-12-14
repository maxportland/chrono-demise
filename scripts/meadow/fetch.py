import os,requests,concurrent.futures as cf,hashlib,pathlib
root=pathlib.Path(os.environ['ME'])
root.mkdir(parents=True,exist_ok=True)
sources={'leafy_grass':'T_Leaf','brown_mud_rocks_01':'T_Loam','rock_pitted_mossy':'T_Rock','grass_medium_01':'T_Sedge','fir_tree_01':'T_Fir'}
def get(item):
 n,b,key,res=item
 ent=metadata[n][b][res]['jpg']
 dest=root/(key+'.jpg')
 r=requests.get(ent['url'],headers={'User-Agent':'SaddleRex-Meadow-Scene/1.0'},timeout=30)
 if not r.ok:print(r.status_code,ent['url']);return
 assert hashlib.md5(r.content).hexdigest()==ent['md5']
 dest.write_bytes(r.content)
 print(key,len(r.content))
def manifest(asset_id):
 res=requests.get('https://api.polyhaven.com/files/'+asset_id,headers={'User-Agent':'SaddleRex-Meadow-Scene/1.0'},timeout=30)
 res.raise_for_status()
 return res.json()
metadata={n:manifest(n) for n in sources}
todo=[]
for n,tex in sources.items():
 if n=='fir_tree_01':
  todo.extend([(n,'twig_alpha',tex+'_Mask','1k'),(n,'twig_diff',tex,'1k'),(n,'bark_diff','T_Bark','1k')])
 elif n=='grass_medium_01':todo.extend([(n,'Alpha',tex+'_Mask','1k'),(n,'Diffuse',tex,'1k')])
 else:todo.extend([(n,'Diffuse',tex,'2k'),(n,'nor_dx',tex+'_Normal','2k')])
with cf.ThreadPoolExecutor(max_workers=5) as ex:list(ex.map(get,todo))
