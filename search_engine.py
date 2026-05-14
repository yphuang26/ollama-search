from concurrent.futures import ThreadPoolExecutor
from typing import Generator

import trafilatura
from ddgs import DDGS
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

_SYSTEM_PROMPT = (
    "你是一個私人搜尋助手。根據以下搜尋結果，用繁體中文回答用戶的問題。\n"
    "回答要直接切入重點，整合多個來源的資訊。\n"
    "若不同來源有衝突，說明不同觀點。\n"
    "在回答末尾用 [1][2] 等標記引用的來源。\n\n"
    "搜尋結果：\n{context}"
)


class PrivateSearchEngine:
    def __init__(self, model: str = "llama3.2", num_results: int = 3):
        self.llm = ChatOllama(model=model)
        self.num_results = num_results
        self._prompt = ChatPromptTemplate.from_messages([
            ("system", _SYSTEM_PROMPT),
            ("human", "{query}"),
        ])

    def _search(self, query: str) -> list[dict]:
        with DDGS() as ddgs:
            return list(ddgs.text(query, max_results=self.num_results))

    def _fetch_content(self, url: str) -> str:
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                content = trafilatura.extract(downloaded)
                return content[:3000] if content else ""
        except Exception:
            pass
        return ""

    def search_and_fetch(self, query: str) -> tuple[str, list[dict]]:
        """Search the web and fetch page content. Returns (context, sources)."""
        results = self._search(query)

        def fetch(result: dict) -> tuple[str, str, str]:
            url = result.get("href", "")
            return url, result.get("title", ""), self._fetch_content(url) or result.get("body", "")

        with ThreadPoolExecutor(max_workers=len(results)) as executor:
            fetched = list(executor.map(fetch, results))

        context_parts, sources = [], []
        for i, (url, title, content) in enumerate(fetched):
            if content:
                context_parts.append(f"[來源 {i + 1}] {title}\nURL: {url}\n\n{content}")
                sources.append({"index": i + 1, "title": title, "url": url})

        context = "\n\n---\n\n".join(context_parts)
        return context, sources

    def stream_response(self, query: str, context: str) -> Generator[str, None, None]:
        """Yield LLM response chunks given a pre-fetched context."""
        chain = self._prompt | self.llm | StrOutputParser()
        yield from chain.stream({"context": context, "query": query})

    def ask(self, query: str) -> None:
        """CLI interface."""
        print(f"\n搜尋中：{query}\n")
        context, sources = self.search_and_fetch(query)

        if not context:
            print("找不到相關結果")
            return

        print(f"找到 {len(sources)} 個結果，整合答案中...\n")
        print("=" * 60)
        for chunk in self.stream_response(query, context):
            print(chunk, end="", flush=True)
        print("\n" + "=" * 60)

        print("\n來源：")
        for s in sources:
            print(f"  [{s['index']}] {s['title']}")
            print(f"       {s['url']}")
        print()
