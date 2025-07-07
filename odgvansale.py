import math
import os
from flask import Flask,render_template,jsonify, send_from_directory
from app import app
from dbconn import *
from datetime import datetime

import firebase_admin
from firebase_admin import credentials, messaging

from dbconods import *
# Set the UPLOAD_FOLDER configuration variable
UPLOAD_FOLDER = 'uploads/'  # Or any path you want
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/vansaleLogin', methods=['POST'])
def vansaleLogin():
    body = request.get_json()
    # fcm_token = "cJYleqAWSsO_EtSIomZMPg:APA91bHqbt4XqHFDVHPwu5_F2Yd3o78y6r8SVjc0IVMCx-tub7S79u5BUESLrY1hnPCNONqiQj1Ymj58ZvIUUzu6su6vyFK2cxCAfZ_sUZSzAgbNHxyyphw"
    # send_push_notification_to_device(fcm_token, "Hello", "This is a test message to one device.")
    print(body)
    with getcursor() as cur:

        sql = """select  usercode, password, name_1, roles, side, department, bank_code, ic_wht, ic_shelf,
                    COALESCE((select doc_no from public.vansale_route_plan where sale_code=a.usercode and start_plan notnull and finish_plan isnull),'') as route_plan
                    from cashvan_user a where   usercode=%s and password=%s"""
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
        if data:
            cur.execute("update cashvan_user set tokend=%s where  usercode=%s",(body['fcmToken'],body['username']))
        print(data)
    return jsonify(data)


@app.route('/updatetokendapp', methods=['POST'])
def updatetokendapp():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update erp_user set address=%s where code=%s""",
                        (body['tokend'],body['usercode']))
    return jsonify({
        "status":"complete"
    }),200

@app.route('/listrequestVansale/<id>')
def listrequestVansale(id):
    with getcursor() as cur:
        cur.execute("""select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,remark,doc_time,doc_format_code,
                    wh_from,location_from,wh_to,location_to,creator_code,
                    case when approve_status=0 then'ລໍຖ້າອະນຸມັດ' else case when doc_success=0 then 'ລໍຖ້າເບີກຈ່າຍ' else 'ເບີກຈ່າຍສຳເລັດ' end end as doc_status
                    from ic_trans where trans_flag='124' and wh_to=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})
