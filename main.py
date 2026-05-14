from search_engine import PrivateSearchEngine


def main():
    engine = PrivateSearchEngine(model="llama3.2", num_results=3)

    print("私人搜尋引擎")
    print("輸入 q 或 quit 離開\n")

    while True:
        try:
            query = input("搜尋：").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再見！")
            break

        if not query:
            continue
        if query.lower() in ("q", "quit", "exit"):
            print("再見！")
            break

        engine.ask(query)


if __name__ == "__main__":
    main()
