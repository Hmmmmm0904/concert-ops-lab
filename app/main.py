import hashlib
import math
import os
import random
import socket
import string
import time
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="ConcertOps - Săn Vé Concert")

# Tên container (Docker tự cấp 1 mã ngẫu nhiên cho mỗi container, hoặc đặt qua env)
SERVER_ID = os.getenv("SERVER_NAME", socket.gethostname())
START_TIME = time.time()
request_count = 0

# Chọn 1 màu neon cố định theo SERVER_ID để lúc có 3 container bấm F5 thấy đổi màu cực rõ
PALETTE = ["#00f5d4", "#ff006e", "#ffbe0b", "#8338ec", "#3a86ff"]
color_index = int(hashlib.md5(SERVER_ID.encode()).hexdigest(), 16) % len(PALETTE)
SERVER_COLOR = PALETTE[color_index]

# Kho vé trong RAM của riêng container này
TICKETS = {
    "vip": {"name": "VIP SOUNDCHECK", "price": "4.500.000đ", "remaining": 50},
    "fanzone": {"name": "FANZONE STANDING", "price": "2.800.000đ", "remaining": 150},
    "standard": {"name": "CAT 1 - KHÁN ĐÀI", "price": "1.200.000đ", "remaining": 300},
}


class BookRequest(BaseModel):
    zone: str
    buyer: str = "Fan cứng"


@app.get("/health")
def health_check():
    """Endpoint cho hệ thống giám sát / CI kiểm tra server còn sống hay không."""
    return {
        "status": "ok",
        "server": SERVER_ID,
        "uptime_seconds": round(time.time() - START_TIME, 1),
    }


@app.get("/api/info")
def get_info():
    """Trả về thông tin container đang phục vụ request này."""
    global request_count
    request_count += 1
    return {
        "server": SERVER_ID,
        "color": SERVER_COLOR,
        "requests_handled": request_count,
        "tickets": TICKETS,
    }


@app.post("/api/book")
def book_ticket(req: BookRequest):
    """Đặt 1 vé concert và trả về mã vé điện tử kèm tên container đã xử lý."""
    global request_count
    request_count += 1
    zone = req.zone.lower()
    if zone not in TICKETS:
        raise HTTPException(status_code=404, detail="Hạng vé không tồn tại")
    if TICKETS[zone]["remaining"] <= 0:
        raise HTTPException(status_code=400, detail="Hết vé hạng này rồi!")

    TICKETS[zone]["remaining"] -= 1
    code = "CONCERT-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return {
        "success": True,
        "ticket_code": code,
        "zone_name": TICKETS[zone]["name"],
        "price": TICKETS[zone]["price"],
        "buyer": req.buyer or "Fan cứng",
        "issued_by": SERVER_ID,
        "remaining": TICKETS[zone]["remaining"],
    }


@app.get("/api/stress")
def cpu_stress(iterations: int = 120000):
    """Endpoint tạo tải CPU nhẹ để sau này thực hành Stress Test ở Giai đoạn 3."""
    global request_count
    request_count += 1
    start = time.time()
    total = sum(math.sqrt(i) for i in range(min(iterations, 500000)))
    elapsed_ms = round((time.time() - start) * 1000, 2)
    return {
        "server": SERVER_ID,
        "elapsed_ms": elapsed_ms,
        "checksum": round(total, 2),
    }


