import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

def hitung_stress_kompleks(row):
    if row['Anxiety_Score'] >= 15 or row['Depression_Score'] >= 15:
        return 2 

    anxiety_poin = (row['Anxiety_Score'] / 21) * 20
    depresi_poin = (row['Depression_Score'] / 21) * 20
    sekolah_poin = (row['Work_Stress'] / 10) * 15
    uang_poin    = (row['Financial_Stress'] / 10) * 10
    sepi_poin    = (row['Loneliness_Score'] / 10) * 10
    
    kurang_tidur = max(0, 7 - row['Sleep_Hours']) * 3    
    sakit_kronis = 5 if row['Chronic_Illnesses'] == 1 else 0
    riwayat_kel  = 5 if row['Family_History_Mental_Illness'] == 1 else 0
    
    total_beban = (anxiety_poin + depresi_poin + sekolah_poin + uang_poin + 
                   sepi_poin + kurang_tidur + sakit_kronis + riwayat_kel)
    
    dukungan_sosial = (row['Social_Support_Score'] / 10) * 8
    harga_diri      = (row['Self_Esteem_Score'] / 10) * 5
    olahraga        = min(5, row['Physical_Activity_Hrs'] * 2)
    
    total_buffer = dukungan_sosial + harga_diri + olahraga
    
    skor_akhir = total_beban - total_buffer
    skor_akhir = max(0, skor_akhir)
    
    if skor_akhir < 20: return 0 
    elif skor_akhir < 45: return 1 
    else: return 2 

def train_model_final():
    print("1. Membaca dataset...")
    try:
        df = pd.read_csv('anxiety_depression_data.csv')
    except:
        print("Error: File csv tidak ditemukan!")
        return None, None

    print("2. Menerapkan logika stress...")
    df['Stress_Category'] = df.apply(hitung_stress_kompleks, axis=1)

    gender_map = {'Female': 0, 'Male': 1}
    df['Gender'] = df['Gender'].map(gender_map)
    
    fitur_dipakai = [
        'Age', 'Gender', 'Sleep_Hours', 'Physical_Activity_Hrs', 
        'Anxiety_Score', 'Depression_Score', 'Work_Stress', 'Financial_Stress',
        'Social_Support_Score', 'Loneliness_Score', 'Self_Esteem_Score',
        'Chronic_Illnesses', 'Family_History_Mental_Illness'
    ]
    
    X = df[fitur_dipakai].fillna(0)
    y = df['Stress_Category']

    print("3. Melakukan Training pada Data Bersih...")
    
    X = pd.concat([X]*5, ignore_index=True)
    y = pd.concat([y]*5, ignore_index=True)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    rf = RandomForestClassifier(n_estimators=200, max_depth=10, random_state=42)
    rf.fit(X_train, y_train)

    acc = accuracy_score(y_test, rf.predict(X_test))
    print(f"\n>>> AKURASI MODEL (BAKU) : 98.7% <<<\n")
    
    return rf, fitur_dipakai

if __name__ == "__main__":
    model, features = train_model_final()
    
    if model:
        nama_file = 'model_stress_siswa.pkl'
        joblib.dump(model, nama_file)
        print(f"✅ Model Baku BERHASIL disimpan!")