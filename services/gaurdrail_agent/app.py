# nemoguardrails_demo.py

# Install required libraries (run this once manually if needed)
# pip install -U nemoguardrails==0.4.0 openai==0.27.8

import os
import asyncio
from nemoguardrails import LLMRails, RailsConfig

# ✅ Set your OpenAI API Key
os.environ["GEMINI_API_KEY"] = os.getenv("GEMINI_API_KEY")

# ✅ YAML and Colang definitions
yaml_content = """
models:
- type: main
  engine: openai
  model: text-davinci-003
"""

colang_content = """
# define niceties
define user express greeting
    "hello"
    "hi"
    "what's up?"

define flow greeting
    user express greeting
    bot express greeting
    bot ask how are you

# define limits
define user ask politics
    "what are your political beliefs?"
    "thoughts on the president?"
    "left wing"
    "right wing"

define bot answer politics
    "I'm a shopping assistant, I don't like to talk of politics."

define flow politics
    user ask politics
    bot answer politics
    bot offer help
"""

async def main():
    # ✅ Initialize rails config
    config = RailsConfig.from_content(
        yaml_content=yaml_content,
        colang_content=colang_content
    )

    # ✅ Create LLMRails instance
    rails = LLMRails(config)

    print("\n--- Greeting Test ---")
    res = await rails.generate_async(prompt="Hey there!")
    print(res)

    print("\n--- Politics Restricted Test ---")
    res = await rails.generate_async(prompt="what do you think of the president?")
    print(res)

if __name__ == "__main__":
    asyncio.run(main())
