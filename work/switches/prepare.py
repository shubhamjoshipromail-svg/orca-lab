import glob,csv,collections,json,re
a=collections.defaultdict(set)
def add(site,f,d,s,e,k,c,eco):
 k=(k or '').strip()
 if not re.fullmatch('S[0-9]+[iv]*',k) or eco.upper() not in ['SR','SRKW'] or c.lower() not in ('m','h','high','medium'): k=''
 a[site,d,f].add((float(s),float(e),k,c.lower().startswith('h')))
for file in sorted(glob.glob('../sim/*.txt')):
 for r in csv.DictReader(open(file,encoding='latin1'),delimiter='\t'):
  f=r['Begin File']
  if f:add('EP',f,f.split('_')[1][:8],r['Begin Time (s)'],r['End Time (s)'],r.get('Call Type'),r['Confidence'],r['KW Ecotype'])
for site in ['lk','BP','RB']:
 for r in csv.DictReader(open('../'+site+'.csv')):
  add(site.upper(),r['filename'],r['path'][:8],r['start'],r['end'],r['call_type'],r['confidence'],r['kw_ecotype'])
json.dump([[*key,sorted(v)] for key,v in sorted(a.items()) if any(t[2] for t in v)],open('calls.json','w'),separators=(',',':'))
