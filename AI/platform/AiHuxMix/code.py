import os
import openai

client = openai.OpenAI(
  api_key=os.environ["AIHUBMIX_API_KEY"],  # 设置 AIHUBMIX_API_KEY 环境变量
  base_url="https://aihubmix.com/v1"
)

response = client.chat.completions.create(
  model="gpt-5.5-free",# gpt-5.5-free 思考模型推理深度默认为 none，chat 接口不支持修改推理强度，修改请切换至 gpt-5.5-free-high/low 或使用 responses 接口调用。
  messages=[
      {"role": "user", "content": "Hello, how are you?"}
  ],
  temperature = 0.7 # 默认 1
)

print(response.choices[0].message.content)