import os
from flask import Flask, json,render_template,jsonify, send_from_directory
import requests
from app import app
from chatbot_linelink import *
from dbconn import *
from datetime import datetime

from dbconnbt import getcursorbt


@app.route('/odgtriplogin', methods=['POST'])
def odgtriplogin():
    body = request.get_json()
    print(body)
    with getcursorbt() as cur:
        sql = "SELECT  username, roles,step FROM odg_trip_user where username=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
        print(data)
    return jsonify(data) 




@app.route('/listtrip',methods=['POST'])
def listtrip():
    body = request.get_json()
    print(body['step'].split(','))
    with getcursorbt() as cur:
        cur.execute("""
                    SELECT a.code,a.name_1,to_char(date_trip, 'dd-MM-yyyy') as date_trip,remark,a.step::text,coalesce(time_trip,'') as time_trip,point,url_image,b.name_1 as car_name,b.code as car_id
                    FROM odg_trip_schedule a
                    CROSS JOIN public.odg_trip_car b
                    WHERE  %s = ANY(string_to_array(emp_code, ',')) and a.code=ANY(%s)
                    ORDER BY a.code::int;""",(body['username'],body['step'].split(',')))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/listpersonintrip',methods=['POST'])
def listpersonintrip():
    body = request.get_json()
    # print(body['step'].split(','))
    with getcursorbt() as cur:
        cur.execute("""
                        select b.emp_code,emp_name,d.name_1 as department_name from odg_trip_schedule a 
                        cross join public.odg_trip_employee b 
                        left join odg_trip_trans c on c.emp_code=b.emp_code and c.s_id=a.code
                        left join odg_department_list d on d.code=b.department_code
                        where a.code=%s and b.car_id=%s """,(body['trip_code'],body['car_code']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})




@app.route('/car')
def car():
    with getcursorbt() as cur:
        cur.execute("SELECT  code, name_1 FROM odg_trip_car")
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

# @app.route('/listtrip/<id>')
# def listtrip(id):
#     with getcursorbt() as cur:
#         cur.execute("""
                        # select a.code,a.name_1,to_char(date_trip,'dd-MM-yyyy') as date_trip,coalesce(c.emp_code,'') as emp_work,car_name,coalesce(car_head,'') as car_head,time_trip,car_code,e.emp_code as intrans ,a.step,
                        # f.code as manager,(SELECT json_agg(row) FROM (SELECT COUNT(s.emp_code) AS total_personnel, COUNT(b.emp_code) AS total_trip,
                        # COUNT(s.emp_code) - COUNT(b.emp_code) AS still FROM personnel_employee s
                        # LEFT JOIN odg_trip_trans b 
                        # ON b.emp_code = s.emp_code WHERE s.status = 0 
                        # AND (s_id IS NULL OR s_id = a.code)) row) AS list_register,
                        # (SELECT json_agg(row) FROM (
                        # select w.code,w.name_1,x.code as s_id,count(y.emp_code) as person_car,count(z.emp_code) as person_admit,
                        # count(y.emp_code)-count(z.emp_code) as person_still, w.emp_code
                        # from odg_trip_car w
                        # cross join odg_trip_schedule x
                        # left join odg_trip_car_emp y on y.car_id=w.code
                        # left join odg_trip_trans z on z.s_id=x.code and z.emp_code=y.emp_code
                        # where  x.code=a.code
                        # group by   w.code,w.name_1,x.code, w.emp_code order by w.code
                        # ) row) AS total_car,url_image
                        # from odg_trip_schedule a 
                        # cross join public.odg_trip_employee b 
                        # left join odg_trip_work c on c.emp_code=b.emp_code and a.code::int=ANY(string_to_array(c.s_id, ',')::int[]) 
                        # left join  (
                        # select a.emp_code,name_1 as car_name,b.emp_code as car_head,code as car_code from odg_trip_car_emp a
                        # left join odg_trip_car b on b.code=a.car_id
                        # ) d on d.emp_code=b.emp_code
                        # left join odg_trip_trans e on e.emp_code=b.emp_code and e.s_id=a.code
                        # left join odg_trip_manager f on f.code=b.emp_code
                        # where b.emp_code=%s
                        # order by a.line_number""",(id,))
#         listitem = cur.fetchall()
#         print(listitem)
#     return jsonify({'list':listitem})

