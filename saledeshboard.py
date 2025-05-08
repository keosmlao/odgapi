
from flask import Flask,render_template,jsonify
from app import app
from dbconn import *
from datetime import datetime, date



@app.route('/saledblogin', methods=['POST'])
def saledblogin():
    body = request.get_json()
    print(body)
    with getcursor() as cur:
        sql = "select code,telephone as role from erp_user where code=%s and password=%s"
        cur.execute(sql,(body['username'],body['password']))
        data= cur.fetchone()
        print(data)
    return jsonify(data) 

@app.route('/total_sale/<id>')
def total_sale(id):
    with getcursor() as cur:
        cur.execute("select trim(to_char(sum(sum_amount),'999G999G999G999D99')) as sale_amount,trim(to_char(sum(sum_lao_cost),'999G999G999G999D99')) as lao_cost,trim(to_char(sum(sum_amount)-sum(sum_lao_cost),'999G999G999G999D99')) as gm from sale_with_cost where year_part='"+id+"'")
        listitem = cur.fetchone()
    return jsonify(listitem)

@app.route('/sale_report_target/<year>')
def sale_report_target(year):
    with getcursor() as cur:
        cur.execute("""
                    SELECT to_char(sales_date,'dd-MM-yyyy') as sales_date,trim(to_char(total_target,'999G999G999G999D99')) as yearly_target,
                    trim(to_char(monthly_target,'999G999G999G999D99')) as monthly_target
                    ,total_working_days,total_workdays_all_year,left_days_all_year,
                    left_days,trim(to_char(initial_daily_target,'999G999G999G999D99')) as initial_daily_target,
                    trim(to_char(daily_sales,'999G999G999G999D99')) as daily_sales,
                    trim(to_char(cumulative_sales_all_year,'999G999G999G999D99')) as cumulative_sales_all_year,
					trim(to_char(cumulative_sales,'999G999G999G999D99')) as cumulative_sales,
                    trim(to_char(adjusted_daily_target,'999G999G999G999D99')) as adjusted_daily_target,
                    trim(to_char(last_year_sales,'999G999G999G999D99')) as last_year_sales,
                    round((cumulative_sales_all_year/total_target)*100,2) as percent,
					round((cumulative_sales/monthly_target)*100,2) as percent_sale_month,
                    round((daily_sales/adjusted_daily_target)*100,2) as percent_sale_day
                    FROM get_sales_data_all_year(%s) where (%s||to_char(sales_date,'-MM-dd'))::date=(%s||to_char(current_date,'-MM-dd'))::date""",
                    (year,year,year))
        listitem = cur.fetchone()
    return jsonify(listitem)




@app.route('/sales_chart_data/<year>')
def sales_chart_data(year):
    with getcursor() as cur:
        print(year)
        cur.execute("""
                    select to_char(sales_date,'dd-MM') as sales_date,adjusted_daily_target,daily_sales,last_year_sales ,adjusted_daily_target,
                    daily_sales/adjusted_daily_target*100 as percent_sale_day,initial_daily_target,
                    daily_sales/last_year_sales*100 as percent_last_year
                    from get_sales_data_all_year(%s)
                    where sales_date between (%s||to_char(current_date-11,'-MM-dd'))::date and (%s||to_char(current_date,'-MM-dd'))::date
                    order by sales_date DESC """,
                    (year,year,year))
        listitem = cur.fetchall()
    return jsonify(listitem)


@app.route('/sale_month_target/<year>')
def sale_month_target(year):
    with getcursor() as cur:

        cur.execute("""
                    WITH MonthlyData AS (
                        SELECT 
                            DATE_TRUNC('month', sales_date) AS sales_month,
                            monthly_target,
                            sales_date,
                            cumulative_sales,
                            cumulative_sales_last_year,
                            ROW_NUMBER() OVER (PARTITION BY DATE_TRUNC('month', sales_date) ORDER BY sales_date) AS rn_target,
                            ROW_NUMBER() OVER (PARTITION BY DATE_TRUNC('month', sales_date) ORDER BY sales_date DESC) AS rn_sales
                        FROM get_sales_data_all_year(%s)
                    )
                    SELECT 
                        to_char(sales_month,'MM') as sales_month,
                        (SELECT monthly_target FROM MonthlyData WHERE rn_target = 1 AND MonthlyData.sales_month = MD.sales_month) AS monthly_target,
                        cumulative_sales,
                        cumulative_sales_last_year
                    FROM MonthlyData MD
                    WHERE rn_sales = 1
                    ORDER BY sales_month;
                    """,(year,))
        listitem = cur.fetchall()
    return jsonify(listitem)


@app.route('/sales_quarter_data/<year>')
def sales_quarter_data(year):
    with getcursor() as cur:
        cur.execute("""
                    WITH MonthlyMax AS (
                        SELECT 
                            EXTRACT(MONTH FROM sales_date) AS month,
                            EXTRACT(QUARTER FROM sales_date) AS quarter,
                            MAX(monthly_target) AS max_monthly_target_per_month,
                            SUM(daily_sales) AS total_sales,
                            SUM(last_year_sales) AS last_year_sales
                        FROM get_sales_data_all_year(%s)
                        GROUP BY EXTRACT(MONTH FROM sales_date), EXTRACT(QUARTER FROM sales_date)
                    )
                    SELECT 
                        quarter,
                        SUM(max_monthly_target_per_month) AS max_monthly_target, 
                        SUM(total_sales) AS total_sales,
                        SUM(last_year_sales) AS last_year_sales
                    FROM MonthlyMax
                    GROUP BY quarter
                    ORDER BY quarter;
                    """,(year,))
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/sale_by_bu/<year>')
def sale_by_bu(year):
    print("bsds"+year)
    with getcursor() as cur:
        cur.execute("""
                    SELECT name_1 as bu_name,max(sum_target_bu) as bu_target,sum(daily_sales) as daily_sales,sum(sales_last_year) as sales_last_year 
                    FROM get_sales_with_targets(%s, '') a
                    left join odg_bu b on b.code=a.bu
                    group by bu,b.name_1
                    """,(year,))
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/listbu')
def listbu():
    with getcursor() as cur:
        cur.execute("select code,name_1 from odg_bu")
        listitem = cur.fetchall()
    return jsonify(listitem)


