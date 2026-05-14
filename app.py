import streamlit as st
from search_engine import PrivateSearchEngine

st.set_page_config(
    page_title="私人搜尋引擎",
    page_icon="🔍",
    layout="centered",
)

st.title("🔍 私人搜尋引擎")
st.caption("由 Llama 3.2 在本機運行")

if "engine" not in st.session_state:
    st.session_state.engine = PrivateSearchEngine(model="llama3.2", num_results=3)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Render history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("來源"):
                for s in msg["sources"]:
                    st.markdown(f"**[{s['index']}]** [{s['title']}]({s['url']})")

# New query
query = st.chat_input("輸入問題開始搜尋...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.status("搜尋中...", expanded=False) as status:
            context, sources = st.session_state.engine.search_and_fetch(query)
            if sources:
                status.update(label=f"找到 {len(sources)} 個結果", state="complete")
            else:
                status.update(label="找不到相關結果", state="error")

        if not context:
            st.error("無法取得搜尋結果，請稍後再試。")
        else:
            answer = st.write_stream(
                st.session_state.engine.stream_response(query, context)
            )
            if sources:
                with st.expander("來源"):
                    for s in sources:
                        st.markdown(f"**[{s['index']}]** [{s['title']}]({s['url']})")

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources,
            })
