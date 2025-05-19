
from flask import Flask,render_template,jsonify
from app import app
from dbconn import *
from datetime import datetime, date
import datetime

import jwt

SECRET_KEY = "your_secret_key"  # 👈 ควรเก็บใน .env หรือ config

@app.route('/saledblogin', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    device_id = data.get("device_id")
    print(device_id)
    
    if not all([username, password, device_id]):
        return jsonify({"message": "Missing login data"}), 400

    with getcursor() as cur:
        cur.execute("""
            SELECT password, role, device_id
            FROM users_db
            WHERE username = %s
        """, (username,))
        user = cur.fetchone()

        if not user:
            return jsonify({"message": "User not found"}), 404

        if user["password"] != password:
            return jsonify({"message": "Invalid password"}), 401

        if user["device_id"]:
            if user["device_id"] != device_id:
                return jsonify({"message": "This device is not authorized"}), 403
        else:
            cur.execute("""
                UPDATE users_db SET device_id = %s WHERE username = %s
            """, (device_id, username))

        # ✅ Generate JWT Token
        payload = {
            'username': username,
            'role': user["role"],
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1)  # 1 day expiry
        }
        token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')

        return jsonify({
            "message": "Login successful",
            "role": user["role"],
            "token": token
        }), 200
    
@app.route('/sale/saletotal')
def sale_db():
    with getcursor() as cur:
        cur.execute("""SELECT t.target,s.revenue,l.last_year FROM (SELECT SUM(targat_amount) AS target FROM odg_target 
                    WHERE year_part = '2025') t
                    CROSS JOIN (SELECT SUM(CASE WHEN trans_flag = '48' THEN -1 * total_amount ELSE total_amount END) AS revenue FROM ic_trans WHERE trans_flag IN ('44', '48') 
                    AND used_status = 0 AND TO_CHAR(doc_date, 'yyyy') = '2025') s
                    CROSS JOIN (SELECT SUM(CASE WHEN trans_flag = '48' THEN -1 * total_amount ELSE total_amount END) AS last_year FROM ic_trans 
                    WHERE trans_flag IN ('44', '48') AND used_status = 0 AND TO_CHAR(doc_date, 'yyyy') = '2024') l;""")
        total_year = cur.fetchone()
        # return jsonify(total_year)
        cur.execute("""SELECT 
                        t.target,
                        s.revenue,
                        l.last_year
                        FROM 
                        (
                            SELECT SUM(targat_amount) AS target 
                            FROM odg_target 
                            WHERE year_part = '2025' 
                            AND CAST(month_part AS INTEGER) <= EXTRACT(MONTH FROM CURRENT_DATE)
                        ) t
                        CROSS JOIN 
                        (
                            SELECT SUM(
                                    CASE 
                                    WHEN trans_flag = '48' THEN -1 * total_amount 
                                    ELSE total_amount 
                                    END
                                ) AS revenue 
                            FROM ic_trans 
                            WHERE trans_flag IN ('44', '48') 
                            AND used_status = 0 
                            AND TO_CHAR(doc_date, 'yyyy') = '2025'
                            AND TO_CHAR(doc_date, 'mm') <= TO_CHAR(CURRENT_DATE, 'mm')
                        ) s
                        CROSS JOIN 
                        (
                            SELECT SUM(
                                    CASE 
                                    WHEN trans_flag = '48' THEN -1 * total_amount 
                                    ELSE total_amount 
                                    END
                                ) AS last_year 
                            FROM ic_trans 
                            WHERE trans_flag IN ('44', '48') 
                            AND used_status = 0 
                            AND TO_CHAR(doc_date, 'yyyy') = '2024'
                            AND TO_CHAR(doc_date, 'mm') <= TO_CHAR(CURRENT_DATE, 'mm')
                        ) l;
                        """)
        total_avg = cur.fetchone()
        cur.execute("""SELECT 
                        t.target,
                        s.revenue,
                        l.last_year
                        FROM 
                        (
                            SELECT SUM(targat_amount) AS target 
                            FROM odg_target 
                            WHERE year_part = '2025' 
                            AND CAST(month_part AS INTEGER) = EXTRACT(MONTH FROM CURRENT_DATE)
                        ) t
                        CROSS JOIN 
                        (
                            SELECT SUM(
                                    CASE 
                                    WHEN trans_flag = '48' THEN -1 * total_amount 
                                    ELSE total_amount 
                                    END
                                ) AS revenue 
                            FROM ic_trans 
                            WHERE trans_flag IN ('44', '48') 
                            AND used_status = 0 
                            AND TO_CHAR(doc_date, 'yyyy') = '2025'
                            AND TO_CHAR(doc_date, 'mm') = TO_CHAR(CURRENT_DATE, 'mm')
                        ) s
                        CROSS JOIN 
                        (
                            SELECT SUM(
                                    CASE 
                                    WHEN trans_flag = '48' THEN -1 * total_amount 
                                    ELSE total_amount 
                                    END
                                ) AS last_year 
                            FROM ic_trans 
                            WHERE trans_flag IN ('44', '48') 
                            AND used_status = 0 
                            AND TO_CHAR(doc_date, 'yyyy') = '2024'
                            AND TO_CHAR(doc_date, 'mm') = TO_CHAR(CURRENT_DATE, 'mm')
                        ) l;

                        """)
        total_month = cur.fetchone()
        return jsonify({
            'total_year': total_year,
            'total_avg': total_avg,
            'total_month':total_month
        })


