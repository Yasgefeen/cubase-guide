import streamlit as st
import google.generativeai as genai

# --- הגדרות תצוגה (רספונסיביות) ---
# הפקודה הזו דואגת שהאתר יתפרס לרוחב במחשב ויתכווץ בנייד
st.set_page_config(
    page_title="Cubase Guide",
    layout="wide",
    page_icon="🎹",
    initial_sidebar_state="expanded"
)

# --- פונקציה לטעינת קובץ המידע ---
def load_data():
    try:
        with open('cubase_data.txt', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "⚠️ שגיאה: קובץ המידע (cubase_data.txt) חסר."

guide_content = load_data()

# --- חיבור למוח של ג'מיני ---
if "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=api_key)
    
    # הגדרת המודל עם יכולת חיפוש בגוגל
    model = genai.GenerativeModel(
        'gemini-1.5-flash',
        tools='google_search_retrieval'
    )
else:
    st.error("חסר מפתח API. נא להגדיר אותו בהגדרות האתר (Secrets).")
    st.stop()

# --- בניית סרגל הצד (הצ'אטבוט) ---
with st.sidebar:
    st.title("💬 העוזר לקיובייס")
    st.info("שאל אותי כל שאלה! אני אענה לפי המדריך, ואם צריך אחפש בגוגל.")
    
    # היסטוריית צ'אט
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # מיכל הודעות עם גלילה
    chat_container = st.container(height=400)
    
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])

    # תיבת קלט
    prompt = st.chat_input("הקלד שאלה כאן...")

    if prompt:
        # שמירת שאלת המשתמש
        st.session_state.messages.append({"role": "user", "content": prompt})
        with chat_container:
            with st.chat_message("user"):
                st.write(prompt)

        # --- המוח ההיברידי ---
        full_prompt = f"""
        אתה מומחה לקיובייס ומדריך סבלני.
        המשתמש קורא כרגע מדריך שמוצג לו על המסך.
        
        התוכן של המדריך הוא:
        {guide_content}
        
        הוראות עבורך:
        1. קודם כל, בדוק אם התשובה נמצאת בטקסט המדריך למעלה.
        2. אם התשובה במדריך: ענה לפיו וציין זאת.
        3. אם התשובה *לא* במדריך: השתמש בכלי החיפוש שלך בגוגל כדי למצוא תשובה מדויקת.
        4. ענה תמיד בעברית ברורה.

        השאלה של המשתמש: {prompt}
        """

        # קבלת תשובה
        with chat_container:
            with st.chat_message("assistant"):
                with st.spinner('חושב...'):
                    try:
                        response = model.generate_content(full_prompt)
                        st.write(response.text)
                        
                        # בדיקה אם בוצע חיפוש חיצוני
                        if response.candidates[0].grounding_metadata.search_entry_point:
                            st.caption("🌐 תשובה זו הושלמה באמצעות חיפוש ברשת")
                            
                        st.session_state.messages.append({"role": "assistant", "content": response.text})
                    except Exception as e:
                        st.error("אירעה שגיאה זמנית. נסה שוב.")

# --- בניית החלק המרכזי (המדריך) ---
st.title("🎹 המדריך המלא ל-Cubase")
st.markdown("---")
st.markdown(guide_content) # כאן מוצג המדריך המעוצב
st.markdown("---")
st.caption("נבנה באמצעות Gemini AI")