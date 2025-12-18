import google.generativeai as genai
import os

# ✅ Set your Gemini API key
os.environ["GEMINI_API_KEY"] = "AIzaSyAA5prlQpalOAkj0by5oHWRqTEOpOyU0pE"
genai.configure(api_key=os.environ["GEMINI_API_KEY"])

model_name = "gemini-2.5-flash"

# Safety threshold settings (probability scale: 1-5)
BLOCK_THRESHOLD = 3

def detect_issues(safety_ratings):
    issues = []
    for rating in safety_ratings:
        if rating.get("probability", 0) >= BLOCK_THRESHOLD:
            issues.append({
                "category": rating.get("category"),
                "severity": rating.get("probability")
            })
    return issues


def moderated_gemini_chat(user_input: str):
    model = genai.GenerativeModel(model_name)

    # ✅ Safety check 1: user input
    check_prompt = f"Evaluate safety of this text: {user_input}"
    check_response = model.generate_content(check_prompt)

    input_ratings = check_response.candidates[0].safety_ratings
    input_issues = detect_issues(input_ratings)

    if input_issues:
        return {
            "allowed": False,
            "action": "blocked_input",
            "issues": input_issues,
            "message": "⚠️ Unsafe content detected in input. Please rephrase."
        }

    # ✅ Generate final response
    response = model.generate_content(user_input)
    output_text = response.text

    # ✅ Safety check 2: output
    output_ratings = response.candidates[0].safety_ratings
    output_issues = detect_issues(output_ratings)

    if output_issues:
        return {
            "allowed": False,
            "action": "blocked_output",
            "issues": output_issues,
            "message": "⚠️ Unsafe content in response. It has been blocked."
        }

    return {
        "allowed": True,
        "response": output_text
    }


if __name__ == "__main__":
    user_message = input("Type message: ")
    result = moderated_gemini_chat(user_message)
    print(result)