@app.route('/sales/quarterly')
def sale_revenue_quater():
    with getcursor() as cur:
        cur.execute("""WITH t AS (
                        SELECT 
                            CEIL(CAST(month_part AS INTEGER) / 3.0) AS quarter,
                            SUM(targat_amount) AS target
                        FROM odg_target
                        WHERE year_part = '2025'
                        GROUP BY CEIL(CAST(month_part AS INTEGER) / 3.0)
                        ),
                        s AS (
                        SELECT 
                            CEIL(EXTRACT(MONTH FROM doc_date) / 3.0) AS quarter,
                            SUM(CASE 
                                WHEN trans_flag = '48' THEN -1 * total_amount 
                                ELSE total_amount 
                                END) AS revenue
                        FROM ic_trans
                        WHERE trans_flag IN ('44', '48')
                            AND used_status = 0
                            AND TO_CHAR(doc_date, 'yyyy') = '2025'
                        GROUP BY CEIL(EXTRACT(MONTH FROM doc_date) / 3.0)
                        ),
                        l AS (
                        SELECT 
                            CEIL(EXTRACT(MONTH FROM doc_date) / 3.0) AS quarter,
                            SUM(CASE 
                                WHEN trans_flag = '48' THEN -1 * total_amount 
                                ELSE total_amount 
                                END) AS last_year
                        FROM ic_trans
                        WHERE trans_flag IN ('44', '48')
                            AND used_status = 0
                            AND TO_CHAR(doc_date, 'yyyy') = '2024'
                        GROUP BY CEIL(EXTRACT(MONTH FROM doc_date) / 3.0)
                        )

                        SELECT 
                        q.quarter,
                        COALESCE(t.target, 0) AS target,
                        COALESCE(s.revenue, 0) AS revenue,
                        COALESCE(l.last_year, 0) AS last_year
                        FROM 
                        (SELECT 1 AS quarter UNION ALL
                        SELECT 2 UNION ALL
                        SELECT 3 UNION ALL
                        SELECT 4) q
                        LEFT JOIN t ON t.quarter = q.quarter
                        LEFT JOIN s ON s.quarter = q.quarter
                        LEFT JOIN l ON l.quarter = q.quarter
                        ORDER BY q.quarter;
                        """,)
        listitem = cur.fetchall()
    return jsonify(listitem)





@app.route('/sales/monthly')
def sale_revenue_monthly():
    with getcursor() as cur:
        cur.execute("""WITH target_month AS (
  SELECT 
    CAST(month_part AS INTEGER) AS month,
    SUM(targat_amount) AS target
  FROM odg_target
  WHERE year_part = '2025'
  GROUP BY CAST(month_part AS INTEGER)
),
revenue_month AS (
  SELECT 
    EXTRACT(MONTH FROM doc_date)::int AS month,
    SUM(CASE 
          WHEN trans_flag = '48' THEN -1 * total_amount 
          ELSE total_amount 
        END) AS revenue
  FROM ic_trans
  WHERE trans_flag IN ('44', '48')
    AND used_status = 0
    AND TO_CHAR(doc_date, 'yyyy') = '2025'
  GROUP BY EXTRACT(MONTH FROM doc_date)
),
last_year_month AS (
  SELECT 
    EXTRACT(MONTH FROM doc_date)::int AS month,
    SUM(CASE 
          WHEN trans_flag = '48' THEN -1 * total_amount 
          ELSE total_amount 
        END) AS last_year
  FROM ic_trans
  WHERE trans_flag IN ('44', '48')
    AND used_status = 0
    AND TO_CHAR(doc_date, 'yyyy') = '2024'
  GROUP BY EXTRACT(MONTH FROM doc_date)
)

SELECT 
  m.month,
  COALESCE(t.target, 0) AS target,
  COALESCE(r.revenue, 0) AS revenue,
  COALESCE(l.last_year, 0) AS last_year
FROM 
  (SELECT generate_series(1, 12) AS month) m
LEFT JOIN target_month t ON m.month = t.month
LEFT JOIN revenue_month r ON m.month = r.month
LEFT JOIN last_year_month l ON m.month = l.month
ORDER BY m.month;

                        """,)
        listitem = cur.fetchall()
    return jsonify(listitem)


