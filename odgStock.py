from flask import Flask,render_template,jsonify
from app import app
from dbconn import *
from datetime import datetime, date

@app.route('/')
def index():

    return 'APT WORK',200

@app.route('/mobilelogin', methods=['POST'])
def mobilelogin():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        sql = """SELECT a.code,a.name_1,department,title,logistic_code,ic_wht,coalesce(b.name_1,'') as wh_name FROM erp_user a
                left join ic_warehouse b on b.code=a.ic_wht 
                where a.code=%s and a.password=%s"""
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
 
    return jsonify(data) 


@app.route('/listwarehouse')
def listwarehouse():
    with getcursor() as cur:
        cur.execute("select code,name_1 from ic_warehouse order by code")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/listsmlLocation/<id>')
def listsmlLocation(id):
    with getcursor() as cur:
        cur.execute("select code,name_1,* from ic_shelf where whcode=%s",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})






@app.route('/listlocation/<id>')
def listlocation(id):
    with getcursor() as cur:
        cur.execute("SELECT code,name_1 FROM odg_wms_location where wh_code=%s",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/listlocation1/<id>/<id1>')
def listlocation1(id,id1):
    with getcursor() as cur:
        cur.execute("SELECT code,name_1 FROM odg_wms_location1 where wh_code=%s and location_id=%s",(id,id1))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/check_plan_count')
def check_plan_count():
    with getcursor() as cur:
        cur.execute("select cycle_check  from odg_wms_stock_count_plan where status=0")
        listitem = cur.fetchone()
        if listitem:
            return jsonify({'plan':listitem['cycle_check']})
        else:
            return jsonify({'plan': 'ບໍພົບແຜນກວດນັບສິນຄ້າ'})


@app.route('/listproduct')
def listproduct():
    with getcursor() as cur:
        cur.execute("""
        select code,name_1,coalesce(barcode,'' ) as barcode,a.unit_cost from ic_inventory a
        left join ic_inventory_barcode b on b.ic_code=a.code and b.unit_code=a.unit_cost""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/unitCode/<id>')
def unitCode(id):
    with getcursor() as cur:
        cur.execute("select code from ic_unit_use where ic_code=%s",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/Liststockcount/<id>/<id1>')
def Liststockcount(id,id1):
    print(id)
    with getcursor() as cur:
        cur.execute("""
                    SELECT doc_no,to_char(doc_date,'DD-MM-YYYY') as doc_date, wh_code,b.name_1 as wh_name, user_created, c.name_1 as user_name,item_count 
                    FROM odg_wms_stock_count a
                    left join ic_warehouse b on b.code=a.wh_code
                    left join erp_user c on c.code=a.user_created
                    where user_created=%s and cycle_check=%s
                    """,(id,id1))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/savetodata', methods=['POST'])
def savetodata():
    body = request.get_json()
    doc_no=doc_nos()
    dateTimeObj = datetime.now()
    doc_date = dateTimeObj.strftime("%Y-%m-%d")
    with getcursor() as cur:
        sql = "INSERT INTO odg_wms_stock_count(doc_no, doc_date, wh_code, user_created,item_count,cycle_check,time_count)VALUES (%s,%s,%s,%s,%s,%s,%s);"
        cur.execute(sql,(doc_no,doc_date,body['wh_code'],body['user_created'],body['item_count'],body['plan'],body['time_count']))
        for item in body['BILL']:
            sql = """
            INSERT INTO odg_wms_stock_count_detail(doc_no, doc_date, item_code, item_name, qty, unit_code, wh_code, shalf_code, user_created,cycle_check,doc_time,product_grade,shalf_code1,time_count)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);"""
            cur.execute(sql,(doc_no,doc_date,item['item_code'],item['item_name'],item['qty'],item['unit_code'],item['wh_code'],item['sh_code'],body['user_created'],body['plan'],item['doc_time'],item['product_grade'],item['sh_code1'],body['time_count'] ))
    return 'complete',200


@app.route('/ListstockcountDetail/<id>')
def ListstockcountDetail(id):
    print(id)
    with getcursor() as cur:
        cur.execute("""
                    SELECT doc_no, doc_date, item_code, item_name, qty, unit_code, a.wh_code,b.name_1 as wh_name, shalf_code,c.name_1 as sh_name, user_created,shalf_code1
                    FROM odg_wms_stock_count_detail a 
                    left join ic_warehouse b on b.code=a.wh_code
                    left join odg_wms_location c on c.code=a.shalf_code and c.wh_code=a.wh_code
                    where doc_no=%s
                    """,(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/deleteDoc/<id>',)
def deleteDoc(id):
    with getcursor() as cur:
        cur.execute("delete from  odg_wms_stock_count where doc_no=%s",(id,))
        cur.execute("delete from  odg_wms_stock_count_detail where doc_no=%s",(id,))
    return 'complete',200

@app.route('/productspeci/<id>')
def productspeci(id):
    print(id)
    with getcursor() as cur:
        cur.execute("""
                    select split_part(name_1,':', 1) as name_1,case when split_part(name_1,':', 2)=' ' then '-' else split_part(name_1,':', 2)end as name_2
                    from ic_name_short where ic_code=%s order by roworder
                    """,(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/stockbalancedetail/<id>')
def stockbalancedetail(id):
    print(id)
    with getcursor() as cur:
        cur.execute("""
                select a.ic_code,a.ic_name,b.name_1 as wh,c.name_1 as sh,balance_qty::int as qty,ic_unit_code from 
                sml_ic_function_stock_balance_warehouse_location('2099-12-31',%s, '', '') a 
                left join ic_warehouse b on a.warehouse=b.code left join public.ic_shelf c on c.code=a.location and c.whcode=a.warehouse where balance_qty>0
                    """,(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/stockbalancedetailsn/<id>')
def stockbalancedetailsn(id):
    print(id)
    with getcursor() as cur:
        cur.execute("""
                    select  a.ic_code,a.ic_name,b.name_1 as wh,balance_qty::int as qty,ic_unit_code,
                  coalesce ((select sum(qty) from sn_inventory where item_code=a.ic_code and wh_code=a.warehouse and status=0 ),0) as sn
                    from sml_ic_function_stock_balance_warehouse('2099-12-31',%s, '') a
                    left join ic_warehouse b on a.warehouse=b.code 
                    """,(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/stocksnDetail/<id>')
def stocksnDetail(id):
    print(id)
    with getcursor() as cur:
        cur.execute("select sn,qty,unit_code,to_char(create_date_time_now,'DD-MM-YYYY HH:MM') as date_add,(current_date-create_date_time_now)::text as spend_day from sn_inventory where item_code=%s and status=0 order by (current_date-create_date_time_now) DESC",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/updatebarcode', methods=['POST'])
def updatebarcode():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("update ic_inventory_barcode set barcode=%s where ic_code=%s and barcode=%s",(body['barcode_new'],body['ic_code'],body['barcode']))
    return 'complete',200

@app.route('/savebarcode', methods=['POST'])
def savebarcode():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("select ic_code,description from ic_inventory_barcode where barcode=%s",(body['barcode'],))
        barrr = cur.fetchone() 
        if barrr:
            return {
                    'description':barrr['description'],
                    'barcode':barrr['barcode'],
                    'result':"ເລກທີເອກະສານຊ້ຳ"
                    },201
        else:
            cur.execute("insert into ic_inventory_barcode(ic_code, barcode, description, unit_code)values(%s,%s,%s,%s)",(body['ic_code'],body['barcode'],body['description'],body['unit_code']))
            return 'complete',200

def doc_nos():
    with getcursor() as cur:   
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("  SELECT  max(doc_no) as doc_no FROM odg_wms_stock_count where to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM')")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no=get_docmonth+'00001'
        else:
            doc_no=int(data['doc_no'])+1
        return doc_no
    
@app.route('/checkdocumentcode/<id>/<id1>')
def checkdocumentcode(id,id1):
    with getcursor() as cur:
        cur.execute(" select doc_no,doc_date,item_code,item_name,qty,unit_code from ic_trans_detail where doc_no=%s and trans_flag in(6,70,48)  and wh_code=%s ",(id,id1))
        listitem = cur.fetchall()
        if len(listitem)==0:
            return jsonify({'status':'nodata'})
        else:
            return jsonify({'status':listitem})
@app.route('/checkdocumentcodefordp/<id>/<id1>')
def checkdocumentcodefordp(id,id1):
    print(id)
    with getcursor() as cur:
        cur.execute(" select doc_no,doc_date,item_code,item_name,qty,unit_code from ic_trans_detail where doc_no=%s and trans_flag in(72,44) and wh_code=%s",(id,id1))
        listitem = cur.fetchall()
   
    return jsonify({'list':listitem})

   

@app.route('/checklocation/<id>')
def checklocation(id):
    with getcursor() as cur:
        cur.execute("""SELECT a.code,a.name_1 as sh_name_1,a.wh_code,a.location_id,b.name_1 as sh_name,c.name_1 as wh_name  FROM odg_wms_location1 a
                        left join odg_wms_location b on b.code=a.location_id
                        left join ic_warehouse c on c.code=a.wh_code
                        where a.code=%s""",(id,))
        listitem = cur.fetchone()
        if listitem:
            data=listitem
        else:
            data='nodata'

    return jsonify(data)



@app.route('/checkbillfordispatch/<id>')
def checkbillfordispatch(id):
    with getcursor() as cur:
        cur.execute("SELECT doc_no,doc_date FROM ic_trans  where doc_no=%s",(id,))
        listitem = cur.fetchone()
        if listitem:
            data=listitem
        else:
            data='nodata'

    return jsonify(data)

@app.route('/savepdtoatabase', methods=['POST'])
def savepdtoatabase():
    with getcursor() as cur:
        body = request.get_json()
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("SELECT  max(SUBSTRING(doc_no,4)) as doc_no FROM odg_wms_trans where doc_no like 'DPP%' and trans_flag=2")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no='DPP'+str(get_docmonth+'00001')
        else:
            doc_no='DPP'+str(int(data['doc_no'])+1)
        dateTimeObj = datetime.now()
        doc_date = dateTimeObj.strftime("%Y-%m-%d")
        doc_time = dateTimeObj.strftime("%H:%M")

        sql = """INSERT INTO odg_wms_trans(doc_date, doc_time, doc_no, wh_code, user_created, status,trans_flag)
        VALUES (%s,%s,%s,%s,%s,%s,%s);"""
        cur.execute(sql,(doc_date,doc_time,doc_no,body['wh_code'],body['user_created'],0,2))
        for item in body['BILL']:
            sql = """
           INSERT INTO odg_wms_trans_detail(doc_date, doc_no, doc_ref, item_code, item_name, qty, unit_code,
           shelf_code, shelf_code1, wh_code, user_created, status, calc_flag,trans_flag,doc_time)VALUES
             (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);"""
            cur.execute(sql,(doc_date,doc_no,item['barcode'],item['item_code'],item['item_name'],item['qty'],item['unit_code'],
                             item['sh_code'],item['sh_code1'],item['wh_code'],body['user_created'],0,-1,item['trans_flag'],item['doc_time'] ))
    return 'complete',200




def doc_nodp():
    with getcursor() as cur:   
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("  SELECT  max(doc_no) as doc_no FROM odg_wms_trans where to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM') and trans_flag=1")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no=get_docmonth+'00001'
        else:
            doc_no=int(data['doc_no'])+1
        return doc_no
    


@app.route('/liststockmovement',methods=['POST'])
def liststockmovement():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""
        SELECT to_char(doc_date,'dd-MM-yyyy') as doc_date, doc_time, doc_no, doc_ref, wh_code,c.name_1 user_created, b.name_1 as warehouse FROM 
        odg_wms_trans a
        left join ic_warehouse b on b.code=a.wh_code
        left join erp_user c on c.code=a.user_created where user_created=%s and doc_date=%s and trans_flag=%s""",
        (body['usercode'],body['doc_date'],body['trans_flag']))
        listitem = cur.fetchall()

    return jsonify({'list':listitem})