@app.route('/sale_report_target_bu/<year>/<bu>')
def sale_report_target_bu(year,bu):
    with getcursor() as cur:
        cur.execute("""
                    select year_part,bu,trim(to_char(sum_target_bu,'999G999G999G999D99')) as sum_target_bu,count_day_year,trim(to_char(target_day,'999G999G999G999D99')) as target_day,
                    trim(to_char(target_month,'999G999G999G999D99')) as target_month,generated_day,trim(to_char(daily_sales,'999G999G999G999D99')) as daily_sales,
                    trim(to_char(sales_last_year,'999G999G999G999D99')) as sales_last_year,trim(to_char(cumulative_sales_all_year,'999G999G999G999D99')) as cumulative_sales_all_year,
                    trim(to_char(cumulative_sales_all_year_last_year,'999G999G999G999D99')) as cumulative_sales_all_year_last_year,
                    trim(to_char(cumulative_sales_month,'999G999G999G999D99')) as cumulative_sales_month,
                    trim(to_char(cumulative_sales_month_last_year,'999G999G999G999D99')) as cumulative_sales_month_last_year,
                    trim(to_char(adjust_target_daily,'999G999G999G999D99')) as adjust_target_daily,
                    day_left_year,day_left_month,days_in_month,
                    round((cumulative_sales_all_year/sum_target_bu)*100,2) as year_percent,
                    round((cumulative_sales_month/target_month)*100,2) as month_percent,
                    round((daily_sales/adjust_target_daily)*100,2) as day_percent
                    from get_sales_with_targets(%s, %s)
                    where (%s||to_char(generated_day,'-MM-dd'))::date=(%s||to_char(current_date,'-MM-dd'))::date
                    """,
                    (year,bu,year,year))
        listitem = cur.fetchone()
    return jsonify(listitem)
@app.route('/sales_chart_daily_bu/<year>/<bu>')
def sales_chart_daily_bu(year,bu):
    with getcursor() as cur:
        print(year)
        cur.execute("""
                select adjust_target_daily,daily_sales,to_char(generated_day,'dd-MM-yyyy') as doc_date,(daily_sales/target_day)*100 as percent_day,sales_last_year
                from get_sales_with_targets(%s, %s)
                where generated_day between (%s||to_char(current_date-11,'-MM-dd'))::date and (%s||to_char(current_date,'-MM-dd'))::date
                order by generated_day DESC""",
                    (year,bu,year,year))
        listitem = cur.fetchall()
    return jsonify(listitem)



@app.route('/sale_month_target_bu/<year>/<bu>')
def sale_month_target_bu(year,bu):    
    with getcursor() as cur:
        print(year)
        cur.execute("""
                    SELECT month_part,max(target_month) as target_month,sum(daily_sales) as daily_sales,
                    sum(sales_last_year) as sales_last_year FROM get_sales_with_targets(%s, %s) group by month_part order by month_part
                    """,(year,bu))
        listitem = cur.fetchall()
        print(listitem)
    return jsonify(listitem)



# prayonglism ALL

@app.route('/prayonglismall')
def prayonglismall():
    with getcursor() as cur:
        cur.execute("""
                            select to_char(current_date,'MM')::int-1 as last_month,total_target,monthly_target,initial_daily_target,last_year_sales,cumulative_sales,cumulative_sales_last_year,cumulative_sales_all_year,
                            (select sum(targat_amount) from odg_target where year_part=to_char(sales_date,'yyyy') 
                            and month_part between '01' and to_char(sales_date,'MM'))  as cumulative_monrh_target,cumulative_sales_all_last_year,
                            '1_'||to_char(sales_date,'MM')::int as avg_mn,(SELECT SUM(CASE WHEN ic_trans.trans_flag = 48 THEN -1 * ic_trans.total_amount ELSE ic_trans.total_amount END) AS last_year_sales
                            FROM ic_trans WHERE ic_trans.trans_flag IN (44, 48) and status=0 AND TO_CHAR(ic_trans.doc_date, 'YYYY') = (2024)::TEXT) as total_last_year_sales
                            from get_sales_data_all_year(2025) where to_char(sales_date,'MM')::int = CASE 
                                                WHEN EXTRACT(MONTH FROM CURRENT_DATE) = 1 
                                                THEN 12 
                                                ELSE EXTRACT(MONTH FROM CURRENT_DATE) - 1 
                                            END
                            AND sales_date = (DATE_TRUNC('MONTH', CURRENT_DATE) - INTERVAL '1 day');""")
        listitem = cur.fetchone()
    return jsonify(listitem)



@app.route('/estthismonth')
def estthismonth():
    print(id)
    with getcursor() as cur:
        cur.execute("""
                        select sum(targat_amount) as target_amount
                        ,AVG(ach_est::float) as ach_est,
                        sum((targat_amount*ach_est::float)/100::float )as ach_est_value,
                        (select cumulative_sales_all_year from get_sales_data_all_year(2025) where to_char(sales_date,'MM')::int = CASE 
                        WHEN EXTRACT(MONTH FROM CURRENT_DATE) = 1 THEN 12 ELSE EXTRACT(MONTH FROM CURRENT_DATE) - 1 END
                        AND sales_date = (DATE_TRUNC('MONTH', CURRENT_DATE) - INTERVAL '1 day'))+sum((targat_amount*ach_est::float)/100::float ) as EST_YTD,
                        (select sum(targat_amount) from odg_target where year_part=a.year_part
                        and month_part between '01' and a.month_part )  as cumulative_month_target_YTD
                        from odg_target a where month_part=to_char(current_date,'MM') and year_part=to_char(current_date,'yyyy')
                        group by year_part,month_part
                    """)
        listitem = cur.fetchone()
    return jsonify(listitem)

