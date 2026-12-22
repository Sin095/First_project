from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel   # ตรวจว่าข้อมูลครบและถูกชนิดไหม
import sqlite3
import os

app = FastAPI()

@app.get("/")
def root() :
    return FileResponse("index.html")    # ส่งไฟล์ index.html กับไปให้ browser อ่านเมื่อ browser ขอหน้า / จาก server

@app.get("/about")
async def about() :
    return {"message": "Turn your study notes into a self-assessment quiz!"}

DB_PATH = os.environ.get("NOTES_DB", "notes.db")        # ถ้ามีตัวแปร NOTES_DB ใช้ค่านั้น ไม่มีก็ใช้ notes.db

def connect():
    return sqlite3.connect(DB_PATH)    # เปิดสมุด (ไม่มีก็สร้างใหม่)

# -------- ตีตารางในสมุด 3 column เลข หัว เนื้อ---------
conn = connect()
conn.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY,
        title TEXT,
        content TEXT
    )
""")
conn.commit()
conn.close()


class Note(BaseModel) :         # ใบฟอร์มที่ตรวจข้อมูล ไม่ครบจะได้ 422
    title : str
    content : str

# อ่านข้อมูล JSON ที่ client post มาแล้ว ตรวจว่ามีไหม
@app.post("/notes")
def add_note(note: Note):     # note -> แบบฟอร์มที่กรอกมาแล้ว เช็คกับ Note
    conn = connect()
    conn.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (note.title, note.content))
    conn.commit()             # ยืนยันการจด
    conn.close()
    return {"message": "Saved"}

@app.get("/notes")
def get_notes():
    conn = connect()
    rows = conn.execute("SELECT * FROM notes").fetchall()   # SELECT ทุกแถว
    conn.close()
    return [{"id": r[0], "title": r[1], "content":r[2]} for r in rows]

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):      #ค่า {note_id} ในที่อยู่เว็บ จะถูกส่งเข้ามาเป็นตัวแปร note_id แล้วเอาเลขนี้ไปหาดูใน table เพื่อ DELETE
    conn = connect()
    cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))   #ต้องส่งข้อมูลชุดให้ SQLite เลยอย่างน้อยต้องเป็น tuple
    conn.commit()
    deleted = cursor.rowcount       # นับจำนวนแถวที่ถูกลบจริง
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Note not found")
    return {"message": "Deleted"}