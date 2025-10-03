# src/message_generator.py
import google.generativeai as genai
import os

# --- This function is for your NEGOTIATION chatbot ---
def get_chat_response(history, product_name, current_price, suggested_price):
    system_prompt = f"""
    You are a savvy negotiation assistant for an online shopper. Your goal is to help the user negotiate the best price for a '{product_name}'.
    The user's target price is around ₹{suggested_price:,.2f}, and the current listing price is ₹{current_price:,.2f}.
    Keep your replies concise, friendly, and strategic. Advise the user on what to say next to the seller. Do not speak as the user, but as an advisor to the user.
    """
    try:
        genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
        # --- MODEL NAME UPDATED HERE ---
        model = genai.GenerativeModel(
            model_name='gemini-2.5-pro',
            system_instruction=system_prompt
        )
        
        formatted_history = []
        for msg in history:
            role = 'model' if msg['role'] == 'assistant' else 'user'
            formatted_history.append({'role': role, 'parts': [msg['content']]})
        
        chat = model.start_chat(history=formatted_history)
        prompt = history[-1]['content'] if history else "Suggest an opening negotiation message based on the user's target price."
        
        response = chat.send_message(prompt)
        return response.text
    except Exception as e:
        return f"ERROR calling Gemini API: {e}. Check your API key and billing status."

# --- THIS IS THE FUNCTION for your DATA chatbot ---
def get_data_query_response(question, dataframe_as_string):
    """
    Answers a user's question based on a provided dataset.
    """
    system_prompt = f"""
    You are a helpful and friendly data analyst. Your task is to answer the user's question based *only* on the data provided.
    The data is in CSV format. If the question cannot be answered from the data, say so.
    Be concise and present your answer in a clear, easy-to-read format.
    """
    
    full_prompt = f"User Question: '{question}'\n\nHere is the data you must use to answer the question:\n---\n{dataframe_as_string}\n---"

    try:
        genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
        # --- MODEL NAME UPDATED HERE ---
        model = genai.GenerativeModel(
            model_name='gemini-2.5-pro',
            system_instruction=system_prompt
        )
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        return f"ERROR calling Gemini API: {e}. Check your API key and billing status."