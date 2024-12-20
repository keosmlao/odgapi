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
        sql = "SELECT  code, name_1, sale_hub_user,area_paybill as bu FROM erp_user where code=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
    return jsonify(data) 


@app.route('/jobfor_add_tech', methods=['POST'])
def jobfor_add_tech():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""SELECT job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date, a.remark, emp_code,name_1 as cust_name,telephone
                        ,(select json_agg(row) from ( 
                        SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                        row) as list,bu
                        FROM odg_service_install a
                        left join ar_customer b on b.code=a.cust_code
                        where appoint_date::date <=%s  and a.bu=%s and emp_code isnull""",(body['appoint_date'],body['bu'],))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})
@app.route('/listtechical/<bu>')
def listtechical(bu):
    with getcursorods() as cur:
        cur.execute("""
                    select code,name_1,
                    (select count(job_code) from public.odg_service_install where job_finish isnull and emp_code=a.code and is_cancel =0) as all_job,
                    (select count(job_code) from public.odg_service_install where job_finish isnull and emp_confirm isnull and emp_code=a.code and is_cancel =0) as not_confirm,
                    (select count(job_code) from public.odg_service_install where job_finish isnull and emp_confirm notnull and emp_code=a.code and is_cancel =0) as comfirm 
                    from erp_user a where side='400' and sale_hub_user in ('technical','headtechnical') and  area_paybill = ANY(%s) and side='400' """,(bu.split(','),))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/assigtjob', methods=['POST'])
def assigtjob():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update odg_service_install set emp_code=%s,assigh_user=%s,assigh_time=%s where job_code=%s""",
                        (body['emp_code'],body['user_assigt'],body['doc_date'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200


@app.route('/job_tech_getjob', methods=['POST'])
def job_tech_getjob():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date, a.remark, emp_code,b.name_1 as cust_name,b.telephone
                        ,(select json_agg(row) from ( 
                        SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                        row) as list,bu,c.name_1 as emp_name
                        FROM odg_service_install a
                        left join ar_customer b on b.code=a.cust_code
                        left join erp_user c on c.code=a.emp_code
                        where appoint_date::date<=%s and a.bu=%s and emp_code notnull and  emp_confirm isnull""",(body['appoint_date'],body['bu'],))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/listforchecking')
def listforchecking():
    with getcursorods() as cur:
        cur.execute("""SELECT job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date, a.remark, emp_code,b.name_1 as cust_name,b.telephone
                ,(select json_agg(row) from ( 
                SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                row) as list,bu,c.name_1 as emp_name
                FROM odg_service_install a
                left join ar_customer b on b.code=a.cust_code
                left join erp_user c on c.code=a.emp_code  
                where checking_start notnull and checking_finish isnull""",)
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/listforcheckingdetail/<id>')
def listforcheckingdetail(id):
    with getcursorods() as cur:
        cur.execute("""SELECT standard_id,b.name_1, job_code, emp_code, pic, approve_status, a.remark, user_approve, date_time
                        FROM odg_service_install_standard_in_job a
                        left join odg_service_install_standard b on b.code=a.standard_id
                        where job_code=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/job_inprocess', methods=['POST'])
def job_inprocess():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ'
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_finish isnull and appoint_date::date<=%s and emp_confirm notnull and is_cancel=0 and bu=%s""",
                    (body['appoint_date'],body['bu']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/job_inprocessbyadmin', methods=['POST'])
def job_inprocessbyadmin():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ' 
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_finish isnull and appoint_date::date<=%s and is_cancel=0""",
                    (body['appoint_date'],))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/job_for_close', methods=['POST'])
def job_for_close():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ'
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_finish isnull and date_time_checkout notnull   and is_cancel=0""")
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/job_completebymgt', methods=['POST'])
def job_completebymgt():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy HH24:MI') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy HH24:MI') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ'
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner,to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_finish notnull and job_date::date=%s and is_cancel=0""",
                    (body['job_date'],))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/job_install_all', methods=['POST'])
def job_install_all():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy HH24:MI') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy HH24:MI') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ'
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner,to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_date::date=%s""",
                    (body['job_date'],))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/job_install_allbytech', methods=['POST'])
def job_install_allbytech():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy HH24:MI') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy HH24:MI') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ' 
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner,to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_date::date=%s and a.emp_code=%s""",
                    (body['job_date'],body['emp_code']))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})

