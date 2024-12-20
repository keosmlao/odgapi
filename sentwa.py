import requests
import json

# Set your access token and phone number ID
access_token = 'c9b590197d070084f55f5991e76be91f'  # Replace with your actual access token
phone_number_id = '02099910808'  # Replace with your phone number ID
recipient_phone_number = '02099910808'  # Recipient phone number in international format

# Define the API endpoint
url = f'https://graph.facebook.com/v15.0/{phone_number_id}/messages'

# Set the headers for authentication
headers = {
    'Authorization': f'Bearer {access_token}',
    'Content-Type': 'application/json'
}

# Define the message payload (text message in this case)
data = {
    "messaging_product": "whatsapp",
    "to": recipient_phone_number,
    "text": {
        "body": "Hello, this is a test message from WhatsApp API!"
    }
}

# Send the POST request
response = requests.post(url, headers=headers, data=json.dumps(data))

# Check the response status
if response.status_code == 200:
    print("Message sent successfully!")
else:
    print(f"Failed to send message. Status code: {response.status_code}")
    print("Response:", response.json())
