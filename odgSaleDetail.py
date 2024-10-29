
from flask import Flask,render_template,jsonify
from app import app
from dbconn import *
from datetime import datetime, date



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