@app.route('/listrequestVansaledetail/<id>')
def listrequestVansaledetail(id):
    with getcursor() as cur:
        cur.execute("""select item_code,item_name,qty,unit_code,roworder,doc_no,doc_date from ic_trans_detail where doc_no=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/delete_reqest_tf/<id>')
def delete_reqest_tf(id):
    with getcursor() as cur:
        cur.execute("delete from  ic_trans where doc_no=%s",(id,))
        cur.execute("delete from  ic_trans_detail where doc_no=%s",(id,))
    return  jsonify({'status':'complete'})




@app.route('/stockblbywhsh', methods=['POST'])
def stockblbywhsh():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("select ic_code,ic_name,balance_qty,ic_unit_code from public.sml_ic_function_stock_balance_warehouse_location('2099-12-31',%s,%s ,%s ) ",
                    (body['item_code'],body['wh_code'],body['sh_code']))
        listitem = cur.fethone()
        print(listitem)
    return jsonify(listitem)





@app.route('/savereqestbyvansale', methods=['POST'])
def savereqestbyvansale():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("SELECT  max(SUBSTRING(doc_no,4)) as doc_no FROM ic_trans where trans_flag='124' and doc_format_code='VRP'")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no='VRP'+str(get_docmonth+'00001')
        else:
            doc_no='VRP'+str(int(data['doc_no'])+1)
        print(body['detail'])
        for item in body['detail']:
            cur.execute("""insert into ic_trans_detail(trans_type,trans_flag,doc_date,doc_no,item_code,barcode,item_name,unit_code,
                            qty,branch_code,wh_code,shelf_code,wh_code_2,shelf_code_2,stand_value,divide_value,ref_row,doc_time,
                            doc_date_calc,doc_time_calc,sale_code)values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (3,124,body['doc_date'],doc_no,item['item_code'],item['barcode'],item['item_name'],item['unit_code'],
                             item['qty'],'00',body['from_wh'],body['from_sh'],body['to_wh'],body['to_sh'],1,1,-1,body['doc_time'],body['doc_date']
                             ,body['doc_time'],body['user_created']))
        cur.execute("""insert into ic_trans(trans_type,trans_flag,branch_code,status,doc_format_code,doc_no,doc_date,remark,doc_time,wh_from,location_from,
                        wh_to,location_to,creator_code,sale_code)values(3,124,'00',0,'VRP',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        (doc_no,body['doc_date'],body['remark'],body['doc_time'],body['from_wh'],body['from_sh'],body['to_wh'],body['to_sh']
                         ,body['user_created'],body['user_created']))
    return jsonify({
        "status":"complete"
    }),200
@app.route('/check_route_plan_start/<id>')
def check_route_plan_start(id):
    with getcursor() as cur:
        cur.execute("SELECT * FROM public.vansale_route_plan where sale_code=%s and start_plan notnull and finish_plan isnull",(id,))
        data= cur.fetchone()
        if data:
            return jsonify({
                "status":"1"
            }),200
        else:
            return jsonify({
                "status":"0"
            }),200
        


@app.route('/listvanrouteplan', methods=['GET'])  # 🛠 เปลี่ยนเป็น GET
def listvanrouteplan():
    with getcursor() as cur:
        sale_code = request.args.get('salecode')  # ดึงจาก query string ?salecode=22020
        cur.execute("""
      SELECT 
        doc_no,
        TO_CHAR(doc_date, 'DD-MM-YYYY') AS doc_date,
        sale_code,
        d.name_1 AS sale_name,
        COALESCE(TO_CHAR(start_plan, 'DD-MM-YYYY HH24:MI'), '') AS start_plan,
        COALESCE(TO_CHAR(finish_plan, 'DD-MM-YYYY HH24:MI'), '') AS finish_plan,
        creator_code,
        a.area_code,
        b.name_1 AS area_name,
        logistic_area,
        c.name_1 AS logistic_name,
        COALESCE(e.name_1, '') AS car_name,
        COALESCE(f.name_1, '') AS driver_name,
        (
          SELECT COUNT(doc_no)
          FROM vansale_route_plan_detail
          WHERE doc_no = a.doc_no
        ) AS cust_count,
        CASE 
          WHEN approve_status = 0 THEN 'ແຜນຍັງບໍ່ໃດ້ອະນຸມັດ'
          WHEN start_plan IS NULL AND finish_plan IS NULL THEN 'ລໍຖ້າດຳເນີນຕາມແຜນ'
          WHEN start_plan IS NOT NULL AND finish_plan IS NULL THEN 'ດຳເນີນຕາມແຜນ'
          ELSE 'ແຜນສຳເລັດ'
        END AS plan_status,
		(select json_agg(row) from ( 
			SELECT  cust_code,name_1 as cust_name,checkin FROM vansale_route_plan_detail x left join ar_customer y on y.code=x.cust_code where doc_no=a.doc_no order by a.roworder ASC) 
			row) as cust_list
      FROM vansale_route_plan a
      LEFT JOIN ar_sale_area b ON b.code = a.area_code
      LEFT JOIN ar_logistic_area c ON c.code = a.logistic_area
      LEFT JOIN erp_user d ON d.code = a.sale_code
      LEFT JOIN odg_vansale_car e ON e.code = a.car
      LEFT JOIN erp_user f ON f.code = a.driver
      WHERE sale_code = %s and finish_plan isnull
      ORDER BY a.doc_no DESC""",(sale_code,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/listvanrouteplanDetail/<id>')
def listvanrouteplanDetail(id):
    with getcursor() as cur:
        cur.execute("""SELECT doc_no, doc_date, cust_code,b.name_1 as cust_name, a.sale_code, checkin, latlng,latitude,longitude,
                        d.name_1 as area_name,e.name_1 as logistic_name,address,
                        trim(coalesce( h.name_1,' ')||'-'||coalesce(g.name_1,' ')||'-'||coalesce(f.name_1,' ')) as address_2 ,
                        (select total_amount from ic_trans where cust_code=a.cust_code and trans_flag=44. and last_status=0 order by roworder limit 1) as total_amount
                        FROM vansale_route_plan_detail a
                        left join ar_customer b on b.code=a.cust_code
                        left join ar_customer_detail c on c.ar_code=a.cust_code
                        left join ar_sale_area d on d.code=a.area_code
                        left join ar_logistic_area e on e.code=a.logistic_area
                        left join erp_province f on f.code=b.province
                        left join erp_amper g on g.code=b.amper and g.province=b.province
                        left join erp_tambon h on h.code=b.amper and h.province=b.province and h.code=b.tambon
                        where doc_no=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/start_plan', methods=['POST'])
def start_plan():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("UPDATE vansale_route_plan SET start_plan=%s,car=%s,driver=%s,kip_for_charge=%s, baht_for_charge=%s WHERE doc_no=%s",
                    (body['plan_start'],body['car'],body['driver'],body['kip_amount'],body['baht_amounnt'],body['doc_no']))
    return  jsonify({'status':'complete'})

@app.route('/finish_plan', methods=['POST'])
def finish_plan():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("UPDATE vansale_route_plan SET finish_plan=%s,return_charge_kip=%s, return_charge_baht=%s, sale_amount_kip=%s, sale_amount_baht=%s   WHERE  sale_code=%s and doc_no=%s",
                        (body['fishis_plan'],body['return_chage_kip'],body['return_chage_baht'],body['sale_kip'],body['sale_baht'],body['sale_code'],body['route_id']))
        return  jsonify({'status':'complete'})
@app.route('/saverouteplanvansale', methods=['POST'])
def saverouteplanvansale():
    body = request.get_json()
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        timestampStr = dateTimeObj.strftime("%Y")
        # doc_no
        cur.execute("""select  COALESCE(max(substring(doc_no,4)),'0')::bigint as doc_no from vansale_route_plan where to_char(doc_date,'YYYY')=to_char(current_date,'YYYY')""")
        bil_no = cur.fetchone()
        print(bil_no)
        if bil_no['doc_no']==0:
            doc_no = 'RPD'+timestampStr+'00001'
        else:
            doc = bil_no['doc_no']
            doc_no ="RPD"+str(1 +doc)

        cur.execute("insert into vansale_route_plan (doc_no, doc_date, sale_code,creator_code, area_code, logistic_area)values(%s,%s,%s,%s,%s,%s)"
                    ,(doc_no,body['doc_date'],body['sale_code'],body['sale_code'],body['area_code'],body['logistic_area']))
        for item in  body['bill']:
            cur.execute("insert into vansale_route_plan_detail (doc_no, doc_date, cust_code, sale_code, area_code, logistic_area)values(%s,%s,%s,%s,%s,%s)"
                        ,(doc_no,body['doc_date'],item['cust_code'],body['sale_code'],body['area_code'],body['logistic_area']))
    return  jsonify({'status':'complete'})

@app.route('/addcusttoroutplan', methods=['POST'])
def addcusttoroutplan():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
       cur.execute("insert into vansale_route_plan_detail (doc_no, doc_date, cust_code, sale_code, area_code, logistic_area,latlng)values(%s,%s,%s,%s,%s,%s,%s)"
                   ,(body['doc_no'],datetime.strptime(body['doc_date'], "%d-%m-%Y").strftime("%Y-%m-%d") ,body['cust_code'],body['sale_code'],body['area_code'],body['logistic_area'],body['latlng']))
    return  jsonify({'status':'complete'})



@app.route('/delete_route_plan/<id>')
def delete_route_plan(id):
    with getcursor() as cur:
        cur.execute("delete from  vansale_route_plan where doc_no=%s",(id,))
        cur.execute("delete from  vansale_route_plan_detail where doc_no=%s",(id,))
    return  jsonify({'status':'complete'})



@app.route('/delete_cust_route_plan/<id>')
def delete_cust_route_plan(id):
    with getcursor() as cur:
        cur.execute("delete from  vansale_route_plan_detail where cust_code=%s",(id,))
    return  jsonify({'status':'complete'})

@app.route('/listcustomerinnroute', methods=['POST'])
def listcustomerinnroute():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT a.doc_no, a.doc_date, a.cust_code,b.name_1 as cust_name, a.sale_code, coalesce(checkin::text,'') as checkin, latlng,coalesce(c.latitude, 0) as latitude,c.longitude,
                        d.name_1 as area_name,e.name_1 as logistic_name,address,
                        trim(coalesce( h.name_1,' ')||'-'||coalesce(g.name_1,' ')||'-'||coalesce(f.name_1,' ')) as address_2 ,
                        trim(to_char((select total_amount from ic_trans where cust_code=a.cust_code and trans_flag=44 and last_status=0 order by roworder limit 1),'999G999G999G999D99')) as total_amount,
                        trim(to_char((select total_amount from cb_trans where ap_ar_code=a.cust_code and trans_flag in(44,239) order by roworder limit 1),'999G999G999G999D99')) as payment,
                        group_main,group_sub_1,pic1,(select count(doc_no) from ic_trans where trans_flag=44 and doc_ref=a.doc_no and cust_code=a.cust_code) as billcount
                        FROM vansale_route_plan_detail a
                        left join ar_customer b on b.code=a.cust_code
                        left join ar_customer_detail c on c.ar_code=a.cust_code
                        left join ar_sale_area d on d.code=a.area_code
                        left join ar_logistic_area e on e.code=a.logistic_area
                        left join erp_province f on f.code=b.province
                        left join erp_amper g on g.code=b.amper and g.province=b.province
                        left join erp_tambon h on h.code=b.amper and h.province=b.province and h.code=b.tambon
                        left join vansale_route_plan i on i.doc_no=a.doc_no
                        where a.sale_code=%s and a.doc_no=%s order by  a.doc_date DESC""",(body['sale_code'],body['route_id'],))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/vansalecheckin', methods=['POST'])
def vansalecheckin():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("UPDATE vansale_route_plan_detail SET  checkin=%s, latlng=%s, status=1,pic1=%s WHERE doc_no=%s and cust_code=%s and sale_code=%s",
                    (body['checkin'],body['latlng'],body['pic'],body['doc_no'],body['cust_code'],body['sale_code']))
    return  jsonify({'status':'complete'})


@app.route('/listorderincust', methods=['POST'])
def listorderincust():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("""
                    select to_char(a.doc_date,'dd-MM-YYYY') as doc_date,a.doc_no,a.doc_ref,total_amount,(select count(item_code ) from ic_trans_detail where doc_no=a.doc_no) as count_item,
                    case when trans_flag=34 then 'ລໍຖ້າກວດສອບ' 
                    when sign isnull then 'ເບີກຈ່າຍຂອງໃດ້' else 'ສຳເລັດ' end as status,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,qty,unit_code,remark FROM ic_trans_detail where doc_no=a.doc_no order by roworder ASC) 
                    row) as list,sign
                    from ic_trans a 
                    left join odg_vansale_dispatch b on b.doc_no=a.doc_no
                    where a.sale_code=%s  AND (%s = '' OR a.cust_code = %s) and doc_format_code='CAV' order by a.doc_no DESC""",
                    (body['sale_code'],body['cust_code'],body['cust_code']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/province')
def province():
    with getcursor() as cur:
        cur.execute("select code,name_1 from erp_province order by code")
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/customerlistforcashvan', methods=['POST'])
def customerlistforcashvan():
    with getcursor() as cur:
        body = request.get_json()
        name_query = f"%{body['query']}%"
        cur.execute("""
                    select a.code as cust_code,a.name_1 as cust_name,address
                    ,COALESCE(f.name_1,'')||'-'||COALESCE(e.name_1,'')||'-'||COALESCE(d.name_1,'')as adress1,COALESCE(telephone) as telephone
                    ,area_code, logistic_area,h.name_1 as group_main_name,i.name_1 as group_sub_name,c.credit_status ,latitude||','||longitude as latlng
                    from ar_customer a
                    left join ar_customer_detail c on a.code=c.ar_code
                    left join erp_province d on d.code=a.province
                    left join erp_amper e on e.code=a.amper and e.province=a.province
                    left join erp_tambon f on f.code=a.amper and e.province=a.province and f.code=a.tambon
                    left join ar_group h on h.code=c.group_main
                    left join ar_group_sub i on i.code=c.group_sub_1
                    where a.province=%s and a.amper=%s and a.reg_group isnull and  (a.name_1 = '' OR a.name_1 like %s)""",(body['province'],body['city'],name_query))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/city/<id>')
def city(id):
    with getcursor() as cur:
        cur.execute("select code,name_1 from erp_amper where province=%s",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/exchang_rate')
def exchang_rate():
    with getcursor() as cur:
        cur.execute("select exchange_rate_present::text from erp_currency_hist where code='02' and doc_date=current_date order by roworder DESC  limit 1")
        listitem = cur.fetchone()

        if listitem:
            rate=str (listitem['exchange_rate_present'])
        else:
            rate='0'
    return jsonify({'exange_rate':rate})



@app.route('/listbillforchecktransfer')
def listbillforchecktransfer():
    with getcursor() as cur:
        cur.execute("""select a.cust_code,b.name_1 as cust_name,c.name_1 as sale_name,to_char(a.doc_date,'dd-MM-YYYY') as doc_date,a.doc_no,a.total_amount,bank_account,pic,(select count(item_code ) from ic_trans_detail where doc_no=a.doc_no) as count_item,
                            case when trans_flag=34 then 'ລໍຖ້າກວດສອບ' else 'ເບີກຈ່າຍຂອງໃດ້' end as status,(select json_agg(row) from ( 
                            SELECT  item_code,item_name,qty,unit_code,remark FROM ic_trans_detail where doc_no=a.doc_no order by roworder ASC) 
                            row) as list,tokend_fcm
                            from ic_trans a 
                            left join ar_customer b on b.code=a.cust_code
                            left join erp_user c on c.code=a.sale_code
                            left join  odg_vansale_bank_transection d on d.doc_no=a.doc_no
                            where a.doc_format_code='CAV' and a.trans_flag='34' order by doc_date DESC""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/incustomer/<id>')