@app.route('/listtripdetail/<id>')
def listtripdetail(id):
    with getcursorbt() as cur:
        cur.execute("""
                        select COUNT(b.emp_code) AS total_personnel, COUNT(c.emp_code) AS total_trip,
                        COUNT(b.emp_code) - COUNT(c.emp_code) AS still,code,
                        (SELECT json_agg(row) FROM (
                        select x.emp_code,y.emp_name,z.name_1 as department_name from  odg_trip_trans x
                        left join odg_trip_employee y on y.emp_code=x.emp_code
                        left join public.odg_department_list z on z.code=y.department_code
                        where  s_id =a.code and y.status='1' order by x.roworder  DESC limit 5
                        ) row) AS list_register
                
                        from odg_trip_schedule a 
                        cross join public.odg_trip_employee b 
                        left join odg_trip_trans c on c.emp_code=b.emp_code and c.s_id=a.code
                        where a.code=%s and b.status='1'
                        group by code""",(id,))
        listitem = cur.fetchone()
        print(listitem)
    return jsonify(listitem)
@app.route('/listtotalincarfirst/<sid>/<car>')
def listtotalincarfirst(sid,car):
    with getcursorbt() as cur:
        cur.execute("""
                        select a.code,a.name_1,b.code as s_id,count(c.emp_code) as person_car,count(d.emp_code) as person_admit,
                        count(c.emp_code)-count(d.emp_code) as person_still,
                        (SELECT json_agg(row) FROM (
                        select x.emp_code,y.emp_name,z.name_1 as department_name from  odg_trip_trans x
                        left join odg_trip_employee y on y.emp_code=x.emp_code
                        left join public.odg_department_list z on z.code=y.department_code
                        where  s_id =b.code and x.car_id=a.code order by x.roworder  DESC limit 5
                        ) row) AS list_register
                        from odg_trip_car a
                        cross join odg_trip_schedule b
                        left join odg_trip_employee c on c.car_id=a.code
                        left join odg_trip_trans d on d.s_id=b.code and d.emp_code=c.emp_code
                        where  a.code=%s and b.code=%s
                        group by   a.code,a.name_1,b.code order by a.code
                    """,(car,sid))
        listitem = cur.fetchone()
        print(listitem)
    return jsonify(listitem)

@app.route('/listtotalincarnext/<sid>/<car>')
def listtotalincarnext(sid,car):
    with getcursorbt() as cur:
        cur.execute("""
                        select a.code,a.name_1,b.code as s_id,count(c.emp_code) as person_car,count(d.emp_code) as person_admit,
                        count(c.emp_code)-count(d.emp_code) as person_still,
                        (SELECT json_agg(row) FROM (
                        select x.emp_code,y.emp_name,z.name_1 as department_name from  odg_trip_trans x
                        left join odg_trip_employee y on y.emp_code=x.emp_code
                        left join public.odg_department_list z on z.code=y.department_code
                        where  s_id =b.code and x.car_id=a.code and y.status=1 order by x.roworder  DESC limit 5
                        ) row) AS list_register
                        from odg_trip_car a
                        cross join odg_trip_schedule b
                        left join odg_trip_employee c on c.car_id=a.code
                        left join odg_trip_trans d on d.s_id=b.code and d.emp_code=c.emp_code
                        where  a.code=%s and b.code=%s and c.status='1'
                        group by   a.code,a.name_1,b.code order by a.code
                    """,(car,sid))
        listitem = cur.fetchone()
        print(listitem)
    return jsonify(listitem)


@app.route('/registertrip',methods=['POST'])
def register():
    body = request.get_json()
    dateTimeObj = datetime.now()
    from_date =dateTimeObj.strftime("%Y-%m-%d ")
    with getcursorbt() as cur:
        cur.execute("SELECT emp_code FROM odg_trip_trans where emp_code=%s and s_id=%s",(body['usercode'],body['trip_code']))
        listitem = cur.fetchall()

        if len(listitem) ==0:

            if body['trip_code']=='1':
                cur.execute("INSERT INTO odg_trip_trans( s_id, date_register, emp_code,car_id)VALUES (%s,%s,%s,%s);",
                            (body['trip_code'],from_date,body['usercode'],body['car_id']))
                cur.execute("update odg_trip_employee set total_point=%s where emp_code=%s",(body['total_point'],body['usercode']))
            else:
            #     if checknull(body['trip_code'],body['usercode'])==False:
                cur.execute("INSERT INTO odg_trip_trans( s_id, date_register, emp_code,car_id)VALUES (%s,%s,%s,%s);",
                                (body['trip_code'],from_date,body['usercode'],body['car_id']))
                cur.execute("update odg_trip_employee set total_point=%s where emp_code=%s",(body['total_point'],body['usercode']))
                # else:
                #     return jsonify({
                #         "status": 'ທ່ານຂ້າມຂັ້ນຕອນ ກະລຸນາ ກັບຄືນໄປເຮັດຂັ້ນຕອນກ່ອນໜ້ານີ້'
                #     }),202 
            if body['trip_code']=='1' or body['trip_code']=='2':
                pass
            elif body['trip_code']=='3':
                trip_register(body['line_id'],body['total_point'])
                cur.execute("update odg_trip_employee set status=1 where emp_code=%s",(body['usercode'],))
            elif body['point_in_step']=='0':
                unpoint(body['line_id'])
            elif  body['trip_code']=='16':
                final_point_luckynumber(body['line_id'],body['total_point'])
            else:
                getpoint(body['line_id'],body['point_in_step'],body['total_point'])
            return 'complete',200
        return 'not complete',201       


