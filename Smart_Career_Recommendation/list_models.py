import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

with open("models.txt", "w") as f:
    f.write("Listing ALL available models:\n")
    try:
        for m in genai.list_models():
            f.write(f"Name: {m.name}, Methods: {m.supported_generation_methods}\n")
    except Exception as e:
        f.write(f"Error: {e}\n")
print("Done writing to models.txt")
