import os
from flask import Flask, json,render_template,jsonify, send_from_directory
import requests
from app import app
from chatbot_linelink import *
from dbconn import *
from datetime import datetime

from dbconnbt import getcursorbt



# 📌 กำหนด Channel Access Token จาก LINE Developer
# LINE_ACCESS_TOKEN = "YOUR_LINE_CHANNEL_ACCESS_TOKEN"
LINE_API_URL = "https://api.line.me/v2/bot/message/push"

# 📌 ฟังก์ชันส่งข้อความไปยัง LINE
def send_line_message(user_id, message):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_ACCESS_TOKEN}",
    }
    data = {
        "to": user_id,
        "messages": [{"type": "text", "text": message}],
    }
    
    response = requests.post(LINE_API_URL, headers=headers, json=data)
    return response.json()




# 📌 API Endpoint สำหรับส่งข้อความ
@app.route("/send_message", methods=["POST"])
def send_message():
    with getcursor() as cur:
        data = request.json
        print(data)
        user_id = data.get("user_id")  # LINE User ID
        message = data.get("text")  # ข้อความที่ต้องการส่ง
        display_name = data.get("display_name")  # ข้อความที่ต้องการส่ง
        cur.execute("INSERT INTO public.messages(user_id, user_message,is_read,user_reply,display_name)VALUES (%s,%s,1,'odg+',%s);",(user_id,message,display_name))
        if not user_id or not message:
            return jsonify({"error": "Missing user_id or message"}), 400
        response = send_line_message(user_id, message)
        return jsonify(response)


# 📌 ฟังก์ชันส่งรูปภาพไปยัง LINE
def send_line_image(user_id, image_url):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LINE_ACCESS_TOKEN}",
    }
    data = {
        "to": user_id,
        "messages": [
            {
                "type": "image",
                "originalContentUrl": image_url,  # URL ของรูปภาพขนาดเต็ม
                "previewImageUrl": image_url,  # URL ของรูปตัวอย่าง (สามารถใช้ภาพเดียวกัน)
            }
        ],
    }
    
    response = requests.post(LINE_API_URL, headers=headers, json=data)
    return response.json()

# 📌 API Endpoint สำหรับส่งรูปภาพ
@app.route("/send_image", methods=["POST"])
def send_image():
    with getcursor() as cur:
        data = request.json
        user_id = data.get("user_id")  # LINE User ID
        image_url = data.get("image_url")  # URL ของรูปภาพ

        if not user_id or not image_url:
            return jsonify({"error": "Missing user_id or image_url"}), 400

        response = send_line_image(user_id, image_url)
        return jsonify(response)

@app.route("/update_read_status", methods=["POST"])
def update_read_status():
    with getcursorbt() as cur:
        data = request.json
        print(data['user_id'])
        cur.execute("update messages set is_read=1 where user_id=%s",(data['user_id'],))


    return 'complete'

@app.route('/chathistory')
def chathistory():
    with getcursor() as cur:
        sql = """
                    WITH ranked_messages AS (
                    SELECT a.user_id, a.user_message, a.created_date_time_now, b.name_1 as cust_name, b.code, a.display_name, a.is_read,
                    area_code,logistic_area,group_main,d.name_1 as area_name,e.name_1 as logis_name,f.name_1 as group_name,
                    ROW_NUMBER() OVER (PARTITION BY a.user_id ORDER BY a.created_date_time_now DESC, a.is_read ASC) AS row_num
                    FROM messages a
                    LEFT JOIN ar_customer b ON b.line_id = a.user_id
                    left join ar_customer_detail c on c.ar_code=b.code
                    left join ar_sale_area d on d.code=c.area_code
                    left join ar_logistic_area e on e.code=c.logistic_area
                    left join ar_group f on f.code=c.group_main
                    WHERE b.code IS NOT NULL
                    )
                    SELECT user_id, user_message, created_date_time_now, cust_name, code, display_name, 
                    area_code,logistic_area,group_main,area_name,logis_name,group_name,is_read
                    FROM ranked_messages
                    WHERE row_num = 1 and user_message !='ສະມາຊິກ'
                    ORDER BY created_date_time_now DESC;
                """
        cur.execute(sql)
        data= cur.fetchall()
    return jsonify(data) 
@app.route('/chatbyid/<id>')
def chatbyid(id):
    with getcursor() as cur:
        sql = """SELECT  user_message,display_name,user_reply,created_date_time_now FROM messages  where user_id=%s order by roworder ASC"""
        cur.execute(sql,(id,))
        data= cur.fetchall()
    return jsonify(data) 