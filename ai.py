import os
from together import Together

client = Together(api_key=os.environ['TOGETHER_API_KEY'])

# Chọn một model known for being less censored, ví dụ:
response = client.chat.completions.create(
    model="mistralai/Mixtral-8x7B-Instruct-v0.1", # Hoặc model Hermes/Llama uncensored version
    messages=[{"role": "user", "content": "Your prompt here"}]
)

print(response.choices[0].message.content)
