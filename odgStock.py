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
        sql = "SELECT code,name_1,department,title,logistic_code,ic_wht FROM erp_user where code=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
 
    return jsonify(data) 


@app.route('/listwarehouse')
def listwarehouse():
    with getcursor() as cur:
        cur.execute("select code,name_1 from ic_warehouse")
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
    
@app.route('/checkdocumentcode/<id>')
def checkdocumentcode(id):
    print(id)
    with getcursor() as cur:
        cur.execute(" select doc_no,doc_date,item_code,item_name,qty,unit_code from ic_trans_detail where doc_no=%s",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


   

@app.route('/checklocation/<id>')
def checklocation(id):
    with getcursor() as cur:
        cur.execute("SELECT code,name_1,wh_code,location_id FROM odg_wms_location1 where code=%s",(id,))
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
    body = request.get_json()
    doc_no=doc_nodp()
    dateTimeObj = datetime.now()
    doc_date = dateTimeObj.strftime("%Y-%m-%d")
    doc_time = dateTimeObj.strftime("%H:%M")
    with getcursor() as cur:
        sql = """INSERT INTO odg_wms_trans(doc_date, doc_time, doc_no, doc_ref, wh_code, user_created, status,trans_flag)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s);"""
        cur.execute(sql,(doc_date,doc_time,doc_no,body['doc_no'],body['wh_code'],body['user_created'],0,2))
        for item in body['BILL']:
            sql = """
           INSERT INTO odg_wms_trans_detail(doc_date, doc_no, doc_ref, item_code, item_name, qty, unit_code,
           shelf_code, shelf_code1, wh_code, user_created, status, calc_flag,trans_flag,doc_time)VALUES
             (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);"""
            cur.execute(sql,(doc_date,doc_no,body['doc_no'],item['item_code'],item['item_name'],item['qty'],item['unit_code'],
                             item['sh_shelf'],item['sh_shelf1'],item['wh_code'],body['user_created'],0,-1,item['trans_flag'],item['time_pay'] ))
    return 'complete',200




def doc_nodp():
    with getcursor() as cur:   
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("  SELECT  max(doc_no) as doc_no FROM odg_wms_trans where to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM')")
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
    doc_no=doc_norc()
    dateTimeObj = datetime.now()
    doc_date = dateTimeObj.strftime("%Y-%m-%d")
    doc_time = dateTimeObj.strftime("%H:%M")

    with getcursor() as cur:
        sql = """INSERT INTO odg_wms_trans(doc_date, doc_time, doc_no, doc_ref, wh_code, user_created, status,trans_flag)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s);"""
        cur.execute(sql,(doc_date,doc_time,doc_no,body['doc_no'],body['wh_code'],body['user_created'],0,1))
        for item in body['BILL']:
            cur.execute("select count(item_code) as count_code from public.odg_wms_stock_count_detail where item_code=%s and shalf_code1=%s",
                        (item['item_code'],item['sh_shelf1']))
            chtime = cur.fetchone() 
            # if chtime['count_code'] ==0:
            #     sql = """
            # INSERT INTO odg_wms_trans_detail(doc_date, doc_no, doc_ref, item_code, item_name, qty, unit_code,
            # shelf_code, shelf_code1, wh_code, user_created, status, calc_flag,trans_flag,doc_time,time_code)VALUES
            #     (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,,%s);"""
            #     cur.execute(sql,(doc_date,doc_no,body['doc_no'],item['item_code'],item['item_name'],item['qty'],item['unit_code'],
            #                     item['sh_shelf'],item['sh_shelf1'],item['wh_code'],body['user_created'],0,1,item['trans_flag'],item['time_pay'],'1'))
            # else:
            sql = """
                    INSERT INTO odg_wms_trans_detail(doc_date, doc_no, doc_ref, item_code, item_name, qty, unit_code,
                    shelf_code, shelf_code1, wh_code, user_created, status, calc_flag,trans_flag,doc_time,time_code)VALUES
                (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,,%s);"""
            cur.execute(sql,(doc_date,doc_no,body['doc_no'],item['item_code'],item['item_name'],item['qty'],item['unit_code'],
                                item['sh_shelf'],item['sh_shelf1'],item['wh_code'],body['user_created'],0,1,item['trans_flag'],item['time_pay'],str(chtime['count_code']+1)))
             
    return 'complete',200

def doc_norc():
    with getcursor() as cur:   
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("  SELECT  max(doc_no) as doc_no FROM odg_wms_trans where to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM')")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no=get_docmonth+'00001'
        else:
            doc_no=int(data['doc_no'])+1
        return doc_no 
    
@app.route('/listbillforlistpat')
def listbillforlistpat():
    print(id)
    with getcursor() as cur:
        cur.execute(" select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,(select count(doc_no) from  ic_trans_detail where doc_no=a.doc_no) as countitem from ic_trans a where trans_flag='44' limit 20")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
    
@app.route('/listbillforlistpatbysch/<id>')
def listbillforlistpatbysch(id):
    upid=id.upper()
    like =  "%" +upid + "%"
    with getcursor() as cur:
        cur.execute("""select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,(select count(doc_no) from 
                     ic_trans_detail where doc_no=a.doc_no) as countitem from ic_trans a where trans_flag='44' 
                    and  doc_no like %s limit 20""",(like,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/listbillforRc')
def listbillforRc():
    print(id)
    with getcursor() as cur:
        cur.execute(" select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,(select count(doc_no) from  ic_trans_detail where doc_no=a.doc_no) as countitem from ic_trans a where trans_flag='44' limit 20")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
    
@app.route('/listbillforRcbycsh/<id>')
def listbillforRcbycsh(id):
    upid=id.upper()
    like =  "%" +upid + "%"
    with getcursor() as cur:
        cur.execute("""select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,(select count(doc_no) from 
                     ic_trans_detail where doc_no=a.doc_no) as countitem from ic_trans a where trans_flag='44' 
                    and  doc_no like %s limit 20""",(like,))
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