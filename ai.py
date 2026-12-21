import os
from groq import Groq

client = Groq(api_key=os.environ['GROQ_API_KEY'])

chat_completion = client.chat.completions.create(
    messages=[
        {
            "role": "user", 
            "content": "Hãy kể một câu chuyện hài hước hơi 'nồng' một chút."
        }
    ],
    model="mixtral-8x7b-32768", # Model miễn phí phổ biến nhất trên Groq
)

print(chat_completion.choices[0].message.content)
