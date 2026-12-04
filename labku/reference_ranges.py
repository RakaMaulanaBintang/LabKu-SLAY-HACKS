"""Fallback reference ranges + plain-language glossary.

IMPORTANT: Ranges printed on the lab report ALWAYS take priority. These generic
adult ranges are only a fallback when the report has none, and they vary by lab,
sex and age. They should be reviewed by a clinician before any real-world use.
"""
import re

PARAMS = {
    "hemoglobin": {
        "aliases": ["hemoglobin", "hb", "hgb"], "unit": "g/dL", "low": 12.0, "high": 17.5,
        "en": "Hemoglobin is the protein in red blood cells that carries oxygen around the body.",
        "id": "Hemoglobin adalah protein di sel darah merah yang membawa oksigen ke seluruh tubuh.",
        "c": {"en": 'Low values are often linked to low iron or vitamin intake, blood loss or a recent illness; high values to dehydration or living at high altitude.', "id": 'Nilai rendah sering terkait kekurangan zat besi atau vitamin, kehilangan darah, atau sakit baru-baru ini; nilai tinggi terkait kurang cairan atau tinggal di dataran tinggi.'},
    },
    "wbc": {
        "aliases": ["leukosit", "wbc", "whitebloodcell", "leukocytes", "lekosit"], "unit": "10^3/uL", "low": 4.0, "high": 11.0,
        "en": "White blood cells are part of the immune system and help fight infection.",
        "id": "Leukosit (sel darah putih) adalah bagian dari sistem imun yang membantu melawan infeksi.",
        "c": {"en": 'Often rises with infection, stress or some medicines; can be lower after a viral illness or with certain medicines.', "id": 'Sering naik saat infeksi, stres, atau obat tertentu; bisa turun setelah sakit akibat virus atau karena obat tertentu.'},
    },
    "platelets": {
        "aliases": ["trombosit", "platelet", "platelets", "plt"], "unit": "10^3/uL", "low": 150, "high": 450,
        "en": "Platelets are tiny cells that help your blood clot.",
        "id": "Trombosit adalah sel kecil yang membantu darah menggumpal saat terjadi luka.",
        "c": {"en": 'Can change with a recent infection, medicines or hydration; the doctor may repeat the test to see the pattern.', "id": 'Bisa berubah karena infeksi baru-baru ini, obat, atau kecukupan cairan; dokter mungkin mengulang tes untuk melihat polanya.'},
    },
    "glucose_fasting": {
        "aliases": ["glukosapuasa", "glukosa", "gdp", "fastingglucose", "glucose", "fastingbloodsugar", "gulapuasa"], "unit": "mg/dL", "low": 70, "high": 100,
        "en": "Fasting glucose is your blood sugar level after not eating for several hours.",
        "id": "Glukosa puasa adalah kadar gula darah setelah tidak makan beberapa jam.",
        "c": {"en": 'Often influenced by the last meal, sleep, stress, body weight, activity and family history; fasting for the full time matters.', "id": 'Sering dipengaruhi makan terakhir, tidur, stres, berat badan, aktivitas, dan riwayat keluarga; puasa yang cukup lama itu penting.'},
    },
    "hba1c": {
        "aliases": ["hba1c", "a1c", "glycatedhemoglobin"], "unit": "%", "low": None, "high": 5.7,
        "en": "HbA1c reflects your average blood sugar over roughly the past 2-3 months.",
        "id": "HbA1c menggambarkan rata-rata kadar gula darah selama sekitar 2-3 bulan terakhir.",
        "c": {"en": 'Reflects eating patterns and activity over about 3 months; weight, family history and some medicines also play a role.', "id": 'Mencerminkan pola makan dan aktivitas selama sekitar 3 bulan; berat badan, riwayat keluarga, dan obat tertentu juga berperan.'},
    },
    "cholesterol_total": {
        "aliases": ["kolesteroltotal", "totalcholesterol", "cholesterol", "kolesterol"], "unit": "mg/dL", "low": None, "high": 200,
        "en": "Total cholesterol is the overall amount of cholesterol (a fat-like substance) in your blood.",
        "id": "Kolesterol total adalah jumlah keseluruhan kolesterol (zat serupa lemak) dalam darah.",
        "c": {"en": 'Often linked to a diet high in saturated fat, low activity, weight, age and family history.', "id": 'Sering terkait pola makan tinggi lemak jenuh, kurang gerak, berat badan, usia, dan riwayat keluarga.'},
    },
    "ldl": {
        "aliases": ["ldl", "ldlcholesterol", "kolesterolldl", "ldlkolesterol"], "unit": "mg/dL", "low": None, "high": 100,
        "en": "LDL is often called 'bad' cholesterol because high levels can build up in blood vessel walls over time.",
        "id": "LDL sering disebut kolesterol 'jahat' karena kadar tinggi bisa menumpuk di dinding pembuluh darah dalam jangka panjang.",
        "c": {"en": 'Often linked to fried and fatty food, coconut milk, low activity, weight and family history.', "id": 'Sering terkait konsumsi gorengan, makanan berlemak, santan, kurang gerak, berat badan, dan riwayat keluarga.'},
    },
    "hdl": {
        "aliases": ["hdl", "hdlcholesterol", "kolesterolhdl", "hdlkolesterol"], "unit": "mg/dL", "low": 40, "high": None,
        "en": "HDL is often called 'good' cholesterol; it helps carry cholesterol away from the blood vessels.",
        "id": "HDL sering disebut kolesterol 'baik' karena membantu membawa kolesterol menjauh dari pembuluh darah.",
        "c": {"en": 'Low values are often linked to low activity, smoking, weight and diet; regular exercise tends to raise it.', "id": 'Nilai rendah sering terkait kurang gerak, merokok, berat badan, dan pola makan; olahraga rutin cenderung menaikkannya.'},
    },
    "triglycerides": {
        "aliases": ["trigliserida", "triglycerides", "triglyceride", "tg"], "unit": "mg/dL", "low": None, "high": 150,
        "en": "Triglycerides are a type of fat in the blood, influenced by diet, weight and activity.",
        "id": "Trigliserida adalah jenis lemak dalam darah yang dipengaruhi pola makan, berat badan, dan aktivitas.",
        "c": {"en": 'Often rises with sugary drinks, refined carbs, alcohol, low activity, or not fasting before the test.', "id": 'Sering naik karena minuman manis, karbohidrat olahan, alkohol, kurang gerak, atau tidak puasa sebelum tes.'},
    },
    "ast": {
        "aliases": ["sgot", "ast", "asat"], "unit": "U/L", "low": None, "high": 40,
        "en": "SGOT/AST is an enzyme found in the liver and muscles; it can rise when these tissues are stressed.",
        "id": "SGOT/AST adalah enzim di hati dan otot; kadarnya bisa naik saat jaringan tersebut terbebani.",
        "c": {"en": 'Can rise after strenuous exercise, alcohol, some medicines or supplements, or when the liver is stressed.', "id": 'Bisa naik setelah olahraga berat, alkohol, obat atau suplemen tertentu, atau saat hati terbebani.'},
    },
    "alt": {
        "aliases": ["sgpt", "alt", "alat"], "unit": "U/L", "low": None, "high": 41,
        "en": "SGPT/ALT is an enzyme mostly found in the liver; it is commonly used to see how the liver is doing.",
        "id": "SGPT/ALT adalah enzim yang banyak di hati; sering dipakai untuk melihat kondisi hati.",
        "c": {"en": 'Can rise with fatigue, little sleep, alcohol, some medicines or supplements, or body weight changes.', "id": 'Bisa naik karena kelelahan, kurang tidur, alkohol, obat atau suplemen tertentu, atau perubahan berat badan.'},
    },
    "creatinine": {
        "aliases": ["kreatinin", "creatinine"], "unit": "mg/dL", "low": 0.5, "high": 1.3,
        "en": "Creatinine is a waste product filtered by the kidneys; it helps show how well they are working.",
        "id": "Kreatinin adalah limbah yang disaring ginjal; kadarnya membantu menilai kerja ginjal.",
        "c": {"en": 'Can vary with hydration, muscle mass, very high protein intake, strenuous exercise or some medicines.', "id": 'Bisa berubah karena cairan tubuh, massa otot, asupan protein sangat tinggi, olahraga berat, atau obat tertentu.'},
    },
    "urea": {
        "aliases": ["ureum", "urea", "bun"], "unit": "mg/dL", "low": 10, "high": 50,
        "en": "Urea is another waste product cleared by the kidneys; it also depends on hydration and diet.",
        "id": "Ureum adalah limbah lain yang dibuang ginjal; kadarnya juga dipengaruhi cairan tubuh dan makanan.",
        "c": {"en": 'Often changes with hydration, protein intake and some medicines.', "id": 'Sering berubah karena cairan tubuh, asupan protein, dan obat tertentu.'},
    },
    "uric_acid": {
        "aliases": ["asamurat", "uricacid"], "unit": "mg/dL", "low": 2.4, "high": 7.0,
        "en": "Uric acid is a by-product of digesting certain foods; high levels can relate to joint problems like gout.",
        "id": "Asam urat adalah hasil pencernaan makanan tertentu; kadar tinggi bisa berkaitan dengan masalah sendi seperti gout.",
        "c": {"en": 'Often linked to purine-rich food (organ meat, seafood), sugary drinks, alcohol, weight and not drinking enough water.', "id": 'Sering terkait makanan tinggi purin (jeroan, seafood), minuman manis, alkohol, berat badan, dan kurang minum air.'},
    },
}


def normalize(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


_ALIAS_INDEX = {}
for _key, _d in PARAMS.items():
    for _a in _d["aliases"]:
        _ALIAS_INDEX[_a] = _key


def canonical_key(name: str):
    """Return canonical key for a parameter name, or None if unknown."""
    n = normalize(name)
    if n in _ALIAS_INDEX:
        return _ALIAS_INDEX[n]
    for alias in sorted(_ALIAS_INDEX, key=len, reverse=True):
        if len(alias) >= 3 and alias in n:
            return _ALIAS_INDEX[alias]
    return None
