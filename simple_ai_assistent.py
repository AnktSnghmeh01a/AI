from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="YOUR_API_KEY"
);


response = client.chat.completions.create(

   model="qwen2.5:0.5b",
    messages=[
        {"role": "user", "content": "hi,waht u do"},
    ]
 

)


print(response.choices[0].message.content);
