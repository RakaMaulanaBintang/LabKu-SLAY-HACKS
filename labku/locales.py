"""UI translations. English is the base; any key missing in a language falls back to English.
Languages without a UI translation (su, ru, th, vi, tr, tl, nl, it) still get AI explanations
in that language, with an English interface. UI strings are written for this project and
should be reviewed by native speakers before real-world use."""

# code, native name, English name (used in the LLM prompt), right-to-left?, has UI translation?
LANGUAGES = [
    ("id", "Bahasa Indonesia", "Indonesian", False), ("en", "English", "English", False),
    ("jv", "Basa Jawa", "Javanese", False), ("su", "Basa Sunda", "Sundanese", False), ("min", "Baso Minang", "Minangkabau", False),
    ("ms", "Bahasa Melayu", "Malay", False), ("zh", "中文 (简体)", "Simplified Chinese", False),
    ("ja", "日本語", "Japanese", False), ("ko", "한국어", "Korean", False),
    ("ar", "العربية", "Arabic", True), ("hi", "हिन्दी", "Hindi", False),
    ("es", "Español", "Spanish", False), ("fr", "Français", "French", False),
    ("de", "Deutsch", "German", False), ("pt", "Português", "Portuguese", False),
    ("ru", "Русский", "Russian", False), ("th", "ไทย", "Thai", False),
    ("vi", "Tiếng Việt", "Vietnamese", False), ("tr", "Türkçe", "Turkish", False),
    ("tl", "Filipino", "Filipino (Tagalog)", False), ("nl", "Nederlands", "Dutch", False),
    ("it", "Italiano", "Italian", False),
]
CODES = [l[0] for l in LANGUAGES]
NATIVE = {l[0]: l[1] for l in LANGUAGES}
ENGLISH = {l[0]: l[2] for l in LANGUAGES}
RTL = {l[0] for l in LANGUAGES if l[3]}

