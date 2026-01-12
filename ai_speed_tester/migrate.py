import sqlite3
conn = sqlite3.connect('ai_test.db')
cursor = conn.cursor()
try:
    cursor.execute('ALTER TABLE models ADD COLUMN supports_thinking BOOLEAN DEFAULT 0')
    conn.commit()
    print("✅ 增加了 supports_thinking 字段")
except: print("⚠️ supports_thinking 已存在")

try:
    cursor.execute('ALTER TABLE models ADD COLUMN enable_thinking BOOLEAN DEFAULT 0')
    conn.commit()
    print("✅ 增加了 enable_thinking 字段")
except: print("⚠️ enable_thinking 已存在")
conn.close()
