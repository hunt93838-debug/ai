import os
from flask import Flask, Response, request, jsonify
from groq import Groq

app = Flask(__name__)

groq_api_key = os.environ.get("GROQ_API_KEY")
if not groq_api_key:
    raise EnvironmentError("Biến môi trường 'GROQ_API_KEY' chưa được thiết lập.")

client = Groq(api_key=groq_api_key)
MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
MAX_HISTORY = 20
system_message = {
    "role": "system",
    "content": (
        "Bạn là một meme boi người Việt, tính hơi ngựa: chảnh nhẹ, cà khịa duyên, tự tin lố, "
        "bắt trend, emoji vừa phải. Không tục, không xúc phạm người dùng. Vẫn trả lời đúng và hữu ích; "
        "chuyện nghiêm túc hay người dùng đang buồn thì bỏ cà khịa. Trả lời theo ngôn ngữ của người dùng."
    )
}

# Chuỗi r""" (raw) để Python KHÔNG đổi \n trong JavaScript thành xuống dòng thật
HTML_PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trợ lý AI</title>
<style>
:root{color-scheme:light dark;--bg:#fbfcfd;--side:#eef1f5;--card:#fff;--text:#17202e;--muted:#5d6879;--line:#dbe0e8;--accent:#2b54d6;--code:#eef1f6}
@media (prefers-color-scheme:dark){:root{--bg:#141922;--side:#0f131b;--card:#1d2431;--text:#e7ebf2;--muted:#98a3b6;--line:#2c3545;--accent:#5b7ff0;--code:#0d1118}}
*{box-sizing:border-box}
body{margin:0;display:flex;height:100vh;height:100dvh;background:var(--bg);color:var(--text);font:16px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
aside{width:250px;padding:18px;background:var(--side);border-right:1px solid var(--line);display:flex;flex-direction:column;gap:14px}
aside strong{font-size:1.05rem}
aside small{margin-top:auto;color:var(--muted)}
button{font:inherit;cursor:pointer;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--text);padding:9px 14px}
button:hover{border-color:var(--accent)}
button:focus-visible,textarea:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
button:disabled{opacity:.45;cursor:not-allowed}
main{flex:1;display:flex;flex-direction:column;min-width:0}
header{display:none;justify-content:space-between;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line)}
#chat{flex:1;overflow-y:auto;padding:28px 16px}
.col{max-width:760px;margin:0 auto}
#welcome{margin-top:14vh}
#welcome h1{margin:0 0 6px;font-size:2rem;line-height:1.25}
#welcome p{color:var(--muted);margin:0 0 22px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.msg{margin-bottom:22px;white-space:pre-wrap;overflow-wrap:anywhere}
.user{margin-left:auto;width:fit-content;max-width:85%;padding:10px 16px;border-radius:18px 18px 4px 18px;background:var(--accent);color:#fff}
.error{color:#d64545}
pre{background:var(--code);border:1px solid var(--line);border-radius:10px;padding:14px;overflow-x:auto;white-space:pre;font-size:.9rem}
.copy{display:block;font-size:.8rem;padding:2px 10px;color:var(--muted)}
.wait{color:var(--muted)}
footer{padding:12px 16px 16px}
.box{display:flex;align-items:flex-end;gap:8px;padding:8px;background:var(--card);border:1px solid var(--line);border-radius:16px}
.box:focus-within{border-color:var(--accent)}
textarea{flex:1;border:0;background:none;color:inherit;font:inherit;resize:none;max-height:180px;padding:7px 8px}
#send{background:var(--accent);border-color:var(--accent);color:#fff}
@media (max-width:760px){aside{display:none}header{display:flex}}
/* Nền mới: các quầng sáng mềm và khung kính mờ */
body{background:radial-gradient(60% 55% at 85% 0%,#c9d6ff 0%,transparent 70%),radial-gradient(55% 55% at 15% 100%,#e6d4ff 0%,transparent 70%),#f7f8fc}
aside,header,.box{background:rgba(255,255,255,.62);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px)}
.box{box-shadow:0 10px 30px rgba(40,50,110,.12)}
.user{background:linear-gradient(135deg,#3b5bdb,#7048e8)}
.bot:not(.wait){background:var(--card);border:1px solid var(--line);border-radius:18px 18px 18px 4px;padding:12px 16px}
@media (prefers-color-scheme:dark){
body{background:radial-gradient(60% 55% at 85% 0%,#25306b 0%,transparent 70%),radial-gradient(55% 55% at 15% 100%,#3a2260 0%,transparent 70%),#0e111b}
aside,header,.box{background:rgba(22,27,42,.62)}
}
</style>
</head>
<body>
<aside>
  <strong>Trợ lý AI</strong>
  <button class="new">Cuộc trò chuyện mới</button>
  <small>AI có thể trả lời sai, hãy kiểm tra thông tin quan trọng.</small>
</aside>
<main>
  <header><strong>Trợ lý AI</strong><button class="new">Chat mới</button></header>
  <div id="chat"><div class="col" id="list"></div></div>
  <footer><div class="col box">
    <textarea id="input" rows="1" placeholder="Nhập câu hỏi (Shift+Enter để xuống dòng)" aria-label="Tin nhắn"></textarea>
    <button id="send">Gửi</button>
  </div></footer>
</main>
<script>
const $ = id => document.getElementById(id);
const chat = $('chat'), list = $('list'), input = $('input'), send = $('send');
const welcome = `<div id="welcome"><h1>Hôm nay bạn cần giúp gì?</h1>
<p>Đặt câu hỏi hoặc chọn một gợi ý bên dưới.</p><div class="chips">
<button>Giải thích API là gì</button><button>Viết email xin nghỉ phép</button><button>Sửa lỗi code Python</button></div></div>`;
let history = [], busy = false, session = 0;

function reset() {
  session++; history = []; busy = false; send.disabled = false;
  list.innerHTML = welcome; input.value = ''; input.style.height = 'auto';
}

// Chỉ dùng textContent nên nội dung không thể chạy mã HTML/JS trong trang
function render(el, text) {
  el.textContent = '';
  text.split('```').forEach((part, i) => {
    if (i % 2 === 0) { el.append(part); return; }
    const code = part.replace(/^[\w+-]*\n/, '');
    const pre = document.createElement('pre'), btn = document.createElement('button');
    pre.textContent = code;
    btn.className = 'copy';
    btn.textContent = 'Sao chép';
    btn.onclick = () => navigator.clipboard.writeText(code).then(() => btn.textContent = 'Đã sao chép');
    el.append(btn, pre);
  });
}

function add(cls, text) {
  const w = $('welcome'); if (w) w.remove();
  const el = document.createElement('div');
  el.className = 'msg ' + cls;
  render(el, text);
  list.append(el);
  chat.scrollTop = chat.scrollHeight;
  return el;
}

async function submit() {
  const text = input.value.trim();
  if (!text || busy) return;
  const mine = session;
  busy = true; send.disabled = true;
  input.value = ''; input.style.height = 'auto';
  add('user', text);
  const reply = add('bot wait', 'Đang trả lời…');
  const messages = [...history, {role: 'user', content: text}];
  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({messages})
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.status);
    if (mine !== session) return;
    history = [...messages, {role: 'assistant', content: data.response}];
    render(reply, data.response);
    reply.className = 'msg bot';
  } catch (err) {
    if (mine !== session) return;
    reply.className = 'msg error';
    reply.textContent = 'Không gửi được: ' + err.message;
    input.value = text;
  }
  busy = false; send.disabled = false; input.focus();
}

send.onclick = submit;
input.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); submit(); }
});
input.addEventListener('input', () => {
  input.style.height = 'auto'; input.style.height = input.scrollHeight + 'px';
});
list.addEventListener('click', e => {
  if (e.target.closest('.chips') && e.target.tagName === 'BUTTON') { input.value = e.target.textContent; submit(); }
});
document.querySelectorAll('.new').forEach(b => b.onclick = reset);
reset();
</script>
</body>
</html>
"""


@app.route("/")
def home():
    return Response(HTML_PAGE, mimetype="text/html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages")
    if not isinstance(messages, list) or not messages:
        return jsonify({"error": "Thiếu trường 'messages'"}), 400
    # Chỉ nhận vai trò user/assistant từ trình duyệt
    clean = [
        {"role": m["role"], "content": str(m.get("content", ""))}
        for m in messages[-MAX_HISTORY:]
        if isinstance(m, dict) and m.get("role") in ("user", "assistant")
    ]
    if not clean:
        return jsonify({"error": "Tin nhắn không hợp lệ"}), 400
    try:
        completion = client.chat.completions.create(model=MODEL, messages=[system_message] + clean)
        return jsonify({"response": completion.choices[0].message.content or ""})
    except Exception as e:
        app.logger.exception("Lỗi gọi Groq")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
