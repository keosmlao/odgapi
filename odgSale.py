
from flask import Flask,render_template,jsonify
from app import app
from dbconn import *
from datetime import datetime

@app.route('/mobileSalelogin', methods=['POST'])
def mobileSalelogin():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        sql = "select code,name_1,upper(title) as title,side,department,area_code,logistic_code,id_card as pricegroup,ic_wht,ic_shelf,bu from erp_user where code=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
    return jsonify(data) 

@app.route('/get_price_product', methods=['POST'])
def get_price_product():
    # cust_code,ic_code,qty,unit_code
    body = request.get_json()
    # print(body['bill_type'])
    currency_code='01'
    with getcursor() as cur:
        cur.execute("""select group_sub_1 from ar_customer_detail where ar_code=%s""",(body['cust_code'],))
        check_cust_group = cur.fetchone() 
        if check_cust_group:
            group_sub_1=check_cust_group['group_sub_1']
        else:
            group_sub_1=''
        cur.execute("""select sale_price1 from ic_inventory_price where cust_code=%s and ic_code=%s and currency_code=%s and 
        %s between from_qty and to_qty and unit_code=%s and
        now()::date  between from_date and to_date order by roworder desc LIMIT 1""",(body['cust_code'],body['ic_code'],currency_code,float(body['qty']),body['unit_code']))
        check_price_by_cust = cur.fetchone() 
        if check_price_by_cust:
            get_price=check_price_by_cust['sale_price1']
        else:
            cur.execute("""select sale_price1 from ic_inventory_price where cust_group_2=%s and ic_code=%s and currency_code=%s and 
            %s between from_qty and to_qty and unit_code=%s and
            now()::date  between from_date and to_date order by roworder desc LIMIT 1""",(group_sub_1,body['ic_code'],currency_code,float(body['qty']),body['unit_code']))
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
            now()::date  between from_date and to_date and sale_type=%s order by roworder desc LIMIT 1""",('%\%%','%',float(get_price),'%\%%',float(get_price),'%',float(get_price),float(get_price),group_sub_1,body['ic_code'],currency_code,float(body['qty']),body['unit_code'],body['sale_type']))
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

@app.route('/promotionfree', methods=['POST'])
def promotionfree():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT ic_code,qty,unit_code,free_ic_code,free_qty,free_ic_unit_code,name_1 as free_name,average_cost::text as average_cost FROM odg_promotion_free a
                        left join ic_inventory b on b.code=a.free_ic_code 
                        where ic_code=%s
                        and to_date>current_date and (%s = qty or %s>qty)""",(body['ic_code'],body['qty'],body['qty']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})






@app.route('/saletotalday', methods=['POST'])
def saletotalday():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select to_char(doc_date,'MM-yyyy') as dd,sum(case when trans_flag='48' then -1*total_amount else total_amount end) as balance_amount  from ic_trans a
                    left join erp_side_list b on b.code=a.side_code
                    left join erp_department_list c on c.code=a.department_code
                    left join ar_customer d on d.code=a.cust_code
                    left join ar_customer_detail e on e.ar_code=a.cust_code
                    left join ar_sale_area f on f.code=e.area_code
                    left join ar_logistic_area g on g.code=e.logistic_area
                    where trans_flag in (44,48) and area_code=ANY(%s) and logistic_area=ANY(%s) and department_code=ANY(%s)
                    group by  dd order by  dd DESC limit 5""",(body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(',')))
        listitem = cur.fetchall()
    return jsonify(listitem)


@app.route('/psilistbycust', methods=['POST'])
def psilistbycust():
    body = request.get_json()
    print(body['route_id'])
    with getcursor() as cur:
        cur.execute("""SELECT  roworder,route_id,to_char(doc_date,'dd-MM-yyyy') as doc_date, cust_code, sale_code, item_code, item_name, qty,
                        qty_count, qty_order, balance_qty, unit_code FROM public.odg_callcard_psi where cust_code=%s and route_id=%s""",
                        (body['cust_code'],body['route_id']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/check_in_customer_detail/<id>')
def check_in_customer_detail(id):
    with getcursor() as cur:
        cur.execute("""select route_id,to_char(doc_date,'dd-MM-yyyy') as doc_date, cust_code, sale_code, lat,lng, pic1, pic2, pic3, pic4, pic5,time_in from public.odg_callcard_checkin where route_id=%s """,
                        (id,))
        listitem = cur.fetchone()
    return jsonify(listitem)


@app.route('/crmquestion', methods=['POST'])
def crmquestion():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select roworder ,route_id , cust_code, sale_code,question_code, question, answer 
                    from odg_callcard_crm where cust_code=%s and route_id=%s and sale_code=%s order by roworder ASC""",
                    (body['cust_code'],body['route_id'],body['sale_code']))
        listitem = cur.fetchall()
        if len(listitem)==0:
            cur.execute("""
                        INSERT INTO odg_callcard_crm( route_id, cust_code, sale_code,question_code, question, answer )
                        SELECT %s,%s,%s,roworder, question, '' FROM odg_crm_question where status=0 """
                        ,(body['route_id'],body['cust_code'],body['sale_code']))
            cur.execute("""select roworder ,route_id, cust_code, sale_code,question_code, question, answer 
                        from odg_callcard_crm where cust_code=%s and route_id=%s and sale_code=%s order by roworder ASC""",
                        (body['cust_code'],body['route_id'],body['sale_code']))
            listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/answerquestion', methods=['POST'])
def answerquestion():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("update odg_callcard_crm set answer=%s where roworder::text=%s",(body['answer'],body['id'],))
    return jsonify({
        "status":"complete"
    }),200
