
from flask import Flask,render_template,jsonify
from app import app
from dbconn import *
from datetime import datetime, date




@app.route('/mobilePOSlogin', methods=['POST'])
def mobilePOSlogin():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        sql = "select code,name_1,upper(title) as title,side,department,id_card as pricegroup,ic_wht,ic_shelf,branch_code from erp_user where code=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
    return jsonify(data) 


@app.route('/listcustomerpos')
def listcustomerpos():
    with getcursor() as cur:
        cur.execute("select code,name_1,telephone from ar_customer where reg_group='member'")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/listwarehousepos')
def listwarehousepos():
    with getcursor() as cur:
        cur.execute("select code,name_1 from ic_warehouse order by code ASC ")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/listshcodepos/<id>')
def listshcodepos(id):
    with getcursor() as cur:
        cur.execute("select code,name_1 from ic_shelf where whcode=%s order by code ASC",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/testpdf')
def testpdf():
    with getcursor() as cur:
        cur.execute("""
        select doc_no,to_char(doc_date,'dd-MM-YYYY') as doc_date,cust_code,total_value,total_amount,sale_code,vat_rate,trans_type,vat_type,credit_day,currency_code,remark,credit_date,total_vat_value,
        (select json_agg(row) from ( 
        select doc_no,item_code,item_name,qty,unit_code,price,sum_amount from ic_trans_detail where doc_no=a.doc_no order by roworder ASC) 
        row) as list
        from  ic_trans a where doc_no='CAHSP24000020'""")
        listitem = cur.fetchone()
    return jsonify(listitem)


