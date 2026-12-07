from pathlib import Path
from collections import Counter,defaultdict
from PIL import Image
import json,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('dataset',type=Path);a=p.parse_args();root=a.dataset
manifest=json.loads((root/'manifest.json').read_text());groups=defaultdict(set);hashes=defaultdict(set);counts=Counter();instances=Counter()
for row in manifest:
 f=root/row['file'];label=root/'labels'/row['split']/(f.stem+'.txt')
 with Image.open(f) as im:im.verify()
 assert label.exists(),label
 for line in label.read_text().splitlines():
  v=list(map(float,line.split()));assert len(v)==5 and v[0].is_integer() and 0<=v[0]<8 and all(0<=x<=1 for x in v[1:]) and v[3]>0 and v[4]>0,(label,line)
  assert v[1]-v[3]/2>=-1e-6 and v[1]+v[3]/2<=1+1e-6 and v[2]-v[4]/2>=-1e-6 and v[2]+v[4]/2<=1+1e-6,(label,line)
  instances[int(v[0])]+=1
 groups[row['source_group']].add(row['split']);hashes[hashlib.sha256(f.read_bytes()).hexdigest()].add(row['split']);counts[row['split']]+=1
assert len(manifest)==500 and sum(counts.values())==500
assert all(len(s)==1 for s in groups.values())
assert all(len(s)==1 for s in hashes.values())
assert len(list(root.glob('images/*/*.jpg')))==500
assert len(list(root.glob('labels/*/*.txt')))==500
result={'paired_images':500,'decoded_images':500,'classes_present':sorted(instances),'splits':dict(counts),'known_source_family_overlap':0,'exact_image_overlap':0,'source_photo_groups':len(groups),'photometric_variants':sum(r['transformation'].startswith('photometric') for r in manifest)}
print(json.dumps(result,indent=2));(root/'validation.json').write_text(json.dumps(result,indent=2))
