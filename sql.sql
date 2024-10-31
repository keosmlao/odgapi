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


CREATE TABLE IF NOT EXISTS odg_pomotion_colection
(
    roworder serial PRIMARY KEY,
	pro_code character varying,
	pro_name character varying,
	item_code character varying,
	item_main character varying,
	qty numeric,
	free_ic_code character varying,
	free_ic_unit_code character varying,
	free_qty numeric,
	from_date date,
	to_date date,
	status smallint
)


CREATE TABLE IF NOT EXISTS odg_pomotion_colection_point
(
    roworder serial PRIMARY KEY,
	pro_code character varying,
	pro_name character varying,
	from_date date,
	to_date date,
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
)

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
)