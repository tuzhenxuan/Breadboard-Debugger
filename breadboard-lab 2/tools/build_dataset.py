"""Build 500 paired files from local real photos; never put variants in different splits."""
from pathlib import Path
from collections import Counter, defaultdict
from PIL import Image, ImageEnhance, ImageOps, ImageDraw, ImageFilter
import argparse, random, re, json, hashlib, csv, io

NAMES=['Breadboard','Capacitor','Component Leg','LED/Diode','IC','Jumper','Resistor','Arduino']
OLD={0:0,1:1,2:2,3:3,4:4,5:5,6:3,7:6}
EXTRA={0:0,1:3,2:7,3:6,4:5}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',required=True,type=Path)
    parser.add_argument('--extra',required=True,type=Path)
    parser.add_argument('--out',required=True,type=Path)
    args=parser.parse_args();rng=random.Random(20261125);out=args.out
    groups={}; duplicate_hash={}
    for source,root,mapping in [('roboflow',args.original,OLD),('cs470',args.extra,EXTRA)]:
        for image in sorted(root.rglob('*')):
            if image.suffix.lower() not in {'.jpg','.jpeg','.png'} or 'images' not in image.parts:continue
            relative=list(image.relative_to(root).parts);relative[relative.index('images')]='labels';label=root.joinpath(*relative).with_suffix('.txt')
            if not label.exists():continue
            rows=[]
            for line in label.read_text().splitlines():
                if not line.strip():continue
                values=list(map(float,line.split()))
                if not values[0].is_integer() or int(values[0]) not in mapping or any(not 0<=v<=1 for v in values[1:]):raise ValueError((label,line))
                if len(values)==5: box=values[1:]
                elif len(values)>=7 and len(values)%2==1:
                    xs,ys=values[1::2],values[2::2]
                    box=[(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,max(xs)-min(xs),max(ys)-min(ys)]
                else: raise ValueError((label,line))
                cx,cy,bw,bh=box
                x1,y1,x2,y2=max(0,cx-bw/2),max(0,cy-bh/2),min(1,cx+bw/2),min(1,cy+bh/2)
                if x2<=x1 or y2<=y1: continue
                box=[(x1+x2)/2,(y1+y2)/2,x2-x1,y2-y1]
                rows.append([mapping[int(values[0])],*box])
            group=source+':'+re.sub(r'\.rf\..*','',image.stem)
            digest=hashlib.sha256(image.read_bytes()).hexdigest()
            if digest in duplicate_hash:group=duplicate_hash[digest]
            duplicate_hash[digest]=group
            if group not in groups:groups[group]={'image':image,'label':label,'rows':rows,'source':source,'group':group,'sha256':digest}
    bysource=defaultdict(list)
    for g in groups.values():bysource[g['source']].append(g)
    splits={'train':[],'val':[],'test':[]}
    for source,items in bysource.items():
        rng.shuffle(items);n=24 if source=='roboflow' else 16
        splits['val'].extend(items[:n]);splits['test'].extend(items[n:2*n]);splits['train'].extend(items[2*n:])
    assert len(splits['val'])==40 and len(splits['test'])==40
    manifest=[];counts=Counter();instances=defaultdict(Counter)
    for split,items in splits.items():
        for folder in ['images','labels']:(out/folder/split).mkdir(parents=True,exist_ok=True)
        target=420 if split=='train' else 40
        for i in range(target):
            g=items[i%len(items)];variant=i//len(items);im=Image.open(g['image']);im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((1280,1280))
            transform='original (resized only)'
            if variant:
                brightness=rng.uniform(.65,1.3);contrast=rng.uniform(.85,1.15);saturation=rng.uniform(.9,1.1)
                im=ImageEnhance.Brightness(im).enhance(brightness);im=ImageEnhance.Contrast(im).enhance(contrast);im=ImageEnhance.Color(im).enhance(saturation)
                warm=rng.uniform(.94,1.06);r,gg,b=im.split();im=Image.merge('RGB',(r.point(lambda v:min(255,round(v*warm))),gg,b.point(lambda v:min(255,round(v/warm)))))
                # Gentle soft shadow without moving objects or invalidating boxes.
                mask=Image.new('L',im.size,0);draw=ImageDraw.Draw(mask);x=rng.randint(-im.width//2,im.width);draw.ellipse((x,-im.height//2,x+im.width,im.height*2),fill=rng.randint(35,75));mask=mask.filter(ImageFilter.GaussianBlur(max(8,im.width/8)))
                im=Image.composite(ImageEnhance.Brightness(im).enhance(.7),im,mask)
                if variant%3==0:im=im.filter(ImageFilter.GaussianBlur(.35))
                transform=f'photometric: brightness={brightness:.3f}; contrast={contrast:.3f}; saturation={saturation:.3f}; warm={warm:.3f}; soft shadow; mild blur={variant%3==0}'
            name=f'{split}_{i:04d}';im.save(out/'images'/split/(name+'.jpg'),quality=92)
            (out/'labels'/split/(name+'.txt')).write_text(''.join(str(int(r[0]))+' '+' '.join(f'{x:.7f}' for x in r[1:])+'\n' for r in g['rows']))
            for row in g['rows']:instances[split][NAMES[row[0]]]+=1
            counts[transform.split(':')[0]]+=1
            manifest.append({'file':f'images/{split}/{name}.jpg','split':split,'source_group':g['group'],'source_image':str(g['image'].name),'source_sha256':g['sha256'],'source_label':str(g['label'].name),'source':g['source'],'transformation':transform})
    (out/'data.yaml').write_text('path: .\ntrain: images/train\nval: images/val\ntest: images/test\nnc: 8\nnames:\n'+''.join(f'  {i}: {n}\n' for i,n in enumerate(NAMES)))
    # Absolute root is supplied by train_dataset.py to avoid YAML cwd ambiguity.
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2))
    summary={'total_images':len(manifest),'splits':{'train':420,'val':40,'test':40},'source_photo_groups':len(groups),'transforms':dict(counts),'instances':{s:dict(c) for s,c in instances.items()},'seed':20261125}
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    (out/'README.txt').write_text('BREADBOARD 500 — real-photo sources plus labeled lighting variants\n\n500 images and 500 YOLO detection label files; 420 train, 40 validation, 40 test.\n'+str(len(groups))+' source-photo groups; '+str(counts['photometric'])+' new photometric variants. Source exports may already contain augmentation. This is NOT 500 independent original circuits.\n\nClasses: '+', '.join(NAMES)+'. LED and diode are deliberately combined because the supplemental source does not distinguish them. Do not claim polarity from this class. No detector training data for buttons, buzzers or transistors is provided. Those parts can be mapped manually in the app. Arduino is present, but examples are limited and drawn from one supplemental project.\n\nSPLITS: All known source-name families and exact-image duplicates stay in one split; evaluation files are not newly augmented. Different photographs of the same physical circuit may still occur under different source names; circuit identities were not supplied. Review before claiming generalization.\n\nPROVENANCE: Existing user-downloaded Roboflow dataset: https://universe.roboflow.com/jbhepner/component-detection-e5wj9/dataset/7 ; user supplied metadata declares Public Domain. Supplemental 80 matched image/label pairs from https://github.com/sparaj333/breadboard-object-detection-cs470 at b3310b3175abf787d10db3f450b63ef4ffe5fc7c. Supplemental source has no stated dataset license. Confirm rights before redistribution or commercial use. Original annotations are reused and remapped; segmentation polygons are converted to their enclosing boxes and out-of-frame bounds are clipped, not manually reannotated; source mistakes can remain. See manifest.json for every output and transformation.\n\nCHECK LABELS before a long run. From the application folder run: python train_dataset.py --data /absolute/path/to/this/folder --epochs 50\n\nLighting augmentation changes exposure, contrast, subtle white balance, soft shadow and sometimes mild blur. It does not create new components, perspectives, circuit arrangements or true real-world lighting observations. Boxes remain normalized and geometrically unchanged.\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
