from flask import Flask,render_template
from flask_cors import CORS


app = Flask(__name__)


# เปิดใช้งาน CORS สำหรับทุกโดเมน
CORS(app)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
app.secret_key = "secret key"

# from  odgStock import *
# from  odgSale import *
# from  odgSaleDetail import *
from  odgvansale import *
# from  odg_trip import *
# from  odgevent import *
# from  line_Chat import *
# # Sale Dashbord
# from  saledeshboard import *
# from  sale_report import *
# from  sale_pos import *
# # SERVICE
# from  ods_installation import *
# from  ods_repair import *

from  sale_posdetail import *
if __name__ == "__main__":
    app.run(debug=True,host='0.0.0.0',port='5001')
    
    