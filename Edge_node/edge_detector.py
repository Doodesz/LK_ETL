# Ini isi file: edge_detector.py

import cv2
import requests
import time
import datetime

print("Mulai menjalankan Detektor Gerakan Edge...")

# --- Konfigurasi ---
# Alamat 'Markas Besar' (Central Node) kita
CENTRAL_URL = "http://localhost:8080/stream" 

# AMBANG BATAS Gerakan (Ini mungkin perlu kamu 'tuning' / ubah-ubah!)
# Kalau terlalu sensitif (sering kirim), NAIKKAN angkanya.
# Kalau kurang sensitif (lambai-lambai nggak kedetek), TURUNKAN angkanya.
MOTION_THRESHOLD = 15000 

# Ukuran blur untuk mengurangi noise (biar lebih stabil)
BLUR_SIZE = (21, 21) 
# ---

# 1. [Extract] Nyalakan kamera
cap = cv2.VideoCapture(0) # '0' artinya kamera default laptop

if not cap.isOpened():
    print("Error: Gagal membuka kamera! 📸❌")
    exit()

print("Kamera berhasil dinyalakan. (Tekan 'q' di jendela video untuk keluar)")

# Ambil frame pertama sebagai 'latar belakang' awal
ret, frame = cap.read()
if not ret:
    print("Error: Gagal membaca frame pertama.")
    cap.release()
    exit()

# [Transform] Ubah ke grayscale dan blur biar stabil
prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
prev_gray = cv2.GaussianBlur(prev_gray, BLUR_SIZE, 0)

# Inisialisasi waktu terakhir kirim data (biar nggak 'banjir' data)
last_sent_time = time.time()
COOLDOWN_SECONDS = 3 # Hanya kirim data tiap 3 detik sekali

while True:
    # 2. [Extract] Baca frame baru
    ret, frame = cap.read()
    if not ret:
        print("Stream selesai.")
        break # Keluar loop kalau video selesai/error

    # 3. [Transform] Ubah frame baru ke grayscale dan blur
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, BLUR_SIZE, 0)

    # 4. [Transform] Hitung perbedaan! Ini intinya!
    #    Kita bandingkan frame SEKARANG (gray) dengan frame SEBELUMNYA (prev_gray)
    frame_diff = cv2.absdiff(prev_gray, gray)

    # 5. [Transform] Bikin 'Topeng'
    #    Piksel yang bedanya > 25 (cukup kontras) kita anggap 'gerakan' (putih)
    #    Sisanya kita anggap 'diam' (hitam)
    ret, thresh = cv2.threshold(frame_diff, 25, 255, cv2.THRESH_BINARY)
    
    # 6. [Transform] Hitung Skor Gerakan
    #    Kita hitung ada berapa banyak piksel 'putih' (gerakan) di topeng 'thresh'
    motion_score = cv2.countNonZero(thresh)
    
    # Update frame 'sebelumnya' jadi frame 'sekarang' untuk loop berikutnya
    prev_gray = gray 

    # 7. [Transform] Cek Kondisi
    current_time = time.time()
    if motion_score > MOTION_THRESHOLD and (current_time - last_sent_time > COOLDOWN_SECONDS):
        
        # Update waktu terakhir kirim
        last_sent_time = current_time
        
        # Siapkan data JSON yang mau dikirim
        metadata = {
            "event": "motion_detected",
            "motion_score": motion_score,
            "threshold_setting": MOTION_THRESHOLD,
            "timestamp": datetime.datetime.now().isoformat() # Waktu kejadian
        }
        
        # 8. [Load] Kirim data ke Central Node!
        print(f"🚗 GERAKAN TERDETEKSI! Skor: {motion_score}. Mengirim ke server...")
        
        try:
            # Kita pakai timeout biar nggak nunggu kelamaan kalau servernya error
            requests.post(CENTRAL_URL, json=metadata, timeout=1.0) 
            print("...Data berhasil dikirim!")
            
        except requests.exceptions.RequestException as e:
            # Handle kalau 'markas-besar' (container) kita mati atau error
            print(f"Error: Gagal menghubungi server! 😱 ({e})")

    # --- Bagian Opsional: Tampilkan Video (Biar kita bisa lihat) ---
    # Beri tanda visual kalau ada deteksi
    if motion_score > MOTION_THRESHOLD:
        cv2.putText(frame, "GERAKAN TERDETEKSI!", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("Kamera Asli", frame)
    cv2.imshow("Deteksi (Hitam-Putih)", thresh) # Tampilkan topeng gerakannya
    # -----------------------------------------------------------

    # Cek apakah pengguna menekan tombol 'q' untuk keluar
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("Tombol 'q' ditekan. Menutup program...")
        break

# 9. Cleanup!
print("Mematikan kamera dan menutup jendela.")
cap.release()
cv2.destroyAllWindows()
