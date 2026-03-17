from flask import Flask, request
import os
import csv
import sqlite3

# ======================
# إعداد التطبيق ورفع الملفات
# ======================
app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
DATABASE = 'cyber_assets.db'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ======================
# دالة مساعدة للحصول على asset_id
# ======================
def get_asset_id(hostname):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM assets WHERE hostname=?", (hostname,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None


# ======================
# الصفحة الرئيسية
# ======================
@app.route('/')
def home():
    return '''
    <h1>Welcome to Cyber Asset Management Tracker</h1>
    <form method="POST" action="/upload_assets" enctype="multipart/form-data">
        <label>Upload Assets CSV:</label>
        <input type="file" name="file">
        <input type="submit" value="Upload CSV">
    </form>
    <form method="POST" action="/upload_vulns" enctype="multipart/form-data">
        <label>Upload Vulnerabilities CSV:</label>
        <input type="file" name="file">
        <input type="submit" value="Upload CSV">
    </form>
    <form method="POST" action="/upload_software" enctype="multipart/form-data">
        <label>Upload Software CSV:</label>
        <input type="file" name="file">
        <input type="submit" value="Upload CSV">
    </form>
    '''


# ======================
# رفع Assets
# ======================
@app.route('/upload_assets', methods=['POST'])
def upload_assets():
    file = request.files['file']
    if file.filename == '':
        return "No file selected"
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    with open(filepath, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            hostname = row.get("hostname")
            if not hostname:
                return "Error: missing hostname"
            cursor.execute(
                "INSERT INTO assets (hostname, data) VALUES (?, ?)",
                (hostname, str(row))
            )

    conn.commit()
    conn.close()
    return "Assets uploaded successfully"


# ======================
# رفع Vulnerabilities
# ======================
@app.route('/upload_vulns', methods=['POST'])
def upload_vulns():
    file = request.files['file']
    if file.filename == '':
        return "No file selected"
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    with open(filepath, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            hostname = row.get("hostname")
            if not hostname:
                return "Error: missing hostname"
            asset_id = get_asset_id(hostname)
            if not asset_id:
                return f"Error: hostname not found ({hostname})"
            cursor.execute(
                "INSERT INTO vulnerabilities (asset_id, data) VALUES (?, ?)",
                (asset_id, str(row))
            )

    conn.commit()
    conn.close()
    return "Vulnerabilities uploaded successfully"


# ======================
# رفع Software
# ======================
@app.route('/upload_software', methods=['POST'])
def upload_software():
    file = request.files['file']
    if file.filename == '':
        return "No file selected"
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    with open(filepath, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            hostname = row.get("hostname")
            if not hostname:
                return "Error: missing hostname"
            asset_id = get_asset_id(hostname)
            if not asset_id:
                return f"Error: hostname not found ({hostname})"
            cursor.execute(
                "INSERT INTO software (asset_id, data) VALUES (?, ?)",
                (asset_id, str(row))
            )

    conn.commit()
    conn.close()
    return "Software uploaded successfully"


# ======================
# تشغيل التطبيق
# ======================
if __name__ == "__main__":
    app.run(debug=True)