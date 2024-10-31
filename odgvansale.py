from flask import Flask,render_template,jsonify
from app import app
from dbconn import *
from datetime import datetime

from dbconods import *

@app.route('/vansaleLogin', methods=['POST'])
def vansaleLogin():
    body = request.get_json()
    with getcursor() as cur:
        sql = "select code,name_1,title,ic_wht,ic_shelf from erp_user  where code=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
        print(data)
    return jsonify(data) 

@app.route('/listrequestVansale/<id>')
def listrequestVansale(id):
    with getcursor() as cur:
        cur.execute("""select doc_no,to_char(doc_date,'dd-MM-yyyy') as doc_date,remark,doc_time,doc_format_code,
                    wh_from,location_from,wh_to,location_to,creator_code,doc_success
                        from ic_trans where trans_flag='124' and wh_to=%s limit 10""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/vanstock', methods=['POST'])
def vanstock():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select a.ic_code,ic_name,(a.balance_qty::int)::text,ic_unit_code,b.average_cost,COALESCE(c.barcode,'') as barcode,
                        group_main,d.name_1 as main_name,group_sub,e.name_1 as sub_name,item_brand,b.average_cost::text as average_cost,
                        f.name_1 as item_cat_name,item_category
                        from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                        left join ic_inventory b on b.code=a.ic_code
                        left join ic_inventory_barcode c on c.ic_code=b.code
                        left join ic_group d on d.code=b.group_main
                        left join ic_group_sub e on e.code=b.group_sub
                        left join ic_category f on f.code=b.item_category
                        """,(body['wh_code'],body['sh_code']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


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
        cur.execute("SELECT * FROM public.vansale_route_plan where sale_code=%s and start_plan notnull",(id,))
        data= cur.fetchone()
        if data:
            return jsonify({
                "status":"1"
            }),200
        else:
            return jsonify({
                "status":"0"
            }),200
@app.route('/listvanrouteplan/<id>')
def listvanrouteplan(id):
    with getcursor() as cur:
        cur.execute("""SELECT  doc_no, to_char(doc_date,'dd-MM-yyyy') as doc_date, sale_code,start_plan, finish_plan, creator_code, 
                area_code,b.name_1 as area_name, logistic_area,c.name_1 as logistic_name
                FROM vansale_route_plan a
                left join ar_sale_area b on b.code=a.area_code
                left join ar_logistic_area c on c.code=a.logistic_area
                where sale_code='22020' and start_plan isnull""",(id,))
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
        cur.execute("UPDATE vansale_route_plan SET start_plan=%s WHERE doc_no=%s",(body['plan_start'],body['doc_no']))
    return  jsonify({'status':'complete'})



@app.route('/listcustomerinnroute/<id>')
def listcustomerinnroute(id):
    with getcursor() as cur:
        cur.execute("""SELECT a.doc_no, a.doc_date, a.cust_code,b.name_1 as cust_name, a.sale_code, coalesce(checkin::text,'') as checkin, latlng,latitude,longitude,
                        d.name_1 as area_name,e.name_1 as logistic_name,address,
                        trim(coalesce( h.name_1,' ')||'-'||coalesce(g.name_1,' ')||'-'||coalesce(f.name_1,' ')) as address_2 ,
                        trim(to_char((select total_amount from ic_trans where cust_code=a.cust_code and trans_flag=44 and last_status=0 order by roworder limit 1),'999G999G999G999D99')) as total_amount,
                        trim(to_char((select total_amount from cb_trans where ap_ar_code=a.cust_code and trans_flag in(44,239) order by roworder limit 1),'999G999G999G999D99')) as payment,
                        group_main,group_sub_1
                        FROM vansale_route_plan_detail a
                        left join ar_customer b on b.code=a.cust_code
                        left join ar_customer_detail c on c.ar_code=a.cust_code
                        left join ar_sale_area d on d.code=a.area_code
                        left join ar_logistic_area e on e.code=a.logistic_area
                        left join erp_province f on f.code=b.province
                        left join erp_amper g on g.code=b.amper and g.province=b.province
                        left join erp_tambon h on h.code=b.amper and h.province=b.province and h.code=b.tambon
                        left join vansale_route_plan i on i.doc_no=a.doc_no
                        where a.sale_code=%s and start_plan notnull""",(id,))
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







@app.route('/vanstocksale', methods=['POST'])
def vanstocksale():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select a.ic_code,ic_name,(b.balance_qty::int)::text,ic_unit_code,c.average_cost,COALESCE(d.barcode,'') as barcode,
                        group_main,e.name_1 as main_name,group_sub,f.name_1 as sub_name,item_brand,c.average_cost::text as average_cost,
                        g.name_1 as item_cat_name,item_category,sale_price1,a.unit_code,(b.balance_qty::int)::text as balance_qty,url_image from ic_inventory_price a
                        left join sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) b on b.ic_code=a.ic_code
                        left join ic_inventory c on c.code=a.ic_code
                        left join ic_inventory_barcode d on d.ic_code=c.code
                        left join ic_group e on e.code=c.group_main
                        left join ic_group_sub f on f.code=c.group_sub
                        left join ic_category g on g.code=c.item_category
                        left join product_image h on h.ic_code=a.ic_code
                        where  to_date>current_date and currency_code='01'and cust_group_1=%s and cust_group_2=%s and
                        a.ic_code in (select ic_code from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s))
                        """,(body['wh_code'],body['sh_code'],body['cust_group_1'],body['cust_group_2'],body['wh_code'],body['sh_code']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})