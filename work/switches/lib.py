from pathlib import Path
import requests,xml.etree.ElementTree as ET,sys
url='https://libdrive.ethz.ch/public.php/webdav/'
auth=('teraP2NGnZWWSAi','')
def ls(p):
 r=requests.request('PROPFIND',url+p,headers={'Depth':'1'},auth=auth,timeout=60);r.raise_for_status()
 for j in ET.fromstring(r.content): print(j[0].text[19:],j.findtext('.//{DAV:}getcontentlength'))
if __name__=='__main__':ls(sys.argv[1])
