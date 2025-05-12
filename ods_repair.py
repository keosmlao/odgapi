from flask import Flask, render_template, jsonify
from app import app
from dbconn import *
from datetime import datetime

from dbconods import *
from dbcon_service import *


@app.route("/api/getregister")
def getregister():
    with getcursorods() as cur:
        sqaal = """
                SELECT to_char(create_date_time_now,'dd-MM-YYYY HH:MM') as job_register,job_code, cust_code,b.name_1 as cust_name, tel, product_code, product_name, item_brand, model, sn, doc_ref, issue, a.remark, warrunty,
                serive_type, accessory, url_imge, appoint_date
                FROM odg_ods_product a 
                left join ar_customer b on b.code=a.cust_code
            """
        cur.execute(sqaal)
        data = cur.fetchall()
    return jsonify({"data": data})


@app.route("/api/customers", methods=["GET"])
def get_customers():
    search = request.args.get("search", "").strip()
    try:
        with getcursorods() as cur:
            if search:
                sql = """
                        select  row_number() OVER () as rnum,a.code,a.name_1,f.doc_no,telephone,email,'ບ້ານ '||COALESCE(e.name_1,'-')||' ເມືອງ '||COALESCE(d.name_1,'-')||' ເເຂວງ '||COALESCE(c.name_1,'-') as address,to_char(COALESCE(point_balance, 0), '9G999G999')
                        from ar_customer a 
                        left join ar_customer_detail b on a.code=b.ar_code
                        left join erp_province c on c.code=a.province
                        left join erp_amper d on d.code=a.amper and d.province=a.province
                        left join erp_tambon e on d.code=a.amper and d.province=a.province and e.code=a.tambon
                        left join ic_trans_detail f on a.code = f.cust_code
                    WHERE
                        a.name_1 ILIKE %s OR
                        a.telephone ILIKE %s OR
                        a.code ILIKE %s
                    ORDER BY name_1
                    LIMIT 10
                """
                pattern = f"%{search}%"
                cur.execute(sql, (pattern, pattern, pattern))
            else:
                sql = """
                        select  row_number() OVER () as rnum,a.code,a.name_1,telephone,email,'ບ້ານ '||COALESCE(e.name_1,'-')||' ເມືອງ '||COALESCE(d.name_1,'-')||' ເເຂວງ '||COALESCE(c.name_1,'-') as address,to_char(COALESCE(point_balance, 0), '9G999G999')
                        from ar_customer a 
                        left join ar_customer_detail b on a.code=b.ar_code
                        left join erp_province c on c.code=a.province
                        left join erp_amper d on d.code=a.amper and d.province=a.province
                        left join erp_tambon e on d.code=a.amper and d.province=a.province and e.code=a.tambon
                        limit 10
                """
                cur.execute(sql)

            rows = cur.fetchall()
        return jsonify({"data":rows})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/groupmain")
def get_groumain():
    with getcursor() as cur:
        cur.execute("SELECT code, name_1 FROM public.ic_group;")
        group = cur.fetchall()
    return jsonify({"data":group})


@app.route("/api/product/category", methods=["GET"])
def get_category():
    with getcursor() as cur:
        cur.execute("SELECT code, name_1 FROM public.ic_category;")
        category = cur.fetchall()
    return jsonify({"data": category})


@app.route("/api/product/model", methods=["GET"])
def get_model():
    with getcursor() as cur:
        cur.execute("SELECT code, name_1 FROM public.ic_model;")
        model = cur.fetchall()
    return jsonify({"data": model})


@app.route("/api/product/size", methods=["GET"])
def get_size():
    with getcursor() as cur:
        cur.execute("SELECT code, name_1 FROM public.ic_size;")
        size = cur.fetchall()
        return jsonify({"data": size})


@app.route("/api/product/brand", methods=["GET"])
def get_brand():
    with getcursor() as cur:
        cur.execute("SELECT code, name_1 FROM public.ic_brand")
        brand = cur.fetchall()
        return jsonify({"data": brand})


