import os
from flask import Flask, json,render_template,jsonify, send_from_directory
import requests
from app import app
from chatbot_linelink import *
from dbconn import *
from datetime import datetime


@app.route('/odgevent', methods=['POST'])
def odgevent():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        sql = "SELECT  code,name_1,name_2 FROM erp_user where code=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
        print(data)
    return jsonify(data) 




@app.route('/listevent', methods=['GET'])
def listevent():
    with getcursor() as cur:
        cur.execute("""
                    SELECT code, name_1, destcription, to_char(start_date,'dd-MM-yyyy') as start_date ,to_char(end_date,'dd-MM-yyyy') as  end_date,
                    (select count(doc_no) from public.odg_ar_customer_attend where doc_no=a.code) as count_register,address
                    FROM public.odg_event a where status=0""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/listeventdetail/<doc_no>', methods=['GET'])
def listeventdetail(doc_no):
    with getcursor() as cur:
        cur.execute("""
                SELECT doc_no,doc_date, cust_code,b.name_1 as cust_name, c.group_sub_1, b.line_id, lucky_number
                ,COALESCE(f.name_1,'')||'-'||COALESCE(e.name_1,'')||'-'||COALESCE(d.name_1,'')as adress1,address
                FROM public.odg_ar_customer_attend a
                left join ar_customer b on b.code=a.cust_code
                left join ar_customer_detail c on b.code=c.ar_code
                left join erp_province d on d.code=b.province
                left join erp_amper e on e.code=b.amper and e.province=b.province
                left join erp_tambon f on f.code=b.amper and e.province=b.province and f.code=b.tambon
                left join ar_group h on h.code=c.group_main
                left join ar_group_sub i on i.code=c.group_sub_1
                where doc_no=%s order by a.roworder;
        """,(doc_no,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/registerevent', methods=['POST'])
def registerevent():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        sql = "INSERT INTO odg_ar_customer_attend(doc_no, doc_date, cust_code,user_created)VALUES (%s,%s,%s,%s);"
        cur.execute(sql,(body['doc_no'],body['doc_date'],body['cust_code'],body['user_created']))
        cur.execute("""SELECT code, name_1,line_id FROM ar_customer where code=%s""",(body['cust_code'],))
        data = cur.fetchone()
        cur.execute(""" 
                    select a.code,a.name_1 as event_name,destcription,to_char(start_date,'dd-MM-yyyy') as start_date,
                    address,b.name_1 as event_type_name from public.odg_event a
                    left join odg_event_type b on b.code=a.event_type
                    where a.code=%s""",(body['doc_no'],))
        evt = cur.fetchone()
        sent_line_Message(data['line_id'],data['name_1'],evt['event_name'],evt['start_date'],evt['address'])
    return jsonify({
        "status":"complete"
    }),200




@app.route('/check_cust/<cust_code>', methods=['GET'])
def check_cust(cust_code):
    with getcursor() as cur:
        cur.execute("select * from ar_customer where code=%s",(cust_code,))
        listitem = cur.fetchall()
        
    return jsonify({'customer':len(listitem) })

@app.route('/check_register/<cust_code>', methods=['GET'])
def check_register(cust_code):
    with getcursor() as cur:
        cur.execute("select * from odg_ar_customer_attend where cust_code=%s",(cust_code,))
        listitem = cur.fetchall()
        
    return jsonify({'customer':len(listitem) })





def sent_line_Message(user_id,cust_name,item_name,date_in,at):
    
    # Prepare message data
    message_data = {
        "to": user_id,  # Line user ID
        "messages": [
            {
                "type": "text",
                "text": f"📣📣📣ODIEN GROUP📣📣📣\n---------------\n👉 ຂໍສະແດງຄວາມຍິນດີຕ້ອນຮັບທ່ານ\n🤵 {cust_name}\n👉 ເຂົ້າຮ່ວມງານ: {item_name}\n👉 ຄັ້ງວັນທີ: {date_in}\n🏛️ ທີ່: {at} \n✍️ ຈັດໂດຍ: Odien Group"  # Example message
            }
        ]
    }

    # Set Headers
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_ACCESS_TOKEN}"  # LINE Channel Access Token
    }

    # Send POST request to pushMessage API
    response = requests.post(LINE_API_URL, headers=headers, data=json.dumps(message_data))

    if response.status_code == 200:
        print("Message sent successfully.")
    else:
        print(f"Failed to send message: {response.status_code} {response.text}")
