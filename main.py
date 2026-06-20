from google import genai

client = genai.Client(api_key="Key")

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="What is 1+1?"
)

print(response.text)