# src/message_generator.py
import google.generativeai as genai
import os

def get_chat_response(history, product_name, current_price, suggested_price):
    """
    Generates a response from the LLM based on a full conversation history.
    """
    
    system_prompt = f"""
    You are a savvy negotiation assistant for an online shopper.
    Your goal is to help the user negotiate the best price for a '{product_name}'.
    The user's target price is around ₹{suggested_price:,.2f}, and the current listing price is ₹{current_price:,.2f}.
    
    Keep your replies concise, friendly, and strategic.
    Advise the user on what to say next to the seller. Do not speak as the user, but as an advisor to the user.
    If the seller is firm, suggest ending the negotiation politely.
    If the seller makes a counter-offer, evaluate it against the target price.
    """

    try:
        genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
        
        model = genai.GenerativeModel(
            model_name='gemini-1.5-flash-latest',
            system_instruction=system_prompt
        )
        
        formatted_history = []
        for message in history:
            role = 'model' if message['role'] == 'assistant' else message['role']
            formatted_history.append({
                "role": role,
                "parts": [message['content']]
            })
        
        # --- THIS IS THE FIX ---
        # We now use the chat session feature, which is better for conversations.
        chat = model.start_chat(history=formatted_history)
        
        # If the history is empty, we are starting the conversation.
        # Otherwise, the last message in the history is the user's prompt.
        prompt = history[-1]['content'] if history else "Suggest an opening negotiation message based on the user's target price."

        response = chat.send_message(prompt)
        return response.text

    except Exception as e:
        error_message = f"ERROR calling Gemini API: {e}"
        print(error_message)
        return error_message