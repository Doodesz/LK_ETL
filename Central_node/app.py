# app.py BARU (dengan 'Penyimpanan'!)
from flask import Flask, request, jsonify
import json # <-- 1. TAMBAH INI (buat nulis JSON ke file)

app = Flask(__name__)

# Ini 'database' super mini kita
LOG_FILE = "/app/log_data.jsonl" # .jsonl = JSON Lines

@app.route("/stream", methods=["POST"])
def receive_stream():
    data = request.json
    
    # 1. Tetap print ke log biar kita tahu ada data masuk
    print(f"Menerima data: {data}")
    
    # 2. [LOAD] Ini dia! Simpan data ke file!
    try:
        # 'a' artinya 'append' (tambahkan di akhir file)
        with open(LOG_FILE, "a") as f:
            # <-- 2. TAMBAH INI
            # Ubah data (dict) jadi string JSON dan tulis ke file
            f.write(json.dumps(data) + "\n") # <-- 3. TAMBAH INI
            
    except Exception as e:
        # <-- 4. TAMBAH INI
        print(f"Error: Gagal nulis ke file! {e}") # <-- 5. TAMBAH INI

    return jsonify({"status": "sukses"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
