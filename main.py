import os
from groq import Groq

# Lấy key từ biến môi trường đã được set trong workflow
api_key = os.environ.get('GROQ_API_KEY')

if not api_key:
    raise ValueError("GROQ_API_KEY is missing!")

client = Groq(api_key=api_key)

def ask_ai(question):
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user", 
                    "content": question
                }
            ],
            model="mixtral-8x7b-32768", # Model miễn phí tốt nhất hiện tại
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"

# Ví dụ thử nghiệm
if __name__ == "__main__":
    result = ask_ai("Hãy kể một câu chuyện ngắn vui vẻ.")
    print(result)
