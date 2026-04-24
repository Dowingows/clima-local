from core.orchestrator import run


def main():
    print("Assistente local (phi3). Digite 'sair' para encerrar.\n")
    while True:
        try:
            user_input = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAté logo!")
            break

        if not user_input:
            continue

        if user_input.lower() in ["sair", "exit", "quit"]:
            print("Até logo!")
            break

        answer = run(user_input)
        print(f"Assistente: {answer}\n")


if __name__ == "__main__":
    main()
