import io
import base64
import streamlit.components.v1 as components
from pathlib import Path
import hashlib
from html import escape
from datetime import datetime
import streamlit as st
from PIL import Image, ImageOps

st.set_page_config(page_title="DermaFark AI", page_icon="🔬", layout="centered", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');
html,body,[data-testid="stApp"]{font-family:'Nunito',sans-serif}
[data-testid="stAppViewContainer"]{background:linear-gradient(180deg,#f9f6ff 0%,#ffffff 65%)}
.block-container{max-width:490px;padding:0.7rem 1rem 5rem}
#MainMenu,footer,[data-testid="stDecoration"]{display:none}
h1,h2,h3{color:#351276;letter-spacing:-.035em}
h2{font-size:1.65rem;text-align:center;margin:0.6rem 0 0.2rem}
p{line-height:1.5}
.brand{display:flex;align-items:center;gap:10px;padding:10px 2px 13px;
border-bottom:1px solid #eee7fa;font-weight:900;color:#351276;font-size:19px}
.logo{width:42px;height:42px;display:grid;place-items:center;border-radius:50%;
background:#e9d8ff;color:#661dc5;font-size:25px}
.hero{background:radial-gradient(circle at 70% 20%,#e4d2ff 0%,transparent 42%),linear-gradient(145deg,#f5ecff,#fff);
border-radius:22px;text-align:center;padding:22px 14px 20px;margin:12px 0 15px}
.illustration{font-size:70px;line-height:1.25;margin:8px auto 15px}
.hero h1{font-size:35px;margin:0 0 10px;color:#351276;font-weight:900}
.hero p{color:#342a54;font-size:16px;margin:0 auto 12px;max-width:300px}
.card{border:1px solid #e8dff5;background:white;border-radius:17px;padding:15px;
box-shadow:0 5px 14px #4b277410;margin:8px 0}
.card-title{font-size:17px;font-weight:900;color:#351276}
.card-desc{font-size:13px;color:#4e4c62;margin-top:5px}
.step{display:flex;justify-content:center;align-items:center;gap:11px;margin:20px auto}
.dot{width:31px;height:31px;border:1px solid #bcb1d2;border-radius:50%;display:grid;
place-items:center;color:#706382;font-weight:900}
.dot.active{background:#6b24c7;color:white;border-color:#6b24c7}
.divider{height:2px;background:#ddd2eb;width:24px}
.notice{background:#f1edff;border-radius:14px;padding:13px;color:#493279;font-size:13px;margin:12px 0}
.alert{background:#fff5e8;border:1px solid #ffdfb7;border-radius:14px;padding:12px;color:#7b532b;font-size:13px;margin:10px 0}
.stButton>button[kind="primary"],.stDownloadButton>button[kind="primary"]{
background:linear-gradient(100deg,#5c16b5,#7824d2);color:white;border:0;
border-radius:11px;font-weight:900;min-height:46px;box-shadow:0 4px 9px #651cb526}
.stButton>button{border-radius:11px;font-weight:800;min-height:44px}
[data-testid="stFileUploader"]{background:#fff;border:2px dashed #c7a4f1;border-radius:16px;padding:9px}
[data-testid="stRadio"] label,[data-testid="stCheckbox"] label{font-size:14px}
.caption{color:#81768f;font-size:12px;text-align:center}
@media(max-width:500px){.block-container{padding:0.5rem .8rem 4rem}.hero h1{font-size:32px}}

[data-testid="stAppViewContainer"] {color:#30134d; color-scheme:light;}
[data-testid="stRadio"] label, [data-testid="stRadio"] label p, [data-testid="stCheckbox"] label, [data-testid="stCheckbox"] label p {color:#30134d !important;font-size:18px !important;line-height:1.5 !important;opacity:1 !important;}
[data-testid="stRadio"] [role="radiogroup"] {gap:10px;}
[data-testid="stRadio"] [role="radiogroup"] label {background:#fff !important;border:1px solid #d7c7eb;border-radius:12px;padding:12px;min-height:48px;width:100%;box-sizing:border-box;}
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {background:#f0e5ff !important;border-color:#7025bc;}
[data-testid="stRadio"] [data-testid="stWidgetLabel"] {display:none;}
.stButton>button[kind="secondary"] {background:#fff;color:#482080;border:1px solid #bda7d8;}
.survey-question {font-size:23px;font-weight:800;line-height:1.4;color:#30134d;margin:16px 0;overflow-wrap:anywhere;}
.survey-section {font-size:16px;font-weight:800;color:#6423ad;}
[data-testid="stHeader"]{background:transparent!important;}
[data-testid="stToolbar"], [data-testid="stStatusWidget"]{visibility:hidden!important;}
.block-container{padding-top:4.5rem!important;}
.brand{min-height:64px;}
.stButton>button[kind="primary"]{min-height:58px;font-size:18px;border-radius:16px;}
.stButton>button[kind="primary"] p{font-size:18px;color:white;}
[data-testid="stFileUploaderDropzone"]{background:#f3eaff!important;color:#30134d!important;}
</style>
""",unsafe_allow_html=True)

camera_path = Path(__file__).parent / "camera_ui"
camera_component = components.declare_component("derma_camera", path=str(camera_path)) if (camera_path / "index.html").is_file() else None

PAGES=["Ana Sayfa","Fotoğraf Yükleme / Çekme","Belirti ve Psikososyal Etki","Analiz Ekranı",
       "Analiz ve Sonuç","Cilt Sağlığı ve Farkındalık","Randevu ve Destek","Proje Hakkında"]
if "page" not in st.session_state: st.session_state.page=PAGES[0]
if "photo" not in st.session_state: st.session_state.photo=None
if "answers" not in st.session_state: st.session_state.answers={}


QUESTIONS = [('Kaşıntı şiddeti nedir?', ['Yok', 'Hafif', 'Orta', 'Şiddetli', 'Emin değilim']), ('Kızarıklık var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Pullanma veya deri dökülmesi var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Kuruluk veya çatlak var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Yanma veya batma var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Ağrı veya hassasiyet var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Halka biçimli lekeler var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Gümüş renkli veya beyaz pullar var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Küçük kırmızı kabarcıklar var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Sarımsı veya yağlı pullanma var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Açık veya koyu renkli lekeler var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Kalınlaşmış veya kabarık alanlar var mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Değişim hangi bölgede?', ['Yüz', 'Saçlı deri', 'Gövde', 'Kol', 'Bacak', 'Deri kıvrımları', 'Birden fazla bölge', 'Diğer', 'Belirti yok', 'Emin değilim']), ('Değişimin şekli nasıl?', ['Yuvarlak', 'Oval', 'Halka biçimli', 'Düzensiz', 'Belirti yok', 'Emin değilim']), ('Belirtiler ne kadar süredir var?', ['Belirti yok', '1 haftadan kısa', '1–4 hafta', '1–3 ay', '3–6 ay', '6 aydan uzun', 'Emin değilim']), ('Belirtiler zamanla arttı mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Başka bölgelere yayıldı mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Belirtiler tekrarlıyor mu?', ['Evet', 'Hayır', 'Emin değilim']), ('Sıcaklık veya terleme ile artıyor mu?', ['Evet', 'Hayır', 'Emin değilim']), ('Yeni ürün, deterjan veya temas sonrası başladı mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Önce büyük bir leke ardından küçük lekeler oluştu mu?', ['Evet', 'Hayır', 'Emin değilim']), ('Boyut, renk veya şekil değişti mi?', ['Evet', 'Hayır', 'Emin değilim']), ('Hekimin önerdiği tedaviye rağmen devam ediyor mu?', ['Evet', 'Hayır', 'Tedavi uygulanmadı', 'Emin değilim']), ('Daha önce benzer belirtiler yaşadınız mı?', ['Evet', 'Hayır', 'Emin değilim']), ('Cilt değişimleri sizi endişelendiriyor mu?', ['Hiçbir zaman', 'Nadiren', 'Bazen', 'Sık sık', 'Her zaman', 'Yanıtlamak istemiyorum']), ('Stres yaşamanıza neden oluyor mu?', ['Hiçbir zaman', 'Nadiren', 'Bazen', 'Sık sık', 'Her zaman', 'Yanıtlamak istemiyorum']), ('Özgüveniniz olumsuz etkileniyor mu?', ['Hiçbir zaman', 'Nadiren', 'Bazen', 'Sık sık', 'Her zaman', 'Yanıtlamak istemiyorum']), ('Sosyal ortamlardan kaçınmanıza neden oluyor mu?', ['Hiçbir zaman', 'Nadiren', 'Bazen', 'Sık sık', 'Her zaman', 'Yanıtlamak istemiyorum']), ('Uykunuz olumsuz etkileniyor mu?', ['Hiçbir zaman', 'Nadiren', 'Bazen', 'Sık sık', 'Her zaman', 'Yanıtlamak istemiyorum']), ('Günlük yaşamınız olumsuz etkileniyor mu?', ['Hiçbir zaman', 'Nadiren', 'Bazen', 'Sık sık', 'Her zaman', 'Yanıtlamak istemiyorum']), ('Belirtilerin nedenini bilmemeniz kaygı yaratıyor mu?', ['Hiçbir zaman', 'Nadiren', 'Bazen', 'Sık sık', 'Her zaman', 'Yanıtlamak istemiyorum'])]

def feedback(a):
    messages=[]; videos=['cilt_takibi','mikozis_fungoides']
    if any(a.get(i)=='Evet' for i in range(2,13)) or a.get(1) in ['Hafif','Orta','Şiddetli']:
        messages.append('Bildirilen fiziksel belirtiler farklı deri hastalıklarında görülebilir; tek başına hastalık ayrımı sağlamaz.')
        videos.append('benzer_deri_hastaliklari')
    if a.get(15) in ['1–3 ay','3–6 ay','6 aydan uzun'] or any(a.get(i)=='Evet' for i in [16,17,18,22,23]):
        messages.append('Devam eden, tekrarlayan veya değişen belirtiler için dermatoloji uzmanına başvurmanız önerilir.')
    if any(a.get(i) in ['Bazen','Sık sık','Her zaman'] for i in range(25,32)):
        messages.append('Cilt değişimlerinin günlük yaşam ve duygusal iyi oluş üzerindeki etkileri için destek alabilirsiniz.')
        videos.append('psikososyal_etkiler')
    return messages or ['Yanıtlarınız herhangi bir hastalığı doğrulamaz veya dışlamaz.'], videos

def go(name):
    st.session_state.page=name
    st.rerun()

def button(label,destination,primary=False,key=None):
    if st.button(label,type="primary" if primary else "secondary",use_container_width=True,key=key):
        go(destination)

def steps(current):
    parts=[]
    for i in range(1,6):
        parts.append(f'<span class="dot {"active" if i==current else ""}">{i}</span>')
        if i<5: parts.append('<span class="divider"></span>')
    st.markdown('<div class="step">{"".join(parts)}</div>'.replace('{"".join(parts)}',''.join(parts)),unsafe_allow_html=True)

def card(icon,title,desc):
    st.markdown(f'<div class="card"><div class="card-title">{icon} {escape(title)}</div>'
                f'<div class="card-desc">{escape(desc)}</div></div>',unsafe_allow_html=True)

def title(text,subtitle=""):
    st.markdown(f"<h2>{escape(text)}</h2>",unsafe_allow_html=True)
    if subtitle: st.markdown(f'<p style="text-align:center;color:#574e67;font-size:14px">{escape(subtitle)}</p>',unsafe_allow_html=True)

def show_photo():
    if st.session_state.photo:
        st.image(st.session_state.photo,caption="Yüklenen örnek fotoğraf",use_container_width=True)
        return True
    return False

st.markdown('<div class="brand"><span class="logo">⚕</span> DermaFark AI</div>',unsafe_allow_html=True)
components.html("""<script>try{const w=parent;if(!w.__dermaClickSound){w.__dermaClickSound=true;let ctx;w.document.addEventListener('click',e=>{if(!e.target.closest('button,a[role=button]'))return;try{ctx=ctx||new (w.AudioContext||w.webkitAudioContext)();ctx.resume();const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.value=620;g.gain.setValueAtTime(.035,ctx.currentTime);g.gain.exponentialRampToValueAtTime(.001,ctx.currentTime+.075);o.connect(g);g.connect(ctx.destination);o.start();o.stop(ctx.currentTime+.08)}catch(e){}},true)}}catch(e){}</script>""",height=0,width=0)
with st.sidebar:
    st.subheader("☰ Menü")
    for item in [PAGES[i] for i in (0,1,5,6,7)]:
        if st.button(item,key="nav_"+item,use_container_width=True):
            go(item)
    if st.button("Oturum verilerini temizle"):
        st.session_state.clear()
        st.rerun()
    st.caption("TÜBİTAK 2204-B araştırma prototipi")

if st.session_state.page==PAGES[0]:
    st.markdown('<div class="hero"><div class="illustration">🔎🧬</div>'
                '<h1>DermaFark AI</h1><p>Deri Hastalıkları İçin Yapay Zekâ Destekli '
                'Ön Değerlendirme Sistemi</p></div>',unsafe_allow_html=True)
    button("Cilt Değerlendirmesine Başla →",PAGES[1],True)
    a,b=st.columns(2)
    with a:
        card("📷","Görüntü Analizi","Fotoğraf yükleme")
        button("Fotoğraf Ekle",PAGES[1],key="home_photo")
        card("📖","Hastalık Bilgileri","Bilgi kartları")
        button("Bilgileri Aç",PAGES[5],key="home_info")
    with b:
        card("📋","Belirti Anketi","31 soru • 3 bölüm")
        button("Anketi Aç",PAGES[1],key="home_survey")
        card("ⓘ","Proje Hakkında","Araştırma amacı")
        button("Projeyi Gör",PAGES[7],key="home_about")

elif st.session_state.page==PAGES[1]:
    steps(1)
    title("Görüntü Yükle / Çek","Analiz etmek istediğiniz deri bölgesinin net bir fotoğrafını seçin.")
    st.info("Eğitim amaçlı, izinli örnek görseller kullanın. Gerçek hasta fotoğrafı yüklemeyin.")
    consent=st.checkbox("Bilgilendirmeyi okudum ve kabul ediyorum.",key="photo_consent")
    if not consent:
        st.caption("Fotoğraf seçeneklerini etkinleştirmek için kutuyu işaretleyin.")
    mode=st.radio("Fotoğraf kaynağı",["Galeriden yükle","Kamerayla çek"],horizontal=True,disabled=not consent)
    raw=None
    if consent and mode=="Galeriden yükle":
        upload=st.file_uploader("Galeriden fotoğraf seç",type=["jpg","jpeg","png"])
        if upload is not None: raw=upload.getvalue()
    elif consent:
        capture=camera_component(key="camera_capture",default=None) if camera_component is not None else None
        if capture:
            try: raw=base64.b64decode(capture.split(",",1)[1],validate=True)
            except Exception: st.error("Fotoğraf okunamadı.")
        with st.expander("Kamera açılmazsa alternatif", expanded=camera_component is None):
            fallback=st.camera_input("Tarayıcı kamerası")
            if fallback is not None: raw=fallback.getvalue()
    if raw is not None:
        try:
            if len(raw)>8_000_000: raise ValueError()
            im=Image.open(io.BytesIO(raw))
            if im.width*im.height>24_000_000: raise ValueError()
            im=ImageOps.exif_transpose(im).convert("RGB")
            ident=hashlib.sha256(raw).hexdigest()
            if ident!=st.session_state.get("photo_id"):
                st.session_state.answers={}
                st.session_state.survey_index=1
                st.session_state.photo_id=ident
            st.session_state.photo=im
        except Exception: st.error("Görsel okunamadı. Daha küçük JPG/PNG yükleyin.")
    show_photo()
    if "history" not in st.session_state: st.session_state.history=[]
    if st.session_state.photo is not None and st.button("Takip geçmişine ekle"):
        st.session_state.history.append((datetime.now(),st.session_state.photo.copy()))
    with st.expander("Oturum içi takip geçmişi"):
        for date,img in st.session_state.history: st.image(img,caption=date.strftime("%d.%m.%Y %H:%M"),use_container_width=True)
        st.caption("Kalıcı kayıt değildir; oturum kapanınca kaybolabilir.")
    st.markdown('<div class="notice">ℹ️ İyi fotoğraf için: Yeterli ışık kullanın, '
                'görüntüyü net çekin, yalnızca gerekli bölgeyi kadraja alın.</div>',unsafe_allow_html=True)
    if consent and st.session_state.photo:
        button("Devam Et →",PAGES[2],True)
    st.caption("Yalnızca izinli eğitim görselleri yükleyin; gerçek hasta fotoğrafları kullanmayın.")

elif st.session_state.page==PAGES[2]:
    steps(2)
    title("Belirti ve Psikososyal Etki", "31 soru • 3 bölüm")
    if st.session_state.photo is None:
        st.warning("Önce fotoğraf yükleyin.")
        button("Fotoğraf ekranına dön",PAGES[1])
    else:
        i=max(1,min(31,st.session_state.get("survey_index",1)))
        section="Fiziksel belirtiler" if i<=14 else "Belirtilerin seyri" if i<=24 else "Psikososyal etkiler"
        st.markdown(f'<div class="survey-section">{section} · Soru {i} / 31</div>',unsafe_allow_html=True)
        st.progress(len(st.session_state.answers)/31)
        q,options=QUESTIONS[i-1]
        st.markdown(f'<div class="survey-question">{i}. {escape(q)}</div>',unsafe_allow_html=True)
        old=st.session_state.answers.get(i)
        selected=st.radio("Yanıtınız",options,index=options.index(old) if old in options else None,key=f"mobile_{st.session_state.get('photo_id','')}_{i}",label_visibility="collapsed")
        if selected is not None:
            st.session_state.answers[i]=selected
        if st.button("Sonuç Ekranına Geç →" if i==31 else "Sonraki Soru →",type="primary",use_container_width=True,disabled=selected is None):
            if i<31:
                st.session_state.survey_index=i+1
                st.rerun()
            elif len(st.session_state.answers)==31:
                go(PAGES[4])
            else:
                st.session_state.survey_index=next(n for n in range(1,32) if n not in st.session_state.answers)
                st.rerun()
        if st.button("← Önceki Soru" if i>1 else "← Fotoğrafa Dön",use_container_width=True):
            if i>1:
                st.session_state.survey_index=i-1
                st.rerun()
            else:
                go(PAGES[1])
        with st.expander("Sağlık desteği"):
            st.write("Ateş, ciddi ağrı veya hızla kötüleşme varsa formu tamamlamayı beklemeden tıbbi değerlendirme alın.")
            st.markdown("Acil durumlarda **112**.")
            button("Randevu ve destek",PAGES[6],key="survey_support_link")

elif st.session_state.page in (PAGES[3],PAGES[4]):
    steps(3)
    title("Analiz ve Sonuç")
    if len(st.session_state.answers)!=31:
        st.warning("Önce değerlendirme formunu tamamlayın.")
        button("Forma dön",PAGES[2])
    else:
        st.subheader("Görüntü analizi")
        st.info("Eğitilmiş model henüz bağlı değil. Gerçek görüntü analizi yapılmadı.")
        st.subheader("Belirti ve psikososyal değerlendirme")
        messages,_=feedback(st.session_state.answers)
        for m in messages: st.write(m)
        st.caption("Ateş, ciddi ağrı veya hızla kötüleşme varsa gecikmeden tıbbi değerlendirme alın. Acil durumlarda 112.")
        with st.expander("Anket yanıtları"):
            for i,(q,_) in enumerate(QUESTIONS,1): st.write(f"{i}. {q} — {st.session_state.answers[i]}")
        st.caption("Taslak geri bildirimler uzman değerlendirmesi beklemektedir. Anket görüntü sınıflandırmasını değiştirmez. Tıbbi tanı değildir.")
        button("Farkındalık Videolarına Geç →",PAGES[5],True)
        button("Doğrudan Uzman Desteği",PAGES[6])

elif st.session_state.page==PAGES[5]:
    steps(4)
    title("Cilt Sağlığı ve Farkındalık Merkezi", "Deri hastalıklarını tanıyın, cildinizi bilinçli takip edin.")
    _, recommended=feedback(st.session_state.answers)
    st.info("Bu içerikler eğitim amaçlıdır. Benzer belirtiler farklı hastalıklarda görülebilir; kesin tanı için dermatoloji uzmanına danışın.")
    videos={
        "mikozis_fungoides":("Mikozis fungoides nedir?","Erken belirtiler ve diğer deri hastalıklarıyla benzerlikler."),
        "benzer_deri_hastaliklari":("Benzer belirtiler gösteren deri hastalıkları","Deri değişimlerinin neden tek başına tanı koydurmadığı."),
        "cilt_takibi":("Düzenli cilt takibinin önemi","Değişimlerin tarih ve görünüm açısından izlenmesi."),
        "psikososyal_etkiler":("Cilt sağlığı ve psikolojik iyi oluş","Cilt değişimlerinin günlük ve sosyal yaşama etkileri.")
    }
    st.subheader("🎬 Eğitici videolar")
    for key,(name,desc) in videos.items():
        path=Path(__file__).parent/"videos"/(key+".mp4")
        with st.expander(name, expanded=path.is_file() and key=="mikozis_fungoides"):
            st.write(desc)
            if key in recommended and st.session_state.answers: st.caption("Yanıtlarınıza göre önerilen içerik")
            if path.is_file(): st.video(str(path))
            else: st.caption("Proje videosu henüz yüklenmedi.")
    st.divider()
    st.subheader("📚 Deri hastalıkları ve sağlıklı deri")
    diseases=[
        ("Mikozis fungoides (MF)","Deriyi tutan kutanöz T hücreli lenfomanın en sık görülen türüdür.","Kalıcı, kızarık veya pullu lekeler, kaşıntı ve bazen kalınlaşmış plaklar görülebilir. Erken evrede egzama ve sedefle karışabilir.","mycosis-fungoides"),
        ("Mantar enfeksiyonu (Tinea corporis)","Derinin yüzeyini etkileyen dermatofit mantar enfeksiyonudur.","Halka biçimli, pullu ve kaşıntılı lekeler görülebilir.","tinea-corporis"),
        ("Egzama","Deride iltihaplanmayla seyreden bir grup deri hastalığıdır.","Kuruluk, kaşıntı, kızarıklık ve çatlaklar görülebilir.","dermatitis"),
        ("Sedef hastalığı (Psoriasis)","Bağışıklık sistemiyle ilişkili kronik iltihaplı bir deri hastalığıdır.","Belirgin sınırlı, pullu plaklar ve kaşıntı görülebilir.","psoriasis"),
        ("Alerjik kontakt dermatit","Derinin temas ettiği bir maddeye karşı gelişen alerjik iltihaplanmadır.","Temas bölgesinde kaşıntı, kızarıklık ve bazen kabarcıklar görülebilir.","allergic-contact-dermatitis"),
        ("İsilik (Miliaria)","Ter kanallarının tıkanmasıyla oluşabilen deri döküntüsüdür.","Özellikle sıcak ve nemli ortamlarda küçük kabarcıklar, batma veya kaşıntı görülebilir.","miliaria"),
        ("Gül hastalığı (Pityriasis rosea)","Genellikle kendiliğinden düzelen bir deri döküntüsüdür.","Bazen önce büyük bir leke, ardından gövdede daha küçük oval ve pullu lekeler görülür.","pityriasis-rosea"),
        ("Parapsoriasis","Kalıcı, ince pullu lekeler veya plaklarla seyreden bir grup deri durumudur.","Bazı türleri mikozis fungoides ile benzerlik gösterebilir; uzman takibi önemlidir.","chronic-superficial-scaly-dermatitis"),
        ("Seboreik dermatit","Özellikle yağ bezlerinin yoğun olduğu bölgelerde görülen iltihaplı deri durumudur.","Saçlı deri, kaşlar ve burun çevresinde beyaz veya sarımsı pullanma görülebilir.","seborrhoeic-dermatitis"),
        ("Sağlıklı deri","Deri, vücudu dış etkenlerden koruyan doğal bir bariyerdir.","Deri rengi ve dokusu kişiden kişiye değişebilir. Fotoğrafta belirti görülmemesi hastalık olmadığını kanıtlamaz.",None)
    ]
    for name,desc,signs,slug in diseases:
        with st.expander(name):
            st.markdown("**Tanım**")
            st.write(desc)
            st.markdown("**Genel özellikler**")
            st.write(signs)
            if slug: st.markdown(f"[Ayrıntılı bilgi: DermNet (İngilizce)](https://dermnetnz.org/topics/{slug})")
    st.divider()
    st.subheader("Düzenli cilt takibi")
    st.write("Yeni veya değişen deri belirtilerini tarihleriyle not edin. Devam eden, tekrarlayan veya kötüleşen belirtiler için dermatoloji uzmanına danışın.")
    st.caption("Bilgilendirme metinleri uzman incelemesi bekleyen eğitim taslaklarıdır.")
    button("Randevu ve Destek →",PAGES[6],True)

elif st.session_state.page==PAGES[6]:
    steps(5)
    title("Dermatoloji Uzmanına Yönlendirme")
    card("🗓️","MHRS ile Randevu Al","Resmî MHRS sitesinden dermatoloji randevusu araştırabilirsiniz.")
    st.link_button("Randevu Al ↗","https://www.mhrs.gov.tr/",type="primary",use_container_width=True)
    card("☎️","ALO 182","Türkiye'de MHRS çağrı merkezi numarası.")
    st.markdown('<a href="tel:182" style="display:block;text-align:center;background:#eee0ff;'
                'color:#4e159c;padding:13px;border-radius:12px;font-weight:900;text-decoration:none">'
                '📞 182’yi Ara</a>',unsafe_allow_html=True)
    st.warning("Hızla kötüleşme, ciddi ağrı veya ateş gibi belirtilerde gecikmeden tıbbi değerlendirme alın.")
    st.caption("Bu uygulama sizin adınıza randevu oluşturmaz.")

else:
    title("Proje Hakkında")
    st.markdown('<div class="hero"><div class="illustration">⚗️</div>'
                '<h1 style="font-size:27px">DermaFark AI</h1>'
                '<p>TÜBİTAK 2204-B • Ortaokul Öğrencileri Araştırma Projesi</p></div>',
                unsafe_allow_html=True)
    card("🎯","Projenin Amacı","Görsel olarak benzer deri hastalıklarının yapay zekâ ile araştırılmasına yönelik bir prototip geliştirmek.")
    card("⌨️","Kullanılan Teknolojiler","Python, Streamlit, Pillow; ileride eğitilecek görüntü sınıflandırma modeli.")
    card("🔬","Araştırma Aşaması","Şu anda arayüz tamamlandı. Model eğitimi, bilimsel test ve klinik doğrulama yapılmadı.")

st.markdown('<div class="caption" style="margin-top:22px">DermaFark AI • Eğitim ve araştırma prototipi<br>'
            'Tıbbi tanı veya tarama aracı değildir.</div>',unsafe_allow_html=True)