def incustomer(id):
    print(id)
    with getcursor() as cur:
        cur.execute("""SELECT (SELECT count(cust_code) FROM vansale_route_plan_detail WHERE doc_no IN (SELECT doc_no FROM vansale_route_plan WHERE start_plan IS NOT NULL AND finish_plan IS NULL)) AS cust_all,
                        (select count(cust_code) from vansale_route_plan_detail where  doc_no IN (SELECT doc_no FROM vansale_route_plan WHERE start_plan IS NOT NULL AND finish_plan IS NULL) and checkin notnull) as cust_still,
                        TRIM(TO_CHAR(COALESCE((SELECT sum(total_amount) FROM ic_trans WHERE doc_no IN (SELECT doc_no FROM odg_vansale_dispatch) AND doc_date = CURRENT_DATE AND sale_code =%s), '0'),
                        '999G999G999G999D99')) AS sale_day,
                        TRIM(TO_CHAR(COALESCE((SELECT sum(total_amount) FROM ic_trans WHERE doc_no IN (SELECT doc_no FROM odg_vansale_dispatch) AND TO_CHAR(doc_date, 'yyyy-MM') = TO_CHAR(CURRENT_DATE, 'yyyy-MM') 
                        AND sale_code =%s), '0'),'999G999G999G999D99')) AS sale_month;
""",(id,id))
        data = cur.fetchone()
        print(data)
    return jsonify(data)

@app.route('/totalsalevansale/<id>')
def totalsalevansale(id):
    print(id)
    with getcursor() as cur:
        cur.execute("""select * from (
                        select trim(to_char(coalesce((select sum(total_amount) from ic_trans where doc_no in (select doc_no from odg_vansale_dispatch) and 
                        doc_date=current_date and sale_code=%s),'0'),'999G999G999G999D99')) as sale_day,
                        trim(to_char(coalesce((select sum(total_amount) from ic_trans where doc_no in (select doc_no from odg_vansale_dispatch) and to_char(doc_date,'yyyy-MM')=to_char(current_date,'yyyy-mm')
                        and sale_code=%s),'0'),'999G999G999G999D99')) as sale_month
                        ) as z""",(id,id))
        data = cur.fetchone()
        print(data)
    return jsonify(data)

@app.route('/confirmpayment', methods=['POST'])
def confirmpayment():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("update ic_trans set trans_flag=44 where doc_no=%s", (body["doc_no"],))
        cur.execute("update ic_trans_detail set trans_flag=44 where doc_no=%s", (body["doc_no"],))
        sql_h="""
        insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,total_amount,total_net_amount,tranfer_amount,total_amount_pay,ap_ar_code,pay_type,doc_format_code)
        values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        cur.execute(sql_h, (2,44,body['doc_date'],body['doc_no'],body["total_amount"],body["total_amount"],body["total_amount"],body["total_amount"],body["cust_code"],1,'CAV'))
        cur.execute("""insert into cb_trans_detail(trans_type,trans_flag,doc_date,doc_no,trans_number,bank_code,bank_branch,amount,chq_due_date,doc_type,currency_code,sum_amount_2)
                    values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                      (2,44,body['doc_date'],body["doc_no"],"1010201","1010201",'BCEL01',body["total_amount"],body['doc_date'],1,'01',body["total_amount"]))

        send_push_notification_to_device(body['fcm'], "ກວດສອບສຳເລັດ", body["doc_no"])


    return  jsonify({'status':'complete'})