@app.route('/job_install_cancle', methods=['POST'])
def job_install_cancle():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy HH24:MI') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy HH24:MI') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ'
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner,to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_date::date=%s and is_cancel=1 """,
                    (body['job_date'],))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})
@app.route('/listtimechangforap')
def listtimechangforap():
    with getcursorods() as cur:
        cur.execute("""SELECT  a.job_code, a.emp_code,to_char(old_appoint_time,'dd-MM-yyyy HH24:MI') as old_appoint_time,to_char(new_appoint_time,'dd-MM-yyyy HH24:MI') as  new_appoint_time, a.remark, approve_status, user_approve, date_time
                        FROM odg_service_install_appoint_change_job a
                        left join public.odg_service_install b on b.job_code=a.job_code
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

@app.route('/install_standard/<id>')
def install_standard(id):
    with getcursorods() as cur:
        cur.execute("""
                    SELECT code, name_1, coalesce(remark,'') as remark  FROM odg_service_install_standard 
                    where code not in (select standard_id  from odg_service_install_standard_in_job where status='0' and job_code=%s)""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/install_standard_in_job/<id>')
def install_standard_in_job(id):
    with getcursorods() as cur:
        cur.execute("""
                    select standard_id,name_1 as standard_name,pic,a.remark,approve_status from odg_service_install_standard_in_job a
                    left join odg_service_install_standard b on b.code=a.standard_id
                    where job_code=%s""",(id,))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})



@app.route('/jobwaitingtechaccept', methods=['POST'])
def jobwaitingtechaccept():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""SELECT job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date, a.remark, emp_code,b.name_1 as cust_name,b.telephone
                        ,(select json_agg(row) from ( 
                        SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                        row) as list,bu,c.name_1 as emp_name
                        FROM odg_service_install a
                        left join ar_customer b on b.code=a.cust_code
                        left join erp_user c on c.code=a.emp_code  
                    where emp_confirm isnull and emp_code=%s and appoint_date::date=%s """,(body['emp_code'],body['appoint_date'],))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/techreciptjob', methods=['POST'])
def techreciptjob():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update odg_service_install set emp_confirm=%s where job_code=%s""",
                        (body['doc_date'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200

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
        print(body)
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date,appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,date_time_checkin,latlng_checkin,pic_checkin,latlng_checkout,date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' end as job_status 
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
                    where job_finish isnull and  a.emp_code=%s and  appoint_date::date<=%s and emp_confirm notnull and is_cancel=0""",
                    (body['emp_code'],body['appoint_date']))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/tech_cancle_job_install/<id>')
def tech_cancle_job_install(id):
    with getcursorods() as cur:
        cur.execute("""update odg_service_install set emp_confirm=null where  job_code=%s""",(id,))
    return jsonify({
        "status":"complete"
    }),200

@app.route('/cancel_install_job', methods=['POST'])
def cancel_install_job():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update odg_service_install set is_cancel=1 where job_code=%s""",
                        (body['doc_no'],))
        cur.execute("""INSERT INTO odg_service_install_cancel_job(job_code, emp_code, remark, date_time)
	VALUES (%s,%s,%s,%s);""",(body['doc_no'],body['emp_code'],body['remark'],body['doc_date']))
    return jsonify({
        "status":"complete"
    }),200

@app.route('/change_appoint_install', methods=['POST'])
def change_appoint_install():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update odg_service_install set appoint_date=%s,appoint_change=1 where job_code=%s""",
                        (body['new_appoint'],body['doc_no']))
        cur.execute("""INSERT INTO odg_service_install_appoint_change_job(job_code, emp_code, old_appoint_time,
                     new_appoint_time, remark)VALUES (%s,%s,%s,%s,%s);""",
                        (body['doc_no'],body['emp_code'],body['old_appoint'],body['new_appoint'],body['remark']))
    return jsonify({
        "status":"complete"
    }),200