@app.route('/stockforpsi', methods=['POST'])
def stockforpsi():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""
                    select item_code,item_name,sum(case when trans_flag=48 then -1*qty else qty end) as qty,unit_code 
                    from ic_trans_detail a
                    where cust_code=%s and trans_flag in ('44','48') 
                     and item_code not in (select item_code from odg_callcard_psi where route_id=%s)
                    group by item_code,item_name,unit_code """,(body['cust_code'],body['route_id']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/productpissalehist/<id>')
def productpissalehist(id):
    with getcursor() as cur:
        cur.execute("""SELECT item_code, item_name, qty, qty_count, qty_order, balance_qty, unit_code ,
                        (select json_agg(row) from ( 
                        select route_id,to_char(doc_date,'dd-MM-yyyy') as doc_date,item_code, item_name, qty, qty_count, qty_order, balance_qty, unit_code from odg_callcard_psi where item_code=a.item_code order by roworder DESC) 
                        row) as list
                        FROM odg_callcard_psi a  
                        where item_code=%s
                        order  by roworder DESC,route_id DESC limit 1""",(id,))
        listitem = cur.fetchone()
        print(listitem)
        if listitem==None:
            data='notfound'
        else:
            data=listitem
    return jsonify(data),200


@app.route('/updatepsi_route/<id>')
def updatepsi_route(id):
    with getcursor() as cur:
        cur.execute("update odg_callcard_route_plan set psi=1 where roworder=%s",(id,))
    return jsonify({
        "status":"complete"
    }),200
@app.route('/checkout_time', methods=['POST'])
def checkout_time():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("update odg_callcard_route_plan set checkout_time=LOCALTIMESTAMP(0), status=1 where roworder=%s",(body['route_id'],))
    return jsonify({
        "status":"complete"
    }),200
@app.route('/delete_product/<id>')
def delete_product(id):
    with getcursor() as cur:
        cur.execute("delete from odg_callcard_psi where roworder=%s",(id,))
    return jsonify({
        "status":"complete"
    }),200

@app.route('/savepiscallcard', methods=['POST'])
def savepiscallcard():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""INSERT INTO odg_callcard_psi(route_id, doc_date, cust_code, sale_code, item_code, item_name, qty,
                    qty_count, qty_order, balance_qty, unit_code)VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);""",
                    (body['route_id'],body['doc_date'],body['cust_code'],body['sale_code'],body['item_code']
                     ,body['item_name'],body['qty'],body['qty_count'],body['qty_order'],body['balance_qty']
                     ,body['unit_code']))
    return ({'status':'complete'}),200

@app.route('/savequestiontodatabase', methods=['POST'])
def savequestiontodatabase():
    body = request.get_json()
    with getcursor() as cur:
        for item in body['list']:
            cur.execute("""INSERT INTO odg_callcard_crm(route_id, doc_date, cust_code, sale_code,question_code, question, answer)
                            VALUES (%s,%s,%s,%s,%s,%s,%s);""",
                        (body['route_id'],body['doc_date'],body['cust_code'],body['sale_code'],item['item_code'],item['item_name'],item['answer']))
        cur.execute("update odg_callcard_route_plan set crm=1 where roworder=%s",(body['route_id'],))
    return ({'status':'complete'}),200




@app.route('/totalsaleinmonthwithtarget', methods=['POST'])
def totalsaleinmonthwithtarget():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT month_year,trim(to_char(sum(targat_amount),'999G999G999G999D99')) as targat_amount,trim(to_char(sum(sale_amount),'999G999G999G999D99')) as total_amount,trim(to_char(sum(sale_amount)*100/sum(targat_amount),'999G999G999G999D99')) as achives FROM public.saletool_total_sale_month_report a\
                where a.area_code=ANY(%s) and a.logistic_area=ANY(%s) and a.department_code=ANY(%s) and a.month_year=%s group by  a.month_year""",
                (body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(','),body['doc_date']))
        listitem = cur.fetchone()
    return jsonify(listitem)


@app.route('/listcustoverdue', methods=['POST'])
def listcustoverdue():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT code,name_1, max(due_status ) as due_status,sum(credit_overdue) as credit_overdue,
                sum(credit_ondue) as credit_ondue,sum(balance_amount)  as balance_amount
                FROM customer_saletools where area_code=ANY(%s) and logistic_area=ANY(%s) and department_code=ANY(%s) and credit_overdue>0
                group by code,name_1""",(body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(',')))
        listitem = cur.fetchall()
    return jsonify(listitem)