@app.get("/", response_class=HTMLResponse)
def home():
    global request_count
    request_count += 1
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NEON PULSE 2026 - Săn Vé Concert</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }}
    body {{
      min-height: 100vh;
      background: radial-gradient(circle at top, #1b1138 0%, #09090f 65%);
      color: #f4f4f8;
      display: flex;
      justify-content: center;
      padding: 32px 16px;
    }}
    .container {{ width: 100%; max-width: 820px; }}
    .ops-bar {{
      display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
      background: rgba(255,255,255,0.05);
      border: 1px solid {SERVER_COLOR};
      box-shadow: 0 0 20px {SERVER_COLOR}33;
      border-radius: 14px;
      padding: 14px 18px;
      margin-bottom: 24px;
    }}
    .badge {{
      display: inline-flex; align-items: center; gap: 10px;
      font-weight: 700; font-size: 1rem;
    }}
    .dot {{
      width: 12px; height: 12px; border-radius: 50%;
      background: {SERVER_COLOR};
      box-shadow: 0 0 12px {SERVER_COLOR};
    }}
    .server-id {{
      background: {SERVER_COLOR}22; color: {SERVER_COLOR};
      padding: 4px 10px; border-radius: 8px; font-family: Consolas, monospace; font-size: 1.05rem;
    }}
    .req-pill {{
      font-size: 0.9rem; color: #c4c4d8;
      background: rgba(255,255,255,0.07); padding: 6px 12px; border-radius: 999px;
    }}
    .hero {{
      text-align: center; padding: 28px 20px; border-radius: 20px;
      background: linear-gradient(135deg, rgba(131,56,236,0.22), rgba(255,0,110,0.16));
      border: 1px solid rgba(255,255,255,0.1);
      margin-bottom: 24px;
    }}
    .tag {{
      display: inline-block; font-size: 0.78rem; letter-spacing: 2px; font-weight: 700;
      color: #00f5d4; border: 1px solid #00f5d466; padding: 4px 12px; border-radius: 999px; margin-bottom: 12px;
    }}
    h1 {{ font-size: 2.3rem; margin-bottom: 8px; letter-spacing: 0.5px; }}
    .sub {{ color: #b8b8d0; font-size: 0.98rem; }}
    .buyer-box {{
      display: flex; gap: 10px; justify-content: center; margin-top: 18px;
    }}
    .buyer-box input {{
      padding: 10px 14px; border-radius: 10px; border: 1px solid rgba(255,255,255,0.2);
      background: rgba(0,0,0,0.35); color: #fff; width: 260px; outline: none;
    }}
    .grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 16px;
    }}
    .card {{
      background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.1);
      border-radius: 16px; padding: 20px; display: flex; flex-direction: column; gap: 12px;
      transition: transform 0.15s, border-color 0.15s;
    }}
    .card:hover {{ transform: translateY(-3px); border-color: #ff006e99; }}
    .zone-name {{ font-weight: 700; font-size: 1.05rem; color: #fff; }}
    .price {{ font-size: 1.4rem; font-weight: 800; color: #ffbe0b; }}
    .remain {{ font-size: 0.88rem; color: #9ea0b8; }}
    button {{
      margin-top: auto; padding: 11px; border: none; border-radius: 10px; cursor: pointer;
      font-weight: 700; font-size: 0.95rem; color: #fff;
      background: linear-gradient(90deg, #ff006e, #8338ec);
      transition: opacity 0.15s;
    }}
    button:hover {{ opacity: 0.9; }}
    #ticket-result {{
      margin-top: 22px; display: none;
      background: linear-gradient(135deg, #102a2a, #15142b);
      border: 1px dashed #00f5d4; border-radius: 16px; padding: 20px;
    }}
    .ticket-code {{ font-family: Consolas, monospace; font-size: 1.4rem; color: #00f5d4; font-weight: 800; }}
    .hint {{
      margin-top: 22px; text-align: center; font-size: 0.85rem; color: #8c8ea8;
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="ops-bar">
      <div class="badge">
        <span class="dot"></span>
        <span>Container đang phục vụ:</span>
        <span class="server-id">{SERVER_ID}</span>
      </div>
      <div class="req-pill">Lượt phục vụ của hộp này: <strong>#{request_count}</strong></div>
    </div>

    <div class="hero">
      <div class="tag">LIVE IN VIETNAM • 2026</div>
      <h1>NEON PULSE WORLD TOUR</h1>
      <p class="sub">Sân vận động Quốc gia • Mở bán giới hạn • Bấm F5 để xem Container nào đang đón bạn!</p>
      <div class="buyer-box">
        <input id="buyer" type="text" placeholder="Nhập tên của bạn (VD: Minh Ops)" />
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <div class="zone-name">{TICKETS['vip']['name']}</div>
        <div class="price">{TICKETS['vip']['price']}</div>
        <div class="remain">Còn lại: <strong id="rem-vip">{TICKETS['vip']['remaining']}</strong> vé</div>
        <button onclick="book('vip')">Săn vé VIP ngay</button>
      </div>
      <div class="card">
        <div class="zone-name">{TICKETS['fanzone']['name']}</div>
        <div class="price">{TICKETS['fanzone']['price']}</div>
        <div class="remain">Còn lại: <strong id="rem-fanzone">{TICKETS['fanzone']['remaining']}</strong> vé</div>
        <button onclick="book('fanzone')">Săn vé Fanzone</button>
      </div>
      <div class="card">
        <div class="zone-name">{TICKETS['standard']['name']}</div>
        <div class="price">{TICKETS['standard']['price']}</div>
        <div class="remain">Còn lại: <strong id="rem-standard">{TICKETS['standard']['remaining']}</strong> vé</div>
        <button onclick="book('standard')">Săn vé Khán đài</button>
      </div>
    </div>

    <div id="ticket-result"></div>

    <p class="hint">DevOps Lab • Healthcheck: <code>/health</code> • Stress endpoint: <code>/api/stress</code></p>
  </div>

  <script>
    async function book(zone) {{
      const buyer = document.getElementById('buyer').value.trim() || 'Fan cứng';
      const res = await fetch('/api/book', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ zone, buyer }})
      }});
      const data = await res.json();
      const box = document.getElementById('ticket-result');
      box.style.display = 'block';
      if (!res.ok) {{
        box.innerHTML = `<strong style="color:#ff006e">Không đặt được vé:</strong> ${{data.detail}}`;
        return;
      }}
      document.getElementById('rem-' + zone).innerText = data.remaining;
      box.innerHTML = `
        <div style="margin-bottom:6px;color:#00f5d4;font-weight:700;">CHÚC MỪNG! SĂN VÉ THÀNH CÔNG</div>
        <div class="ticket-code">${{data.ticket_code}}</div>
        <div style="margin-top:8px;color:#d6d6e8;">
          Khách hàng: <strong>${{data.buyer}}</strong> | Hạng: <strong>${{data.zone_name}}</strong> (${{data.price}})<br/>
          Xuất vé bởi Container: <code style="color:#ffbe0b">${{data.issued_by}}</code>
        </div>
      `;
    }}
  </script>
</body>
</html>"""
