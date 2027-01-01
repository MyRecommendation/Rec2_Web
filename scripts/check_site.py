#!/usr/bin/env python3
"""Dependency-free checks for static metadata and local page assets."""
import json,re,subprocess,sys,xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self,text):
  super().__init__();self.metas={};self.imgs=[];self.links=[];self.schemas=[];self.schema=False;self.buffer='';self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta':self.metas[a.get('name',a.get('property',''))]=a.get('content','')
  if tag=='img':self.imgs.append(a.get('src',''))
  if tag=='a':self.links.append(a.get('href',''))
  if tag=='script' and a.get('type')=='application/ld+json':self.schema=True;self.buffer=''
 def handle_data(self,data):
  if self.schema:self.buffer+=data
 def handle_endtag(self,tag):
  if tag=='script' and self.schema:self.schemas.append(self.buffer);self.schema=False

def main():
 subprocess.run([sys.executable,str(ROOT/'scripts/site_metadata.py'),'--check'],check=True)
 errors=[];pages={}
 for p in ROOT.rglob('*.html'):
  if '.git' in p.parts:continue
  rel=p.relative_to(ROOT).as_posix();page=Page(p.read_text());pages[rel]=page
  for schema in page.schemas:
   try:json.loads(schema)
   except ValueError as e:errors.append(f'{rel}: invalid JSON-LD: {e}')
  for src in page.imgs:
   u=urlsplit(src)
   if u.scheme or not src:continue
   target=(ROOT/unquote(u.path).lstrip('/')) if src.startswith('/') else p.parent/unquote(u.path)
   if not target.is_file():errors.append(f'{rel}: missing image {src}')
 ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'};seen=set()
 for item in ET.parse(ROOT/'sitemap.xml').findall('s:url',ns):
  loc=item.findtext('s:loc',namespaces=ns);path=urlsplit(loc).path.lstrip('/') or 'index.html'
  if loc in seen or loc.endswith('/index.html'):errors.append('Duplicate canonical sitemap URL: '+loc)
  seen.add(loc)
  if path not in pages:errors.append('Missing sitemap page: '+loc);continue
  if 'noindex' in pages[path].metas.get('robots',''):errors.append('Noindex page in sitemap: '+loc)
  if not item.findtext('s:lastmod',namespaces=ns):errors.append('Missing sitemap date: '+loc)
 for path in ['yoga-sculpt-instructors.html','hinsdale-yoga-fitness-instructors.html']:
  text=(ROOT/path).read_text()
  for marker in ['id="site-header"','id="site-footer"','components.js']:
   if marker not in text:errors.append(path+': missing '+marker)
  for href in pages[path].links:
   u=urlsplit(href)
   if not u.scheme and u.path and not (ROOT/u.path).is_file():errors.append(path+': missing link '+href)
 if errors:raise SystemExit('\n'.join(errors))
 print(f'PASS: {len(pages)} HTML pages, JSON-LD syntax, image references, {len(seen)} sitemap URLs and guide links')
if __name__=='__main__':main()
