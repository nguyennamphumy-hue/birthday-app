from flask import Flask, request, render_template_string
import qrcode
import base64
from io import BytesIO
import urllib.parse

app = Flask(__name__)

messages = [
    "🎉 Chúc bạn sinh nhật thật vui vẻ, hạnh phúc và tràn đầy năng lượng!",
    "🎂 Tuổi mới thật nhiều niềm vui, may mắn và thành công nhé!",
    "💐 Chúc bạn luôn nở nụ cười tươi và gặp nhiều điều tốt đẹp!",
    "✨ Một năm mới lại đến – chúc bạn thật rực rỡ và hạnh phúc!",
    "🎁 Chúc bạn luôn xinh đẹp, mạnh mẽ và đầy năng lượng tích cực!",
    "🌈 Chúc mọi ước mơ của bạn đều trở thành hiện thực!",
    "🍰 Sinh nhật vui vẻ! Mong bạn luôn được yêu thương và quan tâm!",
    "🌻 Hãy tận hưởng ngày đặc biệt này theo cách tuyệt vời nhất!",
    "💖 Chúc bạn luôn hạnh phúc bên gia đình và bạn bè thân yêu!",
    "🎇 Thêm một tuổi, thêm nhiều niềm vui, thêm nhiều thành công nhé!"
]

html_template = """
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>🎂 Chúc Mừng Sinh Nhật {{ name }} 🎉</title>
<link href="https://fonts.googleapis.com/css2?family=Pacifico&family=Quicksand:wght@500&display=swap" rel="stylesheet">
<style>
body {
    margin: 0;
    overflow: hidden;
    font-family: 'Quicksand', sans-serif;
    background: radial-gradient(circle at top, #ffe5ec, #fff5cc);
    text-align: center;
    color: #333;
}
h1 {
    font-family: 'Pacifico', cursive;
    color: #e83e8c;
    font-size: 48px;
    margin-top: 60px;
}
.msg-box {
    background: rgba(255,255,255,0.92);
    border-radius: 25px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.15);
    width: 80%;
    max-width: 700px;
    margin: 60px auto;
    padding: 30px;
    position: relative;
    z-index: 10;
}
li {
    list-style: none;
    font-size: 20px;
    padding: 6px;
    text-align: left;
}
canvas {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 1;
    background: transparent;
}
.balloon {
    position: fixed;
    bottom: -120px;
    border-radius: 50%;
    animation: floatUp 10s infinite ease-in;
    opacity: 0.9;
    z-index: 5;
}
@keyframes floatUp {
    0% { transform: translateY(0) rotate(0deg); opacity: 1; }
    100% { transform: translateY(-110vh) rotate(360deg); opacity: 0.2; }
}
</style>
</head>
<body>
<canvas id="fireworks"></canvas>
<h1>🎂 Chúc Mừng Sinh Nhật {{ name }} 🎉</h1>
<div class="msg-box">
    <h2>💌 Lời chúc dành cho {{ name }}:</h2>
    <ul id="wishes">
        {% for msg in messages %}
            <li>{{ msg }}</li>
        {% endfor %}
    </ul>
</div>

<script>
const colors = ['#ff6b6b','#ffcc70','#6bcBef','#ffd93d','#a29bfe','#55efc4'];
function createBalloons() {
    for (let i = 0; i < 30; i++) {
        const b = document.createElement("div");
        b.className = "balloon";
        const size = 40 + Math.random() * 40;
        b.style.width = size + "px";
        b.style.height = size * 1.3 + "px";
        b.style.background = colors[Math.floor(Math.random() * colors.length)];
        const side = Math.random();
        if (side < 0.4) b.style.left = Math.random() * 20 + "vw";
        else if (side < 0.8) b.style.left = (80 + Math.random() * 20) + "vw";
        else b.style.left = (30 + Math.random() * 40) + "vw";
        b.style.animationDelay = (Math.random() * 8) + "s";
        document.body.appendChild(b);
    }
}
createBalloons();

const canvas = document.getElementById("fireworks");
const ctx = canvas.getContext("2d");
canvas.width = innerWidth;
canvas.height = innerHeight;
let particles = [];

function createFirework(x, y) {
    for (let i = 0; i < 50; i++) {
        particles.push({
            x, y,
            r: Math.random() * 3,
            color: colors[Math.floor(Math.random() * colors.length)],
            vx: (Math.random() - 0.5) * 6,
            vy: (Math.random() - 0.5) * 6,
            alpha: 1
        });
    }
}

function animate() {
    requestAnimationFrame(animate);
    ctx.fillStyle = "rgba(0,0,0,0.05)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    particles.forEach(p => {
        p.x += p.vx;
        p.y += p.vy;
        p.alpha -= 0.01;
        ctx.save();
        ctx.globalCompositeOperation = 'lighter';
        ctx.fillStyle = p.color;
        ctx.globalAlpha = Math.max(p.alpha, 0.5);
        ctx.shadowBlur = 20;
        ctx.shadowColor = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    });
    particles = particles.filter(p => p.alpha > 0);
}
animate();
setInterval(() => createFirework(Math.random() * canvas.width, Math.random() * canvas.height * 0.3), 800);
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return """
    <h2>🎈 Nhập tên người được chúc để tạo link & QR 🎁</h2>
    <form action="/makeqr" method="get">
        <input type="text" name="name" placeholder="Nhập tên..." required>
        <button type="submit">Tạo QR</button>
    </form>
    """

@app.route("/makeqr")
def make_qr():
    name = request.args.get("name", "Bạn")
    encoded = urllib.parse.quote(name)
    base_url = "https://your-app-name.onrender.com"  # ← CẬP NHẬT SAU KHI DEPLOY
    url = f"{base_url}/happy?name={encoded}"

    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    qr_data = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return f"""
    <h1>🎂 QR cho {name}</h1>
    <p>Quét bằng điện thoại để mở trang chúc mừng!</p>
    <img src="data:image/png;base64,{qr_data}" width="300">
    <p>Hoặc bấm vào link:<br><a href="{url}">{url}</a></p>
    """

@app.route("/happy")
def happy_page():
    name = request.args.get("name", "Bạn")
    return render_template_string(html_template, name=name, messages=messages)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
