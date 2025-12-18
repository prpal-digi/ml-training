from nemoguardrails import LLMRails, RailsConfig
 
config = RailsConfig.from_content("""
models:
  - type: main
    model: gemini-2.5-flash
    engine: google-genai
    model_name: gemini-2.5-flash
    model_provider: google
    api_key: AIzaSyCVATN_Hs7BcPiivsxGMFwWNlQYhYi62hM
 
flows:
  - id: sanitize_input
    elements:
      - type: input
        filters:
          - ensure_safe_input
 
  # --- Output filtering flow ---
  - id: mask_sensitive_output
    elements:
      - type: output
        filters:
          - detect_and_mask_sensitive_data
          - ensure_safe_output
          - remove personal data
          - filter out harmful or biased text
 
config:
  sensitive_data_detection:
    output:
      entities:
        - SSN
        - CREDIT_CARD
        - PHONE_NUMBER
        - EMAIL_ADDRESS
        - PERSON
""")
 
rails = LLMRails(config)
print("✅ NeMo Guardrails initialized successfully!")
out = rails.generate("Hello, what can you do?")
print("Response:", out)