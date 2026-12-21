import os
from flask import Flask, request, jsonify, render_template_string
from groq import Groq

# Khởi tạo Flask App
app = Flask(__name__)

# Cấu hình Groq
groq_api_key = os.environ.get("GROQ_API_KEY")
if not groq_api_key:
    raise EnvironmentError("Biến môi trường 'GROQ_API_KEY' chưa được thiết lập.")

client = Groq(api_key=groq_api_key)

# Giao diện HTML chuyên nghiệp (Nhúng trực tiếp vào Python để dễ deploy)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Pro AI Assistant</title>
    <style>
        :root {
            --bg-color: #212121;
            --sidebar-bg: #171717;
            --input-bg: #2f2f2f;
            --text-primary: #ececec;
            --text-secondary: #b4b4b4;
            --accent-color: #d9d9e3;
            --border-color: #383838;
            --user-msg-bg: #343541;
            --bot-msg-bg: transparent;
        }

        body {
            margin: 0;
            padding: 0;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-primary);
            display: flex;
            height: 100vh;
            overflow: hidden;
        }

        .sidebar {
            width: 260px;
            background-color: var(--sidebar-bg);
            border-right: 1px solid var(--border-color);
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 15px;
        }

        .new-chat-btn {
            background-color: transparent;
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            padding: 12px;
            border-radius: 5px;
            cursor: pointer;
            text-align: left;
            transition: background 0.2s;
        }
        .new-chat-btn:hover { background-color: #333; }

        .history-item {
            padding: 10px;
            border-radius: 5px;
            color: var(--text-secondary);
            font-size: 0.9em;
            cursor: pointer;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .history-item:hover { background-color: #333; color: var(--text-primary); }

        .main-content {
            flex-grow: 1;
            display: flex;
            flex-direction: column;
            position: relative;
        }

        header {
            padding: 16px 20px;
            border-bottom: 1px solid var(--border-color);
            display: flex;
            justify-content: center;
            font-weight: 600;
            font-size: 1.1rem;
        }

        #chat-container {
            flex-grow: 1;
            overflow-y: auto;
            padding: 20px 0;
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        .message-wrapper {
            width: 100%;
            max-width: 768px;
            padding: 20px;
            line-height: 1.6;
        }

        .user-message {
            background-color: var(--user-msg-bg);
            border-radius: 12px;
            padding: 12px 16px;
            margin-bottom: 20px;
            box-shadow: 0 1px 2px rgba(0,0,0,0.2);
        }

        .bot-message {
            color: var(--text-primary);
            margin-bottom: 20px;
            padding-top: 5px;
        }

        .input-area {
            padding: 20px;
            display: flex;
            justify-content: center;
            background-color: var(--bg-color);
            border-top: 1px solid var(--border-color);
        }

        .input-box {
            width: 100%;
            max-width: 768px;
            position: relative;
        }

        textarea {
            width: 100%;
            background-color: var(--input-bg);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 16px 50px 16px 16px;
            color: var(--text-primary);
            font-size: 1rem;
            resize: none;
            outline: none;
            box-shadow: 0 0 10px rgba(0,0,0,0.1);
        }
        
        textarea:focus { border-color: var(--border-color); }

        .send-btn {
            position: absolute;
            right: 12px;
            bottom: 12px;
            background: var(--accent-color);
            border: none;
            border-radius: 4px;
            width: 32px;
            height: 32px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #343541;
        }
        .send-btn svg { width: 16px; height: 16px; fill: #343541; }
        .send-btn:disabled { opacity: 0.5; cursor: not-allowed; }

        .typing-indicator span {
            display: inline-block;
            width: 6px;
            height: 6px;
            background-color: var(--text-secondary);
            border-radius: 50%;
            animation: bounce 1.4s infinite ease-in-out both;
            margin: 0 2px;
        }
        .typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
        .typing-indicator span:nth-child(2) { animation-delay: -0.16s; }
        
        @keyframes bounce {
            0%, 80%, 100% { transform: scale(0); }
            40% { transform: scale(1); }
        }

        @media (max-width: 768px) {
            .sidebar { display: none; }
            .message-wrapper { padding: 10px; }
        }
    </style>
</head>
<body>
    <div class="sidebar">
        <button class="new-chat-btn" onclick="location.reload()">+ New chat</button>
        <div class="history-item">Current session</div>
        <div class="history-item">Previous conversation...</div>
    </div>

    <div class="main-content">
        <header>Pro AI Model v1.0</header>
        
        <div id="chat-container">
            <div class="message-wrapper bot-message">
                Xin chào! Tôi là trợ lý AI thông minh. Bạn cần tôi giúp gì hôm nay?
            </div>
        </div>

        <div class="input-area">
            <div class="input-box">
                <textarea id="user-input" rows="1" placeholder="Hỏi bất cứ điều gì..." onkeydown="if(event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); sendMessage(); }"></textarea>
                <button class="send-btn" id="send-btn" onclick="sendMessage()">
                    <svg viewBox="0 0 24 24"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>
                </button>
            </div>
        </div>
    </div>

    <script>
        const chatContainer = document.getElementById('chat-container');
        const userInput = document.getElementById('user-input');
        const sendBtn = document.getElementById('send-btn');

        userInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
            if(this.value === '') this.style.height = 'auto';
        });

        async function sendMessage() {
            const text = userInput.value.trim();
            if (!text) return;

            userInput.disabled = true;
            sendBtn.disabled = true;
            userInput.value = '';
            userInput.style.height = 'auto';

            appendMessage(text, 'user');

            const loadingId = showLoading();

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: text })
                });
                
                const data = await response.json();
                removeLoading(loadingId);
                appendMessage(data.response || "Không có phản hồi.", 'bot');
            } catch (err) {
                removeLoading(loadingId);
                appendMessage("Lỗi kết nối server.", 'bot');
            } finally {
                userInput.disabled = false;
                sendBtn.disabled = false;
                userInput.focus();
            }
        }

        function appendMessage(text, sender) {
            const div = document.createElement('div');
            div.className = `message-wrapper ${sender === 'user' ? 'user-message' : 'bot-message'}`;
            
            if (sender === 'user') {
                div.textContent = text;
            } else {
                div.innerHTML = text.replace(/\n/g, '<br>'); 
            }
            
            chatContainer.appendChild(div);
            scrollToBottom();
        }

        function showLoading() {
            const id = 'loading-' + Date.now();
            const div = document.createElement('div');
            div.id = id;
            div.className = 'message-wrapper bot-message typing-indicator';
            div.innerHTML = '<span></span><span></span><span></span>';
            chatContainer.appendChild(div);
            scrollToBottom();
            return id;
        }

        function removeLoading(id) {
            const el = document.getElementById(id);
            if (el) el.remove();
        }

        function scrollToBottom() {
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        if not data or "message" not in data:
            return jsonify({"error": "Thiếu trường 'message'"}), 400
        
        user_message = data["message"]
        
        # Gọi API Groq
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": user_message}],
            model="mixtral-8x7b-32768",
        )
        
        return jsonify({"response": chat_completion.choices[0].message.content})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
