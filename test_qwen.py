import traceback

try:
    print("Loading local_llm...")
    from app.services.local_llm import get_local_llm, generate_text
    print("Calling generate_text...")
    res = generate_text("Hello!", max_new_tokens=10)
    print("Result:", res)
except Exception as e:
    print("Error!")
    traceback.print_exc()
