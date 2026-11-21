
from app.agent import AgentCore


# Create the agent
agent = AgentCore()

print("Agent initialized successfully!")
print("Type 'exit' to stop the conversation.")

while True:

    user_message = input("\nYou: ")

    if user_message.lower() == "exit":
        print("Agent: Goodbye!")
        break

    try:
        response = agent.chat(user_message)
        print("\nAgent:", response)

    except Exception as e:
        print("Error:", e)