@app.route('/savevansale', methods=['POST'])
# @app.post("/savevansale", methods=['POST'])
def savevansale():
    body = request.get_json()
    doc_no =getVansaleDocno('CAV')
    with getcursor() as cur:
        cur.execute("select address FROM erp_user where  side='600' and (address notnull or address !='')")
        message_ = cur.fetchall()
        for item in message_:
            print(item['address'])
            if item['address'] !='':
                send_push_notification_to_device(item['address'], "ກວດສອບບິນໂອນ", "ມີບິນໂອນຂໍກວດສອບ")
        dateTimeObj = datetime.now()
        doc_date = dateTimeObj.strftime("%Y-%m-%d")
        doc_time = dateTimeObj.strftime("%H:%M")
        cur.execute("""INSERT INTO odg_vansale_bank_transection(doc_no, doc_date, bank_account, total_amount, pic,cust_code,tokend_fcm)
                   values(%s,%s,%s,%s,%s,%s,%s) """, 
                    (doc_no,doc_date,body['bank_account'],body['total_amount'],body['payment_image'],body['cust_code'],body['tokend']))
        # save to sml ic_trans_detail
        for item in body['bill']:
            sql_detail = """insert into ic_trans_detail( 
            trans_type,trans_flag,doc_date,doc_no,cust_code,item_code,item_name,unit_code,qty,price,discount,
            sum_amount,branch_code,wh_code,shelf_code,calc_flag,doc_time,inquiry_type,stand_value,divide_value,doc_date_calc,doc_time_calc,sum_of_cost,discount_amount,price_2,sum_amount_2,item_code_main,remark,doc_ref )
            values(2,34,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1,1,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            data_to_detail = (doc_date, doc_no,body['cust_code'],item['item_code'], item['item_name'], item['unit_code'], item['qty'],
                              item['price'], item['discount'],item['sum_amount'], '00',body['wh_code'], body['sh_code'],-1, doc_time,'1',doc_date,doc_time,
                               item['average_cost'],item['discount_amount'],item['price'],item['sum_amount'],item['item_main_code'],item['product_type'],body['route_id'])
            cur.execute(sql_detail, data_to_detail)
            # save to sml ic_trans
        sql = """insert into ic_trans(trans_type,trans_flag,doc_date,doc_no,vat_type,cust_code,branch_code,currency_code,total_value,total_amount,doc_time,doc_format_code,creator_code,total_amount_2,total_value_2,inquiry_type,
        sale_code,side_code,department_code,doc_ref )
        values(2,34,%s,%s,2,%s,'00','01',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        datatotrand = (doc_date, doc_no,body['cust_code'],body['total_amount'], body['total_amount'],doc_time,'CAV',body['sale_code'], body['total_amount'],body['total_amount'],'1',body['sale_code'],
                       body['side_code'],body['department_code'],body['route_id'])
        cur.execute(sql, datatotrand)
        cur.execute("select tokend FROM cashvan_user where  roles='cashier'")
        message_ = cur.fetchall()
        if item in message_:
            print(item['tokend'])
            send_push_notification_to_device(item['tokend'], "ກວດສອບບິນໂອນ", "ມີບິນໂອນຂໍກວດສອບ")

    return body,200

@app.route('/savevansaleKip', methods=['POST'])
# @app.post("/savevansale", methods=['POST'])
def savevansaleKip():
    body = request.get_json()
    # doc_no =getVansaleDocno('CAV')
    with getcursor() as cur:

        dateTimeObj = datetime.now()
        doc_date = dateTimeObj.strftime("%Y-%m-%d")
        doc_time = dateTimeObj.strftime("%H:%M")
            # save to sml ic_trans
        sql = """insert into ic_trans(trans_type,trans_flag,doc_date,doc_no,vat_type,cust_code,branch_code,currency_code,total_value,total_amount,doc_time,doc_format_code,creator_code,total_amount_2,total_value_2,inquiry_type,
        sale_code,side_code,department_code,doc_ref )
        values(2,44,%s,%s,2,%s,'00','01',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        datatotrand = (doc_date, body['doc_no'],body['cust_code'],body['total_amount'], body['total_amount'],doc_time,'CAV',body['sale_code'], body['total_amount'],body['total_amount'],'1',body['sale_code'],
                       body['side_code'],body['department_code'],body['route_id'])
        cur.execute(sql, datatotrand)
        # save to sml ic_trans_detail
        for item in body['bill']:
            sql_detail = """insert into ic_trans_detail( 
            trans_type,trans_flag,doc_date,doc_no,cust_code,item_code,item_name,unit_code,qty,price,discount,
            sum_amount,branch_code,wh_code,shelf_code,calc_flag,doc_time,inquiry_type,stand_value,divide_value,doc_date_calc,doc_time_calc,sum_of_cost,discount_amount,price_2,sum_amount_2,item_code_main,remark,doc_ref )
            values(2,44,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1,1,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            data_to_detail = (doc_date, body['doc_no'],body['cust_code'],item['item_code'], item['item_name'], item['unit_code'], item['qty'],
                              item['price'], item['discount'],item['sum_amount'], '00',body['wh_code'], body['sh_code'],-1, doc_time,'1',doc_date,doc_time,
                               item['average_cost'],item['discount_amount'],item['price'],item['sum_amount'],item['item_main_code'],item['product_type'],body['route_id'])
            cur.execute(sql_detail, data_to_detail)
        sql_h="""
        insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,total_amount,total_net_amount,tranfer_amount,total_amount_pay,ap_ar_code,pay_type,doc_format_code)
        values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        cur.execute(sql_h, (2,44,doc_date,body['doc_no'],body["total_amount"],body["total_amount"],body["total_amount"],body["total_amount"],body["cust_code"],1,'CAV'))
        cur.execute("""insert into cb_trans_detail(trans_type,trans_flag,doc_date,doc_no,trans_number,bank_code,bank_branch,amount,chq_due_date,doc_type,currency_code,sum_amount_2)
                    values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                      (2,44,doc_date,body["doc_no"],"1010201","1010201",'BCEL01',body["total_amount_2"],doc_date,1,'01',body["total_amount"]))


    return body,200

@app.route('/savevansaleCash', methods=['POST'])
def savevansaleCash():
    body = request.get_json()
    print(body)
    # doc_no =getVansaleDocno('CAV')route_id
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        doc_date = dateTimeObj.strftime("%Y-%m-%d")
        doc_time = dateTimeObj.strftime("%H:%M")
        for item in body['bill']:
            sql_detail = """insert into ic_trans_detail( 
            trans_type,trans_flag,doc_date,doc_no,cust_code,item_code,item_name,unit_code,qty,price,discount,
            sum_amount,branch_code,wh_code,shelf_code,calc_flag,doc_time,inquiry_type,stand_value,divide_value,doc_date_calc,doc_time_calc,sum_of_cost,discount_amount,price_2,sum_amount_2,item_code_main,remark,doc_ref )
            values(2,44,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1,1,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            data_to_detail = (doc_date, body['doc_no'],body['cust_code'],item['item_code'], item['item_name'], item['unit_code'], item['qty'],
                              item['price'], item['discount'],item['sum_amount'], '00',body['wh_code'], body['sh_code'],-1, doc_time,'1',doc_date,doc_time,
                               item['average_cost'],item['discount_amount'],item['price'],item['sum_amount'],item['item_main_code'],item['product_type'],body['route_id'])
            cur.execute(sql_detail, data_to_detail)
            # save to sml ic_trans
        sql = """insert into ic_trans(trans_type,trans_flag,doc_date,doc_no,vat_type,cust_code,branch_code,currency_code,total_value,total_amount,doc_time,doc_format_code,creator_code,total_amount_2,total_value_2,inquiry_type,
        sale_code,side_code,department_code,doc_ref )
        values(2,44,%s,%s,2,%s,'00','01',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        datatotrand = (doc_date, body['doc_no'],body['cust_code'],body['total_amount'], body['total_amount'],doc_time,'CAV',body['sale_code'], body['total_amount'],body['total_amount'],'1',body['sale_code'],
                       body['side_code'],body['department_code'],body['route_id'])
        cur.execute(sql, datatotrand)
        if body['baht_amount'] !='0' and body['kip_amount'] =='0':
            cur.execute("""
            insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,doc_ref,total_amount,total_net_amount,cash_amount,total_amount_pay,ap_ar_code,pay_type,doc_format_code)
            values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", (2,44,doc_date,body['doc_no'],body['route_id'],body["total_amount"],body["total_amount"],body["baht_amount"],body["total_amount"],body["cust_code"],19,'CAV'))
        elif body['baht_amount'] =='0' and body['kip_amount'] !='0':
            cur.execute("""
            insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,doc_ref,total_amount,total_net_amount,cash_amount,total_amount_pay,ap_ar_code,pay_type,doc_format_code,total_other_currency)
            values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", 
            (2,44,doc_date,body['doc_no'],body['route_id'],body["total_amount"],body["total_amount"],body["baht_amount"],body["total_amount"],body["cust_code"],19,'CAV',body["kip_in_baht"]))
            cur.execute("""insert into cb_trans_detail(trans_type,trans_flag,doc_date,doc_no,doc_ref,trans_number,bank_code,bank_branch,amount,chq_due_date,doc_type,currency_code,sum_amount)
                        values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",(2,44,doc_date,body["doc_no"],body['route_id'],"02","",'',body["kip_amount"],doc_date,19,'02',body["kip_in_baht"]))
        else:
            cur.execute("""
            insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,doc_ref,total_amount,total_net_amount,cash_amount,total_amount_pay,ap_ar_code,pay_type,doc_format_code,total_other_currency)
            values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", (2,44,doc_date,body['doc_no'],body['route_id'],body["total_amount"],body["total_amount"],body["baht_amount"],body["total_amount"],body["cust_code"],19,'CAV',body["kip_in_baht"]))
            cur.execute("""insert into cb_trans_detail(trans_type,trans_flag,doc_date,doc_no,doc_ref,trans_number,bank_code,bank_branch,amount,chq_due_date,doc_type,currency_code,sum_amount)
                        values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s )""",(2,44,doc_date,body["doc_no"],body['route_id'],"02","",'',body["kip_amount"],doc_date,19,'02',body["kip_in_baht"]))     
    return body,200


def getVansaleDocno(id):
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        timestampStr = dateTimeObj.strftime("%Y%m")
        # doc_no
        cur.execute("""select  COALESCE(max(substring(doc_no,4)),'0')::bigint as doc_no from ic_trans where doc_format_code=%s and to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM')""",(id,))
        bil_no = cur.fetchone()
        print(bil_no)
        if bil_no['doc_no']==0:
            doc_no = id+timestampStr+'00001'
        else:
            doc = bil_no['doc_no']
            doc_no =id+str(1 +doc)
        return doc_no

@app.route('/getdoc_no/<id>')
def getdoc_no(id):
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        timestampStr = dateTimeObj.strftime("%Y%m")
        # doc_no
        cur.execute("""select  COALESCE(max(substring(doc_no,4)),'0')::bigint as doc_no from ic_trans where doc_format_code=%s and to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM')""",(id,))
        bil_no = cur.fetchone()
        print(bil_no)
        if bil_no['doc_no']==0:
            doc_no = id+timestampStr+'00001'
        else:
            doc = bil_no['doc_no']
            doc_no =id+str(1 +doc)
    return  jsonify(doc_no)



@app.route('/stockblbyiccodeandwh', methods=['POST'])
def stockblbyiccodeandwh():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("select balance_qty::int,ic_unit_code from sml_ic_function_stock_balance_warehouse_location('2099-12-31',%s ,%s ,%s )",
                    (body['ic_code'],body['wh_code'],body['sh_code']))

        data = cur.fetchone()
        print(data)
    return  jsonify(data)

@app.route('/updateRegestQty', methods=['POST'])
def updateRegestQty():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("update ic_trans_detail set qty=%s  where item_code=%s and wh_code=%s and shelf_code=%s and doc_no=%s",
                    (body['qty'],body['ic_code'],body['wh_code'],body['sh_code'],body['doc_no']))
    return  jsonify({'status':'complete'})


@app.route('/updateProductRegestQty', methods=['POST'])
def updateProductRegestQty():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""insert into ic_trans_detail(trans_type,trans_flag,doc_date,doc_no,item_code,barcode,item_name,unit_code,
                            qty,branch_code,wh_code,shelf_code,wh_code_2,shelf_code_2,stand_value,divide_value,ref_row,
                            doc_date_calc,sale_code)values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (3,124,datetime.strptime(body['doc_date'], "%d-%m-%Y").strftime("%Y-%m-%d"),body['doc_no'],body['item_code'],body['barcode'],body['item_name'],body['unit_code'],
                             body['qty'],'00',body['from_wh'],body['from_sh'],body['to_wh'],body['to_sh'],1,1,-1,datetime.strptime(body['doc_date'], "%d-%m-%Y").strftime("%Y-%m-%d")
                             ,body['user_created']))
    return  jsonify({'status':'complete'})



@app.route('/deletesaleorderbill/<id>')
def deletesaleorderbill(id):
    with getcursor() as cur:
        cur.execute("delete from ic_trans where doc_no=%s",(id,))
        cur.execute("delete from ic_trans_detail where doc_no=%s",(id,))
        cur.execute("delete from odg_vansale_bank_transection where doc_no=%s",(id,))

        
    return  jsonify({'status':'complete'})



@app.route('/confirmDispatch', methods=['POST'])
def confirmDispatch():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute(
            """INSERT INTO odg_vansale_dispatch(doc_no, confirmdispatch_date, sign)VALUES (%s,%s,%s);""", 
            (body["doc_no"],body["doc_date"],body["sign"]))


    return  jsonify({'status':'complete'})


