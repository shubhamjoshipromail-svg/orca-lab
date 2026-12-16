import openpyxl,re,json
a=[list(map(lambda z:str(z or ''),r)) for r in list(openpyxl.load_workbook('overview.xlsx').active.values)[1:]]
json.dump(a,open('catalog.json','w'))
for i,(_,_,f,l,d,s,h) in enumerate(a):
 if re.search(r'orca|killer',s,re.I):print(i,f[5:16],l[:18],s[:92],h[:28], 'MIX' if re.search('hump|song',s,re.I) else '')
