from flask import Flask,render_template,jsonify
from app import app
from dbconn import *
from datetime import datetime

from dbconods import *

@app.route('/odservicelogin', methods=['POST'])
def odservicelogin():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        sql = "SELECT  code, name_1, roles FROM users where username=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
    return jsonify(data) 


@app.route('/jobfor_add_tech/<id>')
def jobfor_add_tech(id):
    print(id)
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code, time_register::text, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish, job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date , location_inst,
                        pro_sn, tech_confirm, tech_before, pro_type_code,user_assigt,assigt_time
                        FROM ods_tb_install where job_finish isnull and appoint_date::date<=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/listforchecking')
def listforchecking():
    print(id)
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code, time_register::text, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish, job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date, location_inst,
                        pro_sn, tech_confirm, tech_before, pro_type_code,user_assigt,assigt_time
                        FROM ods_tb_install where start_checking notnull and checking_complete  isnull""",)
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/listforcheckingdetail/<id>')
def listforcheckingdetail(id):
    print(id)
    with getcursorods() as cur:
        cur.execute("""SELECT standard_id,b.name_1, job_code, emp_code, pic, approve_status, a.remark, user_approve, date_time
                        FROM ods_install_standard_in_job a
                        left join ods_install_standard b on b.code=a.standard_id
                        where job_code=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/job_inprocess')
