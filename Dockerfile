# 1. Chọn "cái hộp nền" có sẵn Python 3.11 bản gọn nhẹ (slim giúp ảnh nhẹ hơn gấp 4-5 lần)
FROM python:3.11-slim

# 2. Tạo và đi vào thư mục làm việc bên trong container
WORKDIR /code

# 3. Copy danh sách thư viện và cài đặt TRƯỚC khi copy code
# (Mẹo Ops: lần sau bạn sửa code, Docker dùng lại cache bước này nên build siêu nhanh!)
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy toàn bộ mã nguồn app vào trong container
COPY app/ ./app/

# 5. Khai báo cổng mà app sẽ lắng nghe bên trong container
EXPOSE 8000

# 6. Lệnh khởi chạy web server khi container được bật lên
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
