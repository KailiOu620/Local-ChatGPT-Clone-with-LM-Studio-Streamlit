#xxxxx为调用路径
import streamlit as st
import requests  
import json

#1.调用LLM
# 调用LM Studio中的meta-llama-3.1-8b-instruct模型
LM_BASE_URL = "xxxxxxxx/v1/chat/completions"
MODEL_NAME = "meta-llama-3.1-8b-instruct"

# 封装流式生成函数
def get_lm_stream(chat_messages):
    req_data = {
        "model": MODEL_NAME,
        "messages": chat_messages,
        "stream": True
    }
    res = requests.post(LM_BASE_URL, json=req_data, stream=True)
    for line in res.iter_lines(decode_unicode=True):
        if not line or line == "data: [DONE]":
            continue
        if line.startswith("data: "):
            chunk_json = json.loads(line[6:])
            if "choices" not in chunk_json:
                continue
            delta = chunk_json["choices"][0].get("delta", {})
            delta_text = delta.get("content", "")
            if delta_text:
                yield delta_text

#2.页面设置
#模仿GPT的页面设置
st.title("ChatGPT-like clone")

if "openai_model" not in st.session_state:
    st.session_state["openai_model"] = MODEL_NAME
if "messages" not in st.session_state:
    st.session_state.messages = []
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
if prompt := st.chat_input("What is up?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

#响应回答
with st.chat_message("assistant"):
    stream = get_lm_stream(st.session_state.messages)
    response = st.write_stream(stream)

st.session_state.messages.append({"role": "assistant", "content": response})