_RAW = {
"en": """
tagline | Your lab results, explained like by a friend who's a doctor.
disclaimer | LabKu only explains lab results. **It is not a diagnosis and not a substitute for a doctor.** Always discuss your results with a healthcare professional.
upload | Upload a photo or PDF of your lab report
samples | Or try fictional sample reports
samples_help | Synthetic data for a fictional patient.
s1 | Read the report
s2 | Check the values
s3 | Understand your results
act_read | Read report
act_explain | Explain my results
verify_warn | Some values were hard to read. Please check and correct them before continuing.
verify_ok | All values were read clearly. You can still edit them.
results | Results
questions | Questions for your doctor
trend | Trend across reports
settings | Settings
language | Language
style | Explanation style
st_standard | Standard
st_simple | Simple
st_family | Family mode
demo | Demo mode
demo_help | Uses fictional samples and rule-based explanations, with no AI call.
no_key | No API key found, so Demo mode is on.
privacy | Files are processed in memory and never stored by LabKu. The image goes to the AI provider only to be read; the explanation step receives numbers only, never the patient's name.
none | Upload a report or pick a sample to begin.
reading | Reading the document...
explaining | Writing the explanation...
fail | AI explanation failed; showing the rule-based explanation.
demo_unread | Demo mode cannot read uploaded files. Use the samples, or turn Demo mode off.
demo_note | Demo mode explanations exist in Indonesian and English only.
ui_note | The interface is in English; explanations follow your selected language.
normal | Normal
attention | Worth attention
urgent | See a doctor soon
unknown | Not assessed
range | Range
generic_range | generic range, not from your lab
low_conf | Read confidence
download | Download summary
c_name | Test
c_value | Value
c_unit | Unit
c_lo | Lower
c_hi | Upper
c_conf | Confidence
""",
"id": """
tagline | Hasil lab kamu, dijelaskan seperti oleh teman yang dokter.
disclaimer | LabKu hanya menjelaskan hasil lab. **Bukan diagnosis dan bukan pengganti dokter.** Selalu bahas hasil Anda dengan tenaga kesehatan.
upload | Unggah foto atau PDF hasil lab
samples | Atau coba contoh hasil lab fiktif
samples_help | Data sintetis untuk pasien fiktif.
s1 | Baca hasil lab
s2 | Periksa angka
s3 | Pahami hasil Anda
act_read | Baca hasil lab
act_explain | Jelaskan hasil saya
verify_warn | Beberapa angka sulit dibaca. Mohon cek dan perbaiki sebelum lanjut.
verify_ok | Semua angka terbaca jelas. Anda tetap bisa mengeditnya.
results | Hasil
questions | Pertanyaan untuk dokter
trend | Tren antar hasil lab
settings | Pengaturan
language | Bahasa
style | Gaya penjelasan
st_standard | Standar
st_simple | Sederhana
st_family | Mode keluarga
demo | Mode demo
demo_help | Memakai contoh fiktif dan penjelasan berbasis aturan, tanpa memanggil AI.
no_key | API key belum diatur, jadi Mode demo aktif.
privacy | File diproses di memori dan tidak disimpan LabKu. Gambar dikirim ke penyedia AI hanya untuk dibaca; langkah penjelasan hanya menerima angka, tanpa nama pasien.
none | Unggah hasil lab atau pilih contoh untuk mulai.
reading | Membaca dokumen...
explaining | Menyusun penjelasan...
fail | Penjelasan AI gagal, memakai penjelasan berbasis aturan.
demo_unread | Mode demo tidak bisa membaca file unggahan. Pakai contoh, atau matikan Mode demo.
demo_note | Penjelasan Mode demo hanya tersedia dalam bahasa Indonesia dan Inggris.
normal | Normal
attention | Perlu diperhatikan
urgent | Segera temui dokter
unknown | Tidak dinilai
range | Rentang
generic_range | rentang umum, bukan dari lab Anda
low_conf | Keyakinan baca
download | Unduh ringkasan
c_name | Pemeriksaan
c_value | Hasil
c_unit | Satuan
c_lo | Batas bawah
c_hi | Batas atas
c_conf | Keyakinan
""",
"jv": """
tagline | Asil lab panjenengan, dijelasaké kaya dening kanca sing dokter.
disclaimer | LabKu namung njelasaké asil lab. **Dudu diagnosis lan dudu gantiné dokter.** Tansah rembugan asil panjenengan karo tenaga kesehatan.
upload | Unggah foto utawa PDF asil lab
samples | Utawa coba conto asil lab fiktif
s1 | Waca asil lab
s2 | Priksa angka
s3 | Pahami asil panjenengan
act_read | Waca asil lab
act_explain | Jelasna asil kula
verify_warn | Sawetara angka angel diwaca. Mangga dipriksa lan dibenerake sadurunge nerusake.
verify_ok | Kabeh angka kawaca cetha. Panjenengan isih bisa ngowahi.
results | Asil
questions | Pitakon kanggo dokter
trend | Tren antarane asil lab
settings | Pangaturan
language | Basa
style | Gaya panjelasan
st_standard | Standar
st_simple | Prasaja
st_family | Mode kulawarga
demo | Mode demo
privacy | Berkas diproses ing memori lan ora disimpen LabKu. Gambar dikirim menyang panyedhiya AI mung kanggo diwaca; langkah panjelasan namung nampa angka, tanpa jeneng pasien.
none | Unggah asil lab utawa pilih conto kanggo miwiti.
normal | Normal
attention | Perlu digatèkaké
urgent | Enggal konsultasi dokter
unknown | Ora bisa dinilai
range | Rentang
low_conf | Kayakinan waca
download | Undhuh ringkesan
c_name | Pemeriksaan
c_value | Asil
c_unit | Satuan
""",
"ms": """
tagline | Keputusan makmal anda, dijelaskan seperti oleh rakan yang seorang doktor.
disclaimer | LabKu hanya menerangkan keputusan makmal. **Ia bukan diagnosis dan bukan pengganti doktor.** Sentiasa bincangkan keputusan anda dengan profesional kesihatan.
upload | Muat naik foto atau PDF laporan makmal
samples | Atau cuba contoh laporan fiksyen
s1 | Baca laporan
s2 | Semak nilai
s3 | Fahami keputusan anda
act_read | Baca laporan
act_explain | Terangkan keputusan saya
verify_warn | Beberapa nilai sukar dibaca. Sila semak dan betulkan sebelum meneruskan.
verify_ok | Semua nilai dibaca dengan jelas. Anda masih boleh mengeditnya.
results | Keputusan
questions | Soalan untuk doktor
trend | Trend merentas laporan
settings | Tetapan
language | Bahasa
style | Gaya penerangan
st_standard | Standard
st_simple | Mudah
st_family | Mod keluarga
demo | Mod demo
privacy | Fail diproses dalam memori dan tidak disimpan oleh LabKu. Imej dihantar kepada penyedia AI hanya untuk dibaca; langkah penerangan hanya menerima nombor tanpa nama pesakit.
none | Muat naik laporan atau pilih contoh untuk bermula.
normal | Normal
attention | Perlu diberi perhatian
urgent | Jumpa doktor segera
unknown | Tidak dinilai
range | Julat
low_conf | Keyakinan bacaan
download | Muat turun ringkasan
c_name | Ujian
c_value | Nilai
c_unit | Unit
""",
"zh": """
tagline | 您的化验结果，像医生朋友一样为您讲解。
disclaimer | LabKu 仅用于解释化验结果。**它不是诊断，也不能替代医生。** 请务必与医疗专业人员讨论您的结果。
upload | 上传化验单照片或 PDF
samples | 或试用虚构的示例报告
s1 | 读取报告
s2 | 核对数值
s3 | 了解您的结果
act_read | 读取报告
act_explain | 解释我的结果
verify_warn | 部分数值难以识别，请在继续前检查并更正。
verify_ok | 所有数值均已清晰识别，您仍可编辑。
results | 结果
questions | 向医生提问
trend | 多份报告趋势
settings | 设置
language | 语言
style | 讲解风格
st_standard | 标准
st_simple | 简单
st_family | 家人模式
demo | 演示模式
privacy | 文件仅在内存中处理，LabKu 不会保存。图片仅为读取而发送给 AI 服务商；解释步骤只接收数值，不含患者姓名。
none | 请上传报告或选择示例开始。
normal | 正常
attention | 需关注
urgent | 尽快就医咨询
unknown | 无法评估
range | 参考范围
low_conf | 识别置信度
download | 下载摘要
c_name | 项目
c_value | 结果
c_unit | 单位
""",
"ja": """
tagline | 検査結果を、医師の友人のようにやさしく解説します。
disclaimer | LabKu は検査結果を説明するだけです。**診断ではなく、医師の代わりにもなりません。** 結果は必ず医療専門家とご相談ください。
upload | 検査結果の写真または PDF をアップロード
samples | または架空のサンプルを試す
s1 | レポートを読み取る
s2 | 数値を確認
s3 | 結果を理解する
act_read | レポートを読み取る
act_explain | 結果を説明して
verify_warn | 読み取りにくい数値があります。続行する前に確認・修正してください。
verify_ok | すべての数値を明確に読み取れました。編集も可能です。
results | 結果
questions | 医師への質問
trend | レポート間の推移
settings | 設定
language | 言語
style | 説明スタイル
st_standard | 標準
st_simple | やさしい
st_family | 家族モード
demo | デモモード
privacy | ファイルはメモリ内で処理され、LabKu は保存しません。画像は読み取りのためだけに AI プロバイダへ送信され、説明の段階では患者名を含まない数値のみが渡されます。
none | レポートをアップロードするか、サンプルを選んで開始してください。
normal | 正常
attention | 要注意
urgent | 早めに医師へ相談
unknown | 評価不可
range | 基準値
low_conf | 読み取り信頼度
download | 要約をダウンロード
c_name | 検査項目
c_value | 結果
c_unit | 単位
""",
"ko": """
tagline | 검사 결과를 의사 친구처럼 쉽게 설명해 드립니다.
disclaimer | LabKu는 검사 결과를 설명만 합니다. **진단이 아니며 의사를 대신할 수 없습니다.** 결과는 반드시 의료 전문가와 상담하세요.
upload | 검사 결과지 사진 또는 PDF 업로드
samples | 또는 가상의 샘플 보고서 사용
s1 | 보고서 읽기
s2 | 수치 확인
s3 | 결과 이해하기
act_read | 보고서 읽기
act_explain | 결과 설명해 줘
verify_warn | 일부 수치를 읽기 어려웠습니다. 계속하기 전에 확인하고 수정해 주세요.
verify_ok | 모든 수치를 선명하게 읽었습니다. 필요하면 수정할 수 있습니다.
results | 결과
questions | 의사에게 할 질문
trend | 보고서 간 추이
settings | 설정
language | 언어
style | 설명 방식
st_standard | 표준
st_simple | 쉬운 설명
st_family | 가족 모드
demo | 데모 모드
privacy | 파일은 메모리에서만 처리되며 LabKu는 저장하지 않습니다. 이미지는 판독 목적으로만 AI 제공업체에 전송되고, 설명 단계에는 환자 이름 없이 수치만 전달됩니다.
none | 보고서를 업로드하거나 샘플을 선택해 시작하세요.
normal | 정상
attention | 주의 필요
urgent | 가까운 시일 내 진료 상담
unknown | 평가 불가
range | 기준 범위
low_conf | 판독 신뢰도
download | 요약 다운로드
c_name | 검사
c_value | 결과
c_unit | 단위
""",
"ar": """
tagline | نتائج تحاليلك، موضّحة كما يفعل صديق طبيب.
disclaimer | يشرح LabKu نتائج التحاليل فقط. **هو ليس تشخيصًا ولا يغني عن الطبيب.** ناقش نتائجك دائمًا مع مختص رعاية صحية.
upload | ارفع صورة أو ملف PDF لتقرير التحاليل
samples | أو جرّب تقارير تجريبية وهمية
s1 | قراءة التقرير
s2 | تحقق من القيم
s3 | افهم نتائجك
act_read | قراءة التقرير
act_explain | اشرح نتائجي
verify_warn | يصعب قراءة بعض القيم. يرجى مراجعتها وتصحيحها قبل المتابعة.
verify_ok | تمت قراءة جميع القيم بوضوح. ما زال بإمكانك تعديلها.
results | النتائج
questions | أسئلة للطبيب
trend | الاتجاه عبر التقارير
settings | الإعدادات
language | اللغة
style | أسلوب الشرح
st_standard | قياسي
st_simple | مبسّط
st_family | وضع العائلة
demo | وضع العرض
privacy | تُعالج الملفات في الذاكرة ولا يحفظها LabKu. تُرسل الصورة إلى مزوّد الذكاء الاصطناعي لقراءتها فقط، وتستقبل مرحلة الشرح الأرقام فقط دون اسم المريض.
none | ارفع تقريرًا أو اختر عينة للبدء.
normal | طبيعي
attention | يستحق الانتباه
urgent | راجع الطبيب قريبًا
unknown | تعذّر التقييم
range | المدى
low_conf | ثقة القراءة
download | تنزيل الملخص
c_name | الفحص
c_value | القيمة
c_unit | الوحدة
""",
"hi": """
tagline | आपकी लैब रिपोर्ट, एक डॉक्टर दोस्त की तरह आसान भाषा में समझाई गई।
disclaimer | LabKu केवल लैब रिपोर्ट समझाता है। **यह निदान नहीं है और डॉक्टर का विकल्प नहीं है।** अपने नतीजों पर हमेशा स्वास्थ्य विशेषज्ञ से चर्चा करें।
upload | लैब रिपोर्ट की फ़ोटो या PDF अपलोड करें
samples | या काल्पनिक नमूना रिपोर्ट आज़माएँ
s1 | रिपोर्ट पढ़ें
s2 | मान जाँचें
s3 | अपने नतीजे समझें
act_read | रिपोर्ट पढ़ें
act_explain | मेरे नतीजे समझाएँ
verify_warn | कुछ मान पढ़ने में कठिन थे। आगे बढ़ने से पहले उन्हें जाँचें और सुधारें।
verify_ok | सभी मान साफ़ पढ़े गए। आप चाहें तो उन्हें संपादित कर सकते हैं।
results | नतीजे
questions | डॉक्टर से पूछने के सवाल
trend | रिपोर्टों में रुझान
settings | सेटिंग्स
language | भाषा
style | समझाने की शैली
st_standard | सामान्य
st_simple | सरल
st_family | परिवार मोड
demo | डेमो मोड
privacy | फ़ाइलें मेमोरी में प्रोसेस होती हैं और LabKu उन्हें सहेजता नहीं है। छवि केवल पढ़ने के लिए AI प्रदाता को भेजी जाती है; व्याख्या चरण को मरीज़ के नाम के बिना केवल संख्याएँ मिलती हैं।
none | शुरू करने के लिए रिपोर्ट अपलोड करें या नमूना चुनें।
normal | सामान्य
attention | ध्यान देने योग्य
urgent | जल्द डॉक्टर से मिलें
unknown | आकलन संभव नहीं
range | सामान्य सीमा
low_conf | पढ़ने का भरोसा
download | सारांश डाउनलोड करें
c_name | जाँच
c_value | मान
c_unit | इकाई
""",
"es": """
tagline | Tus resultados de laboratorio, explicados como lo haría un amigo médico.
disclaimer | LabKu solo explica resultados de laboratorio. **No es un diagnóstico ni sustituye a un médico.** Habla siempre tus resultados con un profesional de la salud.
upload | Sube una foto o PDF de tu informe de laboratorio
samples | O prueba informes de ejemplo ficticios
s1 | Leer el informe
s2 | Revisar los valores
s3 | Entender tus resultados
act_read | Leer informe
act_explain | Explicar mis resultados
verify_warn | Algunos valores fueron difíciles de leer. Revísalos y corrígelos antes de continuar.
verify_ok | Todos los valores se leyeron con claridad. Aun así puedes editarlos.
results | Resultados
questions | Preguntas para tu médico
trend | Tendencia entre informes
settings | Ajustes
language | Idioma
style | Estilo de explicación
st_standard | Estándar
st_simple | Sencillo
st_family | Modo familiar
demo | Modo demo
privacy | Los archivos se procesan en memoria y LabKu no los guarda. La imagen se envía al proveedor de IA solo para leerla; el paso de explicación recibe únicamente números, sin el nombre del paciente.
none | Sube un informe o elige un ejemplo para empezar.
normal | Normal
attention | Conviene vigilar
urgent | Consulta pronto a un médico
unknown | No evaluado
range | Rango
low_conf | Confianza de lectura
download | Descargar resumen
c_name | Prueba
c_value | Valor
c_unit | Unidad
""",
"fr": """
tagline | Vos résultats d'analyses, expliqués comme par un ami médecin.
disclaimer | LabKu ne fait qu'expliquer des résultats d'analyses. **Ce n'est ni un diagnostic ni un substitut à un médecin.** Discutez toujours de vos résultats avec un professionnel de santé.
upload | Téléversez une photo ou un PDF de votre bilan
samples | Ou essayez des rapports d'exemple fictifs
s1 | Lire le rapport
s2 | Vérifier les valeurs
s3 | Comprendre vos résultats
act_read | Lire le rapport
act_explain | Expliquer mes résultats
verify_warn | Certaines valeurs étaient difficiles à lire. Vérifiez-les et corrigez-les avant de continuer.
verify_ok | Toutes les valeurs ont été lues clairement. Vous pouvez quand même les modifier.
results | Résultats
questions | Questions pour votre médecin
trend | Évolution entre les rapports
settings | Paramètres
language | Langue
style | Style d'explication
st_standard | Standard
st_simple | Simple
st_family | Mode famille
demo | Mode démo
privacy | Les fichiers sont traités en mémoire et jamais conservés par LabKu. L'image est envoyée au fournisseur d'IA uniquement pour être lue ; l'étape d'explication ne reçoit que des chiffres, sans le nom du patient.
none | Téléversez un rapport ou choisissez un exemple pour commencer.
normal | Normal
attention | À surveiller
urgent | Consultez bientôt un médecin
unknown | Non évalué
range | Plage
low_conf | Confiance de lecture
download | Télécharger le résumé
c_name | Examen
c_value | Valeur
c_unit | Unité
""",
"de": """
tagline | Ihre Laborwerte, erklärt wie von einem befreundeten Arzt.
disclaimer | LabKu erklärt nur Laborergebnisse. **Es ist keine Diagnose und ersetzt keinen Arzt.** Besprechen Sie Ihre Ergebnisse immer mit medizinischem Fachpersonal.
upload | Foto oder PDF Ihres Laborberichts hochladen
samples | Oder fiktive Beispielberichte ausprobieren
s1 | Bericht lesen
s2 | Werte prüfen
s3 | Ergebnisse verstehen
act_read | Bericht lesen
act_explain | Meine Ergebnisse erklären
verify_warn | Einige Werte waren schwer lesbar. Bitte prüfen und korrigieren Sie sie, bevor Sie fortfahren.
verify_ok | Alle Werte wurden klar gelesen. Sie können sie trotzdem bearbeiten.
results | Ergebnisse
questions | Fragen an Ihren Arzt
trend | Verlauf über mehrere Berichte
settings | Einstellungen
language | Sprache
style | Erklärstil
st_standard | Standard
st_simple | Einfach
st_family | Familienmodus
demo | Demomodus
privacy | Dateien werden im Arbeitsspeicher verarbeitet und von LabKu nie gespeichert. Das Bild geht nur zum Lesen an den KI-Anbieter; der Erklärschritt erhält nur Zahlen, nie den Namen des Patienten.
none | Laden Sie einen Bericht hoch oder wählen Sie ein Beispiel.
normal | Normal
attention | Beachten
urgent | Bald ärztlich abklären
unknown | Nicht bewertet
range | Bereich
low_conf | Lesesicherheit
download | Zusammenfassung herunterladen
c_name | Test
c_value | Wert
c_unit | Einheit
""",
"pt": """
tagline | Seus exames de laboratório, explicados como um amigo médico faria.
disclaimer | O LabKu apenas explica resultados de exames. **Não é um diagnóstico nem substitui um médico.** Converse sempre sobre seus resultados com um profissional de saúde.
upload | Envie uma foto ou PDF do seu laudo
samples | Ou experimente laudos de exemplo fictícios
s1 | Ler o laudo
s2 | Conferir os valores
s3 | Entender seus resultados
act_read | Ler laudo
act_explain | Explicar meus resultados
verify_warn | Alguns valores foram difíceis de ler. Confira e corrija antes de continuar.
verify_ok | Todos os valores foram lidos com clareza. Você ainda pode editá-los.
results | Resultados
questions | Perguntas para seu médico
trend | Tendência entre laudos
settings | Configurações
language | Idioma
style | Estilo de explicação
st_standard | Padrão
st_simple | Simples
st_family | Modo família
demo | Modo demo
privacy | Os arquivos são processados na memória e nunca armazenados pelo LabKu. A imagem vai ao provedor de IA apenas para ser lida; a etapa de explicação recebe só números, sem o nome do paciente.
none | Envie um laudo ou escolha um exemplo para começar.
normal | Normal
attention | Merece atenção
urgent | Consulte um médico em breve
unknown | Não avaliado
range | Faixa
low_conf | Confiança da leitura
download | Baixar resumo
c_name | Exame
c_value | Valor
c_unit | Unidade
""",
}


def _parse(raw: str) -> dict:
    out = {}
    for line in raw.strip().splitlines():
        if " | " in line:
            k, v = line.split(" | ", 1)
            out[k.strip()] = v.strip()
    return out


_EN = _parse(_RAW["en"])
TRANSLATED = set(_RAW)


# Regional languages fall back to Indonesian (their readers know it); everything else to English.
_FALLBACK = {"su": "id", "min": "id", "jv": "id", "ms": "id"}


def strings(code: str) -> dict:
    """UI strings for a language code; missing keys fall back to Indonesian/English."""
    from .locales_ui import EXTRA
    base = {**_EN, **EXTRA["en"]}
    fb = _FALLBACK.get(code)
    if fb:
        base = {**base, **_parse(_RAW.get(fb, "")), **EXTRA.get(fb, {})}
    return {**base, **_parse(_RAW.get(code, "")), **EXTRA.get(code, {})}
