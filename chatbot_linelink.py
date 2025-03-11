# LINE Messaging API Token ของคุณ (Channel Access Token)
LINE_ACCESS_TOKEN =  'dtw1zxHNey9iuRcxya7q2a9QyuB7gAp4LB/pd0guH2UkbzPRsQJW6mNfMVYknsohXyTbBHsgxG2oRwRNv4n9x/tBKaRTf/Qwusym/WAi0sPwE15ypptpsSPqUE8E+zIU2Xnjk4dct68vROq9jECzBwdB04t89/1O/w1cDnyilFU='
LINE_API_URL = 'https://api.line.me/v2/bot/message/push'

headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {LINE_ACCESS_TOKEN}'
}