import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="İnşaat Teklif & Maliyet Analizörü AI", page_icon="🏗️", layout="wide")

st.title("🏗️ Yapay Zeka Destekli İnşaat Teklif & Satın Alma Analizörü")
st.markdown("Farklı tedarikçilerden gelen karmaşık teklifleri; **KDV, nakliye, vade farkı ve gizli maliyetlere** göre saniyeler içinde standart hale getirip kıyaslar.")

with st.sidebar:
    st.header("⚙️ Sistem Ayarları")
    api_key = st.text_input("Google Gemini API Anahtarınız:", type="password", help="Google AI Studio'dan aldığınız ücretsiz anahtarı girin.")
    faiz_orani = st.number_input("Aylık Finansman / Vade Maliyeti (%)", min_value=0.0, max_value=20.0, value=4.0, step=0.5)
    secilen_model = st.selectbox("Yapay Zeka Motoru", ["gemini-2.5-flash-lite", "gemini-3.8-flash", "gemini-2.5-pro"])
    st.info("💡 Eğer bir motorda yoğunluk olursa buradan diğer motoru seçebilirsiniz.")

col1, col2 = st.columns(2)

with col1:
    teklif_1 = st.text_area("📄 1. Tedarikçi / Taşeron Teklifi", height=200, placeholder="Örn: A Yapı Malzemeleri - 120 ton nervürlü inşaat demiri, tonu 24.800 TL + KDV. Şantiye teslim nakliye dahil. Ödeme %30 peşin, kalanı 90 gün vadeli çek.")
with col2:
    teklif_2 = st.text_area("📄 2. Tedarikçi / Taşeron Teklifi", height=200, placeholder="Örn: B Metal Tedarik - 120 ton demir, tonu 23.900 TL + KDV. Fabrika teslim, nakliye alıcıya ait (65.000 TL + KDV). Tamamı peşin.")

teklif_3 = st.text_area("📄 3. Tedarikçi / Taşeron Teklifi (İsteğe Bağlı)", height=130, placeholder="Varsa 3. firmanın teklif metnini buraya yapıştırın...")

if st.button("🚀 Teklifleri Analiz Et ve Karşılaştır", type="primary", use_container_width=True):
    if not api_key:
        st.error("Lütfen sol menüden Google Gemini API Anahtarınızı girin.")
    elif not teklif_1 or not teklif_2:
        st.warning("Lütfen karşılaştırma yapmak için en az 2 teklif metni girin.")
    else:
        with st.spinner(f"{secilen_model} motoru ile analiz yapılıyor..."):
            try:
                client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=25000))
                prompt = f"""
                Sen uzman bir inşaat satın alma müdürü ve finansal analistsin. Aşağıdaki tedarikçi tekliflerini analiz et.
                Aylık finansman/vade maliyeti oranı: %{faiz_orani}.
                
                Görevlerin:
                1. Her teklifin KDV dahil toplam tutarını, varsa eksik nakliye/montaj maliyetlerini ve ödeme vadesine göre 'Bugünkü Net Nakit Maliyetini (NPV)' hesapla.
                2. Tüm teklifleri yan yana kıyaslayan net bir Markdown tablosu oluştur.
                3. Tekliflerdeki gizli riskleri veya eksik şartları (örneğin 'nakliye hariç', 'indirme işçiliği hariç', 'kur farkı yansıtılır' gibi tuzakları) tek tek uyar.
                4. Yönetici Özeti olarak hangi firmanın neden seçilmesi gerektiğini ve seçilen teklifin şirkete kaç TL net tasarruf sağlayacağını rakamlarla açıkla.

                Teklif 1: {teklif_1}
                Teklif 2: {teklif_2}
                Teklif 3: {teklif_3}
                """
                response = client.models.generate_content(
                    model=secilen_model,
                    contents=prompt
                )
                st.success("✅ Analiz Tamamlandı!")
                st.markdown(response.text)
            except Exception as e:
                st.error(f"Bağlantı veya yoğunluk hatası: {e}. Lütfen sol menüden farklı bir 'Yapay Zeka Motoru' seçip tekrar deneyin.")
