
import ollama

MODEL = "qwen2.5:3b"

response = ollama.chat(
    model=MODEL,
    messages=[
        {
            "role": "system",
            "content": "You are an accurate enterprise knowledge assistant."
        },
        {
            "role": "user",
            "content": "What is Retrieval-Augmented Generation?"
        }
    ]
)

print(response["message"]["content"])
