doc_no
item_code
item_name
unit_code
qty
wh_code
sh_shelf
sh_shelf
time_pay

CREATE TABLE IF NOT EXISTS odg_pomotion_free
(
    roworder serial PRIMARY KEY,
	ic_code character varying,
	unit_code character varying,
	qty numeric,
	from_qty numeric,
	to_qty numeric,
	from_date date,
	to_date date,
	free_ic_code character varying,
	free_ic_unit_code character varying,
	free_qty numeric,
	status smallint
)

CREATE TABLE IF NOT EXISTS odg_callcard_route_plan
(
    roworder serial PRIMARY KEY,
	ar_customer,
	sale_area character varying,
	logistic_area character varying,
	monthly_visit character varying,
	week_visit character varying,
	day_visit character varying,
	status smallint DEFAULT 0,
	checkin smallint DEFAULT 0,
	psi smallint DEFAULT 0,
	crm smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)
CREATE TABLE IF NOT EXISTS odg_callcard
(
	roworder serial PRIMARY KEY,
    route_id character varying ,
	doc_date date,
	cust_code character varying,
	sale_code character varying,
	latlng character varying,
	pic1 character varying,
	pic2 character varying,
	pic3 character varying,
	pic4 character varying,
	pic5 character varying,
	recomment character varying,
	plan_next_week character varying,
	time_in character varying,
	time_out character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)




CREATE TABLE IF NOT EXISTS odg_callcard_psi
(
	roworder serial PRIMARY KEY,
    route_id character varying ,
	doc_date date,
	cust_code character varying,
	sale_code character varying,
	item_code,
	item_name,
	qty  numeric,
	qty_count  numeric,
	qty_order  numeric,
	balance_qty  numeric,
	unit_code character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)
CREATE TABLE IF NOT EXISTS odg_crm_callcard
(
	roworder serial PRIMARY KEY,
    route_id character varying ,
	doc_date date,
	cust_code character varying,
	sale_code character varying,
	question character varying,
	answer character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)

CREATE TABLE IF NOT EXISTS crm_question_draft
(
	roworder serial PRIMARY KEY,
    route_id character varying ,
	cust_code character varying,
	sale_code character varying,
	question character varying,
	answer character varying
)


CREATE TABLE IF NOT EXISTS time_table
(
    roworder serial PRIMARY KEY,
	emp_ic character varying,
	doc_date  timestamp without time zone ,
	lat  character varying,
	lng  character varying,
	pic  character varying,
	user_created  character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS odg_trip_employee
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	status smallint
)


CREATE TABLE IF NOT EXISTS odg_trip_manager
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying
	status smallint
)



