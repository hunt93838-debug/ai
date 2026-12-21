from flask import Flask, request, jsonify
from groq import Groq
import os

# Khởi tạo Flask app - Tên phải là 'app' để gunicorn nhận diện được
app = Flask(__name__)

# Cấu hình Groq client sử dụng API Key từ Environment Variable
# Bạn cần thêm GROQ_API_KEY vào phần Settings > Environment Variables trên Render
groq_api_key = os.environ.get("GROQ_API_KEY")
if not groq_api_key:
    raise ValueError("Environment variable 'GROQ_API_KEY' is not set.")

client = Groq(api_key=groq_api_key)

@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "API đang hoạt động!"})

@app.route("/chat", methods=["POST"])
def chat():
    try:
        # Nhận dữ liệu JSON từ client
        data = request.get_json()
        
        if not data or "message" not in data:
            return jsonify({"error": "Thiếu trường 'message' trong yêu cầu"}), 400
        
        user_message = data["message"]
        
        # Gọi API Groq (sử dụng model mặc định là mixtral-8x7b-32768 hoặc model bạn muốn)
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            model="mixtral-8x7b-32768",
        )
        
        # Trả về câu trả lời từ AI
        return jsonify({
            "response": chat_completion.choices[0].message.content
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Chạy ứng dụng nếu file này được chạy trực tiếp (không dùng cho production trên Render)
if __name__ == "__main__":
    app.run(debug=True)
