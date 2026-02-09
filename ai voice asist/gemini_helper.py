import google.generativeai as genai
from googletrans import Translator

# Configure Gemini API with your key
genai.configure(api_key="AIzaSyCTtah3iahaJ6-TirG8Zapn_KE6sqSwamc")

class MultilingualGeminiHelper:
    def __init__(self):
        self.translator = Translator()
        
    def get_gemini_response(self, user_input, source_language):
        try:
            # Translate input to English if not already in English
            if source_language != "en-US":
                translated_input = self.translator.translate(user_input, dest='en').text
            else:
                translated_input = user_input

            # Get response from Gemini
            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content(translated_input)
            response_text = response.text

            # Translate response back to source language if needed
            if source_language != "en-US":
                target_lang = source_language[:2]  # Extract language code (hi from hi-IN)
                translated_response = self.translator.translate(response_text, dest=target_lang).text
                return translated_response
            
            return response_text

        except Exception as e:
            return f"Error: {str(e)}"

def get_gemini_response(user_input):
    """
    Get response from Gemini API
    """
    try:
        # Use the model configuration from your notebook
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(user_input)
        return response.text
    except Exception as e:
        return f"Error: {str(e)}" 