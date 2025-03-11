import os
import requests
from flask import Flask, Response, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

LINE_ACCESS_TOKEN = os.getenv("LINE_ACCESS_TOKEN")
LINE_API_URL = "https://api.line.me/v2/bot/richmenu"

HEADERS = {
    "Authorization": f"Bearer {LINE_ACCESS_TOKEN}",
    "Content-Type": "application/json"
}

# @app.route("/richmenu", methods=["GET"])
# def list_rich_menus():
#     """แสดงรายการ Rich Menu"""
#     response = requests.get(f"{LINE_API_URL}/list", headers=HEADERS)
#     data = response.json()

#     if "richmenus" in data:
#         menus = []
#         for menu in data["richmenus"]:
#             menus.append({
#                 "id": menu["richMenuId"],
#                 "name": menu["name"],
#                 "chatBarText": menu["chatBarText"],
#                 "imageUrl": f"http://localhost:5000/richmenu/{menu['richMenuId']}/image"
#             })
#         return jsonify({"richmenus": menus})

#     return jsonify({"richmenus": []})

@app.route("/richmenu", methods=["GET"])
def list_rich_menus():
    """แสดงรายการ Rich Menu"""
    response = requests.get(f"{LINE_API_URL}/list", headers=HEADERS)
    data = response.json()

    if "richmenus" in data:
        menus = []
        for menu in data["richmenus"]:
            menus.append({
                "id": menu["richMenuId"],
                "name": menu["name"],
                "chatBarText": menu["chatBarText"],
                "imageUrl": f"http://localhost:5000/richmenu/{menu['richMenuId']}/image"
            })
        return jsonify({"richmenus": menus})

    return jsonify({"richmenus": []})

@app.route("/richmenu/<richmenu_id>/image", methods=["GET"])
def get_rich_menu_image(richmenu_id):
    """ดึงรูปภาพ Rich Menu และใช้ Flask เป็น Proxy"""
    headers = {
        "Authorization": f"Bearer {LINE_ACCESS_TOKEN}"
    }

    response = requests.get(
        f"https://api-data.line.me/v2/bot/richmenu/{richmenu_id}/content",
        headers=headers,
        stream=True
    )

    if response.status_code == 200:
        return Response(response.raw, content_type=response.headers["Content-Type"])
    else:
        return jsonify({"error": "Failed to fetch image"}), response.status_code
@app.route("/richmenu/create", methods=["POST"])
def create_rich_menu():
    """สร้าง Rich Menu ใหม่"""
    data = request.json

    if not all(key in data for key in ["name", "chatBarText", "areas"]):
        return jsonify({"error": "Missing required fields"}), 400

    if not isinstance(data["areas"], list) or len(data["areas"]) == 0:
        return jsonify({"error": "Areas must be a non-empty list"}), 400

    for area in data["areas"]:
        if not all(key in area for key in ["bounds", "action"]):
            return jsonify({"error": "Invalid area structure"}), 400
        if not all(key in area["bounds"] for key in ["x", "y", "width", "height"]):
            return jsonify({"error": "Bounds must have x, y, width, and height"}), 400
        if "type" not in area["action"]:
            return jsonify({"error": "Action must have a type"}), 400

    payload = {
        "size": {"width": 2500, "height": 1686},
        "selected": False,
        "name": data["name"],
        "chatBarText": data["chatBarText"],
        "areas": data["areas"]
    }

    response = requests.post(LINE_API_URL, headers=HEADERS, json=payload)

    if response.status_code == 200:
        return jsonify({"message": "Rich Menu created successfully", "richMenuId": response.json()["richMenuId"]})
    else:
        return jsonify({"error": response.json()}), response.status_code
@app.route("/richmenu/<richmenu_id>/set_active", methods=["POST"])
def set_active_rich_menu(richmenu_id):
    """ตั้งค่า Active Rich Menu ตามขนาด (เล็ก/ใหญ่)"""
    if not richmenu_id:
        return jsonify({"error": "Missing richmenu_id"}), 400

    # ✅ ดึงข้อมูลรายละเอียดของ Rich Menu
    response = requests.get(
        f"https://api.line.me/v2/bot/richmenu/{richmenu_id}",
        headers=HEADERS
    )

    if response.status_code != 200:
        return jsonify({"error": "Invalid Rich Menu ID"}), 400

    rich_menu_data = response.json()
    width = rich_menu_data.get("size", {}).get("width", 0)
    height = rich_menu_data.get("size", {}).get("height", 0)
    print(f"📏 Rich Menu Size: {rich_menu_data}")  # ✅ Debugging
    print(f"📏 Rich Menu Size: {width}x{height}")  # ✅ Debugging

    # ✅ เช็คว่าเป็น Rich Menu ขนาดใหญ่หรือเล็ก
    if width == 2500 and height == 1686:
        print("🔵 Rich Menu ขนาดใหญ่ → ตั้งค่าเป็น Active")
    elif width == 2500 and height == 843:
        print("🟢 Rich Menu ขนาดเล็ก → ตั้งค่าเป็น Active")
    else:
        return jsonify({"error": "Unknown Rich Menu size"}), 400

    # ✅ ตั้งค่า Active Rich Menu
    activate_response = requests.post(
        f"https://api.line.me/v2/bot/user/all/richmenu/{richmenu_id}",
        headers=HEADERS
    )

    if activate_response.status_code == 200:
        return jsonify({"message": "Rich Menu set as active successfully"})
    else:
        return jsonify({"error": activate_response.json()}), activate_response.status_code

# @app.route("/richmenu/<richmenu_id>/image", methods=["GET"])
# def get_rich_menu_image(richmenu_id):
#     """ดึงรูปภาพ Rich Menu และใช้ Flask เป็น Proxy"""
#     headers = {
#         "Authorization": f"Bearer {LINE_ACCESS_TOKEN}"
#     }

#     response = requests.get(
#         f"https://api-data.line.me/v2/bot/richmenu/{richmenu_id}/content",
#         headers=headers,
#         stream=True
#     )

#     if response.status_code == 200:
#         return Response(response.raw, content_type=response.headers["Content-Type"])
#     else:
#         return jsonify({"error": "Failed to fetch image"}), response.status_code

@app.route("/richmenu/<richmenu_id>/upload", methods=["POST"])
def upload_rich_menu_image(richmenu_id):
    """อัปโหลดรูปภาพให้ Rich Menu"""
    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    image = request.files["image"]
    content_type = "image/jpeg" if image.filename.endswith(".jpg") else "image/png"

    headers = {
        "Authorization": f"Bearer {LINE_ACCESS_TOKEN}",
        "Content-Type": content_type
    }

    response = requests.post(
        f"https://api-data.line.me/v2/bot/richmenu/{richmenu_id}/content",
        headers=headers,
        data=image.read()
    )

    if response.status_code == 200:
        return jsonify({"message": "Image uploaded successfully"})
    else:
        return jsonify({"error": response.json()}), response.status_code
@app.route("/richmenu/<richmenu_id>", methods=["DELETE"])
def delete_rich_menu(richmenu_id):
    """ลบ Rich Menu ออกจาก LINE OA"""
    if not richmenu_id:
        return jsonify({"error": "Missing richmenu_id"}), 400

    response = requests.delete(
        f"https://api.line.me/v2/bot/richmenu/{richmenu_id}",
        headers=HEADERS
    )

    if response.status_code == 200:
        return jsonify({"message": "Rich Menu deleted successfully"})
    else:
        return jsonify({"error": response.json()}), response.status_code

if __name__ == "__main__":
    app.run(debug=True)
