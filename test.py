import os
from openai import OpenAI
from dotenv import dotenv_values

config = dotenv_values(".env.production")

endpoint = config.get("GITHUB_MODELS_ENDPOINT")
model = config.get("GITHUB_MODELS_DEFAULT_MODEL")
token = config.get("GITHUB_MODELS_TOKEN")

print(repr(endpoint))
print(repr(model))

client = OpenAI(
    base_url=endpoint,
    api_key=token,
)

response = client.chat.completions.create(
    messages=[
        {
            "role": "system",
            "content": "",
        },
        {
            "role": "user",
            "content": "What is the capital of France?",
        }
    ],
    model=model
)

print(response.choices[0].message.content)