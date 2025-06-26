
from flask import Flask,render_template,jsonify,request
import psycopg2
import requests
from app import app
from datetime import datetime, timedelta
from flask import request, jsonify
import jwt
from psycopg2.extras import RealDictCursor
# Admin
from flask import request, jsonify
import bcrypt
# import jwt
from datetime import datetime, timedelta
import traceback

def get_connection():
    return psycopg2.connect(
        dbname="odg_test",
        user="postgres",
        password="od@2022",
        host="183.182.125.245",
        cursor_factory=RealDictCursor
    )



SECRET_KEY = "your-secret"
@app.route('/api/pos/login', methods=['POST'])
def login_po():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    try:
        cur.execute("BEGIN")

        sql = """
            SELECT a.code, a.name_1, point_balance, c.name_1 AS group_name, discount
            FROM ar_customer a 
            LEFT JOIN ar_customer_detail b ON b.ar_code = a.code 
            LEFT JOIN ar_group_sub c ON c.code = b.group_sub_1
            WHERE a.code = %s AND password = %s
        """
        cur.execute(sql, (username, password))
        row = cur.fetchone()

        if row:
            payload = {
                "user_code": row["code"],
                "exp": datetime.utcnow() + timedelta(days=1)
            }
            token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

            conn.commit()
            return jsonify({
                "success": True,
                "token": token,
                "user": row
            })
        else:
            conn.rollback()
            return jsonify({"success": False, "message": "Invalid credentials"}), 401

    except Exception as e:
        conn.rollback()
        print(e)
        return jsonify({"success": False, "error": str(e)}), 500
    finally:
        cur.close()
        conn.close()

@app.route('/auth/line-callback', methods=['POST'])
def line_callback():
    code = request.json['code']
    token_res = requests.post('https://api.line.me/oauth2/v2.1/token', data={
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': 'http://localhost:80/line-callback',
        'client_id': "U389fbb55581ed930d73761ace9e27d82",
        'client_secret': "daad5d24926817b1b72cf57cdd47bbdd"
    }, headers={'Content-Type': 'application/x-www-form-urlencoded'})

    access_token = token_res.json()['access_token']

    profile_res = requests.get(
        'https://api.line.me/v2/profile',
        headers={'Authorization': f'Bearer {access_token}'}
    )

    profile = profile_res.json()
    return jsonify({
        'name': profile['displayName'],
        'line_id': profile['userId'],
        'picture': profile.get('pictureUrl'),
        'points': 500  # ແທນເປັນຄະແນນຈາກລະບົບທ່ານ
    })

@app.route('/api/pos/products')
def api_pos_stk():
    page = int(request.args.get('page', 1))
    search = request.args.get('search', '')
    category = request.args.get('category')  # ✅ filter by category
    per_page = 10
    offset = (page - 1) * per_page

    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    try:
        sql = """
        SELECT a.ic_code, ic_name, (a.balance_qty::int)::text AS balance_qty,
               ic_unit_code, b.average_cost, COALESCE(c.barcode,'') as barcode,
               item_brand, b.average_cost::text as average_cost,
               f.name_1 as item_cat_name,
               (SELECT url_image FROM product_image 
                WHERE ic_code = a.ic_code AND line_number = 1) as url_image,
               COALESCE((SELECT sale_price1 FROM ic_inventory_price 
                         WHERE current_date BETWEEN from_date AND to_date 
                         AND currency_code ='02' 
                         AND ic_code=a.ic_code 
                         AND unit_code=a.ic_unit_code 
                         AND cust_group_1='101'
                         ORDER BY roworder DESC LIMIT 1), 0) as sale_price,
               have_point
        FROM sml_ic_function_stock_balance_warehouse_location('2099-12-31', '', '1102', '110201') a
        LEFT JOIN ic_inventory b ON b.code = a.ic_code
        LEFT JOIN ic_inventory_barcode c ON c.ic_code = b.code
        LEFT JOIN ic_inventory_detail d ON d.ic_code = a.ic_code
        LEFT JOIN ic_category f ON f.code = b.item_category
        WHERE a.balance_qty > 0 
          AND group_main IN ('11')
          AND (
            ic_name ILIKE %s OR 
            a.ic_code ILIKE %s
          )
        """

        params = [f"%{search}%", f"%{search}%"]

        # ✅ filter by category if provided
        if category and category.lower() != 'all':
            sql += " AND f.name_1 = %s"
            params.append(category)

        sql += " ORDER BY a.ic_code LIMIT %s OFFSET %s"
        params.extend([per_page, offset])

        cur.execute(sql, params)
        result = cur.fetchall()

        return jsonify({'success': True, 'list': result})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/category')
