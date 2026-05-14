# 私人搜尋引擎

以 LangChain + Ollama + Llama 3.2 打造的本地 AI 搜尋引擎。即時搜尋網路並整合答案，所有推理皆在本機執行。

## 功能

- 即時搜尋 DuckDuckGo 並擷取網頁正文
- 平行抓取多個來源，縮短網頁抓取時間約 60%
- Llama 3.2 在本機整合答案並串流輸出
- 回答附帶來源連結
- 對話歷史記錄

## 技術架構

```
使用者問題 → DuckDuckGo 搜尋 → 平行抓取網頁內容 → Llama 3.2 整合答案 → 串流輸出
```

| 元件             | 版本     |
| ---------------- | -------- |
| Python           | 3.14+    |
| LangChain        | 1.3.0    |
| langchain-ollama | 1.1.0    |
| Ollama           | 本機服務 |
| Llama 3.2        | latest   |
| Streamlit        | 1.57.0   |

## 安裝

**前置需求：** 安裝並啟動 [Ollama](https://ollama.com)，並拉取模型：

```bash
ollama pull llama3.2
```

**安裝依賴：**

```bash
python -m venv langchain_env
source langchain_env/bin/activate
pip install -r requirements.txt
```

## 執行

**Web UI（推薦）：**

```bash
source langchain_env/bin/activate
streamlit run app.py
```

開啟瀏覽器前往 http://localhost:8500

**命令列：**

```bash
source langchain_env/bin/activate
python main.py
```

## 檔案結構

```
├── app.py              # Streamlit Web UI
├── main.py             # 命令列介面
├── search_engine.py    # 核心邏輯
├── benchmark.py        # 依序 vs 平行抓取效能測試
├── requirements.txt
└── .streamlit/
    └── config.toml     # Streamlit 設定（port 等）
```
