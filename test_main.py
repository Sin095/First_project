import os
if os.path.exists("test_notes.db"):         # เริ่มทุกครั้งด้วยไฟล์ที่สะอาด หลักคือ test ต้องเริ่มจากสภาพเดียวกันทุกครั้ง
    os.remove("test_notes.db")
os.environ["NOTES_DB"] = "test_notes.db"    # ตั้งค่า environment variable สำหรับฐานข้อมูลทดสอบ ซึ่งจะปิดไปเองหลัง test เสร็จแล้ว ทำให้ตอนรัน main.py ก็จะไปใช้ notes.db ดังเดิม
# ต้องตั้งก่อน from main import app เพราะ main.py อ่านค่านี้ตอนถูก import

from fastapi.testclient import TestClient

os.environ.pop("DATABASE_URL", None) # ลบคีย์ออกจากพจนานุกรม ถ้าไม่มีคีย์ก็ไม่ต้อง error

from main import app
# ลอง test ระบบดูอย่างไวว่าผลตรงตามที่คาดไหมด้วย pytest

client = TestClient(app)        # browser จำลอง ไม่ต้องรัน server

def test_about():
    response = client.get("/about")
    assert response.status_code == 200
    assert response.json() == {"message": "Turn your study notes into a self-assessment quiz!"}

def test_home_page():
    response = client.get("/")
    assert response.status_code == 200

def test_unknown_page():
    response = client.get("/abc")
    assert response.status_code == 404

def test_add_and_list_note():
    client.post("/notes", json={"title": "Java", "content": "Basic"})
    notes = client.get("/notes").json()     
    # ของที่ส่งกลับมาจะเป็น list ของ dict เช่น [{'id': 1, 'title': 'Java', 'content': 'Basic'}]
    assert notes[-1]["title"] == "Java"

def test_delete_note():
    client.post("/notes", json={"title": "To delete", "content": "x"})
    note_id = client.get("/notes").json()[-1]["id"]     # อันนี้ยังไงก็ต้อง -1 เพราะจะลบไปตัวสุดท้ายเนี่ยไป โดยการเอา id ตัวสุดท้ายมา
    response = client.delete("/notes/" + str(note_id))
    assert response.status_code == 200
    # GET notes อีกครั้งแล้ว assert ว่า note_id ไม่อยู่ในรายการ id ทั้งหมด
    assert note_id not in [n["id"] for n in client.get("/notes").json()]  

def test_delete_missing_note():
    response = client.delete("/notes/99999")
    assert response.status_code == 404