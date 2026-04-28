import streamlit as st
import speech_recognition as sr
import gtts
import os
import re
import locale
from io import BytesIO
import pygame

# Set Indian currency formatting
locale.setlocale(locale.LC_ALL, 'en_IN.UTF-8')

def speak_text(text, lang='en'):
    """Speaks the given text using gTTS."""
    tts = gtts.gTTS(text, lang=lang)
    audio_fp = BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    pygame.mixer.init()
    pygame.mixer.music.load(audio_fp, 'mp3')
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        continue

def calculate_interest(principal, rate, time):
    interest = (principal * rate * time) / 100
    total_amount = principal + interest
    return interest, total_amount

def format_inr(amount):
    return "₹ {:,.2f}".format(amount)

def extract_number(text):
    number_words = {"lakh": 100000, "lakhs": 100000, "crore": 10000000, "crores": 10000000}
    number_map = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "hundred": 100, "thousand": 1000}
    numbers = re.findall(r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand)\s*(lakh|lakhs|crore|crores)?", text.lower())
    total = 0
    for num, unit in numbers:
        value = float(number_map.get(num, num))
        if unit in number_words:
            value *= number_words[unit]
        total += value
    return total if total > 0 else None

def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = recognizer.listen(source, timeout=30, phrase_time_limit=30)
            return recognizer.recognize_google(audio, language="en-IN").lower()
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            return ""
        except sr.WaitTimeoutError:
            return "timeout"

def main():
    st.set_page_config(page_title="FastCalc: Interest Edition", page_icon="💰")
    st.title("FastCalc: Interest Edition")
    st.write("Calculate **Simple Interest** easily with **voice commands**!")

    st.info("Please speak your preferred language (English or Hindi)")
    spoken_language = listen()
    language = "en"
    
    if "hindi" in spoken_language:
        language = "hi"
    
    translations = {
        "en": {
            "principal": "Please say Principal Amount",
            "rate": "Please say Interest Rate",
            "time": "Please say Time Period",
            "calculate": "Say 'Calculate' to compute",
            "interest": "Interest Amount",
            "total": "Total Amount (Principal + Interest)",
            "error": "Invalid input. Please try again.",
        },
        "hi": {
            "principal": "कृपया मूल राशि बोलें",
            "rate": "कृप्या ब्याज दर बोलें",
            "time": "कृप्या समय अवधि बोलें",
            "calculate": "'\u0917\u0923\u0928\u093e \u0915\u0930\u0947\u0902' \u092c\u094b\u0932\u0947\u0902",
            "interest": "ब्याज राशि",
            "total": "कुल राशि (मूल + ब्याज)",
            "error": "अमान्य इनपुट्. कृपया पुनर्य प्रयास करें.",
        }
    }
    
    trans = translations[language]
    speak_text("Please select language", lang=language)
    
    st.info(trans["principal"])
    speak_text(trans["principal"], lang=language)
    principal = extract_number(listen())
    principal_input = st.text_input(trans["principal"], value=str(principal) if principal else "")
    
    st.info(trans["rate"])
    speak_text(trans["rate"], lang=language)
    rate = extract_number(listen())
    rate_input = st.text_input(trans["rate"], value=str(rate) if rate else "")
    
    st.info(trans["time"])
    speak_text(trans["time"], lang=language)
    time = extract_number(listen())
    time_input = st.text_input(trans["time"], value=str(time) if time else "")
    
    st.info(trans["calculate"])
    speak_text(trans["calculate"], lang=language)
    command = listen()
    
    if "calculate" in command or "गणना करें" in command:
        try:
            principal = float(principal_input) if principal_input else None
            rate = float(rate_input) if rate_input else None
            time = float(time_input) if time_input else None
            
            if principal and rate and time:
                interest, total_amount = calculate_interest(principal, rate, time)
                formatted_interest = format_inr(interest)
                formatted_total = format_inr(total_amount)
                
                st.success(f"{trans['interest']}: {formatted_interest}")
                st.success(f"{trans['total']}: {formatted_total}")
                
                speak_text(f"{trans['interest']}: {formatted_interest}", lang=language)
                speak_text(f"{trans['total']}: {formatted_total}", lang=language)
            else:
                st.error(trans["error"])
        except ValueError:
            st.error(trans["error"])
    
if __name__ == "__main__":
    main()