CREATE TABLE IF NOT EXISTS ods_checkin_checkout_install
(
    roworder serial PRIMARY KEY,
	job_id character varying,
	emp_id character varying,
	date_time_checkin timestamp without time zone DEFAULT now(),
	latlng_checkin character varying,
	pic_checkin character varying,
	latlng_checkout character varying,
	date_time_checkout timestamp without time zone,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS ods_install_standard_in_job
(
    roworder serial PRIMARY KEY,
	standard_id character varying,
	job_code character varying,
	emp_code character varying,
	pic  character varying,
	approve_status  status,
	remark character varying,
	user_approve character varying,
	status  character varying,
	created_date_time_now timestamp without time zone DEFAULT now()
)



CREATE TABLE IF NOT EXISTS ods_install_cancel_job
(
    roworder serial PRIMARY KEY,
	job_code character varying,
	emp_code character varying,
	approve_status  status,
	remark character varying,
	user_approve character varying,
	status  smallint DEFAULT 0,
	dat_time timestamp without time zone,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS ods_install_appoint_change_job
(
    roworder serial PRIMARY KEY,
	job_code character varying,
	emp_code character varying,
	old_appoint_time timestamp without time zone,
	new_appoint_time timestamp without time zone,
	remark character varying,
	approve_status  status,
	user_approve character varying,
	status  smallint DEFAULT 0,
	dat_time timestamp without time zone,
	created_date_time_now timestamp without time zone DEFAULT now()
)





CREATE TABLE IF NOT EXISTS odg_chatbot_line_noti
(
    roworder serial PRIMARY KEY,
	doc_date character varying,
	doc_no character varying,
	bill_type character varying,
	total_amount numeric,
	current_name character varying,
	sale_name character varying,
	sale_code character varying,
	trans_type character varying,
	line_pass smallint DEFAULT 0
)


CREATE TABLE IF NOT EXISTS ods_service_type
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	status smallint,
		created_date_time_now timestamp without time zone DEFAULT now()
)





CREATE TABLE IF NOT EXISTS leklao_tamla
(
    roworder serial PRIMARY KEY,
	code csharacter varying,
	name_1 character varying,
	pic_url character varying,
	status smallint,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS customer
(
    roworder serial PRIMARY KEY,
	code csharacter varying,
	name_1 character varying,
	afiliate character varying,
	token character varying,
	province character varying,
	distric character varying,
	village character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)



CREATE TABLE IF NOT EXISTS vansale_route_plan
(
    roworder serial PRIMARY KEY,
	doc_no character varying,
	doc_date date,
	sale_code character varying,
	approve_status smallint DEFAULT 0,
	approve_date timestamp without time zone,
	approve_user character varying,
	start_plan timestamp without time zone,
	finish_plan timestamp without time zone,
	creator_code character varying,
	area_code character varying,
	logistic_area character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
);

CREATE TABLE IF NOT EXISTS vansale_route_plan_detail
(
    roworder serial PRIMARY KEY,
	doc_no character varying,
	doc_date date
	cust_code character varying,
	sale_code character varying,
	checkin timestamp without time zone,
	latlng character varying,
	status smallint DEFAULT 0,
);

CREATE TABLE IF NOT EXISTS tb_bu
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
);


CREATE TABLE IF NOT EXISTS odg_service_install
(
    roworder serial PRIMARY KEY,
	job_code character varying,
	job_date timestamp without time zone  ,
	ref_doc_no  character varying,
	ref_doc_date date,
	cust_code  character varying,
	latlng  character varying,
	appoint_date date,
	remark  character varying,
	emp_code character varying,
	assigh_time timestamp without time zone,
	assigh_user character varying,
	emp_confirm timestamp without time zone,
	checking_start timestamp without time zone,
	checking_finish timestamp without time zone,
	is_cancel smallint DEFAULT 0,
	appoint_change smallint DEFAULT 0,
	job_finish timestamp without time zone,
	user_created character varying,
	created_date_time_now timestamp without time zone DEFAULT now()
)

CREATE TABLE IF NOT EXISTS odg_service_install_detail
(
    roworder serial PRIMARY KEY,
	job_code character varying,
	job_date timestamp without time zone  ,
	ref_doc_no  character varying,
	ref_doc_date date,
	cust_code  character varying,
	item_code  character varying,
	item_name character varying,
	item_code_1 character varying,
	item_name_1 character varying,
	qty numeric,
	unit_code character varying,
	emp_code character varying,
	status smallint DEFAULT 0,
	user_created character varying,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS odg_service_bu
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	status smallint,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS public.odg_service_install_appoint_change_job
(
   roworder serial PRIMARY KEY,
    job_code character varying COLLATE pg_catalog."default",
    emp_code character varying COLLATE pg_catalog."default",
    old_appoint_time timestamp without time zone,
    new_appoint_time timestamp without time zone,
    remark character varying COLLATE pg_catalog."default",
    approve_status smallint DEFAULT 0,
    user_approve character varying COLLATE pg_catalog."default",
    status smallint DEFAULT 0,
    date_time timestamp without time zone,
    created_date_time_now timestamp without time zone DEFAULT now()
)

CREATE TABLE IF NOT EXISTS public.odg_service_install_cancel_job
(
    roworder serial PRIMARY KEY,
    job_code character varying COLLATE pg_catalog."default",
    emp_code character varying COLLATE pg_catalog."default",
    approve_status smallint DEFAULT 0,
    remark character varying COLLATE pg_catalog."default",
    user_approve character varying COLLATE pg_catalog."default",
    status smallint DEFAULT 0,
    date_time timestamp without time zone,
    created_date_time_now timestamp without time zone DEFAULT now()
)

CREATE TABLE IF NOT EXISTS public.odg_service_install_standard
(
	    roworder serial PRIMARY KEY,
    code character varying COLLATE pg_catalog."default",
    name_1 character varying COLLATE pg_catalog."default",
    remark character varying COLLATE pg_catalog."default",
    status smallint,
    created_date_time_now timestamp without time zone DEFAULT now()
)
CREATE TABLE IF NOT EXISTS public.ods_service_install_standard_in_job
(
        roworder serial PRIMARY KEY,
    standard_id character varying COLLATE pg_catalog."default",
    job_code character varying COLLATE pg_catalog."default",
    emp_code character varying COLLATE pg_catalog."default",
    pic character varying COLLATE pg_catalog."default",
    approve_status smallint,
    remark character varying COLLATE pg_catalog."default",
    user_approve character varying COLLATE pg_catalog."default",
    created_date_time_now timestamp without time zone DEFAULT now(),
    date_time timestamp without time zone,
    status smallint
)




CREATE TABLE IF NOT EXISTS odg_vansale_bank_transection
(
    roworder serial PRIMARY KEY,
	doc_no character varying,
	doc_date character varying,
	bank_account character varying,
	total_amount character varying,
	pic,
	    created_date_time_now timestamp without time zone DEFAULT now(),
	status smallint
)


CREATE TABLE IF NOT EXISTS odg_vansale_dispatch
(
    roworder serial PRIMARY KEY,
	doc_no character varying,
	doc_date date,
	confirmdispatch_date  timestamp without time zone
	sign ,
	created_date_time_now timestamp without time zone DEFAULT now(),
	status smallint
)


CREATE TABLE IF NOT EXISTS odg_vansale_count_stock
(
    roworder serial PRIMARY KEY,
	doc_no character varying,
	doc_date date,
	item_count  character varying,
	wh_code  character varying,
	sh_code  character varying,
	doc_time  character varying,
	user_created  character varying,
	sign_comfirm_1  character varying,
	sign_comfirm_2  character varying,
	created_date_time_now timestamp without time zone DEFAULT now(),
	status smallint
)
CREATE TABLE IF NOT EXISTS odg_vansale_count_stock_detail
(
    roworder serial PRIMARY KEY,
	doc_no character varying,
	doc_date date,
	item_code  character varying,
	item_name  character varying,
	balance_qty numeric,
	count_qty numeric,
	wh_code  character varying,
	sh_code  character varying,
	doc_time  character varying,
	created_date_time_now timestamp without time zone DEFAULT now(),
	status smallint
)



CREATE TABLE IF NOT EXISTS odg_bu
(
	roworder serial PRIMARY KEY,
    code character varying,
	name_1 character varying,
	remark  character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now(),
)




CREATE OR REPLACE FUNCTION public.odg_wms_location_balance(
	odg_wh_code text,
	odg_shelf_code text,
	odg_shelf_code1 text)
    RETURNS TABLE(ic_code text, ic_name text, balance_qty numeric, ic_unit_code text, ic_wh_code text, ic_shelf_code text, ic_shelf_code1 text) 
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE PARALLEL UNSAFE
    ROWS 1000

AS $BODY$
BEGIN
    IF odg_shelf_code = '' AND odg_shelf_code1 = '' THEN
        RETURN QUERY
        SELECT item_code::TEXT, item_name::TEXT,
               SUM(CASE WHEN calc_flag = -1 THEN -1 * qty ELSE qty END)::NUMERIC,
               unit_code::TEXT, wh_code::TEXT, shelf_code::TEXT, shelf_code1::TEXT
        FROM odg_wms_trans_detail
        WHERE wh_code = odg_wh_code
        group by item_code, item_name,unit_code,wh_code,shelf_code,shelf_code1;
        
    ELSIF odg_shelf_code != '' AND odg_shelf_code1 = '' THEN
        RETURN QUERY
        SELECT item_code::TEXT, item_name::TEXT,
               SUM(CASE WHEN calc_flag = -1 THEN -1 * qty ELSE qty END)::NUMERIC,
               unit_code::TEXT, wh_code::TEXT, shelf_code::TEXT, shelf_code1::TEXT
        FROM odg_wms_trans_detail
        WHERE wh_code = odg_wh_code AND shelf_code = odg_shelf_code
    group by item_code, item_name,unit_code,wh_code,shelf_code,shelf_code1;
        
    ELSE
        RETURN QUERY
        SELECT item_code::TEXT, item_name::TEXT,
               SUM(CASE WHEN calc_flag = -1 THEN -1 * qty ELSE qty END)::NUMERIC,
               unit_code::TEXT, wh_code::TEXT, shelf_code::TEXT, shelf_code1::TEXT
        FROM odg_wms_trans_detail
        WHERE wh_code = odg_wh_code AND shelf_code = odg_shelf_code AND shelf_code1 = odg_shelf_code1
group by item_code, item_name,unit_code,wh_code,shelf_code,shelf_code1;
    END IF;
END;
$BODY$;

ALTER FUNCTION public.odg_wms_location_balance(text, text, text)
    OWNER TO postgres;




CREATE OR REPLACE FUNCTION public.odg_wms_stockbalance_now(
	in_item_code text)
    RETURNS TABLE(ic_code text, ic_name text, balance_qty numeric, ic_unit_code text, ic_wh_code text, ic_sh_code text, ic_sh_cod1 text) 
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE PARALLEL UNSAFE
    ROWS 1000

AS $BODY$
BEGIN
    RETURN QUERY
    SELECT 
        item_code::TEXT,  -- แปลงเป็น TEXT หาก `item_code` ไม่ได้เป็น TEXT
        item_name::TEXT,  -- แปลงเป็น TEXT
        SUM(CASE WHEN calc_flag = -1 THEN -1 * qty ELSE qty END)::NUMERIC,  -- แปลงเป็น NUMERIC
        unit_code::TEXT,  -- แปลงเป็น TEXT
        wh_code::TEXT,    -- แปลงเป็น TEXT
        shelf_code::TEXT, -- แปลงเป็น TEXT
        shelf_code1::TEXT -- แปลงเป็น TEXT
    FROM odg_wms_trans_detail
    WHERE item_code = in_item_code
    GROUP BY item_code, item_name, unit_code, wh_code, shelf_code, shelf_code1;
END;
$BODY$;

ALTER FUNCTION public.odg_wms_stockbalance_now(text)
    OWNER TO postgres;


CREATE TABLE IF NOT EXISTS public.odg_route_plan
(
	roworder serial PRIMARY KEY,
    doc_no character varying COLLATE pg_catalog."default",
    doc_date date,
    sale_code character varying COLLATE pg_catalog."default",
    approve_status smallint DEFAULT 0,
    approve_date timestamp without time zone,
    approve_user character varying COLLATE pg_catalog."default",
	estimate_start timestamp without time zone,
	 estimate_finish timestamp without time zone,
    start_plan timestamp without time zone,
    finish_plan timestamp without time zone,
    creator_code character varying COLLATE pg_catalog."default",
    area_code character varying COLLATE pg_catalog."default",
    logistic_area character varying COLLATE pg_catalog."default",
    car character varying COLLATE pg_catalog."default",
    driver character varying COLLATE pg_catalog."default",
	status smallint DEFAULT 0,
    created_date_time_now timestamp without time zone DEFAULT now()
)
CREATE TABLE IF NOT EXISTS public.odg_route_plan_detail
(
	roworder serial PRIMARY KEY,
    doc_no character varying  ,
    doc_date date,
    cust_code character varying  ,
    sale_code character varying ,
    latlng character varying ,
    area_code character varying ,
    logistic_area character varying,
    psi smallint  DEFAULT 0,
    crm smallint  DEFAULT 0,
    checkin_time timestamp without time zone,
    checkout_time timestamp without time zone,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)





CREATE TABLE IF NOT EXISTS odg_vansale_car
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	status smallint
)
SELECT code, name_1 FROM public.odg_vansale_car
CREATE TABLE IF NOT EXISTS tb_type
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	status smallint
)