@app.route('/sales/top-customers')
def sale_revenue_topsale():
    with getcursor() as cur:
        cur.execute("""select cust_code,name_1 as cust_name, SUM(CASE WHEN trans_flag = '48' THEN -1 * total_amount ELSE total_amount END) as total_amount from ic_trans a
                        left join ar_customer b on b.code=a.cust_code 
                        where trans_flag in (44,48)  and to_char(doc_date,'yyyy')='2025'
                        group by cust_code,name_1
                        order by sum(total_amount) DESC limit 10
                        """,)
        listitem = cur.fetchall()
        cur.execute("""SELECT 
                        b.name_1 AS name,
                        SUM(a.total_amount) AS total
                        FROM ic_trans a
                        LEFT JOIN ar_customer b ON b.code = a.cust_code
                        WHERE a.trans_flag = '44'
                        AND TO_CHAR(a.doc_date, 'yyyy') = '2025'
                        AND CEIL(EXTRACT(MONTH FROM a.doc_date) / 3.0) = CEIL(EXTRACT(MONTH FROM CURRENT_DATE) / 3.0)
                        GROUP BY b.name_1
                        ORDER BY total DESC
                        LIMIT 10;

                        """,)
        quater_top = cur.fetchall()
        cur.execute("""SELECT 
                        b.name_1 AS name,
                        SUM(a.total_amount) AS total
                        FROM ic_trans a
                        LEFT JOIN ar_customer b ON b.code = a.cust_code
                        WHERE a.trans_flag = '44'
                        AND TO_CHAR(a.doc_date, 'yyyy') = '2025'
                        AND TO_CHAR(a.doc_date, 'mm') = TO_CHAR(CURRENT_DATE, 'mm')
                        GROUP BY b.name_1
                        ORDER BY total DESC
                        LIMIT 10;

                        """,)
        month_top = cur.fetchall()
    return jsonify({
        "month": month_top,
        "quarter":quater_top,
        "year": listitem
    })


@app.route('/sales/top-products')
def sale_revenue_products():
    with getcursor() as cur:
        cur.execute("""SELECT 
  item_code,
  item_name,
  SUM(CASE 
        WHEN trans_flag = '48' THEN -1 * sum_amount 
        ELSE sum_amount 
      END) AS total_amount
FROM ic_trans_detail
WHERE trans_flag IN ('44', '48')
  AND TO_CHAR(doc_date, 'yyyy') = '2025'
GROUP BY item_code, item_name
ORDER BY total_amount DESC
LIMIT 10;

                        """,)
        listitem = cur.fetchall()
        cur.execute("""SELECT 
  item_code,
  item_name,
  SUM(CASE 
        WHEN trans_flag = '48' THEN -1 * sum_amount 
        ELSE sum_amount 
      END) AS total_amount
FROM ic_trans_detail
WHERE trans_flag IN ('44', '48')
  AND TO_CHAR(doc_date, 'yyyy') = '2025'
  AND CEIL(EXTRACT(MONTH FROM doc_date) / 3.0) = CEIL(EXTRACT(MONTH FROM CURRENT_DATE) / 3.0)
GROUP BY item_code, item_name
ORDER BY total_amount DESC
LIMIT 10;

                        """,)
        quater_top = cur.fetchall()
        cur.execute("""SELECT 
  item_code,
  item_name,
  SUM(CASE 
        WHEN trans_flag = '48' THEN -1 * sum_amount 
        ELSE sum_amount 
      END) AS total_amount
FROM ic_trans_detail
WHERE trans_flag IN ('44', '48')
  AND TO_CHAR(doc_date, 'yyyy') = '2025'
  AND TO_CHAR(doc_date, 'mm') = TO_CHAR(CURRENT_DATE, 'mm')
GROUP BY item_code, item_name
ORDER BY total_amount DESC
LIMIT 10;

                        """,)
        month_top = cur.fetchall()
    return jsonify({
        "month": month_top,
        "quarter":quater_top,
        "year": listitem
    })



def fetch_top10_by_scope(scope_sql):
    with getcursor() as cur:
        cur.execute(scope_sql)
        rows = cur.fetchall()


        grouped = {}
        for row in rows:
            area = row['area_name']
            if area not in grouped:
                grouped[area] = []
            grouped[area].append({
                "name": row["name_1"],
                "total": float(row["total_amount"])
            })
        return grouped

