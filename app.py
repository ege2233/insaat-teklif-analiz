import streamlit as st
from google import genai
import time

st.set_page_config(page_title="İnşaat Teklif & Maliyet Analizörü AI", page_icon="🏗️", layout="wide")

st.title("🏗️ Yapay Zeka Destekli İnşaat Teklif & Satın Alma Analizörü")
st.markdown("Farklı tedarikçilerden gelen karmaşık teklifleri; **KDV, nakliye, vade farkı ve gizli maliyetlere** göre saniyeler içinde standart hale getirip kıyaslar.")

with st.sidebar:
    st.header("⚙️ Sistem Ayarları")
    api_key = st.text_input("Google Gemini API Anahtarınız:", type="password", help="Google AI Studio'dan aldığınız ücretsiz anahtarı girin.")
    faiz_orani = st.number_input("Aylık Finansman / Vade Maliyeti (%)", min_value=0.0, max_value=20.0, value=4.0, step=0.5)
    st.info("💡 Vadeli tekliflerin bugünkü net nakit değerini (NPV) hesaplamak için aylık finansman oranı kullanılır.")

col1, col2 = st.columns(2)

with col1:
    teklif_1 = st.text_area("📄 1. Tedarikçi / Taşeron Teklifi", height=200, placeholder="Örn: A Yapı Malzemeleri - 100 ton nervürlü demir, tonu 24.500 TL + KDV. Nakliye şantiye teslim dahil. Ödeme %50 peşin, kalanı 60 gün çek.")
with col2:
    teklif_2 = st.text_area("📄 2. Tedarikçi / Taşeron Teklifi", height=200, placeholder="Örn: B Demir Çelik - 100 ton demir, tonu 23.800 TL + KDV. Nakliye alıcıya ait (tahmini 45.000 TL). Ödeme tamamı peşin.")

teklif_3 = st.text_area("📄 3. Tedarikçi / Taşeron Teklifi (İsteğe Bağlı)", height=130, placeholder="Varsa 3. firmanın teklif metnini veya WhatsApp mesajını buraya yapıştırın...")

if st.button("🚀 Teklifleri Analiz Et ve Karşılaştır", type="primary", use_container_width=True):
    if not api_key:
        st.error("Lütfen sol menüden Google Gemini API Anahtarınızı girin.")
    elif not teklif_1 or not teklif_2:
        st.warning("Lütfen karşılaştırma yapmak için en az 2 teklif metni girin.")
    else:
        with st.spinner("Yapay zeka gizli maliyetleri, KDV ve vade farklarını hesaplıyor..."):
            client = genai.Client(api_key=api_key)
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
            modeller = ["gemini-3.8-flash", "gemini-2.5-flash-lite", "gemini-3.8-pro"]
            basarili = False
            son_hata = ""
            
            for model_adi in modeller:
                try:
                    response = client.models.generate_content(
                        model=model_adi,
                        contents=prompt
                    )
                    st.success("✅ Analiz Tamamlandı!")
                    st.markdown(response.text)
                    basarili = True
                    break
                except Exception as e:
                    son_hata = str(e)
                    time.sleep(1)
                    continue
            
            if not basarili:
                st.warning("Sunucularda anlık yoğunluk var, lütfen 5 saniye sonra tekrar butona basın.")