@app.route('/listinvoice', methods=['POST'])
def listinvoice():
    body = request.get_json()

    with getcursor() as cur:
        cur.execute("""select a.cust_code,b.name_1 as cust_name,c.name_1 as sale_name,to_char(a.doc_date,'dd-MM-YYYY') as doc_date,a.doc_no,a.total_amount,bank_account,pic,(select count(item_code ) from ic_trans_detail where doc_no=a.doc_no) as count_item,
                            case when trans_flag=34 then 'ລໍຖ້າກວດສອບ' 
                    when sign isnull then 'ເບີກຈ່າຍຂອງໃດ້' else 'ສຳເລັດ' end as status,(select json_agg(row) from ( 
                            SELECT  item_code,item_name,qty,unit_code,remark FROM ic_trans_detail where doc_no=a.doc_no order by roworder ASC) 
                            row) as list
                            from ic_trans a 
                            left join ar_customer b on b.code=a.cust_code
                            left join erp_user c on c.code=a.sale_code
                            left join  odg_vansale_bank_transection d on d.doc_no=a.doc_no
                            left join odg_vansale_dispatch e on e.doc_no=a.doc_no
                            where a.doc_format_code='CAV' and a.sale_code=%s and a.doc_date=%s""",(body['sale_code'],body['doc_date']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


# Initialize the Firebase Admin SDK using your service account credentials
cred = credentials.Certificate('vansale-3be8d-firebase-adminsdk-mi0zk-4b4cfda01b.json')
firebase_admin.initialize_app(cred)

# This function sends a push notification to a single device using the FCM token.
@app.route('/send_push_notification_van/<fcm_token>, <title>, <body>')
def send_push_notification_to_device(fcm_token, title, body):
    # Create the message
    message = messaging.Message(
        notification=messaging.Notification(
            title=title,
            body=body
        ),
        token=fcm_token  # Targeting a specific device token
    )

    # Send the message and print the response
    try:
        response = messaging.send(message)
        print('Successfully sent message:', response)
    except Exception as e:
        print(f"Error sending message: {e}")

# This function sends a push notification to multiple devices using FCM tokens.
def send_push_notification_to_multiple_devices(fcm_tokens, title, body):
    # Create a multicast message
    message = messaging.MulticastMessage(
        notification=messaging.Notification(
            title=title,
            body=body
        ),
        tokens=fcm_tokens  # List of device tokens
    )

    # Send the multicast message
    try:
        response = messaging.send_multicast(message)
        print('Successfully sent message to multiple devices:', response)
    except Exception as e:
        print(f"Error sending multicast message: {e}")

# This function subscribes devices to a topic.
def subscribe_devices_to_topic(fcm_tokens, topic):
    try:
        response = messaging.subscribe_to_topic(fcm_tokens, topic)
        print(f"Successfully subscribed devices to topic '{topic}':", response)
    except Exception as e:
        print(f"Error subscribing to topic: {e}")

# This function sends a push notification to a topic.
def send_push_notification_to_topic(topic, title, body):
    # Create a message to send to a topic
    message = messaging.Message(
        notification=messaging.Notification(
            title=title,
            body=body
        ),
        topic=topic  # Targeting the topic
    )

    # Send the message to the topic
    try:
        response = messaging.send(message)
        print(f"Successfully sent message to topic '{topic}':", response)
    except Exception as e:
        print(f"Error sending message to topic: {e}")





@app.route('/savecounttobase', methods=['POST'])
def savecounttobase():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("SELECT  max(SUBSTRING(doc_no,4)) as doc_no FROM odg_vansale_count_stock where doc_no like 'CVS%'")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no='CVS'+str(get_docmonth+'00001')
        else:
            doc_no='CVS'+str(int(data['doc_no'])+1)
        for item in body['bill']:
            cur.execute("""INSERT INTO odg_vansale_count_stock_detail(doc_no, doc_date, item_code, item_name, balance_qty, count_qty, wh_code, sh_code, doc_time,unit_code)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s );""",
            (doc_no,body['doc_date'],item['item_code'],item['item_name'],item['balance_qty'],item['count_qty'],body['wh_code'],body['sh_code'],body['doc_time'],item['unit_code']))
        cur.execute("""INSERT INTO odg_vansale_count_stock(doc_no, doc_date, item_count, wh_code, sh_code, doc_time, user_created)VALUES (%s,%s,%s,%s,%s,%s,%s)""",
            (doc_no,body['doc_date'],body['item_count'],body['wh_code'],body['sh_code'],body['doc_time'],body['sale_code']))
    return  jsonify({'status':'complete'})




@app.route('/listbillcountstock', methods=['POST'])
def listbillcountstock():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT doc_no, to_char(doc_date,'dd-MM-YYYY') as doc_date, item_count, wh_code, sh_code, doc_time, user_created,b.name_1 as create_user, sign_comfirm_1, sign_comfirm_2
                        FROM public.odg_vansale_count_stock a 
                        left join erp_user b on b.code=a.user_created
                    where a.user_created=%s and doc_date between %s and %s""",(body['sale_code'],body['from_date'],body['to_date']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})
@app.route('/listbillcountstockdetail/<id>')
def listbillcountstockdetail(id):
    with getcursor() as cur:
        cur.execute("""SELECT  doc_no, to_char(doc_date,'dd-MM-YYYY') as doc_date,doc_time, item_code, item_name, balance_qty, count_qty,count_qty-balance_qty as diff, unit_code,wh_code,b.name_1 as wh_name, sh_code,c.name_1 as sh_name
                        FROM odg_vansale_count_stock_detail a
                        left join ic_warehouse b on b.code=a.wh_code
                        left join ic_shelf c on c.code=a.sh_code 
                    where doc_no=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})




@app.route('/delete_billcount_stk/<id>')
def delete_billcount_stk(id):
    with getcursor() as cur:
        cur.execute("delete from odg_vansale_count_stock_detail where doc_no=%s",(id,))
        cur.execute("delete from odg_vansale_count_stock where doc_no=%s",(id,))
    return  jsonify({'status':'complete'})