def job_inprocess():
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,to_char(doc_ref_date,'dd-MM-yyyy HH24:MI') as doc_ref_date,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code,to_char(time_register,'dd-MM-yyyy HH24:MI') as  time_register, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish, job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as  appoint_date, location_inst,
                        pro_sn,coalesce(to_char(tech_confirm,'dd-MM-yyyy HH24:MI'),'') as  tech_confirm, tech_before, pro_type_code,user_assigt,to_char(assigt_time,'dd-MM-yyyy HH24:MI') as assigt_time,appoint_change,
                        (select json_agg(row) from ( 
                        SELECT  job_code, emp_code, old_appoint_time, new_appoint_time, remark, approve_status, user_approve, status, date_time
                        FROM ods_install_appoint_change_job where job_code=a.code  ) 
                        row) as list,
                        case when tech_confirm isnull then 'ລໍຖ້າຮັບjob'else case when
						used_spare=1 then 
                        case when reg_start isnull then 'ລໍຖ້າເບີກອາໄຫຼ່'
                        when reg_finish isnull then 'ກຳລັງເບີກ' 
                        when pick_finish isnull then 'ລໍຖ້າຮັບອາໃຫຼ່' 
                        when start_install isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                        when start_checking isnull then 'ກຳລັງຕິດຕັ້ງ'
                        when checking_complete isnull then 'ລໍຖ້າກວດງານ'
                        when finish_install isnull then 'ລໍຖ້າປິດງານ'                    
                        when complain_status= 0 then 'ລໍຖ້າລູກຄ້າປະເມີນ' 
                        when job_finish isnull then 'ລໍຖ້າ Admin ປິດງານ' else 
                        'ສຳເລັດການຕິດຕັ້ງ'
                        end else 
                        case when start_install isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                        when start_checking isnull then 'ກຳລັງຕິດຕັ້ງ'
                        when checking_complete isnull then 'ລໍຖ້າກວດງານ'
                        when finish_install isnull then 'ລໍຖ້າປິດງານ'                    
                        when complain_status =0 then 'ລໍຖ້າລູກຄ້າປະເມີນ' 
                        when job_finish isnull then 'ລໍຖ້າ Admin ປິດງານ' else 
                        'ສຳເລັດການຕິດຕັ້ງ' 
                        end end end as job_status,
                        coalesce(to_char(date_time_checkin,'dd-MM-yyyy HH24:MI'),'') as date_time_checkin,
						coalesce(to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') ,'') as date_time_checkout
                        FROM ods_tb_install a
						left join ods_checkin_checkout_install b on b.job_id=a.code
             where job_finish isnull and tech_code notnull and tech_confirm notnull""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/job_completebymgt/<id>')
def job_completebymgt(id):
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,to_char(doc_ref_date,'dd-MM-yyyy HH24:MI') as doc_ref_date,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code,to_char(time_register,'dd-MM-yyyy HH24:MI') as  time_register, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish,to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as  appoint_date, location_inst,
                        pro_sn,coalesce(to_char(tech_confirm,'dd-MM-yyyy HH24:MI'),'') as  tech_confirm, tech_before, pro_type_code,user_assigt,to_char(assigt_time,'dd-MM-yyyy HH24:MI') as assigt_time,
                        appoint_change,
                        coalesce(to_char(date_time_checkin,'dd-MM-yyyy HH24:MI'),'') as date_time_checkin,
						coalesce(to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') ,'') as date_time_checkout
                        FROM ods_tb_install a
						left join ods_checkin_checkout_install b on b.job_id=a.code
                         where job_finish::date=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/listtechical')
def listtechical():
    with getcursorods() as cur:
        cur.execute("""SELECT roworder, code, name_1, name_2, username, password, roles
                        FROM users where roles in ('technical','headtechnical')""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/listtimechangforap')
def listtimechangforap():
    with getcursorods() as cur:
        cur.execute("""SELECT  job_code,item_name, emp_code,to_char(old_appoint_time,'dd-MM-yyyy HH24:MI') as old_appoint_time,to_char(new_appoint_time,'dd-MM-yyyy HH24:MI') as  new_appoint_time, a.remark, approve_status, user_approve, date_time
                        FROM ods_install_appoint_change_job a
                        left join public.ods_tb_install b on b.code=a.job_code
                        where approve_status=0""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/job_iscancelmgt/<id>')
def job_iscancelmgt(id):
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,to_char(doc_ref_date,'dd-MM-yyyy HH24:MI') as doc_ref_date,  cust_code, item_code, item_name, a.status, complain_status, complain_cust,
                        a.remark, user_created, user_edit, tech_code,to_char(time_register,'dd-MM-yyyy HH24:MI') as  time_register, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish,to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as  appoint_date, location_inst,
                        pro_sn,coalesce(to_char(tech_confirm,'dd-MM-yyyy HH24:MI'),'') as  tech_confirm, tech_before, pro_type_code,user_assigt,to_char(assigt_time,'dd-MM-yyyy HH24:MI') as assigt_time,
                        appoint_change,b.remark as cancel_remark,coalesce(to_char(date_time,'dd-MM-yyyy HH24:MI'),'') as  date_time,user_approve
                        FROM ods_tb_install a
                        left join public.ods_install_cancel_job b on b.job_code=a.code
                        where is_cancel=0 and date_time::date=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/install_standard')
def install_standard():
    with getcursorods() as cur:
        cur.execute("""
                    SELECT code, name_1, coalesce(remRark,'') as remark  FROM ods_install_standard 
                    where code not in (select standard_id  from ods_install_standard_in_job where status='0')""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/install_standard_in_job/<id>')
def install_standard_in_job(id):
    with getcursorods() as cur:
        cur.execute("""
                    select standard_id,name_1 as standard_name,pic,a.remark,approve_status from ods_install_standard_in_job a
                    left join ods_install_standard b on b.code=a.standard_id
                    where job_code=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/job_tech_getjob')
def job_tech_getjob():
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code,to_char(time_register,'dd-MM-yyyy HH24:MI') as  time_register, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish, job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as  appoint_date, location_inst,
                        pro_sn, tech_confirm, tech_before, pro_type_code,user_assigt,to_char(assigt_time,'dd-MM-yyyy HH24:MI') as assigt_time
                        FROM ods_tb_install where job_finish isnull and tech_code notnull and tech_confirm isnull""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/alljobpendingbytech/<id>')
def alljobpendingbytech(id):
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code,to_char(time_register,'dd-MM-yyyy HH24:MI') as  time_register, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish, job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as  appoint_date, location_inst,
                        pro_sn, tech_confirm, tech_before, pro_type_code,user_assigt,to_char(assigt_time,'dd-MM-yyyy HH24:MI') as assigt_time
                        FROM ods_tb_install where job_finish isnull and tech_code=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/job_tech_getjob_byid/<id>')
def job_tech_getjob_byid(id):
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code,to_char(time_register,'dd-MM-yyyy HH24:MI') as  time_register, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish, job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date, location_inst,
                        pro_sn, tech_confirm, tech_before, pro_type_code,user_assigt,to_char(assigt_time,'dd-MM-yyyy HH24:MI') as assigt_time
                        FROM ods_tb_install where job_finish isnull and tech_code=%s and tech_confirm isnull""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/job_inprocess_byid', methods=['POST'])
def job_inprocess_byid():
    with getcursorods() as cur:
        body = request.get_json()
        cur.execute("""SELECT  code, doc_ref_1,to_char(doc_ref_date,'dd-MM-yyyy HH24:MI') as doc_ref_date,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code,to_char(time_register,'dd-MM-yyyyHH24:MI') as  time_register, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish, job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as  appoint_date, location_inst,
                        pro_sn,coalesce(to_char(tech_confirm,'dd-MM-yyyy HH24:MI'),'') as  tech_confirm, tech_before, pro_type_code,user_assigt,to_char(assigt_time,'dd-MM-yyyy HH24:MI') as assigt_time,appoint_change,
                        (select json_agg(row) from ( 
                        SELECT  job_code, emp_code, old_appoint_time, new_appoint_time, remark, approve_status, user_approve, status, date_time
                        FROM ods_install_appoint_change_job where job_code=a.code  ) 
                        row) as list,
                        case when tech_confirm isnull then 'ລໍຖ້າຮັບjob'else case when
						used_spare=1 then 
                        case when reg_start isnull then 'ລໍຖ້າເບີກອາໄຫຼ່'
                        when reg_finish isnull then 'ກຳລັງເບີກ' 
                        when pick_finish isnull then 'ລໍຖ້າຮັບອາໃຫຼ່' 
                        when start_install isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                        when start_checking isnull then 'ກຳລັງຕິດຕັ້ງ'
                        when checking_complete isnull then 'ລໍຖ້າກວດງານ'
                        when finish_install isnull then 'ລໍຖ້າປິດງານ'                    
                        when complain_status= 0 then 'ລໍຖ້າລູກຄ້າປະເມີນ' 
                        when job_finish isnull then 'ລໍຖ້າ Admin ປິດງານ' else 
                        'ສຳເລັດການຕິດຕັ້ງ'
                        end else 
                        case when start_install isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                        when start_checking isnull then 'ກຳລັງຕິດຕັ້ງ'
                        when checking_complete isnull then 'ລໍຖ້າກວດງານ'
                        when finish_install isnull then 'ລໍຖ້າປິດງານ'                    
                        when complain_status =0 then 'ລໍຖ້າລູກຄ້າປະເມີນ' 
                        when job_finish isnull then 'ລໍຖ້າ Admin ປິດງານ' else 
                        'ສຳເລັດການຕິດຕັ້ງ' 
                        end end end as job_status
                        FROM ods_tb_install a where job_finish isnull and is_cancel=0 and  tech_code=%s and  appoint_date::date<=%s""",(body['emp_code'],body['appoint_date']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/job_completebyid/<id>')
def job_completebyid(id):
    with getcursorods() as cur:
        cur.execute("""SELECT  code, doc_ref_1,  cust_code, item_code, item_name, status, complain_status, complain_cust,
                        remark, user_created, user_edit, tech_code,to_char(time_register,'dd-MM-yyyy HH24:MI') as  time_register, reg_start, reg_finish, pick_finish,
                        start_install, finish_install, complain_finish, job_finish, create_date_time_now, install_type,
                        doc_ref_date, pro_brand, pro_model, pro_type, pro_size, used_spare,to_char(appoint_date,'dd-MM-yyyy HH24:MI') as  appoint_date, location_inst,
                        pro_sn, tech_confirm, tech_before, pro_type_code,user_assigt,to_char(assigt_time,'dd-MM-yyyy HH24:MI') as assigt_time
                        FROM ods_tb_install where job_finish notnull and tech_code=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})







@app.route('/listjob_waiting_cancel/<id>')
def listjob_waiting_cancel(id):
    with getcursorods() as cur:
        cur.execute("""SELECT job_code,time_register,doc_ref_1, emp_code, approve_status, a.remark, user_approve, date_time,to_char(appoint_date,'dd-MM-yyyy') as appoint_date
                    FROM ods_install_cancel_job a
                    left join ods_tb_install b on b.code=a.job_code
                    where  emp_code=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})
@app.route('/assigtjob', methods=['POST'])
def assigtjob():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set tech_code=%s,user_assigt=%s,assigt_time=%s where code=%s""",
                        (body['emp_code'],body['user_assigt'],body['doc_date'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200


@app.route('/techreciptjob', methods=['POST'])
def techreciptjob():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set tech_confirm=%s where code=%s""",
                        (body['doc_date'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200

@app.route('/pickup_part', methods=['POST'])
def pickup_part():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set pick_finish=%s where code=%s""",
                        (body['doc_date'],body['doc_no']))
        cur.execute("""update ods_tb_install_detail set pick_finish=%s where code=%s""",
                        (body['doc_date'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200

@app.route('/cancel_install_job', methods=['POST'])
def cancel_install_job():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set is_cancel=1 where code=%s""",
                        (body['doc_no'],))
        cur.execute("""INSERT INTO ods_install_cancel_job(job_code, emp_code, remark, date_time)
	VALUES (%s,%s,%s,%s);""",(body['doc_no'],body['emp_code'],body['remark'],body['doc_date']))
    return jsonify({
        "status":"complete"
    }),200



@app.route('/checkin_install', methods=['POST'])
def checkin_install():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set start_install=%s where code=%s""",
                        (body['time_in'],body['doc_no']))
        cur.execute("""INSERT INTO ods_checkin_checkout_install
                    (job_id, emp_id, date_time_checkin, latlng_checkin, pic_checkin)
                    VALUES (%s,%s,%s,%s,%s);""",
                        (body['doc_no'],body['emp_code'],body['time_in'],body['latlng_checkin'],body['pic1']))
    return jsonify({
        "status":"complete"
    }),200
@app.route('/checkout_install', methods=['POST'])
def checkout_install():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set finish_install=%s where code=%s""",
                        (body['time_in'],body['doc_no']))
        cur.execute("""update ods_checkin_checkout_install set date_time_checkout=%s, latlng_checkout=%s, sign=%s
                    where job_id=%s""",(body['time_in'],body['latlng'],body['sign'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200
@app.route('/complete_install', methods=['POST'])
def complete_install():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set start_checking=%s where code=%s""",
                        (body['time_in'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200



@app.route('/save_install_standard', methods=['POST'])
def save_install_standard():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""INSERT INTO ods_install_standard_in_job(standard_id, job_code, emp_code, pic, approve_status, remark,date_time, status)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s);""",
                        (body['standard_id'],body['doc_no'],body['emp_code'],body['pic1'],0,body['remark'],body['time_in'],0))
    return jsonify({
        "status":"complete"
    }),200


@app.route('/change_appoint_install', methods=['POST'])
def change_appoint_install():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set appoint_date=%s,appoint_change=1 where code=%s""",
                        (body['new_appoint'],body['doc_no']))
        cur.execute("""INSERT INTO ods_install_appoint_change_job(job_code, emp_code, old_appoint_time,
                     new_appoint_time, remark, date_time)VALUES (%s,%s,%s,%s,%s,%s);""",
                        (body['doc_no'],body['emp_code'],body['old_appoint'],body['new_appoint'],body['remark'],body['doc_date']))
    return jsonify({
        "status":"complete"
    }),200


@app.route('/tech_cancle_job_install/<id>')
def tech_cancle_job_install(id):
    with getcursorods() as cur:
        cur.execute("""update ods_tb_install set tech_confirm=null where  code=%s""",(id,))
    return jsonify({
        "status":"complete"
    }),200



@app.route('/passchecking', methods=['POST'])
def passchecking():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("UPDATE ods_install_standard_in_job SET approve_status=1, user_approve=%s WHERE job_code=%s",
                        (body['emp_code'],body['job_code']))
        cur.execute("UPDATE public.ods_tb_install SET  checking_complete=%s WHERE code=%s",(body['doc_date'],body['job_code'] ))
    return jsonify({
        "status":"complete"
    }),200


@app.route('/approve_change_time', methods=['POST'])
def approve_change_time():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("UPDATE ods_install_standard_in_job SET approve_status=1, user_approve=%s WHERE job_code=%s",
                        (body['emp_code'],body['job_code']))
        cur.execute("UPDATE public.ods_tb_install SET  checking_complete=%s WHERE code=%s",(body['doc_date'],body['job_code'] ))
    return jsonify({
        "status":"complete"
    }),200




# ລະບົບສ້ອມແປງ
@app.route('/jobrpforwaitingassight')
def jobrpforwaitingassight():
    print(id)
    with getcursorods() as cur:
        cur.execute("""SELECT a.name_1,sn,p_model,p_brand,issue, warrunty,c.name_1 as service_type,emp_code,time_register,b.name_1 as cust_name,tel FROM public.tb_product a
                        left join ar_customer b on a.cust_code=b.code 
                        left join ods_service_type c on c.code=a.service_type limit 10""",)
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


