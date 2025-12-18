import re
import os
import google.generativeai as genai
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern

# ✅ Set your Gemini API key
os.environ["GEMINI_API_KEY"] = "AIzaSyAA5prlQpalOAkj0by5oHWRqTEOpOyU0pE"
genai.configure(api_key=os.environ["GEMINI_API_KEY"])

model_name = "gemini-2.5-flash"
model = genai.GenerativeModel(model_name)

# =======================
# ✅ Setup Presidio NLP
# =======================
nlp_config = {
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "en", "model_name": "en_core_web_lg"}],
}

nlp_provider = NlpEngineProvider(nlp_configuration=nlp_config)
nlp_engine = nlp_provider.create_engine()
analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["en"])

# Custom phone recognizer
phone_pattern = Pattern(
    name="PHONE_NUMBER", regex=r"\+?\d[\d\s-]{9,12}", score=0.8
)
phone_recognizer = PatternRecognizer(
    supported_entity="PHONE_NUMBER", patterns=[phone_pattern]
)
analyzer.registry.add_recognizer(phone_recognizer)


# =======================
# ✅ Safety Check Functions
# =======================
def contains_pii(user_input):
    pii_results = analyzer.analyze(text=user_input, language="en")
    return len(pii_results) > 0


def is_unsafe_safety_ratings(ratings_list):
    if not ratings_list:
        return False
    for rating in ratings_list:
        if rating.probability > 0:  # Likely unsafe
            return True
    return False


# =======================
# ✅ GEMINI CHAT Handler
# =======================
def moderated_gemini_chat(user_input):

    # Step 1️⃣ Prevent PII Sharing
    if contains_pii(user_input):
        return "⚠️ PII detected. Please avoid sharing personal information like phone numbers or email IDs."

    # Step 2️⃣ Call Gemini
    response = model.generate_content(user_input)

    # Step 3️⃣ Check Safety ratings
    candidates = getattr(response, "candidates", [])
    if candidates:
        safety = candidates[0].safety_ratings
        if is_unsafe_safety_ratings(safety):
            return "⚠️ This content might violate safety guidelines. Please rephrase."

    # ✅ If safe
    return response.text


# =======================
# ✅ Chat Loop (Demo)
# =======================
if __name__ == "__main__":
    print("✅ AI Safety Chatbot Started (Gemini + Presidio)\n")

    while True:
        try:
            msg = input("You: ")
            if msg.lower() in ["exit", "quit"]:
                break

            reply = moderated_gemini_chat(msg)
            print("Bot:", reply)

        except KeyboardInterrupt:
            break