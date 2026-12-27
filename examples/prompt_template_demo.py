from langchain_core.messages import AIMessage, HumanMessage

from ai_engineering_workshop.prompts.prompt_templates import (
    create_chat_prompt_with_history,
)

# 1. Define conversation history
chat_history = [
    HumanMessage(content="What is Python?"),
    AIMessage(content="Python is a high-level programming language."),
]

# 2. Create a reusable chat prompt
prompt_template = create_chat_prompt_with_history(
    system_message="You are an experienced Python tutor.",
    human_message="Explain {concept} with a practical example.",
)

# 3. Supply dynamic inputs
prompt_value = prompt_template.invoke(
    {
        "chat_history": chat_history,
        "concept": "decorators",
    }
)

# 4. Display the formatted messages
for message in prompt_value.to_messages():
    print(f"Role: {message.type}")
    print(f"Content: {message.content}")
    print("-" * 50)