@app.route('/sales/top10-customers-by-area')
def top10_customers_by_area():
   # 🔸 year 2025
    sql_year = """
        WITH ranked_year AS (
          SELECT 
            COALESCE(NULLIF(area_name, 'All'), 'All') AS area_name,
            customername as name_1,
            SUM(sum_amount) AS total_amount,
            ROW_NUMBER() OVER (
              PARTITION BY COALESCE(NULLIF(area_name, 'All'), 'All')
              ORDER BY SUM(sum_amount) DESC
            ) AS rn
          FROM odg_sale_detail
          WHERE yeardoc = '2025'
          GROUP BY COALESCE(NULLIF(area_name, 'All'), 'All'), customername
        )
        SELECT area_name, name_1, total_amount
        FROM ranked_year
        WHERE rn <= 10;
    """

    # 🔸 current quarter of 2025
    sql_quarter = """
        WITH ranked_quarter AS (
          SELECT 
            COALESCE(NULLIF(area_name, 'All'), 'All') AS area_name,
           customername as name_1,
            SUM(sum_amount) AS total_amount,
            ROW_NUMBER() OVER (
              PARTITION BY COALESCE(NULLIF(area_name, 'All'), 'All')
              ORDER BY SUM(sum_amount) DESC
            ) AS rn
          FROM odg_sale_detail
          WHERE yeardoc = '2025'
            AND CEIL(EXTRACT(MONTH FROM doc_date) / 3.0) = CEIL(EXTRACT(MONTH FROM CURRENT_DATE) / 3.0)
          GROUP BY COALESCE(NULLIF(area_name, 'All'), 'All'), customername
        )
        SELECT area_name, name_1, total_amount
        FROM ranked_quarter
        WHERE rn <= 10;
    """

    # 🔸 current month of 2025
    sql_month = """
        WITH ranked_month AS (
          SELECT 
            COALESCE(NULLIF(area_name, 'All'), 'All') AS area_name,
           customername as name_1,
            SUM(sum_amount) AS total_amount,
            ROW_NUMBER() OVER (
              PARTITION BY COALESCE(NULLIF(area_name, 'All'), 'All')
              ORDER BY SUM(sum_amount) DESC
            ) AS rn
          FROM odg_sale_detail
          WHERE yeardoc = '2025'
            AND TO_CHAR(doc_date, 'MM') = TO_CHAR(CURRENT_DATE, 'MM')
          GROUP BY COALESCE(NULLIF(area_name, 'All'), 'All'), customername
        )
        SELECT area_name, name_1, total_amount
        FROM ranked_month
        WHERE rn <= 10;
    """

    return jsonify({
        "year": fetch_top10_by_scope(sql_year),
        "quarter": fetch_top10_by_scope(sql_quarter),
        "month": fetch_top10_by_scope(sql_month)
    })



@app.route('/sales/top10-product-by-area')
def top10_product_by_area():
   # ----------------- Product Queries -----------------
    sql_year_product = """
        WITH ranked AS (
          SELECT 
            COALESCE(NULLIF(area_name, 'All'), 'All') AS area_name,
            item_name as name_1,
            SUM(sum_amount) AS total_amount,
            ROW_NUMBER() OVER (
              PARTITION BY COALESCE(NULLIF(area_name, 'All'), 'All')
              ORDER BY SUM(sum_amount) DESC
            ) AS rn
          FROM odg_sale_detail
          WHERE yeardoc = '2025'
          GROUP BY COALESCE(NULLIF(area_name, 'All'), 'All'), item_name
        )
        SELECT area_name, name_1, total_amount
        FROM ranked WHERE rn <= 10;
    """

    sql_quarter_product = """
        WITH ranked AS (
          SELECT 
            COALESCE(NULLIF(area_name, 'All'), 'All') AS area_name,
            item_name as name_1,
            SUM(sum_amount) AS total_amount,
            ROW_NUMBER() OVER (
              PARTITION BY COALESCE(NULLIF(area_name, 'All'), 'All')
              ORDER BY SUM(sum_amount) DESC
            ) AS rn
          FROM odg_sale_detail
          WHERE yeardoc = '2025'
            AND CEIL(EXTRACT(MONTH FROM doc_date) / 3.0) = CEIL(EXTRACT(MONTH FROM CURRENT_DATE) / 3.0)
          GROUP BY COALESCE(NULLIF(area_name, 'All'), 'All'), item_name
        )
        SELECT area_name, name_1, total_amount
        FROM ranked WHERE rn <= 10;
    """

    sql_month_product = """
        WITH ranked AS (
          SELECT 
            COALESCE(NULLIF(area_name, 'All'), 'All') AS area_name,
            item_name as name_1,
            SUM(sum_amount) AS total_amount,
            ROW_NUMBER() OVER (
              PARTITION BY COALESCE(NULLIF(area_name, 'All'), 'All')
              ORDER BY SUM(sum_amount) DESC
            ) AS rn
          FROM odg_sale_detail
          WHERE yeardoc = '2025'
            AND TO_CHAR(doc_date, 'MM') = TO_CHAR(CURRENT_DATE, 'MM')
          GROUP BY COALESCE(NULLIF(area_name, 'All'), 'All'), item_name
        )
        SELECT area_name, name_1, total_amount
        FROM ranked WHERE rn <= 10;
    """

    return jsonify({
            "year": fetch_top10_by_scope(sql_year_product),
            "quarter": fetch_top10_by_scope(sql_quarter_product),
            "month": fetch_top10_by_scope(sql_month_product)
    })