@app.route('/estnextmonth')
def estnextmonth():
    with getcursor() as cur:
        cur.execute("""
                    select sum(targat_amount) as target_amount
                    ,AVG(ach_est::float) as ach_est,
                    sum((targat_amount*ach_est::float)/100::float )as ach_est_value,
                    (select cumulative_sales_all_year from get_sales_data_all_year(2025) 
                    where to_char(sales_date,'YYYY')=a.year_part and to_char(sales_date,'MM')::int=a.month_part::int-2 
                    order by sales_date DESC limit 1)+
                    sum((targat_amount*ach_est::float)/100::float )+(select sum((targat_amount*ach_est::float)/100::float )as ach_est_value from odg_target 
                    where month_part::int=a.month_part::int-1 and year_part=a.year_part ) as EST_YTD,
                    (select sum(targat_amount) from odg_target where year_part=a.year_part
                    and month_part between '01' and a.month_part )  as cumulative_month_target_YTD
                    from odg_target a where month_part::int=to_char(current_date,'MM')::int+1 and year_part=to_char(current_date,'yyyy')
                    group by year_part,month_part
                    """)
        listitem = cur.fetchone()
    return jsonify(listitem)
@app.route('/estroy')
def estroy():
    with getcursor() as cur:
        cur.execute("""
                    select sum(targat_amount) as target_amount
                    ,AVG(ach_est::float) as ach_est,
                    sum((targat_amount*ach_est::float)/100::float )as ach_est_value,
                    (select cumulative_sales_all_year from get_sales_data_all_year(2025) 
                    where to_char(sales_date,'YYYY')=a.year_part and  to_char(sales_date,'MM')::int=to_char(current_date,'MM')::int-1 order by sales_date DESC limit 1)+
                    (select sum((targat_amount*ach_est::float)/100::float )as ach_est_value from odg_target where
                    year_part=to_char(current_date,'yyyy') and month_part=to_char(current_date,'MM'))+(select sum((targat_amount*ach_est::float)/100::float )as ach_est_value from odg_target where
                    year_part=to_char(current_date,'yyyy') and month_part::int=to_char(current_date,'MM')::int+1)+
                    (select sum((targat_amount*ach_est::float)/100::float )as ach_est_value from odg_target where
                    year_part=to_char(current_date,'yyyy') and month_part::int between to_char(current_date,'MM')::int+2 and 12)as EST_YTD,
                    (select sum(targat_amount) from odg_target where year_part=a.year_part)  as cumulative_month_target_YTD
                    from odg_target a where year_part=to_char(current_date,'yyyy')
                    group by year_part
                    """)
        listitem = cur.fetchone()
    return jsonify(listitem)
@app.route('/prayongsaletarget')
def prayongsaletarget():
    with getcursor() as cur:
        cur.execute("""
            SELECT DISTINCT ON (to_char(sales_date, 'YYYY-MM'))
            to_char(sales_date, 'MM') AS month,
            monthly_target,
            case when cumulative_sales=0 or to_char(sales_date, 'MM')::int >=to_char(current_date,'MM')::int  then (monthly_target*ach_est::float)/100 else cumulative_sales end::numeric
            AS sale_month,
            cumulative_sales_last_year::numeric
            FROM get_sales_data_all_year(2025) a
            left join odg_target b on b.year_part=to_char(sales_date, 'YYYY') and b.month_part=to_char(sales_date, 'MM')
            ORDER BY to_char(sales_date, 'YYYY-MM') DESC, sales_date DESC;
""")
        listitem = cur.fetchall()
    return jsonify(listitem)

@app.route('/prayongsaletargetavg')
def prayongsaletargetavg():
    with getcursor() as cur:
        cur.execute("""
            SELECT DISTINCT ON (to_char(sales_date, 'YYYY-MM'))
            to_char(sales_date, 'MM') AS month,monthly_target,cumulative_sales::numeric AS sale_month,
            cumulative_sales_last_year::numeric
            FROM get_sales_data_all_year(2025) a
            left join odg_target b on b.year_part=to_char(sales_date, 'YYYY') and b.month_part=to_char(sales_date, 'MM')
            ORDER BY to_char(sales_date, 'YYYY-MM') DESC, sales_date DESC;
""")
        listitem = cur.fetchall()
    return jsonify(listitem)
