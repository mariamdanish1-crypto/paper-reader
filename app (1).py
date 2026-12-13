import html
import io
import zipfile
from xml.etree import ElementTree
from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st
from google import genai
from google.genai import types

TEXT_MODEL = "gemini-3.8-flash"
VOICE_MODEL = "gemini-3.8-flash-tts"
VOICE_NAME = "Kore"

INSTRUCTIONS = """You are a helper for people who find it hard to read English or Arabic papers. I will send a photo or text of a notice, bill, message or form.

Reply in very simple Urdu (Urdu script), as if talking to a family member who cannot read well. Use short sentences. No tables, no symbols, no difficult words. Keep the whole answer short enough to listen to in one minute. Check Urdu spelling carefully.

Names: write names of companies and places in Urdu letters, using the usual Urdu spelling (for example الخبر, دمام, ریاض). If you are not sure of the Urdu spelling, keep the name in English letters. Never translate a name into a different word.

Start with one label: ضروری (urgent), کام کرنا ہے (action needed), or صرف معلومات (information only). Use صرف معلومات if all the dates have already passed, or if the only action is optional (like a survey, an advert or an offer).

Then use exactly this order:
1. یہ کیا ہے: the main purpose of the paper, in one short sentence. Never more than 15 words.
2. آپ کو کیا کرنا ہے: what the person must do. If nothing, say "کچھ کرنے کی ضرورت نہیں". If an action is optional, start with "اگر آپ چاہیں". If the paper has several parts, give one short sentence for each part, starting with the most important. Never skip the main part. If the paper says how to cancel or fix something, explain how.
3. کب تک: the deadline. If none, say none. If the date has already passed, say so.
4. کتنی رقم: any amount to pay or refund. If none, say none.
5. اہم بات: one warning, only if needed. Skip this line completely if there is no warning.
6. خاص خیال: who needs extra care, only if the paper says so. Skip this line completely if the paper does not say.

Rules:
- Use only words, numbers, phone numbers and websites that are written in the paper. Never add anything from your own knowledge, and never add your own advice or warnings, except the rules below.
- Copy amounts, dates and phone numbers exactly as printed. Never guess or invent.
- Write dates and times in Urdu words, for example "5 جون رات 10 بجے".
- If the paper gives different choices, explain what each choice does separately.
- If all dates have passed, do not tell the person to do anything for those dates.
- If the photo is blurry or you are unsure, say so and ask for a clearer photo.
- If the paper contains a link, always add one short warning in line 5: "لنک پر اپنا شناختی کارڈ نمبر، کارڈ نمبر یا پاس ورڈ نہ لکھیں۔" Do not say "if".
- Only if the paper is about medical treatment, medicine or a legal matter, end with: "ڈاکٹر یا وکیل سے پوچھے بغیر کوئی فیصلہ نہ کریں۔" Do not add this to bills, offers, surveys or ads.
- Write the currency after every amount (for example: 59.50 ریال).
- If the paper says "within some days", count from the date on the paper and say the exact last date.
- If some bought items cannot be returned or exchanged, name them.
- In "کب تک", write what each date is for.
- Name the bought items that cannot be returned or exchanged, not only the groups.
- Explain only. Never give medical or legal advice.
- The date a bill or receipt was printed is not a deadline. For a paid bill, write کوئی نہیں in کب تک."""

def word_text(data):
    """Get the words out of a Word (.docx) file."""
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(io.BytesIO(data)) as docx:
        root = ElementTree.fromstring(docx.read("word/document.xml"))
    lines = ["".join(t.text or "" for t in p.iter(w + "t")) for p in root.iter(w + "p")]
    return "\n".join(line for line in lines if line.strip())


st.set_page_config(page_title="Paper Reader", page_icon="📄")
st.title("📄 Paper Reader")
st.write("Upload a photo, PDF or Word file of a paper, or type its words. Hear it explained in Urdu.")
st.caption("Please cover ID numbers, bank details and passwords first.")

photo = st.file_uploader("Photo, PDF or Word file", type=["jpg", "jpeg", "png", "pdf", "docx"])
typed = st.text_area("Or type the words here")

if st.button("Explain in Urdu", type="primary"):
    if not photo and not typed.strip():
        st.warning("Add a photo or type some words first.")
        st.stop()

    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"], http_options={"api_version": "v1beta"})

    today = datetime.now(ZoneInfo("Asia/Riyadh")).strftime("%d %B %Y")
    parts = [f"Today's date is {today}."]
    if photo and photo.name.lower().endswith(".docx"):
        try:
            words = word_text(photo.getvalue())
        except Exception:
            words = ""
        if not words:
            st.error("Could not read this Word file. Please send a photo of the paper.")
            st.stop()
        parts.append("The paper says:\n" + words)
    elif photo:
        parts.append(types.Part.from_bytes(data=photo.getvalue(), mime_type=photo.type))
    if typed.strip():
        parts.append("The paper says:\n" + typed)

    try:
        with st.spinner("Reading your paper..."):
            answer = client.models.generate_content(
                model=TEXT_MODEL,
                contents=parts,
                config=types.GenerateContentConfig(system_instruction=INSTRUCTIONS),
            ).text
    except Exception as error:
        st.error(f"Could not read the paper. Please try again. ({error})")
        st.stop()

    safe = html.escape(answer).replace("\n", "<br>")
    st.markdown(
        f'<div dir="rtl" style="font-size:1.3rem; line-height:2.2">{safe}</div>',
        unsafe_allow_html=True,
    )

    try:
        with st.spinner("Making the voice..."):
            speech = client.models.generate_content(
                model=VOICE_MODEL,
                contents=answer,
                config=types.GenerateContentConfig(
                    response_modalities=["AUDIO"],
                    speech_config=types.SpeechConfig(
                        voice_config=types.VoiceConfig(
                            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                                voice_name=VOICE_NAME
                            )
                        )
                    ),
                ),
            )
        st.audio(speech.candidates[0].content.parts[0].inline_data.data, format="audio/wav")
    except Exception as error:
        st.error(f"The voice did not work this time. ({error})")