@app.route("/api/product/serial_number", methods=["GET"])
def get_serial_number():
    query = """
        SELECT sn_inventory.sn  
        FROM sn_inventory 
        INNER JOIN sn_trans_detail 
        ON sn_inventory.sn = sn_trans_detail.sn
        WHERE sn_inventory.status = 1
        LIMIT 10;
    """
    try:
        with getcursor() as cur:
            cur.execute(query)
            serial_numbers = cur.fetchall()
            return jsonify({"data": serial_numbers})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/product/doc_no", methods=["GET"])
def get_doc_no():
    with getcursor() as cur:
        cur.execute("SELECT * FROM sn_trans_detail LIMIT 10;")
        doc_no = cur.fetchall()
    return jsonify({"data": doc_no})


@app.route("/api/product/service_type", methods=["GET"])
def get_service_type():
    with getcursor() as cur:
        cur.execute("SELECT code, name_1 FROM public.tb_service_type;")
        service_type = cur.fetchall()
    return jsonify({"data": service_type})

@app.route("/api/product/detail", methods=["GET"])
def get_product_detail(): 
    item_code = request.args.get("item_code")
    doc_no = request.args.get("doc_no")
    with getcursor() as cur: 
        if doc_no != '-':cur.execute("select doc_no,doc_date,item_code,item_name,cust_code from ic_trans_detail where item_code=%s and trans_flag=44 and doc_no=%s",(item_code,doc_no))
        else : cur.execute("select code as item_code,name_1 as item_name,'-' as doc_no from ic_inventory where code=%s",(item_code,))
        product_detail = cur.fetchall()
    return jsonify({"data": product_detail})

@app.route("/api/trademan/repair_pending")
def get_trademan_repair_pending():
    with getcursorservice() as cur:
        cur.execute("""
            SELECT
                ROW_NUMBER() OVER (ORDER BY a.time_register DESC) as row_num,
                b.name_1 as customer_name,
                a.name_1 as product_name,
                sn,
                p_model,
                p_brand,
                p_access,
                a.warrunty,
                service_type,
                issue,
                doc_def,
                user_regis,
                emp_code,
                a.time_register,
                a.time_check,
                a.time_finish_check,
                a.qt_start,
                a.qt_finish,
                a.spare_reg,
                a.spare_finish,
                a.spare_order,
                a.spare_order_finish,
                a.time_repair,
                a.time_finish_repair,
                tel,
                CASE 
                    WHEN z.status_real = 1 THEN 'ລໍຖ້າກວດເຊັກ'
                    WHEN z.status_real = 2 THEN 'ກຳລັງກວດເຊັກ'
                    WHEN z.status_real = 3 THEN 'ລໍຖ້າສະເໜີລາຄາ'
                    WHEN z.status_real = 4 THEN 'ກຳລັງສະເໜີລາຄາ'
                    WHEN z.status_real = 5 THEN 'ລໍຖ້າເບີກອາໄຫຼ່'
                    WHEN z.status_real = 6 THEN 'ກຳລັງເບີກອາໄຫຼ່'
                    WHEN z.status_real = 7 THEN 'ກຳລັງສັ່ງຊື້ອາໄຫຼ່'
                    WHEN z.status_real = 8 THEN 'ລໍຖ້າສ້ອມເເປງ'
                    WHEN z.status_real = 9 THEN 'ກຳລັງສ້ອມເເປງ'
                    WHEN z.status_real = 10 THEN 'ລໍຖ້າສົ່ງຄືນ'
                    WHEN z.status_real = 11 THEN 'ສົ່ງຄືນສຳເລັດ'
                    WHEN z.status_real = -1 THEN 'ຍົກເລີກເເລ້ວ'
                    ELSE '-' 
                END AS status_name,
                a.code
            FROM 
                tb_product a
            LEFT JOIN 
                ar_customer b ON b.code = a.cust_code
            LEFT JOIN 
                tracking_tb_product z ON z.roworder = a.roworder
            WHERE 
                a.return_complete IS NULL 
                AND status != 6 
            ORDER BY 
                a.time_register DESC 
            LIMIT 10
        """)
        data = cur.fetchall()
    return jsonify({"data":data})