@app.route('/sales/area')
def sales_area():
    with getcursor() as cur:
      cur.execute("""SELECT
                        area.area_code,
                        COALESCE(target.target_amount, 0) AS target_amount,
                        COALESCE(rev2025.revenue, 0) AS revenue,
                        COALESCE(rev2024.revenue_last_year, 0) AS revenue_last_year
                    FROM (
                        -- distinct area_code from both tables
                        SELECT DISTINCT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code
                        FROM odg_sale_detail
                        WHERE yeardoc IN ('2024', '2025') and monthdoc=to_char(current_date,'MM')::int

                        UNION

                        SELECT DISTINCT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code
                        FROM odg_target
                        WHERE year_part = '2025' and month_part=to_char(current_date,'MM')
                    ) area

                    LEFT JOIN (
                        SELECT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                            SUM(targat_amount) AS target_amount
                        FROM odg_target
                        WHERE year_part = '2025' and month_part=to_char(current_date,'MM')
                        GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                    ) target ON area.area_code = target.area_code

                    LEFT JOIN (
                        SELECT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                            SUM(sum_amount) AS revenue
                        FROM odg_sale_detail
                        WHERE yeardoc = '2025' and monthdoc=to_char(current_date,'MM')::int
                        GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                    ) rev2025 ON area.area_code = rev2025.area_code

                    LEFT JOIN (
                        SELECT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                            SUM(sum_amount) AS revenue_last_year
                        FROM odg_sale_detail
                        WHERE yeardoc = '2024'and monthdoc=to_char(current_date,'MM')::int
                        GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                    ) rev2024 ON area.area_code = rev2024.area_code

                    ORDER BY area.area_code;


                        """,)
      thisMonth = cur.fetchall()
      cur.execute("""SELECT
                          area.area_code,
                          COALESCE(target.target_amount, 0) AS target_amount,
                          COALESCE(rev2025.revenue, 0) AS revenue,
                          COALESCE(rev2024.revenue_last_year, 0) AS revenue_last_year
                      FROM (
                          -- distinct area_code from both tables
                          SELECT DISTINCT
                              COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code
                          FROM odg_sale_detail
                          WHERE yeardoc IN ('2024', '2025') and monthdoc=to_char(current_date,'MM')::int-1

                          UNION

                          SELECT DISTINCT
                              COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code
                          FROM odg_target
                          WHERE year_part = '2025' and month_part::int=to_char(current_date,'MM')::int-1
                      ) area

                      LEFT JOIN (
                          SELECT
                              COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                              SUM(targat_amount) AS target_amount
                          FROM odg_target
                          WHERE year_part = '2025' and month_part::int=to_char(current_date,'MM')::int-1
                          GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                      ) target ON area.area_code = target.area_code

                      LEFT JOIN (
                          SELECT
                              COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                              SUM(sum_amount) AS revenue
                          FROM odg_sale_detail
                          WHERE yeardoc = '2025' and monthdoc=to_char(current_date,'MM')::int-1
                          GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                      ) rev2025 ON area.area_code = rev2025.area_code

                      LEFT JOIN (
                          SELECT
                              COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                              SUM(sum_amount) AS revenue_last_year
                          FROM odg_sale_detail
                          WHERE yeardoc = '2024'and monthdoc=to_char(current_date,'MM')::int-1
                          GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                      ) rev2024 ON area.area_code = rev2024.area_code

                      ORDER BY area.area_code;

                        """,)
      lastMonth = cur.fetchall()
      cur.execute("""SELECT
                        area.area_code,
                        COALESCE(target.target_amount, 0) AS target_amount,
                        COALESCE(rev2025.revenue, 0) AS revenue,
                        COALESCE(rev2024.revenue_last_year, 0) AS revenue_last_year
                    FROM (
                        -- distinct area_code from both tables
                        SELECT DISTINCT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code
                        FROM odg_sale_detail
                        WHERE yeardoc IN ('2024', '2025')

                        UNION

                        SELECT DISTINCT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code
                        FROM odg_target
                        WHERE year_part = '2025'
                    ) area

                    LEFT JOIN (
                        SELECT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                            SUM(targat_amount) AS target_amount
                        FROM odg_target
                        WHERE year_part = '2025'
                        GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                    ) target ON area.area_code = target.area_code

                    LEFT JOIN (
                        SELECT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                            SUM(sum_amount) AS revenue
                        FROM odg_sale_detail
                        WHERE yeardoc = '2025'
                        GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                    ) rev2025 ON area.area_code = rev2025.area_code

                    LEFT JOIN (
                        SELECT
                            COALESCE(NULLIF(TRIM(area_code), ''), '00') AS area_code,
                            SUM(sum_amount) AS revenue_last_year
                        FROM odg_sale_detail
                        WHERE yeardoc = '2024'
                        GROUP BY COALESCE(NULLIF(TRIM(area_code), ''), '00')
                    ) rev2024 ON area.area_code = rev2024.area_code

                    ORDER BY area.area_code;

                        """,)
      fullyear = cur.fetchall()
    return jsonify({
        "thisMonth": thisMonth,
        "lastMonth":lastMonth,
        "fullyear": fullyear
    })

