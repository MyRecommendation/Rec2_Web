#!/usr/bin/env python3
"""Create a root-level instructor or studio page from reviewed metadata and HTML."""
import argparse,html,json,subprocess,sys
from pathlib import Path
from string import Template
ROOT=Path(__file__).resolve().parents[1]
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('path',help='New root-level .html filename')
 ap.add_argument('metadata',help='JSON with kind, name, title, description and optional image fields')
 ap.add_argument('body',help='Reviewed HTML content; only verified facts and authorized images')
 a=ap.parse_args();dest=ROOT/a.path
 if Path(a.path).name!=a.path or not a.path.endswith('.html') or dest.exists():ap.error('Use a new root-level .html filename')
 cfg=json.loads(Path(a.metadata).read_text())
 if cfg.get('kind') not in ['instructor','studio']:ap.error('kind must be instructor or studio')
 for k in ['name','title','description']:
  if not cfg.get(k):ap.error('Missing '+k)
 cfg['url']='https://myrecommendation.com/'+a.path
 if cfg.get('image'):
  for k in ['image_alt','width','height']:
   if not cfg.get(k):ap.error('Image requires '+k)
  if not cfg['image'].startswith('https://myrecommendation.com/') or not (ROOT/cfg['image'].replace('https://myrecommendation.com/','')).is_file():ap.error('Use an existing authorized local image')
 body=Path(a.body).read_text();template=Template((ROOT/'templates/profile-page.html').read_text())
 dest.write_text(template.substitute(**{k:html.escape(str(cfg[k]),quote=True) for k in ['name','title','url']},body=body))
 manifest=ROOT/'data/page-metadata.json';data=json.loads(manifest.read_text());data[a.path]=cfg;manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 subprocess.run([sys.executable,str(ROOT/'scripts/site_metadata.py')],check=True)
 print('Created '+a.path+'. Link it from the appropriate directory and add its canonical URL to sitemap.xml before publishing.')
if __name__=='__main__':main()
