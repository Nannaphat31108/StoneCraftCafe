# ระบบจัดซื้อเวชภัณฑ์

เว็บแอป Flask ไม่มีระบบ Login รองรับการใช้งานผ่านเซิร์ฟเวอร์กลางหลายเครื่อง

## ความสามารถ
- เพิ่ม แก้ไข ค้นหา เปิด/ปิดใช้งานบริษัท
- เพิ่ม แก้ไข ค้นหา เปิด/ปิดใช้งานเวชภัณฑ์
- เพิ่ม แก้ไข ค้นหา เปิด/ปิดใช้งานหน่วย
- สร้างและแก้ไขใบสั่งซื้อย้อนหลัง
- 1-6 รายการต่อเอกสาร
- เลือกเวชภัณฑ์แล้วดึงราคา หน่วย และ Spec อัตโนมัติ
- คำนวณยอดต่อรายการและยอดรวมอัตโนมัติ
- พิมพ์ใบสั่งซื้อ 1 รายการ / หลายรายการ
- พิมพ์แบบกำหนด Spec
- พิมพ์ทุกฟอร์มพร้อมกัน

## ติดตั้งบน Windows
1. ติดตั้ง Python 3.11 หรือใหม่กว่า
2. เปิด PowerShell ในโฟลเดอร์นี้
3. สร้าง environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py
python run.py
```

เปิด `http://127.0.0.1:5000`

## ให้เครื่องอื่นในวง LAN ใช้งาน
โปรแกรมเปิดที่ `0.0.0.0:5000` อยู่แล้ว ให้เครื่องอื่นเปิด IP ของเครื่องเซิร์ฟเวอร์ เช่น `http://192.168.1.10:5000` และอนุญาตพอร์ต 5000 ใน Windows Firewall

## ฐานข้อมูล
ค่าเริ่มต้นใช้ SQLite ที่ `instance/hospital_purchase.db` เหมาะกับการเริ่มต้นและผู้ใช้ไม่มาก

สำหรับ MySQL ให้สร้างฐานข้อมูลแล้วกำหนด environment variable:

```powershell
$env:DATABASE_URL="mysql+pymysql://user:password@localhost/hospital_purchase"
python run.py
```

สำหรับ Render/PostgreSQL ให้ตั้ง `DATABASE_URL` ตามค่าของบริการ PostgreSQL และ Start Command เป็น:

```text
gunicorn run:app
```

## หมายเหตุ
แบบพิมพ์เป็น HTML ขนาด A4 กดปุ่มพิมพ์แล้วเลือกเครื่องพิมพ์หรือ Save as PDF ได้ ข้อมูลบริษัทและข้อความราชการสามารถปรับเพิ่มใน template ภายหลังได้