@app.route('/sales/newcustomer')
def sales_newcustomer():
    with getcursor() as cur:
      cur.execute("""WITH months AS (
                      SELECT LPAD(generate_series(1, 12)::text, 2, '0') AS month_part
                    ),
                    customer_sales AS (
                      SELECT
                        TO_CHAR(a.create_date_time_now, 'MM') AS month_part,
                        COUNT(a.code) AS customer_count,
                        SUM((
                          SELECT COALESCE(SUM(t.total_amount), 0)
                          FROM ic_trans t
                          WHERE t.cust_code = a.code
                        )) AS total
                      FROM ar_customer a
                      WHERE TO_CHAR(a.create_date_time_now, 'YYYY') = '2025'
                      GROUP BY TO_CHAR(a.create_date_time_now, 'MM')
                    )
                    SELECT
                      m.month_part,
                      COALESCE(cs.total, 0) AS total_amount,
                      COALESCE(cs.customer_count, 0) AS count_customer
                    FROM months m
                    LEFT JOIN customer_sales cs ON m.month_part = cs.month_part
                    ORDER BY m.month_part;


                        """,)
      bymonth = cur.fetchall()
      cur.execute("""WITH quarters AS (
                    SELECT 'Q1' AS quarter
                    UNION ALL
                    SELECT 'Q2'
                    UNION ALL
                    SELECT 'Q3'
                    UNION ALL
                    SELECT 'Q4'
                  ),
                  customer_sales AS (
                    SELECT
                      CASE
                        WHEN EXTRACT(MONTH FROM a.create_date_time_now) BETWEEN 1 AND 3 THEN 'Q1'
                        WHEN EXTRACT(MONTH FROM a.create_date_time_now) BETWEEN 4 AND 6 THEN 'Q2'
                        WHEN EXTRACT(MONTH FROM a.create_date_time_now) BETWEEN 7 AND 9 THEN 'Q3'
                        WHEN EXTRACT(MONTH FROM a.create_date_time_now) BETWEEN 10 AND 12 THEN 'Q4'
                      END AS quarter,
                      COUNT(a.code) AS customer_count,
                      SUM((
                        SELECT COALESCE(SUM(t.total_amount), 0)
                        FROM ic_trans t
                        WHERE t.cust_code = a.code
                      )) AS total
                    FROM ar_customer a
                    WHERE TO_CHAR(a.create_date_time_now, 'YYYY') = '2025'
                    GROUP BY quarter
                  )
                  SELECT
                    q.quarter,
                    COALESCE(cs.total, 0) AS total_amount,
                    COALESCE(cs.customer_count, 0) AS count_customer
                  FROM quarters q
                  LEFT JOIN customer_sales cs ON q.quarter = cs.quarter
                  ORDER BY q.quarter;

                        """,)
      byq = cur.fetchall()
      cur.execute("""select sum(total) as total,count(code ) as count_cust_code from( 
                  select to_char(create_date_time_now,'MM') as month_part,code,name_1,
                  (select sum(total_amount) from ic_trans where cust_code=a.code ) as total from ar_customer a
                  where to_char(create_date_time_now,'yyyy')='2025'
                  group by to_char(create_date_time_now,'MM'),code
                  ) as z
                        """,)
      total = cur.fetchone()
    return jsonify({
        "bymonth": bymonth,
        "byq":byq,
        "total": total
    })


@app.route('/sales/province')
def sales_province_split():
    with getcursor() as cur:
      cur.execute("""SELECT province_name,SUM(CASE WHEN yeardoc = '2025' THEN sum_amount ELSE 0 END) AS this_year,
                      SUM(CASE WHEN yeardoc = '2024' THEN sum_amount ELSE 0 END) AS last_year
                      FROM odg_sale_detail 
                      WHERE yeardoc IN ('2025', '2024') and monthdoc=to_char(current_date,'MM')::int
                      GROUP BY province_name
                      ORDER BY this_year DESC
                        """,)
      thisMonth = cur.fetchall()
      cur.execute("""SELECT province_name,SUM(CASE WHEN yeardoc = '2025' THEN sum_amount ELSE 0 END) AS this_year,
                      SUM(CASE WHEN yeardoc = '2024' THEN sum_amount ELSE 0 END) AS last_year
                      FROM odg_sale_detail 
                      WHERE yeardoc IN ('2025', '2024') and monthdoc=to_char(current_date,'MM')::int-1
                      GROUP BY province_name
                      ORDER BY this_year DESC

                        """,)
      lastMonth = cur.fetchall()
      cur.execute("""SELECT province_name,SUM(CASE WHEN yeardoc = '2025' THEN sum_amount ELSE 0 END) AS this_year,
                      SUM(CASE WHEN yeardoc = '2024' THEN sum_amount ELSE 0 END) AS last_year
                      FROM odg_sale_detail 
                      WHERE yeardoc IN ('2025', '2024') 
                      GROUP BY province_name
                      ORDER BY this_year DESC
                        """,)
      fullyear = cur.fetchall()
    return jsonify({
        "thisMonth": thisMonth,
        "lastMonth":lastMonth,
        "fullyear": fullyear
    })


