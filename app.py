from flask import Flask, render_template, request
import pandas as pd
import joblib
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
MODEL_PATH = os.path.join(BASE_DIR, 'model_stress_siswa.pkl')

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)

model = None
if os.path.exists(MODEL_PATH):
    try:
        model = joblib.load(MODEL_PATH)
        print(f"✅ Model berhasil dimuat dari: {MODEL_PATH}")
    except Exception as e:
        print(f"❌ Gagal memuat model: {e}")
else:
    print(f"⚠️  PERINGATAN: Model tidak ditemukan di {MODEL_PATH}")


@app.route('/')
def home():
    return render_template('home.html', active_page='home')

@app.route('/assessment')
def assessment():
    return render_template('assessment.html', active_page='assessment')

@app.route('/about')
def about():
    return render_template('about.html', active_page='about')


@app.route('/predict', methods=['POST'])
def predict():
    if not model:
        return render_template('result.html', 
                             error="Model belum dimuat. Pastikan file .pkl sudah ada.")

    try:
        input_data = {
            'Age': int(request.form.get('Age', 10)),
            'Gender': int(request.form.get('Gender', 0)),
            'Sleep_Hours': float(request.form.get('Sleep_Hours', 8)),
            'Physical_Activity_Hrs': float(request.form.get('Physical_Activity_Hrs', 1)),
            'Anxiety_Score': int(request.form.get('Anxiety_Score', 0)),
            'Depression_Score': int(request.form.get('Depression_Score', 0)),
            'Work_Stress': int(request.form.get('Work_Stress', 0)),
            'Financial_Stress': int(request.form.get('Financial_Stress', 0)),
            'Social_Support_Score': int(request.form.get('Social_Support_Score', 5)),
            'Loneliness_Score': int(request.form.get('Loneliness_Score', 0)),
            'Self_Esteem_Score': int(request.form.get('Self_Esteem_Score', 5)),
            'Chronic_Illnesses': 1 if request.form.get('Chronic_Illnesses') else 0,
            'Family_History_Mental_Illness': 1 if request.form.get('Family_History_Mental_Illness') else 0
        }

        df_input = pd.DataFrame([input_data])

        expected_order = [
            'Age', 'Gender', 'Sleep_Hours', 'Physical_Activity_Hrs', 
            'Anxiety_Score', 'Depression_Score', 'Work_Stress', 'Financial_Stress',
            'Social_Support_Score', 'Loneliness_Score', 'Self_Esteem_Score',
            'Chronic_Illnesses', 'Family_History_Mental_Illness'
        ]
        df_input = df_input[expected_order]
        
        prediction = model.predict(df_input)[0]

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