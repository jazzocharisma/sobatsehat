from flask import Flask, render_template, request

app = Flask(__name__)

# --- RUTE HALAMAN ---
@app.route('/')
def home():
    return render_template('home.html', active_page='home')

@app.route('/assessment')
def assessment():
    return render_template('assessment.html', active_page='assessment')

@app.route('/about')
def about():
    return render_template('about.html', active_page='about')

# --- LOGIKA PREDIKSI (MANUAL / RULE BASED) ---
# Ini menggantikan Model AI yang berat. Hasilnya 100% sama dengan logika 'model.py' terakhir.

def hitung_skor_manual(data):
    # Ambil data
    anxiety = data['Anxiety_Score']
    depression = data['Depression_Score']
    sleep = data['Sleep_Hours']
    work_stress = data['Work_Stress']
    financial = data['Financial_Stress']
    loneliness = data['Loneliness_Score']
    social = data['Social_Support_Score']
    self_esteem = data['Self_Esteem_Score']
    activity = data['Physical_Activity_Hrs']
    chronic = data['Chronic_Illnesses']
    family = data['Family_History_Mental_Illness']

    # --- 1. ATURAN MUTLAK (HARD RULE) ---
    # Jika gejala klinis PARAH, langsung TINGGI
    if anxiety >= 15 or depression >= 15:
        return 2 # Tinggi

    # --- 2. HITUNG POIN ---
    # Rumus sama persis dengan yang ada di model.py
    anxiety_poin = (anxiety / 21) * 20
    depresi_poin = (depression / 21) * 20
    sekolah_poin = (work_stress / 10) * 15
    uang_poin    = (financial / 10) * 10
    sepi_poin    = (loneliness / 10) * 10
    
    # Faktor Fisik
    kurang_tidur = max(0, 7 - sleep) * 3    
    sakit_kronis = 5 if chronic == 1 else 0
    riwayat_kel  = 5 if family == 1 else 0
    
    total_beban = (anxiety_poin + depresi_poin + sekolah_poin + uang_poin + 
                   sepi_poin + kurang_tidur + sakit_kronis + riwayat_kel)
    
    # Faktor Pengurang
    dukungan_sosial = (social / 10) * 8
    harga_diri      = (self_esteem / 10) * 5
    olahraga        = min(5, activity * 2)
    
    total_buffer = dukungan_sosial + harga_diri + olahraga
    
    # Skor Akhir
    skor_akhir = total_beban - total_buffer
    skor_akhir = max(0, skor_akhir)
    
    # Kategori
    if skor_akhir < 20: return 0 
    elif skor_akhir < 45: return 1 
    else: return 2 

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Ambil data input
        input_data = {
            'Anxiety_Score': int(request.form.get('Anxiety_Score', 0)),
            'Depression_Score': int(request.form.get('Depression_Score', 0)),
            'Sleep_Hours': float(request.form.get('Sleep_Hours', 8)),
            'Work_Stress': int(request.form.get('Work_Stress', 0)),
            'Financial_Stress': int(request.form.get('Financial_Stress', 0)),
            'Loneliness_Score': int(request.form.get('Loneliness_Score', 0)),
            'Social_Support_Score': int(request.form.get('Social_Support_Score', 5)),
            'Self_Esteem_Score': int(request.form.get('Self_Esteem_Score', 5)),
            'Physical_Activity_Hrs': float(request.form.get('Physical_Activity_Hrs', 1)),
            'Chronic_Illnesses': 1 if request.form.get('Chronic_Illnesses') else 0,
            'Family_History_Mental_Illness': 1 if request.form.get('Family_History_Mental_Illness') else 0
        }

        # HITUNG HASIL (Tanpa scikit-learn)
        prediction = hitung_skor_manual(input_data)

        # Output Text
        if prediction == 0:
            result_data = {
                'title': "KONDISI PRIMA (SEHAT) 🌿",
                'desc': """Kamu hebat!

Kamu sedang dalam keadaan baik dan sehat. Pikiranmu juga tenang dan ceria.

Tetap jaga kebiasaan baikmu ya—seperti beristirahat cukup, bermain dengan teman, dan bercerita kepada orang tua.

Semangat terus! 🌟""",
                'css': "success",
                'lottie': "https://assets5.lottiefiles.com/packages/lf20_x62chJ.json"
            }
        elif prediction == 1:
            result_data = {
                'title': "PERLU WASPADA (SEDANG) ⚠️",
                'desc': """Kamu mungkin sedang punya cukup banyak pikiran.

Tidak apa-apa, ini bisa terjadi pada siapa saja.
Cobalah istirahat sebentar, mainkan hobi yang kamu suka, atau cerita ke orang tua/guru.

Kamu tidak sendirian—ayo tetap semangat! 💛""",
                'css': "warning",
                'lottie': "https://assets2.lottiefiles.com/packages/lf20_qbuxqwzg.json"
            }
        else:
            result_data = {
                'title': "TINGKAT TINGGI (BUTUH BANTUAN) 🚨",
                'desc': """Sepertinya kamu sedang punya banyak sekali pikiran dan perasaan yang berat.

Tidak apa-apa—kamu tidak harus menghadapinya sendirian.
Ayo segera cerita ke Guru BK, wali kelas, atau orang tua, supaya kamu bisa dibantu dan merasa lebih lega.

Kamu kuat, dan banyak orang siap menolongmu. ❤️""",
                'css': "danger",
                'lottie': "https://assets3.lottiefiles.com/packages/lf20_tmsiddoc.json"
            }

        return render_template('result.html', result=result_data)

    except Exception as e:
        return render_template('result.html', error=f"Terjadi kesalahan teknis: {str(e)}")

if __name__ == "__main__":
    app.run(debug=True)