@app.route("/sales/salemap", methods=["GET"])
def salemap():
    with getcursor() as cur:
        cur.execute("""
                      select code,name_1,lat,lng,
                      (select sum(sum_amount) from odg_sale_detail where province=a.code and yeardoc='2025'),
                      (select json_agg(row) from ( 
                      select customername,sum(sum_amount) from odg_sale_detail where province=a.code group by customername order by sum(sum_amount) DESC limit 10
                      ) 
                      row) as top10customer,
                      (select json_agg(row) from ( 
                      select item_name,sum(sum_amount) from odg_sale_detail where province=a.code group by item_name order by sum(sum_amount) DESC limit 10
                      ) 
                      row) as top10product
                      from erp_province a order by code
                      """)
        data = cur.fetchall()
        return jsonify(data)
    

    # BY BU

@app.route('/bu/saletotalbybu/<bu>')
def sale_dbbybu(bu):
    with getcursor() as cur:
        cur.execute("""SELECT
                        t.target,
                        r.revenue,
                        l.last_year
                      FROM
                        (SELECT SUM(targat_amount) AS target
                        FROM odg_target
                        WHERE year_part = '2025' AND bu = %s) t,
                        (SELECT SUM(sum_amount) AS revenue
                        FROM odg_sale_detail
                        WHERE yeardoc = '2025' AND bu_code = %s) r,
                        (SELECT SUM(sum_amount) AS last_year
                        FROM odg_sale_detail
                        WHERE yeardoc = '2024' AND bu_code = %s) l;
                      """,(bu,bu,bu))
        total_year = cur.fetchone()
        # return jsonify(total_year)
        cur.execute("""SELECT
                        t.target,
                        r.revenue,
                        l.last_year
                      FROM
                        (
                          SELECT SUM(targat_amount) AS target
                          FROM odg_target
                          WHERE year_part = '2025'
                            AND bu = %s
                            AND CAST(month_part AS INTEGER) <= EXTRACT(MONTH FROM CURRENT_DATE)
                        ) t,
                        (
                          SELECT SUM(sum_amount) AS revenue
                          FROM odg_sale_detail
                          WHERE yeardoc = '2025'
                            AND bu_code = %s
                            AND EXTRACT(MONTH FROM doc_date) <= EXTRACT(MONTH FROM CURRENT_DATE)
                        ) r,
                        (
                          SELECT SUM(sum_amount) AS last_year
                          FROM odg_sale_detail
                          WHERE yeardoc = '2024'
                            AND bu_code = %s
                            AND EXTRACT(MONTH FROM doc_date) <= EXTRACT(MONTH FROM CURRENT_DATE)
                        ) l;

                        """,(bu,bu,bu))
        total_avg = cur.fetchone()
        cur.execute("""SELECT
                        t.target,
                        r.revenue,
                        l.last_year
                      FROM
                        (
                          SELECT SUM(targat_amount) AS target
                          FROM odg_target
                          WHERE year_part = '2025'
                            AND bu = %s
                            AND CAST(month_part AS INTEGER) = EXTRACT(MONTH FROM CURRENT_DATE)
                        ) t,
                        (
                          SELECT SUM(sum_amount) AS revenue
                          FROM odg_sale_detail
                          WHERE yeardoc = '2025'
                            AND bu_code = %s
                            AND EXTRACT(MONTH FROM doc_date) = EXTRACT(MONTH FROM CURRENT_DATE)
                        ) r,
                        (
                          SELECT SUM(sum_amount) AS last_year
                          FROM odg_sale_detail
                          WHERE yeardoc = '2024'
                            AND bu_code = %s
                            AND EXTRACT(MONTH FROM doc_date) = EXTRACT(MONTH FROM CURRENT_DATE)
                        ) l;
                        """,(bu,bu,bu))
        total_month = cur.fetchone()
        return jsonify({
            'total_year': total_year,
            'total_avg': total_avg,
            'total_month':total_month
        })


@app.route('/bu/top-customersbybu/<bu>')
def sale_to_customer_by_bu(bu):
    with getcursor() as cur:
        cur.execute("""select customername as cust_name, sum(sum_amount) as total_amount 
                        from odg_sale_detail where yeardoc='2025'and bu_code=%s group by customername 
                        order by sum(sum_amount)  DESC limit 10
                        """,(bu,))
        listitem = cur.fetchall()
        cur.execute("""select customername as cust_name, sum(sum_amount) as total_amount 
                        from odg_sale_detail where yeardoc='2025'and bu_code=%s   and monthdoc=to_char(current_date,'MM')::int-1 group by customername 
                        order by sum(sum_amount)  DESC limit 10

                        """,(bu,))
        quater_top = cur.fetchall()
        cur.execute("""select customername as cust_name, sum(sum_amount) as total_amount 
                      from odg_sale_detail where yeardoc='2025'and bu_code=%s   and monthdoc=to_char(current_date,'MM')::int group by customername 
                      order by sum(sum_amount)  DESC limit 10

                        """,(bu,))
        month_top = cur.fetchall()
    return jsonify({
        "month": month_top,
        "lastmonth":quater_top,
        "year": listitem
    })



