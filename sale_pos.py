
from flask import Flask,render_template,jsonify,request
import psycopg2
from app import app
from datetime import datetime, date
from psycopg2.extras import RealDictCursor


def get_connection():
    return psycopg2.connect(
        dbname="odg_test",
        user="postgres",
        password="od@2022",
        host="183.182.125.245",
        cursor_factory=RealDictCursor
    )




@app.route('/saleposlogin', methods=['POST'])
def saleposlogin():
    body = request.get_json()
    conn = get_connection()
    cur = conn.cursor()

    try:
        # ✅ Start transaction explicitly
        cur.execute("BEGIN")

        sql = """
            SELECT 
                code, name_1, title, ic_wht, ic_shelf, side, department, 
                area_code, logistic_code, 
                '102' AS cust_group_main, 
                10202 AS cust_group_sub
            FROM erp_user 
            WHERE code = %s AND password = %s
        """
        cur.execute(sql, (body['username'], body['password']))
        data = cur.fetchone()

        if data:
            conn.commit()  # ✅ commit if everything is okay
            return jsonify(data)
        else:
            conn.rollback()
            return jsonify({"success": False, "message": "Invalid credentials"}), 401

    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "error": str(e)}), 500

    finally:
        cur.close()
        conn.close()

from flask import Flask, request, jsonify
import psycopg2
import psycopg2.extras

@app.route('/pos/stock', methods=['POST'])
def pos_stock():
    body = request.get_json()
    page = int(body.get('page', 1))  # default page = 1
    limit = page * 10
    offset = 0

    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    try:
        cur.execute("BEGIN")

        # Total count
        cur.execute("""
            WITH stock_balances AS (
                SELECT ic_code
                FROM sml_ic_function_stock_balance_warehouse_location('2099-12-31', '', %s, %s)
                WHERE balance_qty > 0
            )
            SELECT COUNT(*) FROM ic_inventory a
            JOIN stock_balances sb ON sb.ic_code = a.code
            WHERE a.group_main = %s
        """, (
            body['wh_code'],
            body['sh_code'],
            body['group_main'],
        ))
        total_rows = cur.fetchone()['count']

        # Paginated query
        cur.execute("""
            WITH stock_balances AS (
                SELECT
                    ic_code,
                    balance_qty::int AS balance_qty
                FROM sml_ic_function_stock_balance_warehouse_location('2099-12-31', '', %s, %s)
                WHERE balance_qty > 0
            ),
            latest_prices AS (
                SELECT DISTINCT ON (ic_code)
                    ic_code,
                    sale_price1,
                    unit_code
                FROM ic_inventory_price
                WHERE 
                    current_date BETWEEN from_date AND to_date
                    AND cust_group_1 = %s
                    AND cust_group_2 = %s
                    AND currency_code = %s
                ORDER BY ic_code, roworder DESC
            )
            SELECT 
                a.code,
                a.name_1,
                a.unit_cost AS unit_code,
                sb.balance_qty,
                lp.sale_price1,
                a.average_cost,
                h.url_image
            FROM ic_inventory a
            JOIN stock_balances sb ON sb.ic_code = a.code
            LEFT JOIN latest_prices lp 
              ON lp.ic_code = a.code 
              AND lp.unit_code = a.unit_cost
            LEFT JOIN product_image h ON h.ic_code = a.code
            WHERE a.group_main = %s
            ORDER BY a.name_1
            LIMIT %s OFFSET %s
        """, (
            body['wh_code'],
            body['sh_code'],
            body['cust_group_main'],
            body['cust_group_sub'],
            body['currency_code'],
            body['group_main'],
            limit,
            offset
        ))

        listitem = cur.fetchall()
        conn.commit()

        return jsonify({
            'list': listitem,
            'page': page,
            'limit': limit,
            'total_rows': total_rows,
            'has_more': limit < total_rows
        })

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()

@app.route('/pos/customer')
def customerlist_pos():
    query = request.args.get('query')
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("BEGIN")

        if query == '':
            cur.execute("""
                SELECT 
                    a.code AS cust_code,
                    a.name_1 AS cust_name,
                    address,
                    COALESCE(f.name_1, '') || '-' || COALESCE(e.name_1, '') || '-' || COALESCE(d.name_1, '') AS adress1,
                    COALESCE(telephone, '') AS telephone,
                    area_code,
                    logistic_area,
                    h.name_1 AS group_main_name,
                    i.name_1 AS group_sub_name,
                    c.credit_status,
                    latitude || ',' || longitude AS latlng
                FROM ar_customer a
                LEFT JOIN ar_customer_detail c ON a.code = c.ar_code
                LEFT JOIN erp_province d ON d.code = a.province
                LEFT JOIN erp_amper e ON e.code = a.amper AND e.province = a.province
                LEFT JOIN erp_tambon f ON f.code = a.tambon AND f.province = a.province AND f.amper = a.amper
                LEFT JOIN ar_group h ON h.code = c.group_main
                LEFT JOIN ar_group_sub i ON i.code = c.group_sub_1
            """)
        else:
            name_query = f"%{query}%"
            cur.execute("""
                SELECT 
                    a.code AS cust_code,
                    a.name_1 AS cust_name,
                    address,
                    COALESCE(f.name_1, '') || '-' || COALESCE(e.name_1, '') || '-' || COALESCE(d.name_1, '') AS adress1,
                    COALESCE(telephone, '') AS telephone,
                    area_code,
                    logistic_area,
                    h.name_1 AS group_main_name,
                    i.name_1 AS group_sub_name,
                    c.credit_status,
                    latitude || ',' || longitude AS latlng
                FROM ar_customer a
                LEFT JOIN ar_customer_detail c ON a.code = c.ar_code
                LEFT JOIN erp_province d ON d.code = a.province
                LEFT JOIN erp_amper e ON e.code = a.amper AND e.province = a.province
                LEFT JOIN erp_tambon f ON f.code = a.tambon AND f.province = a.province AND f.amper = a.amper
                LEFT JOIN ar_group h ON h.code = c.group_main
                LEFT JOIN ar_group_sub i ON i.code = c.group_sub_1
                WHERE a.name_1 ILIKE %s OR a.code ILIKE %s
            """, (name_query, name_query))
        listitem =  cur.fetchall()
        conn.commit()
        return jsonify({'list': listitem})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()