@app.route('/carvansale')
def carvansale():
    with getcursor() as cur:
        cur.execute("SELECT code, name_1 FROM public.odg_vansale_car")
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/drivervansale')
def drivervansale():
    with getcursor() as cur:
        cur.execute("select code,name_1 from erp_user where sale_hub_user='driver'")
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/customerforpos/<id>')
def customerforpos(id):
    with getcursor() as cur:
        cur.execute("""
                    select cust_code,b.name_1 as cust_name,c.group_main,c.group_sub_1 from vansale_route_plan_detail a
                    left join ar_customer b on b.code=a.cust_code
                    left join ar_customer_detail c on c.ar_code=a.cust_code
                    where doc_no=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

# @app.route('/vanstocksale', methods=['POST'])
# def vanstocksale():
#     body = request.get_json()
#     with getcursor() as cur:
#         cur.execute("""select a.ic_code,ic_name,(b.balance_qty::int)::text,ic_unit_code,c.average_cost,COALESCE(d.barcode,'') as barcode,
#                         group_main,e.name_1 as main_name,group_sub,f.name_1 as sub_name,item_brand,c.average_cost::text as average_cost,
#                         g.name_1 as item_cat_name,item_category,sale_price1,a.unit_code,(b.balance_qty::int)::text as balance_qty
#                         ,url_image from ic_inventory_price a
#                         left join sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) b on b.ic_code=a.ic_code
#                         left join ic_inventory c on c.code=a.ic_code
#                         left join ic_inventory_barcode d on d.ic_code=c.code
#                         left join ic_group e on e.code=c.group_main
#                         left join ic_group_sub f on f.code=c.group_sub
#                         left join ic_category g on g.code=c.item_category
#                         left join product_image h on h.ic_code=a.ic_code
#                         where  to_date>current_date and currency_code='01'and cust_group_1=%s and cust_group_2=%s and
#                         a.ic_code in (select ic_code from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s))
#                         """,(body['wh_code'],body['sh_code'],body['cust_group_1'],body['cust_group_2'],body['wh_code'],body['sh_code']))
#         listitem = cur.fetchall()
#     return jsonify({'list':listitem})

@app.route('/vanstocksale', methods=['POST'])
def vanstocksale():
    body = request.get_json()
    wh_code = body.get('wh_code')
    sh_code = body.get('sh_code')
    cust_group_1 = body.get('cust_group_1', '102')
    limit = body.get('limit', 10)
    offset = body.get('offset', 0)
    search = body.get('search', '').strip().lower()

    with getcursor() as cur:
        search_query = f"%{search}%"

        cur.execute("""
        WITH stock AS (
          SELECT *
          FROM sml_ic_function_stock_balance_warehouse_location('2099-12-31', '', %s, %s)
          WHERE balance_qty > 0
          ORDER BY ic_code
          LIMIT %s OFFSET %s
        )
        SELECT a.ic_code, a.ic_name, (a.balance_qty::int)::text AS balance_qty,
               a.ic_unit_code, b.average_cost, COALESCE(c.barcode, '') as barcode,
               b.item_brand, b.average_cost::text as average_cost,
               f.name_1 as item_cat_name,
               (SELECT url_image FROM product_image 
                WHERE ic_code = a.ic_code order by roworder LIMIT 1) as url_image,
               COALESCE((SELECT sale_price1 FROM ic_inventory_price 
                         WHERE current_date BETWEEN from_date AND to_date 
                         AND currency_code = '01' 
                         AND ic_code = a.ic_code 
                         AND unit_code = a.ic_unit_code 
                         ORDER BY roworder DESC LIMIT 1), 0) as sale_price
        FROM stock a
        LEFT JOIN ic_inventory b ON b.code = a.ic_code
        LEFT JOIN ic_inventory_barcode c ON c.ic_code = b.code
        LEFT JOIN ic_inventory_detail d ON d.ic_code = a.ic_code
        LEFT JOIN ic_category f ON f.code = b.item_category
        WHERE LOWER(a.ic_name) LIKE %s OR LOWER(a.ic_code) LIKE %s 
        """, (
            wh_code, sh_code,
            limit, offset,
            search_query, search_query
        ))

        listitem = cur.fetchall()

    return jsonify({'list': listitem})



@app.route('/vanstock', methods=['POST'])
def vanstock():
    body = request.get_json()
    with getcursor() as cur:
        if body['cat_code']=='' and body['brand_code']=='':
            cur.execute("""select a.ic_code,ic_name,(a.balance_qty::int)::text,ic_unit_code,b.average_cost,COALESCE(c.barcode,'') as barcode,
                            group_main,d.name_1 as main_name,group_sub,e.name_1 as sub_name,item_brand,b.average_cost::text as average_cost,
                            f.name_1 as item_cat_name,item_category,(select url_image from product_image where ic_code=a.ic_code and line_number=1) url_image
                            from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                            left join ic_inventory b on b.code=a.ic_code
                            left join ic_inventory_barcode c on c.ic_code=b.code
                            left join ic_group d on d.code=b.group_main
                            left join ic_group_sub e on e.code=b.group_sub
                            left join ic_category f on f.code=b.item_category where a.balance_qty>0
                            """,(body['wh_code'],body['sh_code']))
        elif body['cat_code'] !='' and body['brand_code']=='':
            cur.execute("""select a.ic_code,ic_name,(a.balance_qty::int)::text,ic_unit_code,b.average_cost,COALESCE(c.barcode,'') as barcode,
                            group_main,d.name_1 as main_name,group_sub,e.name_1 as sub_name,item_brand,b.average_cost::text as average_cost,
                            f.name_1 as item_cat_name,item_category,(select url_image from product_image where ic_code=a.ic_code and line_number=1) url_image
                            from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                            left join ic_inventory b on b.code=a.ic_code
                            left join ic_inventory_barcode c on c.ic_code=b.code
                            left join ic_group d on d.code=b.group_main
                            left join ic_group_sub e on e.code=b.group_sub
                            left join ic_category f on f.code=b.item_category
                            where b.item_category=%s and a.balance_qty>0 limit 20
                            """,(body['wh_code'],body['sh_code'],body['cat_code']))
        elif body['cat_code'] =='' and body['brand_code'] !='':
            cur.execute("""select a.ic_code,ic_name,(a.balance_qty::int)::text,ic_unit_code,b.average_cost,COALESCE(c.barcode,'') as barcode,
                            group_main,d.name_1 as main_name,group_sub,e.name_1 as sub_name,item_brand,b.average_cost::text as average_cost,
                            f.name_1 as item_cat_name,item_category,(select url_image from product_image where ic_code=a.ic_code and line_number=1) url_image
                            from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                            left join ic_inventory b on b.code=a.ic_code
                            left join ic_inventory_barcode c on c.ic_code=b.code
                            left join ic_group d on d.code=b.group_main
                            left join ic_group_sub e on e.code=b.group_sub
                            left join ic_category f on f.code=b.item_category
                            where b.item_brand=%s and a.balance_qty>0 limit 20
                            """,(body['wh_code'],body['sh_code'],body['brand_code']))
        else:
            cur.execute("""select a.ic_code,ic_name,(a.balance_qty::int)::text,ic_unit_code,b.average_cost,COALESCE(c.barcode,'') as barcode,
                            group_main,d.name_1 as main_name,group_sub,e.name_1 as sub_name,item_brand,b.average_cost::text as average_cost,
                            f.name_1 as item_cat_name,item_category,(select url_image from product_image where ic_code=a.ic_code and line_number=1) url_image
                            from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                            left join ic_inventory b on b.code=a.ic_code
                            left join ic_inventory_barcode c on c.ic_code=b.code
                            left join ic_group d on d.code=b.group_main
                            left join ic_group_sub e on e.code=b.group_sub
                            left join ic_category f on f.code=b.item_category
                            where b.item_category=%s and b.item_brand=%s and a.balance_qty>0 limit 20
                            """,(body['wh_code'],body['sh_code'],body['cat_code'],body['brand_code']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


# @app.route('/vanstockBand', methods=['POST'])
# def vanstockBand():
#     body = request.get_json()
#     with getcursor() as cur:
#         cur.execute("""select count(ic_code) as count_item,c.name_1 as brand_name,b.item_brand as brand_code from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '', '990103', '99010301') a
#                         left join ic_inventory b on b.code=a.ic_code
#                         left join ic_brand c on c.code=b.item_brand
#                         group by c.name_1,item_brand""",(body['wh_code'],body['sh_code']))
#         listitem = cur.fetchall()
#     return jsonify({'list':listitem})


@app.route('/finish_vs_route_plan/<id>')
def finish_vs_route_plan(id):
    with getcursor() as cur:
        cur.execute("UPDATE vansale_route_plan SET  finish_plan=LOCALTIMESTAMP(0) WHERE doc_no=%s",(id,))
    return  jsonify({'status':'complete'})


# @app.route('/check_plan_still_open')
# def check_plan_still_open():
#     with getcursor() as cur:
#         cur.execute("UPDATE vansale_route_plan SET  finish_plan=LOCALTIMESTAMP(0) WHERE doc_no=%s")
#     return  jsonify({'status':'complete'})


# @app.route('/vanstockCat', methods=['POST'])
# def vanstockCat():
#     body = request.get_json()
#     with getcursor() as cur:
#         cur.execute("""select count(ic_code) as count_item,c.name_1 as cat_name,b.item_category as cat_code from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s, %s) a
#                         left join ic_inventory b on b.code=a.ic_code
#                         left join ic_category c on c.code=b.item_category
#                         group by c.name_1,b.item_category""",(body['wh_code'],body['sh_code']))
#         listitem = cur.fetchall()
#         print(listitem)
#     return jsonify({'list':listitem})


# groupmain,groupsub,groupsub_2,cat,pattern,brand,query

# @app.route('/vanstockforrequest', methods=['POST'])
# def vanstockforrequest():
#     body = request.get_json()
#     with getcursor() as cur:
#         # if body['groupmain']=='' and body['groupsub']=='' and body['groupsub_2']==''and body['cat']==''and body['pattern']==''and body['brand']==''and body['query']=='':
#             cur.execute("""select a.ic_code,ic_name,(a.balance_qty::int)::text,ic_unit_code,b.average_cost,COALESCE(c.barcode,'') as barcode,
#                             group_main,d.name_1 as main_name,group_sub,e.name_1 as sub_name,item_brand,b.average_cost::text as average_cost,
#                             g.name_1 as item_cat_name,item_category,COALESCE((select url_image from product_image where ic_code=a.ic_code and line_number=1 limit 1),'') as url_image,item_pattern
#                             from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
#                             left join ic_inventory b on b.code=a.ic_code
#                             left join ic_inventory_barcode c on c.ic_code=b.code
#                             left join ic_group d on d.code=b.group_main
#                             left join ic_group_sub e on e.code=b.group_sub
#                             left join ic_group_sub f on f.code=b.group_sub2
#                             left join ic_category g on g.code=b.item_category
#                             left join ic_pattern  h on h.code=b.item_pattern
#                             where a.balance_qty>0   AND (%s = '' OR b.group_main = %s) AND (%s = '' OR b.group_sub = %s) AND (%s = '' OR b.group_sub2 = %s)
#                             AND (%s = '' OR b.item_category = %s)AND (%s = '' OR b.item_pattern = %s)AND (%s = '' OR b.item_brand = %s) and 
#                         (a.ic_code like %s or a.ic_name like %s or c.barcode like %s)
#                             limit 100
#                             """,(body['wh_code'],body['sh_code'],body['group_main'],body['group_main'],body['group_sub'],body['group_sub'],
#                                  body['group_sub_2'],body['group_sub_2'],body['cat'],body['cat'],body['pattern'],body['pattern'],
#                                  body['item_brand'],body['item_brand'],
#                                  f"%{body['query']}%", f"%{body['query']}%", f"%{body['query']}%"))
#             listitem = cur.fetchall()
#     return jsonify({'list':listitem})


@app.route('/vanstockforrequest', methods=['POST'])
def vanstockforrequest():
    body = request.get_json()

    # Extract limit and offset from the request body
    # Provide default values if they are not present, though frontend should send them
    limit = body.get('limit', 20)  # Default limit to 20 if not provided
    offset = body.get('offset', 0) # Default offset to 0 if not provided

    # Ensure limit and offset are integers
    try:
        limit = int(limit)
        offset = int(offset)
    except ValueError:
        return jsonify({'error': 'Limit and offset must be integers.'}), 400

    # Extract other filter parameters
    wh_code = body.get('wh_code', '')
    sh_code = body.get('sh_code', '')
    group_main = body.get('group_main', '')
    group_sub = body.get('group_sub', '')
    group_sub2 = body.get('group_sub_2', '') # Corrected variable name from 'groupsub_2' in original to match 'group_sub2' in SQL where clause
    item_category = body.get('cat', '') # Renamed for clarity in Python
    item_pattern = body.get('pattern', '') # Renamed for clarity in Python
    item_brand = body.get('item_brand', '')
    query = body.get('query', '')

    with getcursor() as cur:
        # Construct the SQL query with LIMIT and OFFSET
        sql_query = """
            SELECT
                a.ic_code,
                ic_name,
                (a.balance_qty::int)::text AS balance_qty, -- Cast to int then text
                ic_unit_code,
                b.average_cost,
                COALESCE(c.barcode, '') AS barcode,
                group_main,
                d.name_1 AS main_name,
                group_sub,
                e.name_1 AS sub_name,
                item_brand,
                b.average_cost::text AS average_cost,
                g.name_1 AS item_cat_name,
                item_category,
                COALESCE((SELECT url_image FROM product_image WHERE ic_code=a.ic_code AND line_number=1 LIMIT 1), '') AS url_image,
                item_pattern
            FROM
                sml_ic_function_stock_balance_warehouse_location('2099-12-31', '', %s, %s) a
            LEFT JOIN
                ic_inventory b ON b.code = a.ic_code
            LEFT JOIN
                ic_inventory_barcode c ON c.ic_code = b.code
            LEFT JOIN
                ic_group d ON d.code = b.group_main
            LEFT JOIN
                ic_group_sub e ON e.code = b.group_sub
            LEFT JOIN
                ic_group_sub f ON f.code = b.group_sub2 -- This 'f' alias is not used in where clause for group_sub2
            LEFT JOIN
                ic_category g ON g.code = b.item_category
            LEFT JOIN
                ic_pattern h ON h.code = b.item_pattern
            WHERE
                a.balance_qty > 0
                AND (%s = '' OR b.group_main = %s)
                AND (%s = '' OR b.group_sub = %s)
                AND (%s = '' OR b.group_sub2 = %s) -- Using b.group_sub2 directly
                AND (%s = '' OR b.item_category = %s)
                AND (%s = '' OR b.item_pattern = %s)
                AND (%s = '' OR b.item_brand = %s)
                AND (a.ic_code ILIKE %s OR a.ic_name ILIKE %s OR c.barcode ILIKE %s) -- Using ILIKE for case-insensitive search
            ORDER BY a.ic_name -- It's good practice to have an ORDER BY clause for consistent pagination
            LIMIT %s OFFSET %s;
        """

        # Prepare parameters for execution
        params = (
            wh_code, sh_code,
            group_main, group_main,
            group_sub, group_sub,
            group_sub2, group_sub2, # Use group_sub2
            item_category, item_category,
            item_pattern, item_pattern,
            item_brand, item_brand,
            f"%{query}%", f"%{query}%", f"%{query}%",
            limit, offset
        )

        cur.execute(sql_query, params)
        listitem = cur.fetchall()

    return jsonify({'list': listitem})



@app.route('/vansale_groupmain')
def vansale_groupmain():
    with getcursor() as cur:
        cur.execute(" SELECT * FROM public.ic_group where code not like '9%' ORDER BY code ASC ")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
    
@app.route('/vansale_groupsub/<groupmain>')
def vansale_groupsub(groupmain):
    with getcursor() as cur:
        cur.execute("SELECT * FROM public.ic_group_sub where main_group=%s ORDER BY code ASC ",(groupmain,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/vansale_groupsub2/<groupmain>/<groupsub>')
def vansale_groupsub2(groupmain,groupsub):
    with getcursor() as cur:
        cur.execute("SELECT * FROM public.ic_group_sub2 where main_group=%s and ic_group_sub_code=%s ORDER BY code ASC ",(groupmain,groupsub))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

    

@app.route('/vanstockCat', methods=['POST'])
def vanstockCat():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select count(a.ic_code) as count_item,b.item_category, g.name_1 as item_cat_name
                            from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                            left join ic_inventory b on b.code=a.ic_code
                            left join ic_inventory_barcode c on c.ic_code=b.code
                            left join ic_group d on d.code=b.group_main
                            left join ic_group_sub e on e.code=b.group_sub
                            left join ic_group_sub f on f.code=b.group_sub2
                            left join ic_category g on g.code=b.item_category
                            where a.balance_qty>0   AND (%s = '' OR b.group_main = %s) AND (%s = '' OR b.group_sub = %s) AND (%s = '' OR b.group_sub2 = %s)
                            AND (%s = '' OR b.item_category = %s)AND (%s = '' OR b.item_pattern = %s)AND (%s = '' OR b.item_brand = %s) 
                            group by b.item_category,g.name_1
                            """,(body['wh_code'],body['sh_code'],body['group_main'],body['group_main'],body['group_sub'],body['group_sub'],
                                 body['group_sub_2'],body['group_sub_2'],body['cat'],body['cat'],body['pattern'],body['pattern'],
                                 body['item_brand'],body['item_brand']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/vanstockPattern', methods=['POST'])
def vanstockPattern():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select count(a.ic_code) as count_item,b.item_pattern, h.name_1 as item_pattern_name
                            from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                            left join ic_inventory b on b.code=a.ic_code
                            left join ic_inventory_barcode c on c.ic_code=b.code
                            left join ic_group d on d.code=b.group_main
                            left join ic_group_sub e on e.code=b.group_sub
                            left join ic_group_sub f on f.code=b.group_sub2
                            left join ic_category g on g.code=b.item_category
                            left join ic_pattern  h on h.code=b.item_pattern
                          where a.balance_qty>0   AND (%s = '' OR b.group_main = %s) AND (%s = '' OR b.group_sub = %s) AND (%s = '' OR b.group_sub2 = %s)
                            AND (%s = '' OR b.item_category = %s)AND (%s = '' OR b.item_pattern = %s)AND (%s = '' OR b.item_brand = %s) 
                            group by b.item_pattern,h.name_1
                            """,(body['wh_code'],body['sh_code'],body['group_main'],body['group_main'],body['group_sub'],body['group_sub'],
                                 body['group_sub_2'],body['group_sub_2'],body['cat'],body['cat'],body['pattern'],body['pattern'],
                                 body['item_brand'],body['item_brand']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/vanstockBand', methods=['POST'])
def vanstockBand():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select count(a.ic_code) as count_item,b.item_brand
                            from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                            left join ic_inventory b on b.code=a.ic_code
                            left join ic_inventory_barcode c on c.ic_code=b.code
                            left join ic_group d on d.code=b.group_main
                            left join ic_group_sub e on e.code=b.group_sub
                            left join ic_group_sub f on f.code=b.group_sub2
                            left join ic_category g on g.code=b.item_category
                            left join ic_pattern  h on h.code=b.item_pattern
                            where a.balance_qty>0   AND (%s = '' OR b.group_main = %s) AND (%s = '' OR b.group_sub = %s) AND (%s = '' OR b.group_sub2 = %s)
                            AND (%s = '' OR b.item_category = %s)AND (%s = '' OR b.item_pattern = %s)AND (%s = '' OR b.item_brand = %s) 
                            group by b.item_brand
                            """,(body['wh_code'],body['sh_code'],body['group_main'],body['group_main'],body['group_sub'],body['group_sub'],
                                 body['group_sub_2'],body['group_sub_2'],body['cat'],body['cat'],body['pattern'],body['pattern'],
                                 body['item_brand'],body['item_brand']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/vansaleImage/<id>')
def vansaleImage(id):
    with getcursor() as cur:
        cur.execute("""
                        select doc_no,to_char(doc_date,'dd-MM-YYYY') as doc_date,cust_code,b.name_1 as cust_name,b.address,b.telephone,trim(to_char(total_value,'999G999G999G999D99')) as total_value, 
                        trim(to_char(total_amount,'999G999G999G999D99'))  as total_amount,sale_code,c.name_1 as sale_name,vat_rate,trans_type,vat_type,credit_day,currency_code,a.remark,trim(to_char(total_vat_value,'999G999G999G999D99')) as total_vat_value,
                        (select json_agg(row) from ( 
                        select doc_no,item_code,
                        case when remark='free' then '***'||item_name else item_name end as item_name,qty,unit_code,trim(to_char(price,'999G999G999G999D99')) as price,trim(to_char(sum_amount,'999G999G999G999D99')) as sum_amount from ic_trans_detail where doc_no=a.doc_no order by roworder ASC) 
                        row) as list,
                        (select sign from odg_vansale_dispatch where doc_no=a.doc_no) as sign,coalesce(b.line_id,'') as cust_line_id 
                        from  ic_trans a 
                        left join ar_customer b on b.code=a.cust_code
                        left join erp_user c on c.code=a.sale_code
                     where doc_no=%s""",(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)




@app.route('/uploadbillimg', methods=['POST'])
def uploadbillimg():
    if 'file' not in request.files:
        return 'No file part', 400

    file = request.files['file']
    
    if file.filename == '':
        return 'No selected file', 400
    
    # Save the file
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)
    
    return f'File uploaded successfully: {file.filename}', 200

# Serve the uploaded files (static files)
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)



@app.route('/deleteiteminrequeststk/<id>')
def deleteiteminrequeststk(id):
    with getcursor() as cur:
        cur.execute("delete from  ic_trans_detail where roworder=%s",(id,))
    return  jsonify({'status':'complete'})



@app.route('/getplanstillstart/<id>')
def getplanstillstart(id):
    with getcursor() as cur:
        cur.execute("""select a.doc_no,kip_for_charge,baht_for_charge,
                        (select sum(amount) from cb_trans_detail where currency_code='02'and doc_ref=a.doc_no ) as sale_kip,
                        (select sum(cash_amount) from cb_trans where doc_ref=a.doc_no )  as sale_baht
                        from vansale_route_plan a where doc_no=%s""",(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)



@app.route('/sum_creditbyarcv')
def sum_creditbyarcv():
    cust_code = request.args.get('custcode')  # 🔹 ดึง query param เช่น ?custcode=01234
    print(cust_code)

    with getcursor() as cur:
        cur.execute("""
            SELECT  
                COALESCE(TRIM(TO_CHAR(SUM(credit_overdue), '999G999G999G999D99')), '00.00') AS credit_overdue,
                COALESCE(TRIM(TO_CHAR(SUM(credit_ondue), '999G999G999G999D99')), '00.00') AS credit_ondue,
                COALESCE(TRIM(TO_CHAR(SUM(balance_amount), '999G999G999G999D99')), '00.00') AS balance_amount
            FROM customer_saletools
            WHERE code = %s
        """, (cust_code,))
        
        listitem = cur.fetchone()
        print(listitem)

    return jsonify(listitem)

@app.route('/get_price_productvs', methods=['POST'])
def get_price_productvs():
    # cust_code,ic_code,qty,unit_code
    body = request.get_json()
    print(body)
    # print(body['bill_type'])
    currency_code='01'
    with getcursor() as cur:
        # cur.execute("""select group_sub_1 from ar_customer_detail where ar_code=%s""",(body['cust_code'],))
        # check_cust_group = cur.fetchone() 
        # if check_cust_group:
        #     group_sub_1=check_cust_group['group_sub_1']
        # else:
        #     group_sub_1=''
        cur.execute("""select sale_price1 from ic_inventory_price where cust_code=%s and ic_code=%s and currency_code=%s and 
        %s between from_qty and to_qty and unit_code=%s and
        now()::date  between from_date and to_date order by roworder desc LIMIT 1""",(body['cust_code'],body['ic_code'],currency_code,float(body['qty']),body['unit_code']))
        check_price_by_cust = cur.fetchone() 
        if check_price_by_cust:
            get_price=check_price_by_cust['sale_price1']
        else:
            cur.execute("""select sale_price1 from ic_inventory_price where cust_group_2=%s and ic_code=%s and currency_code=%s and 
            %s between from_qty and to_qty and unit_code=%s and
            now()::date  between from_date and to_date order by roworder desc LIMIT 1""",('102',body['ic_code'],currency_code,float(body['qty']),body['unit_code']))
            check_price_by_channel = cur.fetchone() 
            if check_price_by_channel:
                get_price=check_price_by_channel['sale_price1']
            else:
                get_price=0
        print(body['sale_type'])
       
        cur.execute("""select discount,
        case when discount like %s then (REPLACE(discount,%s,'')::numeric/100)*%s 
        else discount::numeric end as discount_amount,
        case when discount like %s then %s-(REPLACE(discount,%s,'')::numeric/100)*%s 
        else %s-discount::numeric end as after_discount
         from ic_inventory_discount where cust_code=%s and ic_code=%s and currency_code=%s and 
        %s between from_qty and to_qty and unit_code=%s and
        now()::date  between from_date and to_date and sale_type=%s order by roworder desc LIMIT 1""",('%\%%','%',float(get_price),'%\%%',float(get_price),'%',float(get_price),float(get_price),body['cust_code'],body['ic_code'],currency_code,float(body['qty']),body['unit_code'],body['sale_type']))
        check_discount_by_cust = cur.fetchone() 
        if check_discount_by_cust:
            get_discount=check_discount_by_cust['discount']
            discount_amount=check_discount_by_cust['discount_amount']
            after_discount=check_discount_by_cust['after_discount']
        else:
            cur.execute("""select discount,
            case when discount like %s then (REPLACE(discount,%s,'')::numeric/100)*%s 
            else discount::numeric end as discount_amount,
            case when discount like %s then %s-(REPLACE(discount,%s,'')::numeric/100)*%s 
            else %s-discount::numeric end as after_discount
             from ic_inventory_discount where cust_group_2=%s and ic_code=%s and currency_code=%s and 
            %s between from_qty and to_qty and unit_code=%s and
            now()::date  between from_date and to_date and sale_type=%s order by roworder desc LIMIT 1""",('%\%%','%',float(get_price),'%\%%',float(get_price),'%',float(get_price),float(get_price),'102',body['ic_code'],currency_code,float(body['qty']),body['unit_code'],body['sale_type']))
            check_discount_by_channel = cur.fetchone() 
            if check_discount_by_channel:
                get_discount=check_discount_by_channel['discount']
                discount_amount=check_discount_by_channel['discount_amount']
                after_discount=check_discount_by_channel['after_discount']
            else:
                get_discount=''
                discount_amount=0
                after_discount=float(get_price)    
        return jsonify({
            "sale_price":get_price,
            "discount":str(get_discount),
            "discount_amount":str(discount_amount),
            "after_discount":str(after_discount)
        })
    

@app.route('/savegps', methods=['POST'])
def save_gps():
    data = request.get_json()
    print(data)
    lat = data.get('lat')
    lng = data.get('lng')
    # user_code = d÷ata.get('user_code')
    device_id = data.get('device_id')
    imei = data.get('imei')
    model = data.get('device_model')
    timestamp = data.get('timestamp')
    with getcursor() as cur:
        cur.execute("""
            INSERT INTO odg_vansale_gps ( lat, lng, gps_time, device_id,imei,model)
            VALUES ( %s, %s,%s, %s, %s, %s)
        """, ( lat, lng,timestamp, device_id,imei,model))

    return jsonify({'status': 'ok'})




@app.route('/api/gps/realtime')
def realtime_gps():
    with getcursor() as cur:
        cur.execute("""SELECT a.device_id,vehicle_name, MAX(gps_time) as gps_time, 
                        (array_agg(lat ORDER BY gps_time DESC))[1] as lat,
                        (array_agg(lng ORDER BY gps_time DESC))[1] as lng
                        FROM odg_vansale_gps a
                        left join gps_vehicles b on b.device_id=a.device_id
                        GROUP BY a.device_id,vehicle_name""")
        rows = cur.fetchall()

        result = []
        for row in rows:
            device_id = row['device_id']
            cur.execute("""
                SELECT lat, lng FROM odg_vansale_gps
                WHERE device_id = %s ORDER BY gps_time DESC LIMIT 10
            """, (device_id,))
            history = cur.fetchall()
            result.append({
                'device_id': device_id,
                'name': row['vehicle_name'],
                'gps_time': row['gps_time'].isoformat(),
                'lat': row['lat'],
                'lng': row['lng'],
                'route': history
            })
        return jsonify(result)
    
@app.route('/api/history', methods=['GET'])
def get_gps_data():
    with getcursor() as cur:
        try:

            cur.execute("""
                SELECT id, user_code, lat, lng, gps_time, device_id, imei, speed_kph
                FROM public.odg_vansale_gps
                ORDER BY gps_time DESC
                LIMIT 100
            """)
            rows = cur.fetchall()
            return jsonify(rows)

        except Exception as e:
            return jsonify({'error': str(e)}), 500
        finally:
            if cur: cur.close()

# ---- Utility ----
def haversine(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

@app.route("/api/gps/trip-summary", methods=["POST"])
def trip_summary():
    data = request.get_json(silent=True) or {}
    vehicle_id = data.get("vehicle_id")
    start_date = data.get("start")
    end_date = data.get("end")

    if not all([vehicle_id, start_date, end_date]):
        return jsonify({"error": "Missing parameters"}), 400

    try:
        with getcursor() as cur:
            cur.execute("""
                SELECT lat, lng, gps_time
                FROM odg_vansale_gps
                WHERE device_id = %s
                  AND gps_time::date BETWEEN %s AND %s
                  AND lat IS NOT NULL AND lng IS NOT NULL
                ORDER BY gps_time
            """, (vehicle_id, start_date, end_date))
            rows = cur.fetchall()

        if not rows:
            return jsonify({"points": [], "total_distance_km": 0})

        total_distance = 0
        for p1, p2 in zip(rows, rows[1:]):
            total_distance += haversine(p1["lat"], p1["lng"], p2["lat"], p2["lng"])

        return jsonify({
            "points": rows,
            "total_distance_km": round(total_distance, 2)
        })

    except Exception as e:
        app.logger.exception("Trip summary failed")
        return jsonify({"error": str(e)}), 500

# ---- Vehicle List API ----
@app.route("/api/gps/vehicles", methods=["GET"])
def get_vehicles():
    try:
        with getcursor() as cur:
            cur.execute("""
                SELECT DISTINCT device_id, vehicle_name
                FROM gps_vehicles
                WHERE device_id IS NOT NULL AND vehicle_name IS NOT NULL
                ORDER BY vehicle_name
            """)
            rows = cur.fetchall()

        result =rows
        return jsonify(result)

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": str(e)}), 500