@app.route('/prayongsalecumulative')
def prayongsalecumulative():
    with getcursor() as cur:
        cur.execute("""
        WITH sales_data AS (
            SELECT 
                TO_CHAR(doc_date, 'yyyy') AS year_part,
                TO_CHAR(doc_date, 'MM') AS month_part,
                SUM(sum_amount) AS sum_amount
            FROM odg_sale_detail
            GROUP BY TO_CHAR(doc_date, 'yyyy'), TO_CHAR(doc_date, 'MM')
        )
        SELECT
            a.year_part,
            a.month_part,
            SUM(a.targat_amount) AS targat_amount,
            CASE
                WHEN a.month_part < TO_CHAR(CURRENT_DATE, 'MM')
                THEN COALESCE(b.sum_amount, 0)
                ELSE SUM(a.targat_amount * a.ach_est::numeric / 100)
            END::float AS est_ach,
            COALESCE(b.sum_amount, 0)::float AS sum_amount,
            COALESCE(c.sum_amount, 0)::float AS last_year,

            -- Cumulative Columns
            SUM(SUM(a.targat_amount)) OVER (PARTITION BY a.year_part ORDER BY a.month_part) AS cumulative_target,
            SUM(
                CASE 
                    WHEN a.month_part < TO_CHAR(CURRENT_DATE, 'MM') 
                    THEN COALESCE(b.sum_amount, 0) 
                    ELSE SUM(a.targat_amount * a.ach_est::numeric / 100)
                END
            ) OVER (PARTITION BY a.year_part ORDER BY a.month_part) AS cumulative_est_ach,
            SUM(COALESCE(c.sum_amount, 0)) OVER (PARTITION BY a.year_part ORDER BY a.month_part) AS cumulative_last_year
        FROM
            odg_target a
        LEFT JOIN sales_data b 
            ON b.year_part = a.year_part AND b.month_part = a.month_part
        LEFT JOIN sales_data c 
            ON c.year_part::int = a.year_part::int - 1 AND c.month_part = a.month_part
        WHERE 
            a.year_part = '2025'
        GROUP BY
            a.year_part,
            a.month_part,
            b.sum_amount,
            c.sum_amount
        ORDER BY 
            a.month_part;
""")
        listitem = cur.fetchall()
    return jsonify(listitem)
@app.route('/prayongsaleest_quater')
def prayongsaleest_quater():
    with getcursor() as cur:
        cur.execute("""
                    SELECT 
                        year_part,
                        to_char(to_date(year_part || '-' || month_part || '-01', 'YYYY-MM-DD'), 'Q') AS quarter_part,
                        SUM(cumulative_sales) AS cumulative_sales,
                        SUM(total_target_amount) AS total_target_amount,
                        SUM(est_total) AS est_total,
                        SUM(cumulative_sales_last_year) AS cumulative_sales_last_year
                    FROM public.est_quater where year_part='2025'
                    GROUP BY year_part, quarter_part
                    ORDER BY year_part, quarter_part;""")
        listitem = cur.fetchall()
        print(listitem)
    return jsonify(listitem)

@app.route('/prayongsaleAVG_quater')
def prayongsaleAVG_quater():
    with getcursor() as cur:
        cur.execute("""
                SELECT 
                year_part,
                to_char(to_date(year_part || '-' || month_part || '-01', 'YYYY-MM-DD'), 'Q') AS quarter_part,
                SUM(cumulative_sales)/3 AS cumulative_sales,
                SUM(total_target_amount)/3 AS total_target_amount,
                SUM(est_total)/3 AS est_total,
                SUM(cumulative_sales_last_year)/3 AS cumulative_sales_last_year
                FROM public.est_quater where year_part='2025'
                GROUP BY year_part, quarter_part
                ORDER BY year_part, quarter_part;""")
        listitem = cur.fetchall()
        print(listitem)
    return jsonify(listitem)
@app.route('/prayongsaleAVG')
def prayongsaleAVG():
    with getcursor() as cur:
        cur.execute("""
                WITH sales AS (
                    -- รวมยอดขายต่อเดือนของปีปัจจุบัน
                    SELECT 
                        EXTRACT(MONTH FROM doc_date) AS month_part,
                        EXTRACT(YEAR FROM doc_date) AS year_part,
                        SUM(sum_amount) AS sale_amount
                    FROM odg_sale_detail
                    GROUP BY month_part, year_part
                ),
                last_year_sales AS (
                    -- รวมยอดขายต่อเดือนของปีที่แล้ว
                    SELECT 
                        EXTRACT(MONTH FROM doc_date) AS month_part,
                        EXTRACT(YEAR FROM doc_date) AS year_part,
                        SUM(sum_amount) AS sale_amount
                    FROM odg_sale_detail
                    GROUP BY month_part, year_part
                ),
                targets AS (
                    -- รวมเป้าหมายและยอดขายประมาณการของปี 2025
                    SELECT 
                        CAST(month_part AS INT) AS month_part,
                        year_part,
                        SUM(targat_amount) AS targat_amount,
                        SUM(targat_amount * ach_est::NUMERIC / 100) AS est_ach
                    FROM odg_target
                    WHERE year_part = '2025'
                    GROUP BY month_part, year_part
                )
                SELECT 
                    SUM(t.targat_amount) AS targat_amount,
                    SUM(t.est_ach) AS est_ach,
                    SUM(COALESCE(s.sale_amount, 0)) AS sale_amount,
                    SUM(COALESCE(l.sale_amount, 0)) AS last_year,
                        SUM(CASE WHEN t.month_part < EXTRACT(MONTH FROM CURRENT_DATE) THEN t.targat_amount ELSE 0 END) AS tg_before_month,
                    SUM(CASE WHEN t.month_part = EXTRACT(MONTH FROM CURRENT_DATE) THEN t.targat_amount ELSE 0 END) AS tg_this_month,
                    SUM(CASE WHEN t.month_part = EXTRACT(MONTH FROM CURRENT_DATE) + 1 THEN t.targat_amount ELSE 0 END) AS tg_next_month,
                    SUM(CASE WHEN t.month_part < EXTRACT(MONTH FROM CURRENT_DATE) THEN s.sale_amount ELSE 0 END) AS est_before_month,
                    SUM(CASE WHEN t.month_part = EXTRACT(MONTH FROM CURRENT_DATE) THEN t.est_ach ELSE 0 END) AS est_this_month,
                    SUM(CASE WHEN t.month_part = EXTRACT(MONTH FROM CURRENT_DATE) + 1 THEN t.est_ach ELSE 0 END) AS est_next_month,
                    SUM(CASE WHEN t.month_part < EXTRACT(MONTH FROM CURRENT_DATE) THEN l.sale_amount ELSE 0 END) AS ls_before_month,
                    SUM(CASE WHEN t.month_part = EXTRACT(MONTH FROM CURRENT_DATE) THEN l.sale_amount ELSE 0 END) AS ls_this_month,
                    SUM(CASE WHEN t.month_part = EXTRACT(MONTH FROM CURRENT_DATE) + 1 THEN l.sale_amount ELSE 0 END) AS ls_next_month
                FROM targets t
                LEFT JOIN sales s ON s.month_part = t.month_part AND s.year_part::int = t.year_part::int
                LEFT JOIN last_year_sales l ON l.month_part = t.month_part AND l.year_part::int = t.year_part::int - 1;""")
        listitem = cur.fetchall()
        print(listitem)
    return jsonify(listitem)