@app.route('/checkemployee/<id>')
def checkemployee(id):
    with getcursorbt() as cur:
        cur.execute("SELECT emp_code,emp_name,total_point,line_id,car_id FROM public.odg_trip_employee where emp_code=%s",(id,))
        listitem = cur.fetchone()
        print(listitem)
    return jsonify(listitem)


def checknull(code,username):
    with getcursorbt() as cur:
        cur.execute("""WITH ranked_data AS (SELECT a.code,b.emp_code,c.emp_code AS trans_id,
        LAG(c.emp_code) OVER (PARTITION BY b.emp_code ORDER BY a.code::int) AS previous_trans_id FROM 
        odg_trip_schedule a CROSS JOIN odg_trip_employee b LEFT JOIN 
        odg_trip_trans c  ON c.emp_code = b.emp_code AND c.s_id = a.code
            WHERE b.emp_code = %s
        )
        SELECT previous_trans_id IS NULL AS is_previous_trans_id_null
        FROM ranked_data WHERE code =%s""",(username,code))
        listitem = cur.fetchone()
        print(listitem)
        return listitem['is_previous_trans_id_null']



def trip_register(user_id,point_):
    
    # Prepare message data
    message_data = {
        "to": user_id,  # Specify the Line ID of the recipient
        "messages": [
            {
                "type": "text",
                "text": f"ຍິນດີຕ້ອນຮັບທ່ານ\nເຂົ້າສູ່ກິດຈະກຳສະສົມຄະແນນເພື່ອໂອກາດໃນການຊິງໂຊກຂອງລາງວັນໃນງານ OD Team Building ປະຈຳປິ 2025\nທີ່ ວັງວຽງ \n--------------\n++ທ່ານມີຄະແນນສະສົມ {point_} ຄະແນນ"  # Example message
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


def unpoint(user_id):
    
    # Prepare message data
    message_data = {
        "to": user_id,  # Specify the Line ID of the recipient
        "messages": [
            {
                "type": "text",
                "text": f"ການດຳເນີນການຄັ້ງນີ້ບໍ່ພົບແຕ້ມສະສົມ \n--------------\nກະລຸນາດຳເນີນຕາມຂັ້ນຕອນຕໍ່ໄປເພື່ອໂອກາດໃນການຮັບເເຕ້ມສະສົມ"  # Example message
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


@app.route('/getpiontinstep/<user_id>/<point_>/<total_point>')
def getpoint(user_id,point_,total_point):
    
    # Prepare message data
    message_data = {
        "to": user_id,  # Specify the Line ID of the recipient
        "messages": [
            {
                "type": "text",
                "text": f"ສະແດງຄວາມຍິນດີ\nທ່ານໃດ້ຮັບເພີ່ມ {point_} \n--------------\n++ທ່ານມີຄະແນນສະສົມ {total_point} ຄະແນນ"  # Example message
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
        return 'complete'
        print("Message sent successfully.")
    else:
        print(f"Failed to send message: {response.status_code} {response.text}")




def final_point_luckynumber(user_id,total_point,lucky_draw):
    
    # Prepare message data
    message_data = {
        "to": user_id,  # Specify the Line ID of the recipient
        "messages": [
            {
                "type": "text",
                "text": f"ສະແດງຄວາມຍິນດີ\n++ທ່ານມີຄະແນນສະສົມຄົບ {total_point} ຄະແນນ \n==========================\n++ກະລຸນາກວດເບີ່ງໜາຍເລກນຳໂຊກຂອງທ່ານຢຸ່ທີ່ ປຸ່ມ ຊິງໂຊກ"  # Example message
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


# def ramdom():
#     with getcursorbt() as cur:
#         # Randomly select one code from gen_lucky_draw
#         cur.execute("""
#             SELECT code
#             FROM gen_lucky_draw
#             ORDER BY random()
#             LIMIT 1;
#         """)
#         result = cur.fetchone()  # Fetch one random code
#         if result:
#             random_code = result[0]  # Get the random code value
#             # Update odg_trip_employee with the random code where emp_code = '22020'
#             cur.execute("""
#                 UPDATE odg_trip_employee
#                 SET luckky_number = %s
#                 WHERE emp_code = '22020';
#             """, (random_code,))