from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize your models
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.environ.get("GROK_API_KEY"),
    temperature=0.1, 
)

gemini_model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", 
    google_api_key=os.environ.get("GOOGLE_API_KEY")
)

