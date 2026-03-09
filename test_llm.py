from llm_client import call_llm

print("开始测试...")

system_prompt = "You are a helpful assistant."
user_prompt = "请用一句话介绍你自己。"

result = call_llm(system_prompt, user_prompt)

print("模型返回结果：")
print(result)

print("测试结束。")