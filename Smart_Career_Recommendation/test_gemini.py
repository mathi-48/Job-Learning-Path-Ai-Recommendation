import gemini_backend as backend
try:
    response = backend.generate_response("Hello, are you working?")
    print(f"Response: {response}")
except Exception as e:
    print(f"Error: {e}")