@app.route("/api/schproductfromsml")
def schproductfromsml():
    with getcursor() as cur:
        txt_csh = "%" + request.args.get("tt_sch", "").strip() + "%"
        cur.execute("""
            SELECT code AS item_code, name_1 AS item_name, '-' AS doc_no
            FROM ic_inventory
            WHERE code LIKE %s OR name_1 LIKE %s OR item_brand LIKE %s
            ORDER BY code DESC
            LIMIT 10
        """, (txt_csh, txt_csh, txt_csh))
        data = cur.fetchall()
    return jsonify({"data":data})

@app.route("/api/groupsub/<id>")
def get_groupsub(id):
    with getcursor() as cur:
        print(id)
        sql = "SELECT code, name_1 FROM ic_group_sub where main_group=%s "
        cur.execute(sql, (id,))
        groupsub = cur.fetchall()
    return jsonify(groupsub)
    

@app.route("/api/schproductfromsml")
def schproductfromsml_api():
    search = request.args.get("tt_sch", "").strip()
    txt_csh = f"%{search}%"

    query = """
        SELECT code AS item_code, name_1 AS item_name, '-' AS doc_no
        FROM ic_inventory
        WHERE (code ILIKE %s OR name_1 ILIKE %s OR item_brand ILIKE %s)
        ORDER BY code DESC
        LIMIT 10
    """

    try:
        with getcursor() as cur:
            cur.execute(query, (txt_csh, txt_csh, txt_csh))
            rows = cur.fetchall()
        return jsonify(rows)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/save_job", methods=["POST"])
def api_save_job():
    data = request.get_json()

    try:
        with getcursor() as cur:
            sql = """
                INSERT INTO odg_ods_product (
                    cust_code, tel, product_code, product_name, group_main, group_sub,
                    item_size, item_brand, model, sn, doc_ref, doc_ref_no,
                    issue, remark, warrunty, serive_type, accessory, appoint_date
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            values = (
                data.get("custcode"),
                data.get("contact_name"),
                data.get("item_code"),
                data.get("item_name"),
                data.get("groupmain"),
                data.get("groupsub"),
                data.get("item_size"),
                data.get("item_brand"),
                data.get("item_model"),
                data.get("item_sn"),
                data.get("doc_ref"),
                data.get("doc_ref_date"),
                data.get("item_issue"),
                data.get("remark"),
                data.get("warrunty"),
                data.get("product_type"),
                data.get("selectval"),
                data.get("appointpment"),
            )

            # Optional: handle file upload field if using base64 or separate upload API
            cur.execute(sql, values)

        return jsonify({"status": "success", "message": "Job saved successfully"}), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/search_serial_number")
def schsn():
    with getcursor() as cur:
        sn_query = request.args.get("sn", "") 
        sn_pattern = f"%{sn_query.upper()}%"
        cur.execute("""
            SELECT 
                a.doc_ref, item_code, item_name, a.doc_date, sn, 
                c.name_1 AS cust_name, telephone,
                'ບ້ານ ' || COALESCE(f.name_1,'-') || 
                ' ເມືອງ ' || COALESCE(e.name_1,'-') || 
                ' ເເຂວງ ' || COALESCE(d.name_1,'-') AS address
            FROM sn_trans_detail a
            LEFT JOIN ic_trans b ON b.doc_no = a.doc_ref
            LEFT JOIN ar_customer c ON c.code = b.cust_code 
            LEFT JOIN erp_province d ON d.code = c.province
            LEFT JOIN erp_amper e ON e.code = c.amper AND e.province = c.province
            LEFT JOIN erp_tambon f ON f.code = c.tambon AND f.province = c.province
            WHERE calc_flag = -1 
              AND b.trans_flag = '44' 
              AND UPPER(sn) LIKE %s
            ORDER BY a.doc_date DESC
            LIMIT 10
        """, (sn_pattern,))
        
        data = cur.fetchone()

        if data:
            return jsonify({"data": data})
        else:
            return jsonify({"status": "nodata"})