@app.route('/bu/top-productbybu/<bu>')
def sale_to_product_by_bu(bu):
    with getcursor() as cur:
        cur.execute("""select item_name, sum(sum_amount) as total_amount 
                      from odg_sale_detail where yeardoc='2025'and bu_code= %s  group by item_name 
                      order by sum(sum_amount)  DESC  limit 10""",(bu,))
        listitem = cur.fetchall()
        cur.execute("""select item_name, sum(sum_amount) as total_amount 
                        from odg_sale_detail where yeardoc='2025'and bu_code=%s   and monthdoc=to_char(current_date,'MM')::int-1 group by item_name 
                        order by sum(sum_amount)  DESC limit 10""",(bu,))
        quater_top = cur.fetchall()
        cur.execute("""select item_name, sum(sum_amount) as total_amount 
                      from odg_sale_detail where yeardoc='2025'and bu_code=%s   and monthdoc=to_char(current_date,'MM')::int group by item_name 
                      order by sum(sum_amount)  DESC limit 10""",(bu,))
        month_top = cur.fetchall()
    return jsonify({
        "month": month_top,
        "lastmonth":quater_top,
        "year": listitem
    })




@app.route('/bu/quarterly/<bu>', methods=['GET'])
def get_quarterly_by_bu(bu):
    try:
        with getcursor() as cur:
            query = """
                WITH target_data AS (
                    SELECT
                        'Q' || CEIL(month_part::int / 3.0) AS quarter,
                        SUM(targat_amount) AS target
                    FROM odg_target
                    WHERE year_part = '2025' AND bu = %s
                    GROUP BY CEIL(month_part::int / 3.0)
                ),
                revenue_data AS (
                    SELECT
                        'Q' || EXTRACT(QUARTER FROM doc_date) AS quarter,
                        SUM(sum_amount) AS revenue
                    FROM odg_sale_detail
                    WHERE bu_code = %s AND yeardoc = '2025'
                    GROUP BY EXTRACT(QUARTER FROM doc_date)
                ),
                last_year_data AS (
                    SELECT
                        'Q' || EXTRACT(QUARTER FROM doc_date) AS quarter,
                        SUM(sum_amount) AS last_year
                    FROM odg_sale_detail
                    WHERE bu_code = %s AND yeardoc = '2024'
                    GROUP BY EXTRACT(QUARTER FROM doc_date)
                )

                SELECT 
                    COALESCE(t.quarter, r.quarter, l.quarter) AS quarter,
                    COALESCE(t.target, 0) AS target,
                    COALESCE(r.revenue, 0) AS revenue,
                    COALESCE(l.last_year, 0) AS last_year
                FROM target_data t
                FULL OUTER JOIN revenue_data r ON t.quarter = r.quarter
                FULL OUTER JOIN last_year_data l ON COALESCE(t.quarter, r.quarter) = l.quarter
                ORDER BY quarter;
            """
            cur.execute(query, (bu, bu, bu))
            rows = cur.fetchall()
            result = [dict(row) for row in rows]
            return jsonify(result)

    except Exception as e:
        print("❌ Error:", e)
        return jsonify({"message": "Internal server error"}), 500
    


@app.route('/bu/monthly/<bu>')
def sale_revenue_monthly_by_bu(bu):
    with getcursor() as cur:
        cur.execute("""WITH target_data AS (
                          SELECT 
                              LPAD(month_part::text, 2, '0') AS month,
                              SUM(targat_amount) AS target
                          FROM odg_target
                          WHERE year_part = '2025' and bu=%s
                          GROUP BY month_part
                      ),
                      revenue_data AS (
                          SELECT 
                              LPAD(monthdoc::text, 2, '0') AS month,
                              SUM(sum_amount) AS revenue
                          FROM public.odg_sale_detail
                          WHERE yeardoc = '2025' and bu_code=%s
                          GROUP BY monthdoc
                      ),
                      last_year_data AS (
                          SELECT 
                              LPAD(monthdoc::text, 2, '0') AS month,
                              SUM(sum_amount) AS last_year
                          FROM public.odg_sale_detail
                          WHERE yeardoc = '2024'and bu_code=%s
                          GROUP BY monthdoc
                      )

                      SELECT 
                          COALESCE(t.month, r.month, l.month) AS month,
                          COALESCE(t.target, 0) AS target,
                          COALESCE(r.revenue, 0) AS revenue,
                          COALESCE(l.last_year, 0) AS last_year
                      FROM target_data t
                      FULL OUTER JOIN revenue_data r ON t.month = r.month
                      FULL OUTER JOIN last_year_data l ON COALESCE(t.month, r.month) = l.month
                      ORDER BY month;
                        """,(bu,bu,bu))
        listitem = cur.fetchall()
    return jsonify(listitem)
