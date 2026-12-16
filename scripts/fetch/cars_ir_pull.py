import json,urllib.request,urllib.parse,sys,time
def pull(rid,fields,fn,flt=None):
  out=[];off=0
  while True:
    q={'resource_id':rid,'limit':32000,'offset':off,'fields':fields}
    if flt: q['filters']=json.dumps(flt,ensure_ascii=False)
    for t in range(4):
      try: r=json.load(urllib.request.urlopen('https://data.gov.il/api/3/action/datastore_search?'+urllib.parse.urlencode(q),timeout=300))['result'];break
      except Exception as e: print(fn,'retry',e,flush=True);time.sleep(5)
    out+=r['records'];off+=len(r['records'])
    if off>=r['total'] or not r['records']:break
  json.dump(out,open('raw/'+fn,'w'),ensure_ascii=False);print(fn,len(out),r['total'],flush=True)
J={'deliv':('602ac32d-19c0-4b41-88e0-e3ce8a7e80b7','sgira_month,sug_degem,tozeret_cd,tozeret_nm,degem_cd,degem_nm,car_num,kinuy_mishari',None),
'price':('39f455bf-6db0-4926-859d-017f34eacbcb','semel_yevuan,shem_yevuan,sug_degem,tozeret_cd,tozeret_nm,degem_cd,degem_nm,shnat_yitzur,mehir,kinuy_mishari',None),
'wltp':('142afde2-6228-49f9-8a29-9b6c3a0cbe40','sug_degem,tozeret_cd,tozeret_nm,tozeret_eretz_nm,tozar,degem_cd,shnat_yitzur,nefah_manoa,mishkal_kolel,hanaa_nm,automatic_ind,merkav,ramat_gimur,delek_nm,mispar_dlatot,koah_sus,mispar_moshavim,technologiat_hanaa_nm,kinuy_mishari,ramat_eivzur_betihuty,nikud_betihut,halon_bagg_ind,galgaley_sagsoget_kala_ind,mispar_halonot_hashmal,mispar_kariot_avir,matzlemat_reverse_ind,bakarat_shyut_adaptivit_ind,mazgan_ind,hege_koah_ind,kvutzat_zihum',None),
'pub':('cf29862d-ca25-4691-84f6-1be60dcb4a1e','sug_rechev_nm,shnat_yitzur,tozeret_cd,tozeret_nm,degem_cd,kinuy_mishari,mispar_mekomot,mishkal_kolel',None),
'pimp':('03adc637-b6fe-402b-9937-7c3d3afc9140','mispar_rechev,tozeret_nm,tozeret_eretz_nm,sug_rechev_nm,degem_nm,shnat_yitzur,sug_yevu,moed_aliya_lakvish,sug_delek_nm',None),
'moto':('bf9df4e2-d90d-4c0a-a400-19e15af8e95f','mispar_rechev,tozeret_nm,tozeret_eretz_nm,degem_nm,shnat_yitzur,sug_delek_nm,nefach_manoa,moed_aliya_lakvish,sug_rechev_nm,mkoriut_nm,baalut',None),
'heavy':('cd3acc5c-03c3-4c89-9c54-d40f93c0d790','mispar_rechev,shnat_yitzur,tozeret_nm,tozeret_eretz_nm,sug_delek_nm,mishkal_kolel,degem_nm,moed_aliya_lakvish,kvutzat_sug_rechev,tkina_EU,mispar_mekomot',None)}
pull(*J[sys.argv[1]][:2],sys.argv[1]+'.json')
