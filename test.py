from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage

app = Flask(__name__)

# Channel Access Token และ Channel Secret ของคุณ
line_bot_api = LineBotApi('dtw1zxHNey9iuRcxya7q2a9QyuB7gAp4LB/pd0guH2UkbzPRsQJW6mNfMVYknsohXyTbBHsgxG2oRwRNv4n9x/tBKaRTf/Qwusym/WAi0sPwE15ypptpsSPqUE8E+zIU2Xnjk4dct68vROq9jECzBwdB04t89/1O/w1cDnyilFU=')
handler = WebhookHandler('daad5d24926817b1b72cf57cdd47bbdd')

# Endpoint สำหรับรับ Webhook
@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

# ฟังก์ชันสำหรับจัดการข้อความที่ผู้ใช้ส่งมา
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    # ดึง userId จาก event
    user_id = event.source.user_id
    print(f"User ID: {user_id}")
    
    # ส่งข้อความกลับไปยังผู้ใช้
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=f"User ID ของคุณคือ: {user_id}")
    )

if __name__ == "__main__":
    app.run(debug=True)
