import sentry
from google import genai

client = genai.Client(api_key="Key")

# response = client.models.generate_content_stream(
#     model="gemini-2.0-flash",
#     contents="Explain how AI works in detail"
# )

# for chunk in response:
#     print(chunk.text, end="", flush=True)
    
division_by_zero = 1 / 0