from agent import Agent

def main():
    print("Payment Collection AI Agent initialized. Type 'exit' to quit.\n")
    agent = Agent()
    while True:
        try:
            user_input = input("You: ")
            if user_input.lower() in ["exit", "quit", "cancel"]:
                break
            result = agent.next(user_input)
            print(f"Agent: {result['message']}\n")
            
            if agent.session_ended:
                break
        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()