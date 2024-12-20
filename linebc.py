import os
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.models import TextMessage, TextSendMessage

app = Flask(__name__)

# LINE Bot credentials
line_bot_api = LineBotApi('ZuOSgegXg/L8Ptjkr7Z1eo+FvCGMextI6VsX28sScU1icX/F1turuc5W6GCB9E0oH2JVS/J/FNZF+IugeUCWgVYlZD/a0ACbRhpZzabMZN3wISjfFG2e0wdq0r/SEP+NMEnkWJoQyenG8UM7ZnhJFAdB04t89/1O/w1cDnyilFU=')
handler = WebhookHandler('a69af7cf96f1eebee3b44785fec95cb4')

@app.route("/callback", methods=['POST'])
def callback():
    # รับข้อมูลจาก LINE Messaging API
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    print
    # ตรวจสอบการยืนยัน Webhook
    try:
        handler.handle(body, signature)
    except Exception as e:
        abort(400)

    return 'OK'

@app.route("/aruba-webhook", methods=['POST'])
def aruba_webhook():
    # รับข้อมูลจาก Aruba Webhook
    data = request.get_json()
    
    # ตัวอย่างการส่งข้อความไปยัง LINE
    message = "Aruba Network Alert: " + str(data)
    try:
        line_bot_api.push_message('USER_ID', TextSendMessage(text=message))
    except Exception as e:
        print(f"Error: {e}")
    
    return 'OK'

if __name__ == "__main__":
    app.run(debug=True,port=6000,host='0.0.0.0')