# prayonglism BU AND DEPARTMENT



@app.route('/prayonglismallbu/<bu>')
def prayonglismallbu(bu):
    with getcursor() as cur:
        cur.execute("""
                            select total_target,monthly_target,initial_daily_target,last_year_sales,cumulative_sales,cumulative_sales_last_year,cumulative_sales_all_year,
                            (select sum(targat_amount) from odg_target where year_part=to_char(sales_date,'yyyy') 
                            and month_part between '01' and to_char(sales_date,'MM'))  as cumulative_monrh_target,cumulative_sales_all_last_year,
                            '1_'||to_char(sales_date,'MM')::int as avg_mn,(SELECT SUM(CASE WHEN ic_trans.trans_flag = 48 THEN -1 * ic_trans.total_amount ELSE ic_trans.total_amount END) AS last_year_sales
                            FROM ic_trans WHERE ic_trans.trans_flag IN (44, 48) and status=0 AND TO_CHAR(ic_trans.doc_date, 'YYYY') = (2024)::TEXT) as total_last_year_sales
                            from get_sales_data_all_year(2025) where to_char(sales_date,'MM')::int = CASE 
                                                WHEN EXTRACT(MONTH FROM CURRENT_DATE) = 1 
                                                THEN 12 
                                                ELSE EXTRACT(MONTH FROM CURRENT_DATE) - 1 
                                            END
                            AND sales_date = (DATE_TRUNC('MONTH', CURRENT_DATE) - INTERVAL '1 day');""")
        listitem = cur.fetchone()
    return jsonify(listitem)








# @app.route('/sale_by_bu/<year>')
# def sale_by_bu(year):
#     # print(month)
#     with getcursor() as cur:
#         cur.execute("""
#                     select bu,bu_name,trim(to_char(sum(target_amount),'999G999G999G999D99')) as target_amount ,trim(to_char(sum(sale_amount),'999G999G999G999D99')) as sale_amount ,
#                     trim(to_char(sum(sale_amount_last_year),'999G999G999G999D99')) as sale_amount_last_year,
#                     round((sum(sale_amount)/sum(target_amount))*100,2) as compare_target,
#                     round((sum(sale_amount)/sum(sale_amount_last_year))*100,2) as compare_last_year
#                     from odg_sale_with_target
#                     where year_part=%s
#                     group by bu,bu_name
#                     order by bu
#                     """,(year,))
#         listitem = cur.fetchall()
#     return jsonify(listitem)
# @app.route('/sale_by_bu_by_month/<year>/<month>')
# def sale_by_bu_by_month(year,month):
#     # print(month)
#     with getcursor() as cur:
#         cur.execute("""
#                     select bu,bu_name,trim(to_char(sum(target_amount),'999G999G999G999D99')) as target_amount ,trim(to_char(sum(sale_amount),'999G999G999G999D99')) as sale_amount ,
#                     trim(to_char(sum(sale_amount_last_year),'999G999G999G999D99')) as sale_amount_last_year,
#                     round((sum(sale_amount)/sum(target_amount))*100,2) as compare_target,
#                     round((sum(sale_amount)/sum(sale_amount_last_year))*100,2) as compare_last_year
#                     from odg_sale_with_target
#                     where year_part=%s and month_part=%s
#                     group by bu,bu_name
#                     order by bu
#                     """,(year,month))
#         listitem = cur.fetchall()
#     return jsonify(listitem)


# @app.route('/sale_report')
# def sale_report():
#     # print(month)
#     with getcursor() as cur:
#         cur.execute("""
#                     SELECT bu,bu_name,trim(to_char(sum(targat_amount),'999G999G999G999D99')) as targat_amount,
#                     trim(to_char(sum(sale_amount_this_year),'999G999G999G999D99')) as sale_amount_this_year,
#                     round(sum(sale_amount_this_year)/sum(targat_amount)*100,2) as percent_year,
#                     trim(to_char(sum(sale_amount_last_year),'999G999G999G999D99')) as sale_amount_last_year,
#                     round(sum(sale_amount_this_year)/sum(sale_amount_last_year)*100,2) as compare_last_year
#                     ,trim(to_char(sum(targat_amount_ytd),'999G999G999G999D99')) as targat_amount_ytd,
#                     round(sum(sale_amount_this_year)/sum(targat_amount_ytd)*100,2) as percent_ytd,
#                     trim(to_char(sum(targat_amount_befor_month),'999G999G999G999D99')) as targat_amount_befor_month,
#                     trim(to_char(sum(sale_amount_befor_month_befor),'999G999G999G999D99')) as sale_amount_befor_month_befor
#                     ,round((sum(sale_amount_befor_month_last)/sum(targat_amount_befor_month))*100,2) as percent_month_befor,
#                     trim(to_char(sum(sale_amount_befor_month_last),'999G999G999G999D99')) as  sale_amount_befor_month_last,
#                     round((sum(sale_amount_befor_month_last )/sum(sale_amount_befor_month_befor))*100,2) as percent_month_befor_compare,
#                     trim(to_char(sum(targat_amount_this_month),'999G999G999G999D99')) as  targat_amount_this_month,
#                     trim(to_char(sum(sale_this_month_last),'999G999G999G999D99')) as sale_this_month_last,
#                     round(sum(sale_this_month_last)/sum(targat_amount_this_month)*100,2) as percent_month_this,
#                     trim(to_char(sum(sale_this_month_befor),'999G999G999G999D99')) as  sale_this_month_befor,
#                     round(sum(sale_this_month_last)/sum(sale_this_month_befor)*100,2) as percent_month_this_befor
#                     FROM odg_sale_by_bu
#                     group by bu,bu_name
#                     order by bu

