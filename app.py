import streamlit as st
from google import genai
from openai import OpenAI

st.set_page_config(page_title="İnşaat Teklif & Maliyet Analizörü AI", page_icon="🏗️", layout="wide")

st.title("🏗️ Yapay Zeka Destekli İnşaat Teklif & Satın Alma Analizörü")
st.markdown("Farklı tedarikçilerden gelen karmaşık teklifleri; **KDV, nakliye, vade farkı ve gizli maliyetlere** göre saniyeler içinde standart hale getirip kıyaslar.")

with st.sidebar:
    st.header("⚙️ Sistem Ayarları")
    saglayici = st.radio("Yapay Zeka Sağlayıcısı:", ["OpenRouter (Ücretsiz Modeller)", "Google Gemini"])
    api_key = st.text_input("API Anahtarınız:", type="password", help="Seçtiğiniz sağlayıcının ücretsiz API anahtarını girin.")
    faiz_orani = st.number_input("Aylık Finansman / Vade Maliyeti (%)", min_value=0.0, max_value=20.0, value=4.0, step=0.5)
    st.info("💡 Vadeli tekliflerin bugünkü net nakit değerini (NPV) hesaplamak için aylık finansman oranı kullanılır.")

col1, col2 = st.columns(2)

with col1:
    teklif_1 = st.text_area("📄 1. Tedarikçi / Taşeron Teklifi", height=200, placeholder="Örn: A Yapı Malzemeleri - 120 ton nervürlü inşaat demiri, tonu 24.800 TL + KDV. Şantiye teslim nakliye dahil. Ödeme %30 peşin, kalanı 90 gün vadeli çek.")
with col2:
    teklif_2 = st.text_area("📄 2. Tedarikçi / Taşeron Teklifi", height=200, placeholder="Örn: B Metal Tedarik - 120 ton demir, tonu 23.900 TL + KDV. Fabrika teslim, nakliye alıcıya ait (65.000 TL + KDV). Tamamı peşin.")

teklif_3 = st.text_area("📄 3. Tedarikçi / Taşeron Teklifi (İsteğe Bağlı)", height=130, placeholder="Varsa 3. firmanın teklif metnini buraya yapıştırın...")

if st.button("🚀 Teklifleri Analiz Et ve Karşılaştır", type="primary", use_container_width=True):
    if not api_key:
        st.error("Lütfen sol menüden API Anahtarınızı girin.")
    elif not teklif_1 or not teklif_2:
        st.warning("Lütfen karşılaştırma yapmak için en az 2 teklif metni girin.")
    else:
        with st.spinner("Yapay zeka gizli maliyetleri, KDV ve vade farklarını hesaplıyor..."):
            try:
                prompt = f"""
                Sen uzman bir inşaat satın alma müdürü ve finansal analistsin. Aşağıdaki tedarikçi tekliflerini Türkçe olarak analiz et.
                Aylık finansman/vade maliyeti oranı: %{faiz_orani}.
                
                Görevlerin:
                1. Her teklifin KDV dahil toplam tutarını, varsa eksik nakliye/montaj maliyetlerini ve ödeme vadesine göre 'Bugünkü Net Nakit Maliyetini (NPV)' adım adım hesapla.
                2. Tüm teklifleri yan yana kıyaslayan net bir Markdown tablosu oluştur.
                3. Tekliflerdeki gizli riskleri veya eksik şartları (örneğin 'nakliye hariç', 'indirme işçiliği hariç', 'kur farkı yansıtılır' gibi tuzakları) tek tek uyar.
                4. Yönetici Özeti olarak hangi firmanın neden seçilmesi gerektiğini ve seçilen teklifin şirkete kaç TL net tasarruf sağlayacağını rakamlarla açıkla.

                Teklif 1: {teklif_1}
                Teklif 2: {teklif_2}
                Teklif 3: {teklif_3}
                """
                if "OpenRouter" in saglayici:
                    client = OpenAI(
                        base_url="https://openrouter.ai/api/v1",
                        api_key=api_key,
                        default_headers={"HTTP-Referer": "https://streamlit.app", "X-Title": "Insaat Teklif AI"}
                    )
                    aktif_modeller = [
                        "nvidia/nemotron-3-ultra-550b-a55b:free",
                        "google/gemma-4-31b-it:free",
                        "nvidia/nemotron-3.5-lightning:free",
                        "google/gemma-4-26b-a4b-it:free",
                        "openrouter/free"
                    ]
                    sonuc = None
                    son_hata = ""
                    for m_id in aktif_modeller:
                        try:
                            completion = client.chat.completions.create(
                                model=m_id,
                                messages=[{"role": "user", "content": prompt}],
                            )
                            sonuc = completion.choices[0].message.content
                            if sonuc:
                                break
                        except Exception as err:
                            son_hata = str(err)
                            continue
                    if not sonuc:
                        raise Exception(f"Hata detayı: {son_hata}")
                else:
                    client = genai.Client(api_key=api_key)
                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=prompt
                    )
                    sonuc = response.text

                st.success("✅ Analiz Tamamlandı!")
                st.markdown(sonuc)
            except Exception as e:
                st.error(f"Bir hata oluştu: {e}")