def api_pos_category():
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""select f.name_1,count(a.ic_code)
                        from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '','1102','110201') a
                        left join ic_inventory b on b.code=a.ic_code
                        left join ic_inventory_barcode c on c.ic_code=b.code
                        left join ic_group d on d.code=b.group_main
                        left join ic_group_sub e on e.code=b.group_sub
                        left join ic_category f on f.code=b.item_category 
                        where a.balance_qty>0 and group_main in ('11') and f.name_1 not in('ຂອງແຖມ')
                        group by f.name_1
                    """)
        
        result = cur.fetchall()
        return jsonify({'list': result})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/docno')
def pos_api_doc_no():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    try:
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("SELECT  max(SUBSTRING(doc_no,4)) as doc_no FROM ic_trans where doc_format_code like 'POM'")
        data = cur.fetchone() 
        if data['doc_no']==None:
            doc_no='POM'+str(get_docmonth+'00001')
        else:
            print(data['doc_no'])
            doc_no='POM'+str(int(data['doc_no'])+1)
        return jsonify({'doc_no': doc_no})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()

@app.route('/api/pos/exchange_rate')
def pos_api_exchange_rate():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    try:
        cur.execute("select exchange_rate_present from public.erp_currency where code='02'")

        result = cur.fetchone()
        return jsonify({'rate': result['exchange_rate_present']})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/posbilling', methods=['POST'])
def pos_savebill_api():
    body = request.get_json()
    conn = get_connection()
    cur = conn.cursor()
    print(body)
    trans_flag='44'
    print(body['payment_methods'])
    if body['payment_methods']=='cash':
        trans_flag='34'
    print(trans_flag)
    try:
        # ✅ Start transaction explicitly
        cur.execute("BEGIN")
        dateTimeObj = datetime.now()
        doc_date = dateTimeObj.strftime("%Y-%m-%d")
        doc_time = dateTimeObj.strftime("%H:%M")
        send_type=0
        if body['receiveMethod']=='delivery':
            send_type='1'
        # save to sml ic_trans
        sql = """insert into ic_trans(doc_ref,trans_type,trans_flag,doc_date,doc_no,vat_type,cust_code,branch_code,currency_code,total_value,total_amount,doc_time,doc_format_code,creator_code,total_amount_2,total_value_2,inquiry_type,
        sale_code,side_code,department_code,discount_word,sum_point,send_type,remark_4)
        values(%s,2,%s,%s,%s,2,%s,'00','01',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        datatotrand = (body['doc_ref'],trans_flag,doc_date, body['doc_no'],body['cust_code'],body['total_amount'], body['total_amount'],doc_time,'POM',body['sale_code'], body['total_amount_2'],body['total_amount_2'],'1',body['sale_code'],
                       body['side_code'],body['department_code'], body['discount'],body['point'],send_type,body['payment_methods'])
        cur.execute(sql, datatotrand)
        # save to sml ic_trans_detail
        for item in body['bill']:
            sql_detail = """insert into ic_trans_detail(
            trans_type,trans_flag,doc_date,doc_no,cust_code,item_code,item_name,unit_code,qty,price,discount,
            sum_amount,branch_code,wh_code,shelf_code,calc_flag,doc_time,inquiry_type,stand_value,divide_value,doc_date_calc,doc_time_calc,sum_of_cost,discount_amount,discount_amount_2,price_2,sum_amount_2,item_code_main,remark,doc_ref )
            values(2,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1,1,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            data_to_detail = (trans_flag,doc_date, body['doc_no'],body['cust_code'],item['item_code'], item['item_name'], item['unit_code'], item['qty'],
                              item['price'], item['discount'],item['sum_amount'], '00',body['wh_code'], body['sh_code'],-1, doc_time,'1',doc_date,doc_time,
                               item['average_cost'],item['discount_amount'],item['discount_amount_2'],item['price_2'],item['sum_amount_2'],item['item_main_code'],item['product_type'],body['doc_ref'])
            cur.execute(sql_detail, data_to_detail)
        if body['payment_methods'] !='cash':
            sql_h="""
                insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,total_amount,total_net_amount,tranfer_amount,total_amount_pay,ap_ar_code,pay_type,doc_format_code)
                values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            cur.execute(sql_h, (2,44,body['doc_date'],body['doc_no'],body["total_amount"],body["total_amount"],body["total_amount"],body["total_amount"],body["cust_code"],1,'POM'))
            cur.execute("""insert into cb_trans_detail(trans_type,trans_flag,doc_date,doc_no,trans_number,bank_code,bank_branch,amount,chq_due_date,doc_type,currency_code,sum_amount_2)
                            values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (2,44,body['doc_date'],body["doc_no"],"1010201","1010201",'BCEL01',body["total_amount_2"],body['doc_date'],1,'02',body["total_amount"])) 
            cur.execute('update ar_customer set point_balance=point_balance+%s where code=%s', (body['point'],body['cust_code'],))
        # ✅ Commit if all succeed
        conn.commit()
        return jsonify({'success': True, 'message': 'Transaction committed'})
    
    except Exception as e:
        # ❌ Rollback on failure
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/countpending/<cust_code>')
def pos_api_countpending(cust_code):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    print(cust_code)
    try:
        cur.execute("select count(doc_no) as item_count from ic_trans where doc_format_code='POM' and trans_flag='34' and cust_code=%s",(cust_code,))
        result = cur.fetchone()
        return jsonify({'count': result['item_count']})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/pending-orders/<cust_code>')
def pos_api_listpending(cust_code):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    print(cust_code)
    try:
        cur.execute("""select doc_ref,doc_no,cust_code,
                        case when trans_flag='44' then 'ຊຳລະເງິນແລ້ວ' else 'ລໍຖ້າຊຳລະ' end as status,
                        (select name_1 from ar_customer where code=a.cust_code) as cust_name,to_char(doc_date,'dd-MM-yyyy') as doc_date,
                        (select sum(price_2) from ic_trans_detail where doc_no=a.doc_no) as total_amount,(select sum(discount_amount_2) from ic_trans_detail where doc_no=a.doc_no) as discount,total_amount_2,total_amount as bath_amount,discount_word,sum_point,
                        (select count(item_code) from ic_trans_detail where doc_no=a.doc_no) as item_count,case when send_type=0 then 'ຮັບເອງ' else 'ຈັດສົ່ງໃຫ້' end as sent,
                        case when remark_4='cash' then 'ຈ່າຍສົດ' else 'ໂອນ' end as payment,
                        (select json_agg(row) from ( 
                        SELECT  item_code,item_name,qty,unit_code,remark FROM ic_trans_detail where doc_no=a.doc_no order by roworder ASC) row) as list
                        from ic_trans a where doc_format_code='POM' and  cust_code=%s""",(cust_code,))
        result = cur.fetchall()
        print(result)
        return jsonify({'data': result})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()






SECRET_KEY = "your-secret-key"
@app.route('/api/pos/admin_login', methods=['POST'])
def admin_login():
    data = request.json
    print(data)
    usercode = data.get('usercode')
    password = data.get('password')
    
    try:
        conn = get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # 👇 Query รหัสผ่านที่ถูกเข้ารหัสไว้
        cur.execute("SELECT code,name_1,telephone as role,ic_wht,branch_code FROM erp_user WHERE code = %s and password=%s", (usercode,password))
        user = cur.fetchone()
        token = jwt.encode({
            'usercode': user['code'],
            'role': user['role'],  # หรือชื่อ field ที่มีใน DB
            'exp': datetime.utcnow() + timedelta(hours=1)
        }, SECRET_KEY, algorithm='HS256')

        return jsonify({
            'token': token,
            'user':user
        })

    except Exception as e:
        print(e)
        return jsonify({'message': 'Internal server error', 'error': str(e)}), 500
    
@app.route('/api/pos/pending-orders-all')
def pos_api_listpending_all():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("""select doc_ref,doc_no,cust_code,
                        case when trans_flag='44' then 'ຊຳລະເງິນແລ້ວ' else 'ລໍຖ້າຊຳລະ' end as process,
                        (select name_1 from ar_customer where code=a.cust_code) as cust_name,to_char(doc_date,'dd-MM-yyyy') as doc_date,
                        (select sum(price_2) from ic_trans_detail where doc_no=a.doc_no) as total_amount,(select sum(discount_amount_2) from ic_trans_detail where doc_no=a.doc_no) as discount,total_amount_2,total_amount as bath_amount,discount_word,sum_point,
                        (select count(item_code) from ic_trans_detail where doc_no=a.doc_no) as item_count,case when send_type=0 then 'ຮັບເອງ' else 'ຈັດສົ່ງໃຫ້' end as sent,
                        case when remark_4='cash' then 'ຈ່າຍສົດ' else 'ໂອນ' end as payment,
                        (select json_agg(row) from ( 
                        SELECT  item_code,item_name,qty,unit_code,remark FROM ic_trans_detail where doc_no=a.doc_no order by roworder ASC) row) as list
                        from ic_trans a where doc_format_code='POM' """)
        result = cur.fetchall()
        print(result)
        return jsonify({'data': result})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/categorybysale', methods=['POST'])
def api_pos_categorybysale():
    body = request.get_json()
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""select f.name_1,count(a.ic_code)
                        from sml_ic_function_stock_balance_warehouse_location('2099-12-31', '',%s,%s) a
                        left join ic_inventory b on b.code=a.ic_code
                        left join ic_inventory_barcode c on c.ic_code=b.code
                        left join ic_group d on d.code=b.group_main
                        left join ic_group_sub e on e.code=b.group_sub
                        left join ic_category f on f.code=b.item_category 
                        where a.balance_qty>0 and group_main in ('11') and f.name_1 not in('ຂອງແຖມ') 
                        group by f.name_1
                    """,(body['wh_code'],body['sh_code']))
        
        result = cur.fetchall()
        return jsonify({'list': result})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/warehouse')