CREATE TABLE IF NOT EXISTS tb_lekout
(
    roworder serial PRIMARY KEY,
	code character varying,
	date_out date,
	type_id  character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)

CREATE TABLE IF NOT EXISTS tb_quota
(
    roworder serial PRIMARY KEY,
	digit character varying,
	amount numeric,
	lek character varying,
	lekoukout_id character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS odg_lao_cost
(
    roworder serial PRIMARY KEY,
	ic_code character varying,
	unit_code character varying,
	cost character varying,
	start_date date,
	to_date date,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)



CREATE TABLE IF NOT EXISTS odg_trip_schedule
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS public.odg_trip_trans
(
    roworder serial PRIMARY KEY,
    s_id character varying ,
    date_register date,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)

CREATE TABLE IF NOT EXISTS odg_trip_car
(
    roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)

    {
        "BU": "11",
        "AREA": "11",
        "LOGISIC": "1101",
		"list": [
    {
        "01": "14760000",
        "02": "15210000.00",
        "03": "18000000",
        "04": "13050000.00",
        "05": "15480000",
        "06": "13680000",
        "07": "12960000",
        "08": "14850000.00",
        "09": "12420000.0",
        "10": "13860000.0",
        "11": "17280000",
        "12": "18450000.00",
        "bu": "11",
        "department_code": "2011",
        "name_1": "target",
        "rrow": 1,
        "total_target_amountl": "180000000.00"
    },
    {
        "01": "11237788.00",
        "02": "3205600.00",
        "03": "0",
        "04": "0",
        "05": "0",
        "06": "0",
        "07": "0",
        "08": "0",
        "09": "0",
        "10": "0",
        "11": "0",
        "12": "0",
        "bu": "11",
        "department_code": "2011",
        "name_1": "sale_amount",
        "rrow": 2,
        "total_target_amountl": "14443388.00"
    }
]
    }

CREATE TABLE IF NOT EXISTS odg_event
(
	roworder serial PRIMARY KEY,
	code character varying,
	name_1 character varying,
	destcription character varying,
	start_date date,
	end_date date,
	status smallint DEFAULT 0,
	created_date_time_now timestamp without time zone DEFAULT now()
)


CREATE TABLE IF NOT EXISTS public.odg_target_ach_est
(
    roworder serial PRIMARY KEY,
    month_year character varying COLLATE pg_catalog."default",
    area_code character varying COLLATE pg_catalog."default",
    logistic_area character varying COLLATE pg_catalog."default",
    department_code character varying COLLATE pg_catalog."default",
    ach_est numeric,
    remark character varying COLLATE pg_catalog."default",
    sub_area character varying COLLATE pg_catalog."default",
    month_part character varying COLLATE pg_catalog."default",
    year_part character varying COLLATE pg_catalog."default",
    bu character varying COLLATE pg_catalog."default",
	doc_date  timestamp without time zone DEFAULT now() ,
	status smallint DEFAULT 0
)

CREATE TABLE IF NOT EXISTS public.odg_vansale_dispatch
(
    roworder serial PRIMARY KEY,
    doc_no character varying COLLATE pg_catalog."default",
    doc_date date,
    confirmdispatch_date timestamp without time zone,
    sign character varying COLLATE pg_catalog."default",
    created_date_time_now timestamp without time zone DEFAULT now(),
    status smallint
)


CREATE TABLE IF NOT EXISTS public.odg_vansale_count_stock
(
    roworder serial PRIMARY KEY,
    doc_no character varying COLLATE pg_catalog."default",
    doc_date date,
    item_count character varying COLLATE pg_catalog."default",
    wh_code character varying COLLATE pg_catalog."default",
    sh_code character varying COLLATE pg_catalog."default",
    doc_time character varying COLLATE pg_catalog."default",
    user_created character varying COLLATE pg_catalog."default",
    sign_comfirm_1 character varying COLLATE pg_catalog."default",
    sign_comfirm_2 character varying COLLATE pg_catalog."default",
    created_date_time_now timestamp without time zone DEFAULT now(),
    status smallint DEFAULT 0
);
CREATE TABLE IF NOT EXISTS public.odg_vansale_count_stock_detail
(
    roworder serial PRIMARY KEY,
    doc_no character varying COLLATE pg_catalog."default",
    doc_date date,
    item_code character varying COLLATE pg_catalog."default",
    item_name character varying COLLATE pg_catalog."default",
    balance_qty numeric,
    count_qty numeric,
    wh_code character varying COLLATE pg_catalog."default",
    sh_code character varying COLLATE pg_catalog."default",
    doc_time character varying COLLATE pg_catalog."default",
    created_date_time_now timestamp without time zone DEFAULT now(),
    status smallint DEFAULT 0,
    unit_code character varying COLLATE pg_catalog."default"
)