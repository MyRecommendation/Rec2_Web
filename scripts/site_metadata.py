#!/usr/bin/env python3
"""Sync static head metadata from the reviewed page manifest. Run before publishing."""
import argparse,html,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def meta_tags(text):
 return re.findall(r'<meta\b[^>]*>',text,re.I)
def attr(tag,key):
 m=re.search(r'\b'+key+r'\s*=\s*([\"\'])(.*?)\1',tag,re.I|re.S)
 return html.unescape(m.group(2)) if m else ''
def set_meta(head,key,value,prop=False):
 field='property' if prop else 'name';tag=f'<meta {field}="{key}" content="{html.escape(str(value),quote=True)}">'
 found=[t for t in meta_tags(head) if attr(t,field)==key]
 if found:
  for old in found[1:]:head=head.replace(old,'')
  return head.replace(found[0],tag,1)
 return head+'\n'+tag

def render(text,cfg):
 m=re.search(r'(<head\b[^>]*>)(.*?)(</head>)',text,re.I|re.S)
 if not m:raise ValueError('Missing head')
 head=m.group(2)
 for k,v in [('apple-itunes-app','app-id=6753791197'),('description',cfg['description']),('twitter:card','summary_large_image' if cfg.get('image') else 'summary'),('twitter:title',cfg['title']),('twitter:description',cfg['description'])]:head=set_meta(head,k,v)
 for k,v in [('og:type','profile' if cfg['kind']=='instructor' else 'website'),('og:title',cfg['title']),('og:url',cfg['url']),('og:description',cfg['description'])]:head=set_meta(head,k,v,True)
 if cfg.get('image'):
  for k in ['og:image','twitter:image']:head=set_meta(head,k,cfg['image'],k.startswith('og:'))
  for k in ['og:image:alt','twitter:image:alt']:head=set_meta(head,k,cfg['image_alt'],k.startswith('og:'))
  for k in ['width','height']:head=set_meta(head,'og:image:'+k,cfg[k],True)
 # Preserve existing reviewed structured data. Add a basic truthful type only where absent.
 if not re.search(r'type=[\"\']application/ld\+json',head,re.I):
  obj={'@context':'https://schema.org','@type':'WebPage','url':cfg['url'],'name':cfg['title'],'description':cfg['description']}
  if cfg['kind']=='instructor':obj.update({'@type':'ProfilePage','mainEntity':{'@type':'Person','name':cfg['name'],'url':cfg['url']}})
  elif cfg['kind']=='studio':obj['mainEntity']={'@type':'ExerciseGym','name':cfg['name'],'url':cfg['url']}
  if cfg.get('image'):
   obj['primaryImageOfPage']={'@type':'ImageObject','url':cfg['image'],'width':cfg['width'],'height':cfg['height']}
   if cfg['kind']=='instructor':obj['mainEntity']['image']=cfg['image']
  head+='\n<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False).replace('</',r'<\/')+'</script>'
 return text[:m.start(2)]+head+text[m.end(2):]

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args();bad=[];changed=0
 data=json.loads((ROOT/'data/page-metadata.json').read_text())
 for path,cfg in data.items():
  p=ROOT/path;text=p.read_text();updated=render(text,cfg)
  if updated!=text:
   if args.check:bad.append(path)
   else:p.write_text(updated);changed+=1
  if cfg.get('image'):
   asset=ROOT/cfg['image'].replace('https://myrecommendation.com/','')
   if not asset.is_file():bad.append(path+': missing share image')
 if bad:raise SystemExit('Metadata out of sync: '+', '.join(bad))
 print(f'{len(data)} managed pages; {changed} updated; metadata check passed')
if __name__=='__main__':main()