def pos_api_warehouse():
    whcode = request.args.get('whcode')
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""select code,name_1,(select json_agg(row) from ( 
                        SELECT  code,name_1 FROM ic_shelf where whcode=a.code order by roworder ASC) row) as list
                        from ic_warehouse a   where code=ANY(%s)
            """,(whcode.split(','),))
        listitem = cur.fetchall()
        print(listitem)
        return jsonify({'list': listitem})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/productbysale', methods=['POST'])
def api_pos_productbysale():
    body = request.get_json()
    print(body)
    # ✅ ดึงค่าจาก body
    page = int(body.get('page', 1))
    per_page = int(body.get('per_page', 20))
    search = body.get('search', '')
    category = body.get('category', None)
    wh_code = body.get('wh_code', '')
    sh_code = body.get('sh_code', '')

    offset = (page - 1) * per_page

    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    try:
        sql = """
        SELECT a.ic_code, ic_name, (a.balance_qty::int)::text AS balance_qty,
               ic_unit_code, b.average_cost, COALESCE(c.barcode,'') as barcode,
               item_brand, b.average_cost::text as average_cost,
               f.name_1 as item_cat_name,
               (SELECT url_image FROM product_image 
                WHERE ic_code = a.ic_code AND line_number = 1) as url_image,
               COALESCE((SELECT sale_price1 FROM ic_inventory_price 
                         WHERE current_date BETWEEN from_date AND to_date 
                         AND currency_code ='02' 
                         AND ic_code=a.ic_code 
                         AND unit_code=a.ic_unit_code 
                         AND cust_group_1='101'
                         ORDER BY roworder DESC LIMIT 1), 0) as sale_price,
               have_point
        FROM sml_ic_function_stock_balance_warehouse_location('2099-12-31', '', %s, %s) a
        LEFT JOIN ic_inventory b ON b.code = a.ic_code
        LEFT JOIN ic_inventory_barcode c ON c.ic_code = b.code
        LEFT JOIN ic_inventory_detail d ON d.ic_code = a.ic_code
        LEFT JOIN ic_category f ON f.code = b.item_category
        WHERE a.balance_qty > 0 
          AND group_main IN ('11')
          AND (
            ic_name ILIKE %s OR 
            a.ic_code ILIKE %s
          )
        """

        params = [wh_code, sh_code, f"%{search}%", f"%{search}%"]

        # ✅ filter by category
        if category and category.lower() != 'all':
            sql += " AND f.name_1 = %s"
            params.append(category)

        sql += " ORDER BY a.ic_code LIMIT %s OFFSET %s"
        params.extend([per_page, offset])

        cur.execute(sql, params)
        result = cur.fetchall()

        return jsonify({'success': True, 'list': result})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/customerlist')
def pos_api_customer():
    conn = get_connection()
    cur = conn.cursor()
    try:
        search = request.args.get('search', '').strip()
        params = []

        search_clause = ""
        if search:
            search_clause = "AND (a.code ILIKE %s OR a.name_1 ILIKE %s)"
            like_str = f"%{search}%"
            params.extend([like_str, like_str])

        # ✅ STEP 1: Load customer data (เร็ว)
        query_customers = f"""
                         SELECT 
                            a.code AS cust_code, 
                            a.name_1 AS cust_name, 
                            a.point_balance, 
                            c.name_1 AS member_level, 
                            b.group_sub_1, 
                        c.discount
                            FROM ar_customer a
                            LEFT JOIN ar_customer_detail b ON b.ar_code = a.code
                            LEFT JOIN ar_group_sub c ON c.code = b.group_sub_1
                            WHERE reg_group = 'member' 
                            {search_clause} ORDER BY a.name_1 LIMIT 10"""
        cur.execute(query_customers, params)
        rows = cur.fetchall()

        return jsonify({'list': rows})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()




@app.route('/api/pos/orders-statsbysale/<id>')
def pos_api_order_statusbysale(id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("""select doc_ref,doc_no,cust_code,
                        case when trans_flag='44' then 'ຊຳລະເງິນແລ້ວ' else 'ລໍຖ້າຊຳລະ' end as status,
                        (select name_1 from ar_customer where code=a.cust_code) as cust_name,to_char(doc_date,'dd-MM-yyyy') as doc_date,
                        (select sum(price_2) from ic_trans_detail where doc_no=a.doc_no) as total_amount,(select sum(discount_amount_2) from ic_trans_detail where doc_no=a.doc_no) as discount,total_amount_2,total_amount as bath_amount,discount_word,sum_point,
                        (select count(item_code) from ic_trans_detail where doc_no=a.doc_no) as item_count,case when send_type=0 then 'ຮັບເອງ' else 'ຈັດສົ່ງໃຫ້' end as sent,
                        case when remark_4='cash' then 'ຈ່າຍສົດ' else 'ໂອນ' end as payment,
                        (select json_agg(row) from ( 
                        SELECT  item_code,item_name,qty,unit_code,remark FROM ic_trans_detail where doc_no=a.doc_no order by roworder ASC) row) as list
                        from ic_trans a where doc_format_code='POM' and (sale_code=''  or sale_code=%s)""",(id,))
        result = cur.fetchall()
        print(result)
        return jsonify({'data': result})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()




@app.route('/api/pos/order-paid', methods=['POST'])
def pos_update_payment():
    body = request.get_json()
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute('update ic_trans set trans_flag=44 where doc_no=%s', (body['doc_no'],))
        cur.execute('update ic_trans_detail set trans_flag=44 where doc_no=%s', (body['doc_no'],))
        if body['payment_methods'] =='cash':
            sql_h="""
                insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,total_amount,total_net_amount,total_other_currency,total_amount_pay,ap_ar_code,pay_type,doc_format_code)
                values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            cur.execute(sql_h, (2,44,body['doc_date'],body['doc_no'],body["bath_amount"],body["bath_amount"],body["bath_amount"],body["bath_amount"],body["cust_code"],1,'POM'))
            cur.execute("""insert into cb_trans_detail(trans_type,trans_flag,doc_date,doc_no,trans_number,amount,sum_amount,doc_type)
                            values(%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (2,44,body['doc_date'],body["doc_no"],"02",body["kip_amount"],body["bath_amount"],19))
        else:
            sql_h="""
                insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,total_amount,total_net_amount,tranfer_amount,total_amount_pay,ap_ar_code,pay_type,doc_format_code)
                values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
            cur.execute(sql_h, (2,44,body['doc_date'],body['doc_no'],body["bath_amount"],body["bath_amount"],body["bath_amount"],body["bath_amount"],body["cust_code"],1,'POM'))
            cur.execute("""insert into cb_trans_detail(trans_type,trans_flag,doc_date,doc_no,trans_number,bank_code,bank_branch,amount,chq_due_date,doc_type,currency_code,sum_amount_2)
                            values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (2,44,body['doc_date'],body["doc_no"],"1010201","1010201",'BCEL01',body["kip_amount"],body['doc_date'],1,'02',body["bath_amount"])) 
        cur.execute('update ar_customer set point_balance=point_balance+%s where code=%s', (body['point'],body['cust_code'],))
        # ✅ Commit if all succeed
        conn.commit()
        return jsonify({'success': True, 'message': 'Transaction committed'})
    
    except Exception as e:
        # ❌ Rollback on failure
        print(e)
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()

@app.route('/api/pos/my-orders/<cust_code>')
def pos_api_myorders(cust_code):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    print(cust_code)
    try:
        cur.execute("""select doc_ref,a.doc_no,a.cust_code,
                        case when trans_flag='34' then 'ລໍຖ້າຊຳລະ' when trans_flag='44' and sender_code='' then 'ຊຳລະເງິນເເລ້ວ' else 'ຮັບເຄື່ອງແລ້ວ ' end as status,
                        (select name_1 from ar_customer where code=a.cust_code) as cust_name,to_char(a.doc_date,'dd-MM-yyyy') as doc_date,
                        (select sum(price_2) from ic_trans_detail where doc_no=a.doc_no) as total_amount,(select sum(discount_amount_2) from ic_trans_detail where doc_no=a.doc_no) as discount,total_amount_2,total_amount as bath_amount,discount_word,sum_point,
                        (select count(item_code) from ic_trans_detail where doc_no=a.doc_no) as item_count,case when send_type=0 then 'ຮັບເອງ' else 'ຈັດສົ່ງໃຫ້' end as sent,
                        case when remark_4='cash' then 'ຈ່າຍສົດ' else 'ໂອນ' end as payment,
                        (select json_agg(row) from ( 
                        SELECT  item_code,item_name,qty,unit_code,remark FROM ic_trans_detail where doc_no=a.doc_no order by roworder ASC) row) as list
                        from ic_trans a 
                        where doc_format_code='POM' and  cust_code=%s""",(cust_code,))
        result = cur.fetchall()
        print(result)
        return jsonify({'data': result})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()






@app.route('/api/pos/orders/<id>/receive', methods=['PUT'])
def pos_api_order_completesender(id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    print(id)
    try:
        cur.execute("update ic_trans set sender_code='1' where doc_no=%s",(id,))
        conn.commit()
        return jsonify({'data': "complete"})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()

        



@app.route('/api/pos/sale-flashsale', methods=['GET'])
def get_sale_flashsale():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    try:
        cur.execute("""
            SELECT ic_main_code, ic_main_name, main_qty, main_unit_code, ic_main_price, to_date
            FROM promotion_retail 
        """)
        rows = cur.fetchall()
        return jsonify({'success': True, 'data': rows})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/sale-clearance', methods=['GET'])
def get_sale_clearance():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    try:
        cur.execute("""
            SELECT ic_main_code, ic_main_name, main_qty, main_unit_code, ic_main_price, to_date
            FROM promotion_retail  
        """)
        rows = cur.fetchall()
        return jsonify({'success': True, 'data': rows})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        cur.close()
        conn.close()


@app.route('/api/pos/sale-rewards', methods=['GET'])
def get_sale_rewards():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)

    try:
        cur.execute("""
           select ic_code,name_1,point_promotion::numeric,card_type,free_qty,
            (SELECT url_image from product_image where ic_code=a.ic_code and line_number=1) as url_image
             from odg_pomotion_point a where a.status=0 and current_date between from_date and to_date
             order by point_promotion::numeric asc
        """)
        rows = cur.fetchall()
        return jsonify({'success': True, 'data': rows})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
    finally:
        cur.close()
        conn.close()