@app.route('/job_completebyid', methods=['POST'])
def job_completebyid():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy HH24:MI') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy HH24:MI') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ'
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner,to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_finish notnull and job_date::date=%s and is_cancel=0 and a.emp_code=%s
                    """,(body['job_date'],body['emp_code']))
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




@app.route('/checkin_install', methods=['POST'])
def checkin_install():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        # cur.execute("""update odg_service_install set start_install=%s where job_code=%s""",
        #                 (body['time_in'],body['doc_no']))
        cur.execute("""INSERT INTO odg_service_install_checkin_checkout
                    (job_code, emp_code, date_time_checkin, latlng_checkin, pic_checkin)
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
        # cur.execute("""update ods_tb_install set finish_install=%s where code=%s""",
        #                 (body['time_in'],body['doc_no']))
        cur.execute("""update odg_service_install_checkin_checkout set date_time_checkout=%s, latlng_checkout=%s, sign=%s
                    where job_code=%s""",(body['time_in'],body['latlng'],body['sign'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200
@app.route('/complete_install', methods=['POST'])
def complete_install():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update odg_service_install set checking_start=%s where job_code=%s""",
                        (body['time_in'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200



@app.route('/save_install_standard', methods=['POST'])
def save_install_standard():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""INSERT INTO odg_service_install_standard_in_job(standard_id, job_code, emp_code, pic, approve_status, remark,date_time, status)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s);""",
                        (body['standard_id'],body['doc_no'],body['emp_code'],body['pic1'],0,body['remark'],body['time_in'],0))
    return jsonify({
        "status":"complete"
    }),200

@app.route('/update_install_standard', methods=['POST'])
def update_install_standard():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update  odg_service_install_standard_in_job set  pic=%s, approve_status=0,date_time=%s where standard_id=%s and job_code=%s""",
                        (body['pic1'],body['time_in'],body['standard_id'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200





@app.route('/passchecking', methods=['POST'])
def passchecking():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("UPDATE odg_service_install_standard_in_job SET approve_status=1, user_approve=%s WHERE job_code=%s",
                        (body['emp_code'],body['job_code']))
        cur.execute("UPDATE public.odg_service_install SET  checking_finish=%s WHERE job_code=%s",(body['doc_date'],body['job_code'] ))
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


@app.route('/jobpeningforopeninstall')
def jobpeningforopeninstall():
    with getcursorods() as cur:
        cur.execute("""select to_char(a.doc_date,'dd-MM-yyyy') as doc_date,a.doc_no,a.cust_code,c.name_1 as cust_name,c.telephone,sale_code,
                        remark_4 as time_installation,send_date,  coalesce(latitude::text,'0') as latitude,coalesce(longitude::text,'0') as longitude,d.name_1 as sale_name,
                        (select json_agg(row) from ( 
                        SELECT  item_code,item_name,qty,unit_code
                        FROM ic_trans_detail where doc_no=a.doc_no and  item_code like '970101%' ) 
                        row) as list
                        from ic_trans a
                        left join ic_trans_shipment b on b.doc_no=a.doc_no
                        left join ar_customer c on c.code=a.cust_code
                        left join erp_user d on d.code=a.sale_code
                        where a.doc_no in (select doc_no from ic_trans_detail 
                        where item_code like '970101%' and trans_flag='44' and case when ref_cust_code='' then '0' else ref_cust_code end::int-qty !=0) and a.doc_date>='2024-11-08' """,)
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})

@app.route('/listworkinginjob/<id>')
def listworkinginjob(id):
    print(id)
    with getcursorods() as cur:
        cur.execute("""SELECT  item_code,item_name,qty,unit_code FROM ic_trans_detail where item_code like %s and (case when ref_cust_code='' then '0' else ref_cust_code end::int-qty !=0) and doc_no=%s""",('970101%',id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})



@app.route('/listproductinjob/<id>')
def listproductinjob(id):
    print(id)
    with getcursorods() as cur:
        cur.execute("""SELECT  item_code,item_name,qty,unit_code FROM ic_trans_detail where item_code like %s and (ref_cust_code='' or ref_cust_code isnull) and doc_no=%s""",('11%',id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/updateBillintrans', methods=['POST'])
def updateBillintrans():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""update ic_trans_detail set ref_cust_code=%s where  doc_no=%s and item_code=%s""",(body['status'],body['doc_no'],body['item_code']))
    return jsonify({
        "status":"complete"
    }),200

@app.route('/saveopenjobinstall', methods=['POST'])
def saveopenjobinstall():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        dateTimeObj = datetime.now()
        get_docmonth = dateTimeObj.strftime("%Y%m")
        cur.execute("SELECT  max(SUBSTRING(job_code,4)) as job_code FROM odg_service_install where job_code like'INT%'")
        data = cur.fetchone() 
        if data['job_code']==None:
            doc_no='INT'+str(get_docmonth+'00001')
        else:
            doc_no='INT'+str(int(data['job_code'])+1)
        print(body['detail'])
        cur.execute("""
                    INSERT INTO odg_service_install(job_code, job_date, ref_doc_no, cust_code, latlng, appoint_date, remark, user_created,bu)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s);""",(doc_no,body['job_date'],body['doc_no'],body['cust_code'],body['latlng']
                    ,body['appoint_date'],body['remark'],body['user_created'],body['bu']))
        for item in body['detail']:
            cur.execute("""
                        INSERT INTO odg_service_install_detail(job_code, job_date, ref_doc_no, cust_code, item_code, 
                        item_name, item_code_1, item_name_1, qty, unit_code, user_created)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);""",
            (doc_no,body['job_date'],body['doc_no'],body['cust_code'],item['item_code'],item['item_name'],
             item['item_code_1'],item['item_name_1'],item['qty'],item['unit_code'],body['user_created']))
    return jsonify({
        "status":"complete"
    }),200


@app.route('/listjobopenbydate/<id>')
def listjobopenbydate(id):
    print(id)
    with getcursorods() as cur:
        cur.execute("""
                SELECT job_code, to_char(job_date,'dd-MM-yyyy') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy') as appoint_date, a.remark,
                     coalesce(emp_code,'') as emp_code,name_1 as cust_name,telephone
                ,(select json_agg(row) from ( 
                SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                row) as list
                FROM odg_service_install a
                left join ar_customer b on b.code=a.cust_code
                where job_date::date=%s""",(id,))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify({'list':listitem})


@app.route('/closejobinstall', methods=['POST'])
def closejobinstall():
    body = request.get_json()
    print(body)
    with getcursorods() as cur:
        cur.execute("""update odg_service_install set job_finish=%s where  job_code=%s""",(body['doc_date'],body['doc_no']))
    return jsonify({
        "status":"complete"
    }),200




@app.route('/total_transection')
def total_transection():
    with getcursorods() as cur:
        cur.execute("""select 
                    (select count(doc_no) from ic_trans_detail where   item_code like '970101%' and doc_date>='2024-10-01') as all_job,
                    (select count(doc_no) from ic_trans_detail where   item_code like '970101%' and doc_date>='2024-10-01' 
                    and doc_no not in(select ref_doc_no from odg_service_install)) as pending,
                    count(job_code) as open,
                    count(case when is_cancel=0 and job_finish isnull then  job_code end) as inprocess,
                    count(case when is_cancel=1 then  job_code end) as job_cancle,
                    count(case when is_cancel=0 and job_finish notnull then  job_code end) as job_finish
                    from odg_service_install""")
        listitem = cur.fetchone()
    return jsonify(listitem)


# MANAGER

@app.route('/job_completeallmgt', methods=['POST'])
def job_completeallmgt():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy HH24:MI') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy HH24:MI') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ'
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner,
					to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish,to_char(checking_start,'dd-MM-yyyy HH24:MI') as checking_start
                    ,to_char(checking_finish,'dd-MM-yyyy HH24:MI') as  checking_finish
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_finish notnull and job_finish::date=%s and is_cancel=0 and job_finish notnull""",(body['job_date'],))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/alltransbymgt', methods=['POST'])
def alltransbymgt():
    body = request.get_json()
    with getcursorods() as cur:
        cur.execute("""SELECT a.job_code, to_char(job_date,'dd-MM-yyyy HH24:MI') as job_date, ref_doc_no, ref_doc_date, cust_code, latlng, to_char(appoint_date,'dd-MM-yyyy HH24:MI') as appoint_date,
                    appoint_date as appoint_date_v, a.remark, a.emp_code,b.name_1 as cust_name,b.telephone
                    ,(select json_agg(row) from ( 
                    SELECT  item_code,item_name,item_code_1,item_name_1,qty,unit_code FROM odg_service_install_detail where job_code=a.job_code ) 
                    row) as list,bu,c.name_1 as emp_name,to_char(date_time_checkin,'dd-MM-yyyy HH24:MI') as date_time_checkin,COALESCE(latlng_checkin,'') as latlng_checkin,pic_checkin,
                    COALESCE(latlng_checkout,'') as latlng_checkout,
                    to_char(date_time_checkout,'dd-MM-yyyy HH24:MI') as date_time_checkout,sign,
                    case when emp_confirm isnull then 'ລໍຖ້າຈັດຊ່າງ'
                    when emp_confirm isnull then 'ລໍຖ້າຊ່າງຮັບ'
                    when date_time_checkin isnull then 'ລໍຖ້າຕິດຕັ້ງ'
                    when checking_start isnull then 'ກຳລັງຕິດຕັ້ງ'
                    when checking_finish  isnull then 'ລໍຖ້າກວດງານ'
                    when date_time_checkout isnull then 'ລໍຖ້າຢືນຢິນອອກຈາກໜ້າງານ' 
                    when job_finish  isnull then 'ລໍຖ້າປິດງານ' else 'ປິດງານ' end as job_status,e.name_1 as assigner,
					to_char(job_finish,'dd-MM-yyyy HH24:MI') as job_finish,to_char(checking_start,'dd-MM-yyyy HH24:MI') as checking_start
                    ,to_char(checking_finish,'dd-MM-yyyy HH24:MI') as  checking_finish
                    FROM odg_service_install a
                    left join ar_customer b on b.code=a.cust_code
                    left join erp_user c on c.code=a.emp_code 
                    left join odg_service_install_checkin_checkout d on d.job_code=a.job_code
					left join erp_user e on e.code=a.assigh_user
                    where job_finish notnull and job_date::date=%s""",(body['job_date'],))
        listitem = cur.fetchall()
    return jsonify({'list':listitem})


@app.route('/total_transection_for_head')
def total_transection_for_head():
    with getcursorods() as cur:
        cur.execute("""select 
                count(case when is_cancel=0 and job_finish isnull then  job_code end) as all_job_working,
                count(case when is_cancel=0 and emp_code isnull then  job_code end) as no_emp,
                count(case when is_cancel=0 and emp_code notnull and emp_confirm isnull then  job_code end) as not_confirm,
                count(case when is_cancel=0 and emp_code notnull and emp_confirm notnull and job_finish isnull then  job_code end) as inprocess
                from odg_service_install""")
        listitem = cur.fetchone()
    return jsonify(listitem)


@app.route('/empDashboard/<id>')
def empDashboard(id):
    with getcursorods() as cur:
        cur.execute("""
                    select code,name_1,
                    (select count(job_code) from public.odg_service_install where job_finish isnull and emp_code=a.code and is_cancel =0) as all_job,
                    (select count(job_code) from public.odg_service_install where job_finish isnull and emp_confirm isnull and emp_code=a.code and is_cancel =0) as not_confirm,
                    (select count(job_code) from public.odg_service_install where job_finish isnull and emp_confirm notnull and emp_code=a.code and is_cancel =0) as comfirm 
                    from erp_user a where  code=%s """,(id,))
        listitem = cur.fetchone()
    return jsonify(listitem)


@app.route('/deleteitemobjob/<id>')
def deleteitemobjob(id):
    with getcursorods() as cur:
        cur.execute("delete from odg_service_install where job_code=%s",(id,))
        cur.execute("delete from odg_service_install_detail where job_code=%s",(id,))
        cur.execute("""update ic_trans_detail  a set ref_cust_code='' from odg_service_install_detail b where  a.doc_no=b.ref_doc_no and a.item_code=b.item_code and b.job_code=%s""",(id,))
    return jsonify({
        "status":"complete"
    }),200