#                     """)
#         listitem = cur.fetchall()
#     return jsonify(listitem)


# @app.route('/report_target_by_bu/<bu>/<dpt>')
# def report_target_by_bu(bu,dpt):
#     with getcursor() as cur:
#         cur.execute("""
#                         select *  from (
#                             SELECT 1 as rrow,'ເປົ້າຂາຍ' as name_1,bu,department_code,
#                             trim(to_char(SUM(CASE WHEN month_part = '01' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_01,
#                             trim(to_char(SUM(CASE WHEN month_part = '02' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_02,
#                             trim(to_char(SUM(CASE WHEN month_part = '03' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_03,
#                             trim(to_char(SUM(CASE WHEN month_part = '04' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_04,
#                             trim(to_char(SUM(CASE WHEN month_part = '05' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_05,
#                             trim(to_char(SUM(CASE WHEN month_part = '06' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_06,
#                             trim(to_char(SUM(CASE WHEN month_part = '07' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_07,
#                             trim(to_char(SUM(CASE WHEN month_part = '08' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_08,
#                             trim(to_char(SUM(CASE WHEN month_part = '09' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_09,
#                             trim(to_char(SUM(CASE WHEN month_part = '10' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_10,
#                             trim(to_char(SUM(CASE WHEN month_part = '11' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_11,
#                             trim(to_char(SUM(CASE WHEN month_part = '12' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_12,
#                             -- Add more months dynamically if needed
#                             trim(to_char(SUM(target_amount),'999G999G999G999D99')) AS total_target_amountl
#                         FROM public.odg_sale_with_target WHERE bu = %s GROUP BY department_code,bu
#                         union all
#                             SELECT 2 as rrow,'ຍອດຂາຍ' as name_1,bu,department_code,
#                             trim(to_char(SUM(CASE WHEN month_part = '01' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_01,
#                             trim(to_char(SUM(CASE WHEN month_part = '02' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_02,
#                             trim(to_char(SUM(CASE WHEN month_part = '03' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_03,
#                             trim(to_char(SUM(CASE WHEN month_part = '04' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_04,
#                             trim(to_char(SUM(CASE WHEN month_part = '05' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_05,
#                             trim(to_char(SUM(CASE WHEN month_part = '06' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_06,
#                             trim(to_char(SUM(CASE WHEN month_part = '07' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_07,
#                             trim(to_char(SUM(CASE WHEN month_part = '08' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_08,
#                             trim(to_char(SUM(CASE WHEN month_part = '09' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_09,
#                             trim(to_char(SUM(CASE WHEN month_part = '10' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_10,
#                             trim(to_char(SUM(CASE WHEN month_part = '11' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_11,
#                             trim(to_char(SUM(CASE WHEN month_part = '12' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_12,
#                             -- Add more months dynamically if needed
#                             trim(to_char(SUM(sale_amount),'999G999G999G999D99')) AS total_target_amountl
#                         FROM public.odg_sale_with_target WHERE bu = %s GROUP BY department_code,bu
#                         union all
#                             SELECT 3 as rrow,'ທຽບເປົ້າ' as name_1,bu,department_code,
#                             round(SUM(CASE WHEN month_part = '01' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '01' THEN target_amount ELSE 0 END)*100,2)::text AS month_01,
#                             round(SUM(CASE WHEN month_part = '02' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '02' THEN target_amount ELSE 0 END)*100,2)::text AS month_02,
#                             round(SUM(CASE WHEN month_part = '03' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '03' THEN target_amount ELSE 0 END)*100,2)::text AS month_03,
#                             round(SUM(CASE WHEN month_part = '04' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '04' THEN target_amount ELSE 0 END)*100,2)::text AS month_04,
#                             round(SUM(CASE WHEN month_part = '05' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '05' THEN target_amount ELSE 0 END)*100,2)::text AS month_05,
#                             round(SUM(CASE WHEN month_part = '06' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '06' THEN target_amount ELSE 0 END)*100,2)::text AS month_06,
#                             round(SUM(CASE WHEN month_part = '07' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '07' THEN target_amount ELSE 0 END)*100,2)::text AS month_07,
#                             round(SUM(CASE WHEN month_part = '08' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '08' THEN target_amount ELSE 0 END)*100,2)::text AS month_08,
#                             round(SUM(CASE WHEN month_part = '09' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '09' THEN target_amount ELSE 0 END)*100,2)::text AS month_09,
#                             round(SUM(CASE WHEN month_part = '10' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '10' THEN target_amount ELSE 0 END)*100,2)::text AS month_10,
#                             round(SUM(CASE WHEN month_part = '11' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '11' THEN target_amount ELSE 0 END)*100,2)::text AS month_11,
#                             round(SUM(CASE WHEN month_part = '12' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '12' THEN target_amount ELSE 0 END)*100,2)::text AS month_12,
#                             -- Add more months dynamically if needed 
#                             round(SUM(sale_amount)/SUM( target_amount)*100,2)::text AS total_target_amount
#                         FROM public.odg_sale_with_target WHERE bu = %s GROUP BY department_code,bu
#                         union all
#                             SELECT 4 as rrow,'ປີຜ່ານມາ' as name_1,bu,department_code,
#                             trim(to_char(SUM(CASE WHEN month_part = '01' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_01,
#                             trim(to_char(SUM(CASE WHEN month_part = '02' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_02,
#                             trim(to_char(SUM(CASE WHEN month_part = '03' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_03,
#                             trim(to_char(SUM(CASE WHEN month_part = '04' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_04,
#                             trim(to_char(SUM(CASE WHEN month_part = '05' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_05,
#                             trim(to_char(SUM(CASE WHEN month_part = '06' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_06,
#                             trim(to_char(SUM(CASE WHEN month_part = '07' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_07,
#                             trim(to_char(SUM(CASE WHEN month_part = '08' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_08,
#                             trim(to_char(SUM(CASE WHEN month_part = '09' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_09,
#                             trim(to_char(SUM(CASE WHEN month_part = '10' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_10,
#                             trim(to_char(SUM(CASE WHEN month_part = '11' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_11,
#                             trim(to_char(SUM(CASE WHEN month_part = '12' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_12,
#                             -- Add more months dynamically if needed
#                             trim(to_char(SUM(sale_amount_last_year),'999G999G999G999D99')) AS total_target_amountl
#                         FROM public.odg_sale_with_target WHERE bu = %s GROUP BY department_code,bu
#                         union all
#                        SELECT 5 as rrow,'ສົມທຽບປີຜ່ານມາ' as name_1,bu,department_code,
#                             round(SUM(CASE WHEN month_part = '01' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '01' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_01,
#                             round(SUM(CASE WHEN month_part = '02' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '02' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_02,
#                             round(SUM(CASE WHEN month_part = '03' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '03' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_03,
#                             round(SUM(CASE WHEN month_part = '04' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '04' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_04,
#                             round(SUM(CASE WHEN month_part = '05' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '05' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_05,
#                             round(SUM(CASE WHEN month_part = '06' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '06' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_06,
#                             round(SUM(CASE WHEN month_part = '07' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '07' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_07,
#                             round(SUM(CASE WHEN month_part = '08' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '08' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_08,
#                             round(SUM(CASE WHEN month_part = '09' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '09' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_09,
#                             round(SUM(CASE WHEN month_part = '10' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '10' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_10,
#                             round(SUM(CASE WHEN month_part = '11' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '11' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_11,
#                             round(SUM(CASE WHEN month_part = '12' THEN sale_amount ELSE 0 END)/SUM(coalesce(CASE WHEN month_part = '12' THEN sale_amount_last_year ELSE 0 END,1))*100,2)::text AS month_12,
#                             -- Add more months dynamically if needed
#                         round(SUM(sale_amount)/SUM( sale_amount_last_year)*100,2)::text AS total_target_amount
#                         FROM public.odg_sale_with_target WHERE bu =%s  GROUP BY department_code,bu
#                         ) as z 
#                     where department_code=%s
#                     order by department_code,rrow ASC
#                     """,(bu,bu,bu,bu,bu,dpt))
#         listitem = cur.fetchall()
#     return jsonify(listitem)