@app.route('/pos/saveBill', methods=['POST'])
def pos_savebill():
    body = request.get_json()
    conn = get_connection()
    cur = conn.cursor()
    # return body,200
    try:
        # ✅ Start transaction explicitly
        cur.execute("BEGIN")

        dateTimeObj = datetime.now()
        doc_date = dateTimeObj.strftime("%Y-%m-%d")
        doc_time = dateTimeObj.strftime("%H:%M")
        # save to sml ic_trans
        sql = """insert into ic_trans(trans_type,trans_flag,doc_date,doc_no,vat_type,cust_code,branch_code,currency_code,total_value,total_amount,doc_time,doc_format_code,creator_code,total_amount_2,total_value_2,inquiry_type,
        sale_code,side_code,department_code )
        values(2,44,%s,%s,2,%s,'00','01',%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        datatotrand = (doc_date, body['doc_no'],body['cust_code'],body['total_amount'], body['total_amount'],doc_time,'CAV',body['sale_code'], body['total_amount'],body['total_amount'],'1',body['sale_code'],
                       body['side_code'],body['department_code'])
        cur.execute(sql, datatotrand)
        # save to sml ic_trans_detail
        for item in body['bill']:
            sql_detail = """insert into ic_trans_detail( 
            trans_type,trans_flag,doc_date,doc_no,cust_code,item_code,item_name,unit_code,qty,price,discount,
            sum_amount,branch_code,wh_code,shelf_code,calc_flag,doc_time,inquiry_type,stand_value,divide_value,doc_date_calc,doc_time_calc,sum_of_cost,discount_amount,price_2,sum_amount_2,item_code_main,remark )
            values(2,44,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1,1,%s,%s,%s,%s,%s,%s,%s,%s)"""
            data_to_detail = (doc_date, body['doc_no'],body['cust_code'],item['item_code'], item['item_name'], item['unit_code'], item['qty'],
                              item['price'], item['discount'],item['sum_amount'], '00',body['wh_code'], body['sh_code'],-1, doc_time,'1',doc_date,doc_time,
                               item['average_cost'],item['discount_amount'],item['price'],item['sum_amount'],item['item_main_code'],item['product_type'])
            cur.execute(sql_detail, data_to_detail)
        sql_h="""
        insert into cb_trans(trans_type,trans_flag,doc_date,doc_no,total_amount,total_net_amount,tranfer_amount,total_amount_pay,ap_ar_code,pay_type,doc_format_code)
        values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""
        cur.execute(sql_h, (2,44,doc_date,body['doc_no'],body["total_amount"],body["total_amount"],body["total_amount"],body["total_amount"],body["cust_code"],1,'CAV'))
        cur.execute("""insert into cb_trans_detail(trans_type,trans_flag,doc_date,doc_no,trans_number,bank_code,bank_branch,amount,chq_due_date,doc_type,currency_code,sum_amount_2)
                    values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                      (2,44,doc_date,body["doc_no"],"1010201","1010201",'BCEL01',body["total_amount_2"],doc_date,1,'01',body["total_amount"]))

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


@app.route('/pos/docno')
def pos_doc_no():
    conn = get_connection()
    cur = conn.cursor()

    try:
        # ✅ Begin transaction (optional for SELECT, but good for consistency)
        cur.execute("BEGIN")
        now = datetime.now()
        year_month = now.strftime("%Y%m")
        prefix = 'POM'
        cur.execute("""
            SELECT COALESCE(MAX(SUBSTRING(doc_no, 8, 5)), '0')::bigint AS doc_no
            FROM ic_trans
            WHERE doc_format_code = %s
              AND TO_CHAR(doc_date, 'YYYY-MM') = TO_CHAR(current_date, 'YYYY-MM')
        """, (prefix,))
        
        result = cur.fetchone()
        current_no = result['doc_no'] if result else 0

        # ✅ Format next document number with 5-digit padding
        next_no = int(current_no) + 1
        new_doc_no = f"{prefix}{year_month}{next_no:05d}"

        conn.commit()
        return jsonify({'doc_no': new_doc_no})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()




@app.route('/pos/inventory')
def pos_inventory():
    groupmain = request.args.get('groupmain')
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("BEGIN")
        cur.execute("""select code,name_1,unit_cost as unit_code from ic_inventory where  balance_qty>0 where group_main like %s or name_1 like %s""", (groupmain,))
        listitem =  cur.fetchall()
        conn.commit()
        return jsonify({'list': listitem})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()



@app.route('/pos/inventory_qty', methods=['POST'])
def inventory_qty():
    body = request.get_json()
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("BEGIN")
        cur.execute("""
                        select balance_qty::int from sml_ic_function_stock_balance_warehouse_location('2099-12-31', %s, %s, %s) where  balance_qty>0""", (body['item_code'],body['wh_code'],body['sh_code']))
        listitem =  cur.fetchall()
        conn.commit()
        return jsonify({'list': listitem})

    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

    finally:
        cur.close()
        conn.close()