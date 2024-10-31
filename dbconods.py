# from datetime import datetime, date
# import sqlite3
# from flask import Flask, render_template, request, url_for,redirect,session
# from psycopg2.pool import SimpleConnectionPool
# from contextlib import contextmanager
# dbConnection = "dbname='odservice' user='postgres' host='202.137.144.138' port='5532' password='sml'"
# # dbConnection = "dbname='odservice' user='postgres' host='10.0.40.135' port='5432' password='sml'"
# from psycopg2.extras import RealDictCursor
#     # pool define with 10 live connections
# connectionpool = SimpleConnectionPool(1,10,dsn=dbConnection)

# @contextmanager
# def getcursorods():
#     con = connectionpool.getconn()
#     con.autocommit = True
#     try:
#         yield con.cursor(cursor_factory=RealDictCursor)
#     finally:
#         connectionpool.putconn(con)