# @app.route('/report_target_by_bu_zone/<bu>/<dpt>/<zone>')
# def report_target_by_bu_zone(bu,dpt,zone):
#     with getcursor() as cur:
#         cur.execute("""
#                         select *  from (
#                             SELECT 1 as rrow,'ເປົ້າຂາຍ' as name_1,bu,department_code,area_code,
#                             trim(to_char(SUM(CASE WHEN month_part = '01' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_01,
#                             trim(to_char(SUM(CASE WHEN month_part = '02' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_02,
#                             trim(to_char(SUM(CASE WHEN month_part = '03' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_03,
#                             trim(to_char(SUM(CASE WHEN month_part = '04' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_04,
#                             trim(to_char(SUM(CASE WHEN month_part = '05' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_05,
#                             trim(to_char(SUM(CASE WHEN month_part = '06' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_06,
#                             trim(to_char(SUM(CASE WHEN month_part = '07' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_07,
#                             trim(to_char(SUM(CASE WHEN month_part = '08' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_08,
#                             trim(to_char(SUM(CASE WHEN month_part = '09' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_09,
#                             trim(to_char(SUM(CASE WHEN month_part = '10' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_10,
#                             trim(to_char(SUM(CASE WHEN month_part = '11' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_11,
#                             trim(to_char(SUM(CASE WHEN month_part = '12' THEN target_amount ELSE 0 END),'999G999G999G999D99')) AS month_12,
#                             -- Add more months dynamically if needed
#                             trim(to_char(SUM(target_amount),'999G999G999G999D99')) AS total_target_amountl
#                         FROM public.odg_sale_with_target WHERE bu = %s GROUP BY department_code,bu,area_code
#                         union all
#                             SELECT 2 as rrow,'ຍອດຂາຍ' as name_1,bu,department_code,area_code,
#                             trim(to_char(SUM(CASE WHEN month_part = '01' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_01,
#                             trim(to_char(SUM(CASE WHEN month_part = '02' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_02,
#                             trim(to_char(SUM(CASE WHEN month_part = '03' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_03,
#                             trim(to_char(SUM(CASE WHEN month_part = '04' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_04,
#                             trim(to_char(SUM(CASE WHEN month_part = '05' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_05,
#                             trim(to_char(SUM(CASE WHEN month_part = '06' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_06,
#                             trim(to_char(SUM(CASE WHEN month_part = '07' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_07,
#                             trim(to_char(SUM(CASE WHEN month_part = '08' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_08,
#                             trim(to_char(SUM(CASE WHEN month_part = '09' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_09,
#                             trim(to_char(SUM(CASE WHEN month_part = '10' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_10,
#                             trim(to_char(SUM(CASE WHEN month_part = '11' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_11,
#                             trim(to_char(SUM(CASE WHEN month_part = '12' THEN sale_amount ELSE 0 END),'999G999G999G999D99')) AS month_12,
#                             -- Add more months dynamically if needed
#                             trim(to_char(SUM(sale_amount),'999G999G999G999D99')) AS total_target_amountl
#                         FROM public.odg_sale_with_target WHERE bu = %s GROUP BY department_code,bu,area_code
#                         union all
#                             SELECT 3 as rrow,'ທຽບເປົ້າ' as name_1,bu,department_code,area_code,
#                             round(SUM(CASE WHEN month_part = '01' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '01' THEN target_amount ELSE 0 END)*100,2)::text AS month_01,
#                             round(SUM(CASE WHEN month_part = '02' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '02' THEN target_amount ELSE 0 END)*100,2)::text AS month_02,
#                             round(SUM(CASE WHEN month_part = '03' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '03' THEN target_amount ELSE 0 END)*100,2)::text AS month_03,
#                             round(SUM(CASE WHEN month_part = '04' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '04' THEN target_amount ELSE 0 END)*100,2)::text AS month_04,
#                             round(SUM(CASE WHEN month_part = '05' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '05' THEN target_amount ELSE 0 END)*100,2)::text AS month_05,
#                             round(SUM(CASE WHEN month_part = '06' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '06' THEN target_amount ELSE 0 END)*100,2)::text AS month_06,
#                             round(SUM(CASE WHEN month_part = '07' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '07' THEN target_amount ELSE 0 END)*100,2)::text AS month_07,
#                             round(SUM(CASE WHEN month_part = '08' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '08' THEN target_amount ELSE 0 END)*100,2)::text AS month_08,
#                             round(SUM(CASE WHEN month_part = '09' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '09' THEN target_amount ELSE 0 END)*100,2)::text AS month_09,
#                             round(SUM(CASE WHEN month_part = '10' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '10' THEN target_amount ELSE 0 END)*100,2)::text AS month_10,
#                             round(SUM(CASE WHEN month_part = '11' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '11' THEN target_amount ELSE 0 END)*100,2)::text AS month_11,
#                             round(SUM(CASE WHEN month_part = '12' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '12' THEN target_amount ELSE 0 END)*100,2)::text AS month_12,
#                             -- Add more months dynamically if needed 
#                             round(SUM(sale_amount)/SUM( target_amount)*100,2)::text AS total_target_amount
#                         FROM public.odg_sale_with_target WHERE bu = %s GROUP BY department_code,bu,area_code
#                         union all
#                             SELECT 4 as rrow,'ປີຜ່ານມາ' as name_1,bu,department_code,area_code,
#                             trim(to_char(SUM(CASE WHEN month_part = '01' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_01,
#                             trim(to_char(SUM(CASE WHEN month_part = '02' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_02,
#                             trim(to_char(SUM(CASE WHEN month_part = '03' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_03,
#                             trim(to_char(SUM(CASE WHEN month_part = '04' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_04,
#                             trim(to_char(SUM(CASE WHEN month_part = '05' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_05,
#                             trim(to_char(SUM(CASE WHEN month_part = '06' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_06,
#                             trim(to_char(SUM(CASE WHEN month_part = '07' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_07,
#                             trim(to_char(SUM(CASE WHEN month_part = '08' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_08,
#                             trim(to_char(SUM(CASE WHEN month_part = '09' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_09,
#                             trim(to_char(SUM(CASE WHEN month_part = '10' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_10,
#                             trim(to_char(SUM(CASE WHEN month_part = '11' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_11,
#                             trim(to_char(SUM(CASE WHEN month_part = '12' THEN sale_amount_last_year ELSE 0 END),'999G999G999G999D99')) AS month_12,
#                             -- Add more months dynamically if needed
#                             trim(to_char(SUM(sale_amount_last_year),'999G999G999G999D99')) AS total_target_amountl
#                         FROM public.odg_sale_with_target WHERE bu = %s GROUP BY department_code,bu,area_code
#                         union all
#                         SELECT 5 as rrow,'ສົມທຽບປີຜ່ານມາ' as name_1,bu,department_code,area_code,
#                             round(SUM(CASE WHEN month_part = '01' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '01' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_01,
#                             round(SUM(CASE WHEN month_part = '02' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '02' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_02,
#                             round(SUM(CASE WHEN month_part = '03' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '03' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_03,
#                             round(SUM(CASE WHEN month_part = '04' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '04' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_04,
#                             round(SUM(CASE WHEN month_part = '05' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '05' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_05,
#                             round(SUM(CASE WHEN month_part = '06' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '06' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_06,
#                             round(SUM(CASE WHEN month_part = '07' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '07' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_07,
#                             round(SUM(CASE WHEN month_part = '08' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '08' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_08,
#                             round(SUM(CASE WHEN month_part = '09' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '09' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_09,
#                             round(SUM(CASE WHEN month_part = '10' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '10' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_10,
#                             round(SUM(CASE WHEN month_part = '11' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '11' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_11,
#                             round(SUM(CASE WHEN month_part = '12' THEN sale_amount ELSE 0 END)/SUM(CASE WHEN month_part = '12' THEN sale_amount_last_year ELSE 0 END)*100,2)::text AS month_12,
#                             -- Add more months dynamically if needed
#                         round(SUM(sale_amount)/SUM( sale_amount_last_year)*100,2)::text AS total_target_amount
#                         FROM public.odg_sale_with_target WHERE bu = %s  GROUP BY department_code,bu,area_code
#                         ) as z 
#                     where department_code=%s and area_code=%s
#                     order by department_code,rrow ASC
#                     """,(bu,bu,bu,bu,bu,dpt,zone))
#         listitem = cur.fetchall()
#     return jsonify(listitem)




  