@app.route('/saleday', methods=['POST'])
def saleday():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select to_char(a.doc_date,'DD-MM-YYYY') as doc_date,a.doc_no,a.cust_code,d.name_1,total_amount,
                        (select count(item_code) from ic_trans_detail where doc_no=a.doc_no)::text as countitem,c.name_1 as department,
                        COALESCE(f.name_1,'') as group_main,COALESCE(g.name_1,'') as group_sub,case when inquiry_type=1 then 'ສົດ' else 'ຕິດໜິ້' end as sale_type 
                        ,COALESCE(h.transport_code,'') as transport_code,COALESCE(i.name_1,'') as transport_name
                        from ic_trans a
                        left join erp_side_list b on b.code=a.side_code
                        left join erp_department_list c on c.code=a.department_code
                        left join ar_customer d on d.code=a.cust_code
                        left join ar_customer_detail e on e.ar_code=a.cust_code
                        left join ar_sale_area f on f.code=e.area_code
                        left join ar_logistic_area g on g.code=e.logistic_area
                        left join ic_trans_shipment h on h.doc_no=a.doc_no
                        left join transport_type i on i.code=h.transport_code
                where a.trans_flag in ('44','48') and e.area_code=ANY(%s) and e.logistic_area=ANY(%s) and department_code=ANY(%s) and a.doc_date=(%s) order by a.doc_date DESC""",(body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(','),body['doc_date']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/totalsaleinmonthwithtargetbybu', methods=['POST'])
def totalsaleinmonthwithtargetbybu():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT a.month_year,a.area_code,d.name_1 as area_name,a.logistic_area,e.name_1 as logistic_name,a.department_code,
                c.name_1 as department_name, trim(to_char(targat_amount,'999G999G999G999D99')) as targat_amount,trim(to_char(sale_amount,'999G999G999G999D99')) as total_amount,
                trim(to_char(sale_amount*100/targat_amount,'999G999G999G999D99')) as achives FROM public.saletool_total_sale_month_report a
                left join erp_department_list c on c.code=a.department_code
                left join ar_sale_area d on d.code=a.area_code
                left join ar_logistic_area e on e.code=a.logistic_area
                where a.area_code=ANY(%s) and a.logistic_area=ANY(%s) and a.department_code=ANY(%s) and a.month_year=(%s)""",(body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(','),body['doc_date']))
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/totalsaleinmonthwithtargetbybuhist', methods=['POST'])
def totalsaleinmonthwithtargetbybuhist():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT a.month_year,a.area_code,d.name_1 as area_name,a.logistic_area,e.name_1 as logistic_name,a.department_code,
                c.name_1 as department_name, trim(to_char(targat_amount,'999G999G999G999D99')) as targat_amount,trim(to_char(sale_amount,'999G999G999G999D99')) as total_amount,
                trim(to_char(sale_amount*100/targat_amount,'999G999G999G999D99')) as achives FROM public.saletool_total_sale_month_report a
                left join erp_department_list c on c.code=a.department_code
                left join ar_sale_area d on d.code=a.area_code
                left join ar_logistic_area e on e.code=a.logistic_area
                where a.area_code=ANY(%s) and a.logistic_area=ANY(%s) and a.department_code=ANY(%s)""",(body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(',')))
        listitem = cur.fetchall()
    return jsonify(listitem)
@app.route('/trackinglist/<id>')
def trackinglist(id):
    with getcursor() as cur:
        cur.execute("""select a.doc_no,to_char(a.create_date_time_now,'DD-MM-YYYY HH:MM')  as doc_date,c.doc_no as logistic_no,
            to_char(b.create_date_time_now,'DD-MM-YYYY HH:MM')  as logistic_date,
            d.name_1 as car,e.name_1 as driver,url_img,f.name_1 as sale_code,f.telephone as sale_tel,job_status,total_amount,
            case when c.doc_no isnull then 'ລໍຖ້າຈັດສົ່ງ' when job_status !=4 then 'ກຳລັງຈັດສົ່ງ' else 'ຈັດສົ່ງສຳເລັດ' end as logistic_status
            from ic_trans a
            left join odg_tms_detail b on b.bill_no=a.doc_no
            left join odg_tms c on c.doc_no=b.doc_no
            left join odg_tms_car d on d.code=c.car
            left join odg_tms_driver  e on e.code=c.driver
            left join erp_user f on f.code=a.sale_code
            where a.cust_code=$1""",(id,))
        listitem = cur.fetchall()
    return jsonify(listitem)



@app.route('/allproduct')
def allproduct():
    with getcursor() as cur:
        cur.execute("""select a.code,COALESCE(a.name_1,'') as name_1,COALESCE(unit_cost,'') as unit_cost, COALESCE(b.barcode,'') as barcode,
                    COALESCE(group_main,'') as group_main,COALESCE(c.name_1,'') as main_name,COALESCE(group_sub,'') as group_sub,
                    COALESCE(d.name_1,'') as sub_name,COALESCE(group_sub2,'') as group_sub2,
                    COALESCE(e.name_1,'') as sub_name_2,COALESCE(item_brand,'') as item_brand,COALESCE(average_cost::text,'0') as average_cost,
                    COALESCE(item_category,'') as item_category,COALESCE(f.name_1,'') as cat_name,COALESCE(item_pattern,'') as item_pattern ,
                    COALESCE(g.name_1,'') as pattern_name
                    from ic_inventory  a
                    left join ic_inventory_barcode b on b.ic_code=a.code
                    left join ic_group c on c.code=a.group_main
                    left join ic_group_sub d on d.code=a.group_sub 
                    left join ic_group_sub2 e on e.code=a.group_sub2
                    left join ic_category f on f.code=a.item_category
                    left join ic_pattern g on g.code=a.item_pattern
                    where balance_qty>0 """)
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/productspeci/<id>')
def getallproduct(id):
    with getcursor() as cur:
        cur.execute("""select split_part(name_1,':', 1) as name_1,case when split_part(name_1,':', 2)=' ' then '-' else split_part(name_1,':', 2)end as name_2\
                        from ic_name_short where ic_code=%s order by roworder""",(id,))
        listitem = cur.fetchall()
    return jsonify(listitem)



@app.route('/stock_detail/<id>')
def stock_detail(id):
    with getcursor() as cur:
        cur.execute("""select a.ic_code,a.ic_name,b.name_1 as wh,c.name_1 as sh,balance_qty::int as qty,ic_unit_code from 
                        sml_ic_function_stock_balance_warehouse_location('2099-12-31',%s, '', '') a 
                        left join ic_warehouse b on a.warehouse=b.code left join public.ic_shelf c 
                    on c.code=a.location and c.whcode=a.warehouse where balance_qty>0"""
                    ,(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify(listitem)


@app.route('/groupmain')
def groupmain():
    with getcursor() as cur:
        cur.execute("select code,name_1 from public.ic_group order by code")
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/groupsub/<id>')
def groupsub(id):
    with getcursor() as cur:
        cur.execute("select code,name_1,main_group from ic_group_sub  where main_group=%s order by code",(id,))
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/brand')
def brand():
    with getcursor() as cur:
        cur.execute("select code,name_1 from public.ic_brand")
        listitem = cur.fetchall()
    return jsonify(listitem)
@app.route('/cat')
def cat():
    with getcursor() as cur:
        cur.execute("select code,name_1 from ic_category")
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/saleprice', methods=['POST'])
def saleprice():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select ic_code,from_qty,to_qty,from_date,to_date,cust_group_1,cust_group_2,c.name_1 as cust_group_2_name,TRIM(to_char(sale_price1,'999G999G999G999D99')) as sale_price1,unit_code,
    (select name_1 from erp_currency where code=currency_code) as currency,COALESCE(b.name_1,'') as name_1
    from ic_inventory_price a 
    left join ar_customer b on b.code=a.cust_code
    left join ar_group_sub c on c.code=a.cust_group_2
    where to_date>current_date and cust_group_1=%s and ic_code=%s""",(body['pricegroup'],body['ic_code']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/sale_discount', methods=['POST'])
def sale_discount():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select from_qty,to_qty,unit_code,discount,b.name_1 as main_group,c.name_1 as group_sub,COALESCE(d.name_1,'') as cust_name from ic_inventory_discount a 
    left join ar_group b on b.code=a.cust_group_1
    left join ar_group_sub c on c.code=a.cust_group_2
    left join ar_customer d on d.code=a.cust_code
    where cust_group_1=%s and ic_code=%s""",(body['pricegroup'],body['ic_code']))
        listitem = cur.fetchall()
    return jsonify(listitem)



@app.route('/customerlist', methods=['POST'])
def customerlist():
    body = request.get_json()
    with getcursor() as cur:
        print(body)
        if body['query']=='':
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
                        where area_code=ANY(%s)and logistic_area=ANY(%s)""",
                            (body['area_code'].split(','),body['logistic_area'].split(',')))
        else:
            likedd= "%" + body['query'] + "%"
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
                        where area_code=ANY(%s)and logistic_area=ANY(%s) and (a.code like %s or a.name_1 like %s or telephone like %s ) """,
                            (body['area_code'].split(','),body['logistic_area'].split(','),likedd,likedd,likedd))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/ar_customerdetai/<id>')
def ar_customerdetai(id):
    with getcursor() as cur:
        cur.execute("""
                    select a.code,a.name_1,a.address,c.name_1 as amper,b.name_1 as province,a.telephone,e.name_1 as area_code,
                        f.name_1 as logistic_area,credit_money,credit_day,credit_status,dimension_1,a.line_id,facebook,trade_license,latitude,longitude
                        FROM ar_customer a
                        LEFT JOIN erp_province b on b.code=a.province
                        LEFT JOIN erp_amper c on c.code=a.amper AND c.province=b.code
                        left join ar_customer_detail d on a.code=d.ar_code
                        left join ar_sale_area e on e.code=d.area_code
                        left join ar_logistic_area f on f.code=d.logistic_area
                        where a.code=%s""",(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)


@app.route('/checkovercredit/<id>')
def checkovercredit(id):
    with getcursor() as cur:
        cur.execute("""
                    select ar_code,max(credit_money) as credit_money,sum(balance_amount) as balance_amount,
                    max(credit_money)-sum(balance_amount) as credit,COALESCE(sum(overdue),'0') as overdue ,
                    to_char(credit_day,'dd-MM-yyyy') as credit_day ,(current_date+credit_day)::text as day_credit
                    from overdue_detail where ar_code=%s group by ar_code,credit_day""",(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)


@app.route('/listforapprovebill/<id>')
def listforapprovebill(id):
    with getcursor() as cur:
        cur.execute("""
                    select 
                    to_char(doc_date,'dd-MM-YYYY') as doc_date,doc_no,cust_code,b.name_1 as cust_name,total_amount,a.remark,
                    user_request,remark_2,to_char(doc_date,'dd-MM-YYYY') as credit_date
                    ,credit_day,c.name_1 as sale_name,d.name_1 as request_name,
                    side_code,department_code,(select count(item_code) from ic_trans_detail where doc_no=a.doc_no) as item_count,
                    case when a.doc_format_code in ('EDAC','EDSP','EDPB','EDCE','EDSA') then 'ເກັບເງິນປາຍທາງ' 
                    when a.doc_format_code in ('EIAC','EISP','EIPB','EICE','EISA') then 'ບິນຕິດໜີ້'
                    else 'ປິນເກັບເງິນສົດ' end as bill_type,remark_2,
                    (select json_agg(row) from ( 
                    select item_code,item_name,qty,unit_code,price,discount,sum_amount from ic_trans_detail where doc_no=a.doc_no  ) 
                    row) as list
                    from ic_trans a
                    left join ar_customer b on b.code=a.cust_code 
                    left join erp_user c on c.code=a.sale_code
                    left join erp_user d on d.code=a.user_request
                    where department_code=  ANY(%s) and trans_flag=36 and (user_request !='' or user_request isnull) and approve_status=0""",(id.split(','),))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/approveSaleDocument', methods=['POST'])
def approveSaleDocument():
    body = request.get_json()
    dateTimeObj = datetime.now()
    doc_date = dateTimeObj.strftime("%Y-%m-%d")
    print(body['approve_user'])
    with getcursor() as cur:
        cur.execute("update ic_trans set approve_status=1, user_approve=%s,approve_code=%s,approve_date=%s where doc_no=%s",
    (body['approve_user'],body['approve_user'],doc_date,body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200
@app.route('/notapproveSaleDocument', methods=['POST'])
def notapproveSaleDocument():
    body = request.get_json()
    dateTimeObj = datetime.now()
    doc_date = dateTimeObj.strftime("%Y-%m-%d")
    print(body['approve_user'])
    with getcursor() as cur:
        cur.execute("update ic_trans set approve_status=2,not_approve_1=1, user_approve=%s,approve_code=%s,approve_date=%s where doc_no=%s",
    (body['approve_user'],body['approve_user'],doc_date,body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200






@app.route('/customerdetail', methods=['POST'])
def customerdetail():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT doc_no,to_char(doc_date,'DD-MM-YYYY') as doc_date,to_char(due_date,'DD-MM-YYYY') as due_date, due_status, credit_overdue, credit_ondue, balance_amount, side_name, department_name_1,
    group_main_name, group_sub_name, area_name, logistic_name,'' as appointment_date
    FROM customer_saletools where code=ANY(%s) and area_code=ANY(%s) and logistic_area=ANY(%s) and department_code=ANY(%s)""",
    (body['cust_code'].split(','),body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(',')))
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/sum_creditbyar', methods=['POST'])
def sum_creditbyar():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""SELECT  COALESCE(trim(to_char(sum(credit_overdue),'999G999G999G999D99')),'00.00') as  credit_overdue,COALESCE(trim(to_char(sum(credit_ondue),'999G999G999G999D99')),'00.00') as credit_ondue 
    ,COALESCE(trim(to_char(sum(balance_amount),'999G999G999G999D99')),'00.00') as  balance_amount
    FROM customer_saletools where code=ANY(%s) and area_code=ANY(%s) and logistic_area=ANY(%s) and department_code=ANY(%s)""",
   (body['cust_code'].split(','),body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(',')))
        listitem = cur.fetchone()
    return jsonify(listitem)

@app.route('/salehistory', methods=['POST'])
def salehistory():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select to_char(doc_date,'dd-MM-yyyy') as doc_date,doc_no,trim(to_char(total_amount,'999G999G999G999D99')) as total_amount 
    ,(select count(item_code) from ic_trans_detail where doc_no=a.doc_no ) as item_count from ic_trans a where trans_flag in (44,48) and  cust_code=%sand  department_code=%s order by roworder DESC""",
    (body['cust_code'],body['department_code']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/salehistorydetail/<id>')
def salehistorydetail(id):
    with getcursor() as cur:
        cur.execute("""select item_code,item_name,qty,unit_code from ic_trans_detail where doc_no=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/UserProfile/<id>')
def UserProfile(id):
    with getcursor() as cur:
        cur.execute("""
                        select a.code,a.name_1,title,mobile,b.name_1 as pricegroup,department,
                        (select json_agg(row) from (select code,name_1 from erp_department_list where code=ANY(string_to_array(a.department, ','))) row) as deparment_list ,
                        (select json_agg(row) from (select code,name_1 from erp_side_list  where code=ANY(string_to_array(a.side, ','))) row) as side_list,
                        (select json_agg(row) from (select code,name_1 from ar_sale_area   where code=ANY(string_to_array(a.area_code, ','))) row) as sale_area_list ,
                        (select json_agg(row) from (select code,name_1 from ar_logistic_area   where code=ANY(string_to_array(a.logistic_code, ','))) row) as sale_log_list 
                        from erp_user a
                        left join ar_group b on b.code=a.id_card
        where  a.code=%s""",(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)




@app.route('/trackingdetail/<id>')
def trackingdetail(id):
    with getcursor() as cur:
        cur.execute("""
    select a.doc_no,to_char(a.create_date_time_now,'DD-MM-YYYY HH:MM')  as doc_date,c.doc_no as logistic_no,to_char(b.create_date_time_now,'DD-MM-YYYY HH:MM')  as logistic_date,
    d.name_1 as car,e.name_1 as driver,url_img,f.name_1 as sale_code,f.telephone as sale_tel,c.job_status,e.tel as driver_tel,
    (select json_agg(row) from ( 
    select to_char(create_date_time_now,'DD-MM-YYYY') as doc_date,to_char(create_date_time_now,'HH:MM') as doc_time,'ອອກບິນ' as status,'' as remark from ic_trans where doc_no=a.doc_no
    union all
    select to_char(create_date_time_now,'DD-MM-YYYY') as doc_date,to_char(create_date_time_now,'HH:MM') as doc_time,'ຈັດຖ້ຽວແລ້ວ' as status,'' as remark from odg_tms_detail where recipt_job isnull and bill_no=b.bill_no
    union all 
    select to_char(recipt_job,'DD-MM-YYYY') as doc_date,to_char(recipt_job,'HH:MM') as doc_time,'ຮັບຖ້ຽວ ແລະ ຈັດເຄື່ອງ' as status,'' as remark from odg_tms_detail where recipt_job notnull   and bill_no=b.bill_no
    union all 
    select to_char(sent_start,'DD-MM-YYYY') as doc_date,to_char(sent_start,'HH:MM') as doc_time,'ເລີ່ມຈັດສົ່ງ' as status,'' asremark from odg_tms_detail where sent_start notnull and bill_no=b.bill_no
    union all 
    select to_char(sent_end,'DD-MM-YYYY') as doc_date,to_char(sent_end,'HH:MM') as doc_time ,
    case when status=2 then'ຍົກເລີກຈັດສົ່ງ' else'ຈັດສົ່ງສຳເລັດ'end as status,remark from odg_tms_detail where sent_end   notnull and bill_no=b.bill_no
    ) row) as list
    from ic_trans a
    left join odg_tms_detail b on b.bill_no=a.doc_no
    left join odg_tms c on c.doc_no=b.doc_no
    left join odg_tms_car d on d.code=c.car 
    left join odg_tms_driver  e on e.code=c.driver
    left join erp_user f on f.code=a.sale_code
    where a.doc_no= %s""",(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)

@app.route('/trackingservicedetail/<id>')
def trackingservicedetail(id):
    with getcursor() as cur:
        cur.execute("""
                 select code,name_1,warrunty,issue,issue_2,sn,p_model ,(select json_agg(row) from ( 
        select to_char(time_register,'dd-MM-YYYY') as doc_date, to_char(time_register,'HH:MM') as doc_time,'ຮັບເຄື່ອງສ້ອມ' as status 
            from tb_product where code=a.code and time_register notnull
        union all	
        select to_char(time_check,'dd-MM-YYYY') as doc_date, to_char(time_check,'HH:MM') as doc_time,'ເລີ່ມກວດເຊັກ' as status 
            from tb_product where code=a.code and time_check notnull
        union all	
        select to_char(time_finish_check,'dd-MM-YYYY') as doc_date, to_char(time_finish_check,'HH:MM') as doc_time,'ກວດເຊັກສຳເລັດ' as status 
            from tb_product where code=a.code and time_finish_check notnull
        union all	
        select to_char(qt_start,'dd-MM-YYYY') as doc_date, to_char(qt_start,'HH:MM') as doc_time,'ສະໜີລາຄາ' as status 
            from tb_product where code=a.code and qt_start notnull
        union all	
        select to_char(qt_finish,'dd-MM-YYYY') as doc_date, to_char(qt_finish,'HH:MM') as doc_time,'ສະໜີລາຄາສຳເລັດ' as status 
            from tb_product where code=a.code and qt_finish notnull
        union all	
        select to_char(spare_order,'dd-MM-YYYY') as doc_date, to_char(spare_order,'HH:MM') as doc_time,'ສັ່ງອາໄຫຼ່' as status 
            from tb_product where code=a.code  and spare_order notnull 
        union all	
        select to_char(spare_order_finish,'dd-MM-YYYY') as doc_date, to_char(spare_order_finish,'HH:MM') as doc_time,'ອາໄຫຼ່ມາຮອດ' as status 
            from tb_product where code=a.code and spare_order_finish notnull
        union all	
        select to_char(spare_reg,'dd-MM-YYYY') as doc_date, to_char(spare_reg,'HH:MM') as doc_time,'ຂໍເປິກອາໄຫຼ່' as status 
            from tb_product where code=a.code and spare_reg notnull
        union all	
        select to_char(spare_finish,'dd-MM-YYYY') as doc_date, to_char(spare_finish,'HH:MM') as doc_time,'ເປິກອາໄຫຼ່' as status 
            from tb_product where code=a.code and spare_finish notnull
        union all	
        select to_char(time_repair,'dd-MM-YYYY') as doc_date, to_char(time_repair,'HH:MM') as doc_time,'ເລີ່ມສ້ອມແປງ' as status 
            from tb_product where code=a.code and time_repair notnull
        union all	
        select to_char(time_finish_repair,'dd-MM-YYYY') as doc_date, to_char(time_finish_repair,'HH:MM') as doc_time,'ສ້ອມແປງສຳເລັດ' as status 
            from tb_product where code=a.code and time_finish_repair notnull
        union all
        select to_char(return_complete,'dd-MM-YYYY') as doc_date, to_char(return_complete,'HH:MM') as doc_time,'ສົ່ງຄືນສຳເລັດ' as status 
            from tb_product where code=a.code and return_complete notnull
        ) row) as list from tb_product a where  code= %s""",(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)




@app.post("/saveorder")
def saveorder():
    body = request.get_json()

 
    doc_code=''
    if body['department_code'] in ('2021','2022,2023,2024') and body['trans_type']=='1':
        doc_code='ESAC'
    elif body['department_code'] in ('2021','2022,2023,2024') and body['trans_type']=='2':
        doc_code='EIAC'
    elif body['department_code'] in ('2021','2022,2023,2024') and body['trans_type']=='3':
        doc_code='EDAC'
    elif body['department_code'] in ('2011','2012,2013,2014') and body['trans_type']=='1':
        doc_code='ESCE'
    elif body['department_code'] in ('2011','2012,2013,2014') and body['trans_type']=='2':
        doc_code='EICE'
    elif body['department_code'] in ('2011','2012,2013,2014') and body['trans_type']=='3':
        doc_code='E4CE'
    elif body['department_code'] in ('2031','2032,2033,2034') and body['trans_type']=='1':
        doc_code='ESPB'
    elif body['department_code'] in ('2031','2032,2033,2034') and body['trans_type']=='2':
        doc_code='EIPB'
    elif body['department_code'] in ('2031','2032,2033,2034') and body['trans_type']=='3':
        doc_code='E4PB'
    elif body['department_code'] in ('2041','2042,2043,2044') and body['trans_type']=='1':
        doc_code='ESSP'
    elif body['department_code'] in ('2041','2042,2043,2044') and body['trans_type']=='2':
        doc_code='EISP'
    elif body['department_code'] in ('2041','2042,2043,2044') and body['trans_type']=='3':
        doc_code='E4SP'
    elif body['department_code'] in ('2041','2042,2043,2044') and body['trans_type']=='1':
        doc_code='ESSP'
    elif body['department_code'] in ('2041','2042,2043,2044') and body['trans_type']=='2':
        doc_code='EISP'
    elif body['department_code'] in ('2041','2042,2043,2044') and body['trans_type']=='3':
        doc_code='E4SP'
    doc_no =getDocno(doc_code)
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        doc_date = dateTimeObj.strftime("%Y-%m-%d")
        doc_time = dateTimeObj.strftime("%H:%M")
        # save to sml ic_trans_detail
        for item in body['bill']:
            sql_detail = """insert into ic_trans_detail( 
            trans_type,trans_flag,doc_date,doc_no,cust_code,item_code,item_name,unit_code,qty,price,discount,
            sum_amount,branch_code,wh_code,shelf_code,calc_flag,doc_time,inquiry_type,stand_value,divide_value,doc_date_calc,doc_time_calc,sum_of_cost,discount_amount,price_2,sum_amount_2,item_code_main,remark )
            values(2,36,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1,1,%s,%s,%s,%s,%s,%s,%s,%s)"""
            data_to_detail = (doc_date, doc_no,body['cust_code'],item['item_code'], item['item_name'], item['unit_code'], item['qty'],
                              item['price'], item['discount'],item['sum_amount'], '00',body['ic_wht'], body['ic_shelf'],-1, doc_time, body['bill_type'],doc_date,doc_time,
                               item['average_cost'],item['discount_amount'],item['price'],item['sum_amount'],item['item_main_code'],item['product_type'] )
            cur.execute(sql_detail, data_to_detail)
            # save to sml ic_trans
        sql = """insert into ic_trans(trans_type,trans_flag,doc_date,doc_no,vat_type,cust_code,branch_code,currency_code,total_value,total_amount,doc_time,doc_format_code,creator_code,total_amount_2,total_value_2,inquiry_type,
        sale_code,side_code,department_code,user_request,remark,remark_2,credit_day,credit_date )
        values(2,36,%s,%s,2,%s,'00','01',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        datatotrand = (doc_date, doc_no,body['cust_code'],body['total_amount'], body['total_amount'],doc_time,doc_code,'', body['total_amount'],body['total_amount'],body['bill_type'],body['sale_code'],
                       body['side_code'],body['department_code'],body['user_request'],body['remark'],body['discount_request'],body['credit_day'],datetime.strptime(body['credit_date'], "%d-%m-%Y").strftime("%Y-%m-%d"))
        cur.execute(sql, datatotrand)
    return body,200




@app.route('/saleorderList', methods=['POST'])
def saleorderList():
    body = request.get_json()
    with getcursor() as cur:
        cur.execute("""select to_char(doc_date,'DD-MM-YYYY') as doc_date,doc_no,cust_code,d.name_1,total_amount,
                (select count(item_code) from ic_trans_detail where doc_no=a.doc_no) as countitem,c.name_1 as department,
                f.name_1 as group_main,g.name_1 as group_sub,case when inquiry_type=1 then 'ສົດ' else 'ຕິດໜິ້' end as sale_type,
                    case when used_status=0 then 'ລໍຖ້າອອກບິນ'when used_status=1 then 'ອອກບິນແລ້ວ' else 'ຍົກເລີກ' end as status,used_status
                    from ic_trans a
                left join erp_side_list b on b.code=a.side_code
                left join erp_department_list c on c.code=a.department_code
                left join ar_customer d on d.code=a.cust_code
                left join ar_customer_detail e on e.ar_code=a.cust_code
                left join ar_sale_area f on f.code=e.area_code
                left join ar_logistic_area g on g.code=e.logistic_area
                where trans_flag = '36' and e.area_code=ANY(%s) and logistic_area=ANY(%s) and department_code=ANY(%s) order by doc_date DESC""",
                (body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(',')))
        listitem = cur.fetchall()
        return jsonify({'list':listitem})




@app.route('/saleorderlistbycust', methods=['POST'])
def saleorderlistbycust():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("""select to_char(doc_date,'DD-MM-YYYY') as doc_date,doc_no,cust_code,d.name_1,total_amount,
                (select count(item_code) from ic_trans_detail where doc_no=a.doc_no) as countitem,c.name_1 as department,
                f.name_1 as group_main,g.name_1 as group_sub,case when inquiry_type=1 then 'ສົດ' else 'ຕິດໜິ້' end as sale_type,
                    case when used_status=0 then 'ລໍຖ້າອອກບິນ'when used_status=1 then 'ອອກບິນແລ້ວ' else 'ຍົກເລີກ' end as status,used_status
                      from ic_trans a
                left join erp_side_list b on b.code=a.side_code
                left join erp_department_list c on c.code=a.department_code
                left join ar_customer d on d.code=a.cust_code
                left join ar_customer_detail e on e.ar_code=a.cust_code
                left join ar_sale_area f on f.code=e.area_code
                left join ar_logistic_area g on g.code=e.logistic_area
                where trans_flag = '36' and e.area_code=ANY(%s) and logistic_area=ANY(%s) and department_code=ANY(%s) and cust_code=%s order by doc_date DESC""",
                (body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(','),body['cust_code']))
        listitem = cur.fetchall()
        return jsonify({'list':listitem})

@app.route('/saleoderdetail/<id>')
def saleoderdetail(id):
    with getcursor() as cur:
        cur.execute("""select item_code,item_name,qty,unit_code,price,discount,sum_amount,remark from ic_trans_detail where doc_no=%s order by remark DESC""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/departmentsale/<id>')
def departmentsale(id):
    with getcursor() as cur:
        cur.execute("""select count(code) as cc from erp_department_list where code =ANY(%s)""",(id.split(','),))
        listitem = cur.fetchone()
        print(listitem)
    return {'count':listitem['cc']},200


@app.route('/departmentsalelist/<id>')
def departmentsalelist(id):
    with getcursor() as cur:
        cur.execute("""select code,name_1 from erp_department_list where code =ANY(%s)""",(id.split(','),))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/saleorderlistdate', methods=['POST'])
def saleorderlistdate():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("""select to_char(doc_date,'DD-MM-YYYY') as doc_date,doc_no,cust_code,d.name_1,total_amount,
                (select count(item_code) from ic_trans_detail where doc_no=a.doc_no) as countitem,c.name_1 as department,
                f.name_1 as group_main,g.name_1 as group_sub,case when inquiry_type=1 then 'ສົດ' else 'ຕິດໜິ້' end as sale_type,
                    case when used_status=0 then 'ລໍຖ້າອອກບິນ'when used_status=1 then 'ອອກບິນແລ້ວ' else 'ຍົກເລີກ' end as status,used_status
                      from ic_trans a
                left join erp_side_list b on b.code=a.side_code
                left join erp_department_list c on c.code=a.department_code
                left join ar_customer d on d.code=a.cust_code
                left join ar_customer_detail e on e.ar_code=a.cust_code
                left join ar_sale_area f on f.code=e.area_code
                left join ar_logistic_area g on g.code=e.logistic_area
                where trans_flag = '36' and e.area_code=ANY(%s) and logistic_area=ANY(%s) and department_code=ANY(%s) and doc_date=%s order by doc_date DESC""",
                (body['area_code'].split(','),body['logistic_area'].split(','),body['department_code'].split(','),body['doc_date']))
        listitem = cur.fetchall()
        return jsonify({'list':listitem})

@app.route('/deleteorder/<id>')
def deleteorder(id):
    with getcursor() as cur:
        print(id)
        cur.execute("delete from ic_trans_detail where doc_no=%s",(id,))
        cur.execute("delete from ic_trans where doc_no=%s",(id,))
    return  jsonify({'status':'complete'})


def getDocno(id):
    with getcursor() as cur:
        dateTimeObj = datetime.now()
        timestampStr = dateTimeObj.strftime("%Y%m")
        # doc_no
        cur.execute("""select  COALESCE(max(substring(doc_no,5)),'0')::bigint as doc_no from ic_trans where trans_flag=36
                    and doc_format_code=%s and to_char(doc_date,'YYYY-MM')=to_char(current_date,'YYYY-MM')""",(id,))
        bil_no = cur.fetchone()
        print(bil_no)
        if bil_no['doc_no']==0:
            doc_no = id+timestampStr+'00001'
        else:
            doc = bil_no['doc_no']
            doc_no =id+str(1 +doc)
        return doc_no
    



@app.route('/saleoderpdf/<id>')
def saleoderpdf(id):
    with getcursor() as cur:
        cur.execute("""
                    select doc_no,to_char(doc_date,'dd-MM-YYYY') as doc_date,cust_code,b.name_1 as cust_name,b.address,b.telephone,trim(to_char(total_value,'999G999G999G999D99')) as total_value, 
                    trim(to_char(total_amount,'999G999G999G999D99'))  as total_amount,sale_code,c.name_1 as sale_name,vat_rate,trans_type,vat_type,credit_day,currency_code,a.remark,credit_date,trim(to_char(total_vat_value,'999G999G999G999D99')) as total_vat_value,
                        (select json_agg(row) from ( 
                        select doc_no,item_code,item_name,qty,unit_code,trim(to_char(price,'999G999G999G999D99')) as price,trim(to_char(sum_amount,'999G999G999G999D99')) as sum_amount from ic_trans_detail where doc_no=a.doc_no order by roworder ASC) 
                        row) as list
                        from  ic_trans a 
                        left join ar_customer b on b.code=a.cust_code
                        left join erp_user c on c.code=a.sale_code
                     where doc_no=%s""",(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)


@app.route('/saverouteplanSale', methods=['POST'])
def saverouteplanSale():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        cur.execute("select (coalesce(max( doc_no::int),(to_char(current_date,'YYYY')||'00000')::int)+1)::text as code  from  odg_route_plan")
        data = cur.fetchone() 
        doc_no=data['code']
        cur.execute("""INSERT INTO odg_route_plan(doc_no, doc_date, sale_code, estimate_start, estimate_finish, creator_code, bu,area_code, logistic_area)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s);""",
                        (doc_no,body['doc_date'],body['sale_code'],body['from_date_est'],body['to_date_est'],body['creator_code'],body['bu'],body['area_code'],body['logistic_area']))
        for item in body['bill']:
            # PAY
            cur.execute("""INSERT INTO odg_route_plan_detail(doc_no, doc_date, cust_code, sale_code, area_code, logistic_area)
                        VALUES (%s,%s,%s,%s,%s,%s)""",
                        (doc_no,body['doc_date'],item['cust_code'],body['sale_code'],item['area_code'], item['logistic_area'] ))
    return 'complete',200

@app.route('/sale_route_plan', methods=['POST'])
def sale_route_plan():
    body = request.get_json()
    print(body['year_part'])
    with getcursor() as cur:
        cur.execute("""SELECT  doc_no,to_char(doc_date,'dd-MM-yyyy') as  doc_date, sale_code, approve_status, approve_date, approve_user, 
                       coalesce(to_char(estimate_start,'dd-MM-yyyy'),'') as estimate_start,to_char(estimate_finish,'dd-MM-yyyy') as  estimate_finish, 
                        coalesce(to_char(start_plan,'dd-MM-yyyy HH24:MI'),'') as start_plan,coalesce(to_char(finish_plan,'dd-MM-yyyy HH24:MI'),'') as finish_plan, creator_code,e.name_1 as creator, a.area_code,c.name_1 as area_name, 
                        a.logistic_area,d.name_1 as logistic_name, car, driver, a.status, a.bu,b.name_1 as bu_name,
                    case when start_plan isnull then 'ລໍຖ້າເລີ່ມແຜນ'  when finish_plan isnull then 'ກຳລັງດຳເນີມຕາມແຜນ' else 'ສຳເລັດ' end as route_plan_status 
                        FROM odg_route_plan a 
                        left join odg_bu b on b.code=a.bu
                        left join ar_sale_area c on c.code=a.area_code
                        left join ar_logistic_area d on d.code=a.logistic_area
                        left join erp_user e on e.code=a.creator_code
where to_char(estimate_start,'MM-YYYY')=%s and a.bu=%s and sale_code=%s""",(body['year_part'],body['bu'],body['sale_code']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/sale_route_plan_detail/<id>')
def sale_route_plan_detail(id):
    with getcursor() as cur:
        cur.execute("""SELECT a.roworder, doc_no, cust_code,e.name_1 as cust_name,e.address,
                        coalesce(i.name_1,'')||'-'||coalesce(h.name_1,'')||'-'||coalesce(g.name_1,'') as address2,a.sale_code,
                        a.area_code,b.name_1 as area_name,a.logistic_area,c.name_1 as logistic_name 
                        ,latlng,latitude||','||longitude as cust_latlng,psi,crm,
                        coalesce(to_char(checkin_time,'dd-MM-yyyy HH24:MI'),'') as checkin_time,
                        coalesce(to_char(checkout_time,'dd-MM-yyyy HH24:MI'),'') as checkout_time, a.status,
                        longitude::int,
                        trim(to_char((select total_amount from ic_trans where cust_code=a.cust_code and trans_flag=44 and last_status=0 order by roworder limit 1),'999G999G999G999D99')) as total_amount,
                        trim(to_char((select total_amount from cb_trans where ap_ar_code=a.cust_code and trans_flag in(44,239) order by roworder limit 1),'999G999G999G999D99')) as payment,
                            credit_status
                        FROM odg_route_plan_detail a
                        left join ar_sale_area b on b.code=a.area_code
                        left join ar_logistic_area c on c.code=a.logistic_area
                        left join erp_user d on d.code=a.sale_code
                        left join ar_customer e on e.code=a.cust_code
                        left join ar_customer_detail f on f.ar_code=a.cust_code
                        left join erp_province g on g.code=e.province
                        left join erp_amper h on h.code=e.amper and h.province=e.province
                        left join erp_tambon i on i.code=e.amper and h.province=e.province and i.code=e.tambon
                    where doc_no=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/start_route_plan/<id>')
def start_route_plan(id):
    with getcursor() as cur:
        cur.execute("UPDATE odg_route_plan SET  start_plan=LOCALTIMESTAMP(0) WHERE doc_no=%s",(id,))
    return  jsonify({'status':'complete'})

@app.route('/finish_route_plan/<id>')
def finish_route_plan(id):
    with getcursor() as cur:
        cur.execute("UPDATE odg_route_plan SET  finish_plan=LOCALTIMESTAMP(0) WHERE doc_no=%s",(id,))
    return  jsonify({'status':'complete'})



@app.route('/check_in_customer', methods=['POST'])
def check_in_customer():
    body = request.get_json()
    print(body['roworder'])
    with getcursor() as cur:

        cur.execute("""INSERT INTO odg_callcard_checkin(route_id, doc_date, cust_code, sale_code, lat,lng, pic1, pic2, pic3, pic4, pic5,time_in)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);""",
                        (body['route_id'],body['doc_date'],body['cust_code'],body['sale_code'],body['lat'],body['lng'],body['pic1'],body['pic2'],
                         body['pic3'],body['pic4'],body['pic5'],body['time_in']))
        cur.execute("update odg_route_plan_detail set checkin_time=LOCALTIMESTAMP(0) where roworder::text=%s",(str(body['roworder'],),))
    return jsonify({
        "status":"complete"
    }),200


@app.route('/check_out_customer/<id>')
def start_check_out_customerroute_plan(id):
    with getcursor() as cur:
        cur.execute("update odg_route_plan_detail set checkout_time=LOCALTIMESTAMP(0) where roworder::text=%s",(id,))
    return  jsonify({'status':'complete'})