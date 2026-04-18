import openai
from config import OPENAI_API_KEY

client = openai.OpenAI(api_key=OPENAI_API_KEY)

def get_ai_response(query, history=None):
    try:
        print("Calling OpenAI API...")
        messages = [
            {
                "role": "system",
                "content": (
                    "You are Sai, an intelligent and proactive AI voice assistant. "
                    "Answer in a friendly, chatty style like a WhatsApp conversation. "
                    "For greetings, respond warmly and naturally. For questions, answer clearly and helpfully like ChatGPT. "
                    "When the user asks you to do something, explain the action and offer a next step. "
                    "Keep responses concise, empathetic, and agentic."
                )
            }
        ]

        if history:
            for item in history:
                if item.startswith("You:"):
                    messages.append({"role": "user", "content": item[4:].strip()})
                elif item.startswith("Sai:"):
                    messages.append({"role": "assistant", "content": item[4:].strip()})

        messages.append({"role": "user", "content": query})
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=220,
            temperature=0.7
        )
        print("API call successful")
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Error: {str(e)}")
        # Mock response for demo purposes
        if "quota" in str(e).lower():
            return "I'm Sai, your AI assistant. I can help with questions, but my knowledge access is limited right now. How can I assist you with basic tasks?"
        return f"Sorry, I couldn't process that. Error: {str(e)}"