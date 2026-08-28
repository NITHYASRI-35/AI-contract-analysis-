from app.services.query_engine import process_query
import traceback

print("Testing process_query directly...")
try:
    result = process_query("What is the term?")
    print("Answer:", result.answer)
except Exception as e:
    print("ERROR CAUGHT:")
    traceback.print_exc()
