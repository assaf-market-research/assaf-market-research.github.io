import json,urllib.request,urllib.parse,sys
def pull(rid,fields,fn,flt=None):
  out=[];off=0
  while True:
    q={'resource_id':rid,'limit':32000,'offset':off,'fields':fields}
    if flt: q['filters']=json.dumps(flt,ensure_ascii=False)
    r=json.load(urllib.request.urlopen('https://data.gov.il/api/3/action/datastore_search?'+urllib.parse.urlencode(q),timeout=300))['result']
    out+=r['records'];off+=len(r['records'])
    if off>=r['total'] or not r['records']:break
  json.dump(out,open(fn,'w'),ensure_ascii=False);print(fn,len(out),r['total'])
pull('39f455bf-6db0-4926-859d-017f34eacbcb','semel_yevuan,shem_yevuan,tozeret_cd,tozeret_nm,degem_cd,shnat_yitzur,sug_degem','price.json')
pull('602ac32d-19c0-4b41-88e0-e3ce8a7e80b7','sgira_month,sug_degem,tozeret_cd,tozeret_nm,degem_cd,car_num,kinuy_mishari','deliv.json')