@app.route('/liststockmovementdetail/<id>')
def liststockmovementdetail(id):
    print(id)
    with getcursor() as cur:
        cur.execute("""
        SELECT to_char(doc_date,'dd-MM-yyyy') as doc_date, doc_no, doc_ref, item_code, item_name, qty, unit_code, shelf_code, shelf_code1, a.wh_code, 
        user_created,b.name_1 as warehouse,c.name_1 as location_,d.name_1 as sub_location,doc_time
        FROM public.odg_wms_trans_detail a
        left join ic_warehouse b on b.code=a.wh_code
        left join public.odg_wms_location c on c.code=a.shelf_code and c.wh_code=a.wh_code
        left join public.odg_wms_location1 d on  d.code=a.shelf_code1 and d.location_id=a.shelf_code and d.wh_code=a.wh_code
        where doc_no=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/saverctodatabase', methods=['POST'])
def saverctodatabase():
    body = request.get_json()

    with getcursor() as cur:
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("SELECT  max(SUBSTRING(doc_no,4)) as doc_no FROM odg_wms_trans where doc_no like 'RCP%' and trans_flag=1")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no='RCP'+str(get_docmonth+'00001')
        else:
            doc_no='RCP'+str(int(data['doc_no'])+1)
        dateTimeObj = datetime.now()
        doc_date = dateTimeObj.strftime("%Y-%m-%d")
        doc_time = dateTimeObj.strftime("%H:%M")
        sql = """INSERT INTO odg_wms_trans(doc_date, doc_time, doc_no, wh_code, user_created, status,trans_flag)
            VALUES (%s,%s,%s,%s,%s,%s,%s);"""
        cur.execute(sql,(doc_date,doc_time,doc_no,body['wh_code'],body['user_created'],0,2))
        for item in body['BILL']:
            sql = """INSERT INTO odg_wms_trans_detail(doc_date, doc_no, doc_ref, item_code, item_name, qty, unit_code,
                        shelf_code, shelf_code1, wh_code, user_created, status, calc_flag,trans_flag,doc_time)VALUES
                    (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);"""
            cur.execute(sql,(doc_date,doc_no,item['barcode'],item['item_code'],item['item_name'],item['qty'],item['unit_code'],
            item['sh_code'],item['sh_code1'],item['wh_code'],body['user_created'],0,1,item['trans_flag'],item['doc_time']))
            cur.execute("update ic_trans set remark_4='1' where doc_no=%s and trans_flag  in(6,70,48) ",(item['barcode'],))
    return 'complete',200


@app.route('/listbillRecipt', methods=['POST'])
def listbillRecipt():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("""SELECT doc_no,doc_time,to_char(doc_date,'dd-MM-yyyy') as doc_date,b.name_1 as wh_name,c.name_1 as user_name,'ຮັບສິນຄ້າເຂົ້າສາງ' as doc_type FROM public.odg_wms_trans a
                        left join ic_warehouse b on b.code=a.wh_code
                        left join erp_user c on c.code=a.user_created
                        where trans_flag::text= any(%s) and wh_code=%s and doc_date=%s""",(body['trans_flag'].split(','),body['wh_code'],body['doc_date']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/listbillReciptDetail/<id>')
def listbillReciptDetail(id):
    with getcursor() as cur:
        cur.execute("""SELECT doc_ref,item_code,item_name,qty,unit_code,b.name_1 as wh_name,c.name_1 as sh_name, d.name_1 as sh_name_1 FROM odg_wms_trans_detail a 
                        left join ic_warehouse b on b.code=a.wh_code 
                        left join odg_wms_location c on c.code=a.shelf_code
                        left join odg_wms_location1 d on d.code=a.shelf_code1
                        where doc_no=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/deletrcbill/<id>')
def deletrcbill(id):
    with getcursor() as cur:
        cur.execute("delete from odg_wms_trans_detail where doc_no=%s",(id,))
        cur.execute("delete from odg_wms_trans where doc_no=%s",(id,))
        cur.execute("update ic_trans set remark_4=null where doc_no=%s and trans_flag  in(6,70,48) ",(id,))
    return  jsonify({'status':'complete'})

@app.route('/updatebill/<id>')
def updatebill(id):
    with getcursor() as cur:
        print(id)
        cur.execute("update ic_trans set remark_4='1' where doc_no=%s and trans_flag  in(6,70,48) ",(id,))
    return  jsonify({'status':'complete'})
# def doc_norc():F
#     with getcursor() as cur:   
#         dateTimeObj = datetime.now()
#         get_docmonth = dateTimeObj.strftime("%Y%m")
#         cur.execute("  SELECT  max(doc_no) as doc_no FROM odg_wms_trans where to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM') ")
#         data = cur.fetchone() 
#         if data['doc_no']==None:
#             doc_no=get_docmonth+'00001'
#         else:
#             doc_no=int(data['doc_no'])+1
#         return doc_no 
    
@app.route('/listbillforlistpat/<id>')
def listbillforlistpat(id):
    print(id)
    with getcursor() as cur:
        cur.execute("""select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,
                    (select count(doc_no) from  ic_trans_detail where doc_no=a.doc_no and trans_flag=a.trans_flag) as countitem,trans_flag,wh_from,remark_5 from ic_trans a where trans_flag in(72,44) 
                    and doc_date > '2024-10-01' and (remark_4 isnull or remark_4='')   
                    and doc_no in (select doc_no from ic_trans_detail where wh_code=%s)  order by doc_date DESC limit 20""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
    
@app.route('/listbillforlistpatbysch/<id>')
def listbillforlistpatbysch(id):
    upid=id.upper()
    like =  "%" +upid + "%"
    with getcursor() as cur:
        cur.execute("""select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,(select count(doc_no) from 
                     ic_trans_detail where doc_no=a.doc_no) as countitem from ic_trans a where trans_flag in(6,70,48) 
                    and  doc_no like %s limit 20""",(like,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/listbillDispatch', methods=['POST'])
def listbillDispatch():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("""SELECT doc_no,doc_time,to_char(doc_date,'dd-MM-yyyy') as doc_date,b.name_1 as wh_name,c.name_1 as user_name,'ເບີກຈ່າຍສິນຄ້າອອກສາງ' as doc_type FROM public.odg_wms_trans a
                        left join ic_warehouse b on b.code=a.wh_code
                        left join erp_user c on c.code=a.user_created
                        where trans_flag::text= any(%s) and wh_code=%s and doc_date=%s""",(body['trans_flag'].split(','),body['wh_code'],body['doc_date']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/listbillDispatchDetail/<id>')
def listbillDispatchDetail(id):
    with getcursor() as cur:
        cur.execute("""SELECT item_code,item_name,qty,unit_code,b.name_1 as wh_name,c.name_1 as sh_name, d.name_1 as sh_name_1 FROM odg_wms_trans_detail a 
                        left join ic_warehouse b on b.code=a.wh_code 
                        left join odg_wms_location c on c.code=a.shelf_code
                        left join odg_wms_location1 d on d.code=a.shelf_code1
                        where doc_no=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/deleteDistpatchbill/<id>')
def deleteDistpatchbill(id):
    with getcursor() as cur:
        cur.execute("delete from odg_wms_trans_detail where doc_no=%s",(id,))
        cur.execute("delete from odg_wms_trans where doc_no=%s",(id,))
        cur.execute("update ic_trans set remark_4=null where doc_no=%s and trans_flag in in(6,70,48) ",(id,))
    return  jsonify({'status':'complete'})







@app.route('/listbillforRc/<id>')
def listbillforRc(id):
    with getcursor() as cur:
        cur.execute("""
                    select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,
(select count(doc_no) from  ic_trans_detail where doc_no=a.doc_no and trans_flag=a.trans_flag) as countitem,trans_flag,wh_from,remark_5 from ic_trans a where trans_flag in(6,70,48) 
and doc_date > '2024-10-01' and (remark_4 isnull or remark_4='')
and doc_no in (select doc_no from ic_trans_detail where wh_code='1102' )
order by doc_date DESC limit 20""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
    
@app.route('/listbillforRcbycsh/<id>')
def listbillforRcbycsh(id):
    upid=id.upper()
    like =  "%" +upid + "%"
    with getcursor() as cur:
        cur.execute("""select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,(select count(doc_no) from 
                     ic_trans_detail where doc_no=a.doc_no) as countitem from ic_trans a where trans_flag in(6,70,48)  and doc_no like %s order by doc_date DESC limit 20""",(like,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
    
@app.route('/listProductinstock/<id>')
def listProductinstock(id):
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,sum(case when calc_flag=-1 then -1*qty else qty end) as qty,unit_code,
                    a.wh_code,b.name_1 as warehouse,shelf_code,c.name_1 as rack,shelf_code1 ,d.name_1 as loc
                    from public.odg_wms_trans_detail a
                    left join ic_warehouse b on b.code=a.wh_code
                    left join public.odg_wms_location c on c.code=a.shelf_code and c.wh_code=a.wh_code
                    left join public.odg_wms_location1 d on  d.code=a.shelf_code1 and d.location_id=a.shelf_code and d.wh_code=a.wh_code
                    where a.wh_code=%s
                    group by item_code,item_name,a.wh_code,shelf_code,shelf_code1,unit_code,b.name_1,c.name_1,d.name_1""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/listProductinstockbysch/<id>/<id1>')
def listProductinstockbysch(id,id1):
    like =  "%" +id1 + "%"
    print(like)
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,sum(case when calc_flag=-1 then -1*qty else qty end) as qty,unit_code,
                    a.wh_code,b.name_1 as warehouse,shelf_code,c.name_1 as rack,shelf_code1 ,d.name_1 as loc
                    from public.odg_wms_trans_detail a
                    left join ic_warehouse b on b.code=a.wh_code
                    left join public.odg_wms_location c on c.code=a.shelf_code and c.wh_code=a.wh_code
                    left join public.odg_wms_location1 d on  d.code=a.shelf_code1 and d.location_id=a.shelf_code and d.wh_code=a.wh_code
                    where a.wh_code=%s and (item_code like %s or item_name like%s)
                    group by item_code,item_name,a.wh_code,shelf_code,shelf_code1,unit_code,b.name_1,c.name_1,d.name_1""",(id,like,like))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/listProductinrack/<id>')
def listProductinrack(id):
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,sum(case when calc_flag=-1 then -1*qty else qty end) as qty,unit_code,
                    a.wh_code,b.name_1 as warehouse,shelf_code,c.name_1 as rack,shelf_code1 ,d.name_1 as loc
                    from public.odg_wms_trans_detail a
                    left join ic_warehouse b on b.code=a.wh_code
                    left join public.odg_wms_location c on c.code=a.shelf_code and c.wh_code=a.wh_code
                    left join public.odg_wms_location1 d on  d.code=a.shelf_code1 and d.location_id=a.shelf_code and d.wh_code=a.wh_code
                    where a.shelf_code=%s
                    group by item_code,item_name,a.wh_code,shelf_code,shelf_code1,unit_code,b.name_1,c.name_1,d.name_1""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/listProductinrackbysch/<id>/<id1>')
def listProductinrackbysch(id,id1):
    like =  "%" +id1 + "%"
    print(like)
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,sum(case when calc_flag=-1 then -1*qty else qty end) as qty,unit_code,
                    a.wh_code,b.name_1 as warehouse,shelf_code,c.name_1 as rack,shelf_code1 ,d.name_1 as loc
                    from public.odg_wms_trans_detail a
                    left join ic_warehouse b on b.code=a.wh_code
                    left join public.odg_wms_location c on c.code=a.shelf_code and c.wh_code=a.wh_code
                    left join public.odg_wms_location1 d on  d.code=a.shelf_code1 and d.location_id=a.shelf_code and d.wh_code=a.wh_code
                    where a.shelf_code=%s and (item_code like %s or item_name like%s)
                    group by item_code,item_name,a.wh_code,shelf_code,shelf_code1,unit_code,b.name_1,c.name_1,d.name_1""",(id,like,like))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/listProductinLoca/<id>')
def listProductinLoca(id):
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,sum(case when calc_flag=-1 then -1*qty else qty end) as qty,unit_code,
                    a.wh_code,b.name_1 as warehouse,shelf_code,c.name_1 as rack,shelf_code1 ,d.name_1 as loc
                    from public.odg_wms_trans_detail a
                    left join ic_warehouse b on b.code=a.wh_code
                    left join public.odg_wms_location c on c.code=a.shelf_code and c.wh_code=a.wh_code
                    left join public.odg_wms_location1 d on  d.code=a.shelf_code1 and d.location_id=a.shelf_code and d.wh_code=a.wh_code
                    where a.shelf_code1=%s
                    group by item_code,item_name,a.wh_code,shelf_code,shelf_code1,unit_code,b.name_1,c.name_1,d.name_1""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/listProductinLocabysch/<id>/<id1>')
def listProductinLocabysch(id,id1):
    like =  "%" +id1 + "%"
    print(like)
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,sum(case when calc_flag=-1 then -1*qty else qty end) as qty,unit_code,
                    a.wh_code,b.name_1 as warehouse,shelf_code,c.name_1 as rack,shelf_code1 ,d.name_1 as loc
                    from public.odg_wms_trans_detail a
                    left join ic_warehouse b on b.code=a.wh_code
                    left join public.odg_wms_location c on c.code=a.shelf_code and c.wh_code=a.wh_code
                    left join public.odg_wms_location1 d on  d.code=a.shelf_code1 and d.location_id=a.shelf_code and d.wh_code=a.wh_code
                    where a.shelf_code1=%s and (item_code like %s or item_name like%s)
                    group by item_code,item_name,a.wh_code,shelf_code,shelf_code1,unit_code,b.name_1,c.name_1,d.name_1""",(id,like,like))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/Productscan/<id>')
def Productscan(id):
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,sum(case when calc_flag=-1 then -1*qty else qty end) as qty,unit_code,
                    a.wh_code,b.name_1 as warehouse,shelf_code,c.name_1 as rack,shelf_code1 ,d.name_1 as loc
                    from public.odg_wms_trans_detail a
                    left join ic_warehouse b on b.code=a.wh_code
                    left join public.odg_wms_location c on c.code=a.shelf_code and c.wh_code=a.wh_code
                    left join public.odg_wms_location1 d on  d.code=a.shelf_code1 and d.location_id=a.shelf_code and d.wh_code=a.wh_code
                    where a.item_code=%s
                    group by item_code,item_name,a.wh_code,shelf_code,shelf_code1,unit_code,b.name_1,c.name_1,d.name_1""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/liststockbalancebyloc', methods=['POST'])
def liststockbalancebyloc():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        print(body['wh_code'])
        cur.execute("""select   ic_code,ic_name,balance_qty,ic_unit_code,ic_wh_code,ic_shelf_code,ic_shelf_code1,b.name_1 as wh_name,c.name_1 as sh_name, d.name_1 as sh_name_1 from  odg_wms_location_balance(%s,%s,%s) a
                    left join ic_warehouse b on b.code=a.ic_wh_code 
                    left join odg_wms_location c on c.code=a.ic_shelf_code
                    left join odg_wms_location1 d on d.code=a.ic_shelf_code1
                    """,(body['wh_code'],body['sh_code'],body['sh_code1']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/savechanglocationtodb', methods=['POST'])
def savechanglocationtodb():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("  SELECT  max(doc_no) as doc_no FROM odg_wms_trans where to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM') and trans_flag=3")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no=get_docmonth+'00001'
        else:
            doc_no=int(data['doc_no'])+1
        cur.execute("""INSERT INTO odg_wms_trans(doc_date, doc_time, doc_no, wh_code, user_created , trans_flag)
                        VALUES (%s,%s,%s,%s,%s,%s);""",(body['doc_date'],body['doc_time'],doc_no,body['wh_code'],body['usercode'],'3'))
        for item in body['list']:
            # PAY
            cur.execute("""INSERT INTO odg_wms_trans_detail(
                            trans_flag, doc_date, doc_no, item_code, item_name, qty, unit_code,wh_code, shelf_code, shelf_code1, user_created, calc_flag,doc_time)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);""",
                            ('3',body['doc_date'],doc_no,item['item_code'],item['item_name'],item['from_qty'],item['unit_code'],item['from_wh_code'],item['from_sh_shelf'],
                             item['from_sh_shelf1'],body['usercode'],'-1',item['time_pay']))
            #RECIPT
            cur.execute("""INSERT INTO odg_wms_trans_detail(
                            trans_flag, doc_date, doc_no, item_code, item_name, qty, unit_code,wh_code, shelf_code, shelf_code1, user_created, calc_flag,doc_time)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);""",
                            ('3',body['doc_date'],doc_no,item['item_code'],item['item_code'],item['to_qty'],item['unit_code'],item['to_wh_code'],item['to_sh_shelf'],
                             item['to_sh_shelf1'],body['usercode'],'1',item['time_pay']))
 
    return 'complete',200

@app.route('/listbillchangelocation/<id>')
def listbillchangelocation(id):
    with getcursor() as cur:
        cur.execute("""SELECT doc_no,doc_time,to_char(doc_date,'dd-MM-yyyy') as doc_date,b.name_1 as wh_name,c.name_1 as user_name,'ເອກະສານເຄື່ອນຍ້າຍ' as doc_type FROM public.odg_wms_trans a
                        left join ic_warehouse b on b.code=a.wh_code
                        left join erp_user c on c.code=a.user_created
                        where trans_flag=3 and wh_code=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/listbillchangelocationdetail/<id>')
def listbillchangelocationdetail(id):
    with getcursor() as cur:
        cur.execute("""select a.doc_no,a.doc_date,a.item_code,a.item_name,a.qty,a.unit_code,a.wh_code,c.name_1 as wh_name,a.shelf_code,
                        e.name_1 as shelf_name,a.shelf_code1,
                        g.name_1 as shelf_name1,b.wh_code as to_wh_code,d.name_1 as to_wh_name ,b.shelf_code as to_shelf_code,f.name_1 as to_shelf_name,
                        b.shelf_code1 as to_shelf_code1,h.name_1 as to_shelf_name1 from odg_wms_trans_detail a
                        left join (SELECT  trans_flag, doc_date, doc_no, item_code, item_name, qty, unit_code, shelf_code, shelf_code1, wh_code, user_created, status, calc_flag, doc_time
                        FROM odg_wms_trans_detail where trans_flag=3 and calc_flag=1 ) b on b.doc_no=a.doc_no and b.trans_flag=a.trans_flag and b.item_code=a.item_code
                        left join ic_warehouse c on c.code=a.wh_code
                        left join ic_warehouse d on d.code=b.wh_code
                        left join odg_wms_location e on e.code=a.shelf_code and e.wh_code=a.wh_code
                        left join odg_wms_location f on f.code=b.shelf_code and f.wh_code=b.wh_code
                        left join public.odg_wms_location1  g on g.code=a.shelf_code1 and g.location_id=a.shelf_code and g.wh_code=a.wh_code
                        left join public.odg_wms_location1  h on h.code=b.shelf_code1 and h.location_id=b.shelf_code and h.wh_code=b.wh_code
                        where a.trans_flag=3 and  a.calc_flag=-1 and a.doc_no=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})




@app.route('/deletechangeStkLocation/<id>')
def deletechangeStkLocation(id):
    with getcursor() as cur:
        cur.execute("delete from odg_wms_trans_detail where doc_no=%s",(id,))
        cur.execute("delete from odg_wms_trans where doc_no=%s",(id,))
    return  jsonify({'status':'complete'})


@app.route('/listbillstockadjust/<id>')
def listbillstockadjust(id):
    with getcursor() as cur:
        cur.execute("""SELECT doc_no,doc_time,to_char(doc_date,'dd-MM-yyyy') as doc_date,b.name_1 as wh_name,c.name_1 as user_name,'ເອກະສານເຄື່ອນຍ້າຍ' as doc_type FROM public.odg_wms_trans a
                        left join ic_warehouse b on b.code=a.wh_code
                        left join erp_user c on c.code=a.user_created
                        where trans_flag=4 and wh_code=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})




@app.route('/saveaddjuststocktodb', methods=['POST'])
def saveaddjuststocktodb():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("SELECT  max(SUBSTRING(doc_no,4)) as doc_no FROM odg_wms_trans where doc_no like 'AJD%'")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no='AJD'+str(get_docmonth+'00001')
        else:
            doc_no='AJD'+str(int(data['doc_no'])+1)
        cur.execute("""INSERT INTO odg_wms_trans(doc_date, doc_time, doc_no, wh_code, user_created , trans_flag)
                        VALUES (%s,%s,%s,%s,%s,%s);""",(body['doc_date'],body['doc_time'],doc_no,body['wh_code'],body['usercode'],'4'))
        for item in body['list']:
            # PAY
            cur.execute("""INSERT INTO odg_wms_trans_detail(
                            trans_flag, doc_date, doc_no, item_code, item_name, qty, unit_code,wh_code, shelf_code, shelf_code1, user_created, calc_flag,doc_time)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);""",
                            ('4',body['doc_date'],doc_no,item['item_code'],item['item_name'],item['qty'],item['unit_code'],item['wh_code'],item['sh_code'],
                             item['sh_code1'],body['usercode'],'1',item['doc_time']))


    return 'complete',200



@app.route('/listaddjuststock', methods=['POST'])
def listaddjuststock():
    body = request.get_json()

    with getcursor() as cur:
        cur.execute("""SELECT doc_no,doc_time,to_char(doc_date,'dd-MM-yyyy') as doc_date,b.name_1 as wh_name,c.name_1 as user_name,'ປັບປຸງເພີ່ມ' as doc_type FROM public.odg_wms_trans a
                        left join ic_warehouse b on b.code=a.wh_code
                        left join erp_user c on c.code=a.user_created
                        where trans_flag=%s and wh_code=%s and doc_date=%s""",(body['trans_flag'],body['wh_code'],body['doc_date']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/listaddjuststockdetail/<id>')
def listaddjuststockdetail(id):
    with getcursor() as cur:
        cur.execute("""SELECT item_code,item_name,qty,unit_code,b.name_1 as wh_name,c.name_1 as sh_name, d.name_1 as sh_name_1 FROM odg_wms_trans_detail a 
                        left join ic_warehouse b on b.code=a.wh_code 
                        left join odg_wms_location c on c.code=a.shelf_code
                        left join odg_wms_location1 d on d.code=a.shelf_code1
                        where doc_no=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/deleteaddjuststk/<id>')
def deleteaddjuststk(id):
    with getcursor() as cur:
        cur.execute("delete from odg_wms_trans_detail where doc_no=%s",(id,))
        cur.execute("delete from odg_wms_trans where doc_no=%s",(id,))
    return  jsonify({'status':'complete'})


@app.route('/alltransectionRc', methods=['POST'])
def alltransectionRc():
    body = request.get_json()

    with getcursor() as cur:
        cur.execute("""SELECT doc_no,doc_time,to_char(doc_date,'dd-MM-yyyy') as doc_date,b.name_1 as wh_name,c.name_1 as user_name,'ຮັບສິນຄ້າ' as doc_type FROM public.odg_wms_trans a
                        left join ic_warehouse b on b.code=a.wh_code
                        left join erp_user c on c.code=a.user_created
                        where trans_flag::text=any(%s) and wh_code=%s and doc_date=%s""",(body['trans_flag'].split(',')   ,body['wh_code'],body['doc_date']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/stockblancebyitem/<id>/<id1>')
def stockblancebyitem(id,id1):
    with getcursor() as cur:
        cur.execute("""
                    select ic_code,ic_name,balance_qty,ic_unit_code,ic_wh_code,ic_sh_code,ic_sh_cod1,b.name_1 as wh_name,c.name_1 as sh_name, d.name_1 as sh_name_1 from odg_wms_stockbalance_now(%s) a
                    left join ic_warehouse b on b.code=a.ic_wh_code 
                    left join odg_wms_location c on c.code=a.ic_sh_code
                    left join odg_wms_location1 d on d.code=a.ic_sh_cod1
                    where ic_wh_code=%s
                    """,(id,id1))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/stockdayreport', methods=['POST'])
def stockdaymovein():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,qty,unit_code,b.name_1 as wh_name,c.name_1 as sh_name, d.name_1 as sh_name_1,doc_time from  public.odg_wms_trans_detail a
                        left join ic_warehouse b on b.code=a.wh_code 
                        left join public.odg_wms_location c on c.code=a.shelf_code
                        left join public.odg_wms_location1 d on d.code=a.shelf_code1
                        where calc_flag=%s and doc_date=%s and a.wh_code=%s order by doc_time DESC
                    """,(body['calc_flag'],body['doc_date'],body['wh_code']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/wms_db', methods=['POST'])
def wms_db():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""
                    SELECT 
                    trim(to_char((select SUM(balance_qty)  from odg_wms_location_balance(%s, '', '') ),'999G999G999G999D99')) as stk_all,
                         trim(to_char((SELECT SUM(qty) 
                        FROM odg_wms_trans_detail 
                        WHERE calc_flag = 1 AND doc_date = %s AND wh_code = %s),'999G999G999G999D99')) AS stk_in,
                        trim(to_char( (SELECT SUM(qty) 
                        FROM odg_wms_trans_detail 
                        WHERE calc_flag = -1 AND doc_date = %s AND wh_code = %s),'999G999G999G999D99')) AS stk_out;
                    """,(body['wh_code'],body['doc_date'],body['wh_code'],body['doc_date'],body['wh_code']))
        listitem = cur.fetchone()
    return jsonify(listitem)

