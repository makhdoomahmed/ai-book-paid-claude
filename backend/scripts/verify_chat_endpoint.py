import requests
import json

# Assuming the FastAPI server is running at http://localhost:8000
FASTAPI_BASE_URL = "http://localhost:8000"

def verify_chat_endpoint(query: str, expected_citation: bool, expected_refusal: bool, selected_text: str = None):
    """
    Simulates a chat request and verifies its response based on expected citations and refusal.
    """
    print(f"\n--- Verifying Chat: '{query}' ---")
    payload = {
        "session_id": "test_session_123",
        "query": query,
        "mode": "selected" if selected_text else "full",
        "selected_text": selected_text
    }
    
    try:
        response = requests.post(f"{FASTAPI_BASE_URL}/chat", json=payload)
        response.raise_for_status() # Raise HTTPError for bad responses (4xx or 5xx)
        data = response.json()

        print(f"Chat Response: {json.dumps(data, indent=2)}")

        citations_present = len(data.get("citations", [])) > 0
        refused_status = data.get("refused", False)

        assert citations_present == expected_citation, \
            f"Citation check failed: Expected citations: {expected_citation}, Got: {citations_present}"
        assert refused_status == expected_refusal, \
            f"Refusal check failed: Expected refusal: {expected_refusal}, Got: {refused_status}"
        
        print(f"Verification successful for query: '{query}'")
        return True

    except requests.exceptions.ConnectionError:
        print(f"Error: Could not connect to FastAPI server at {FASTAPI_BASE_URL}. Please ensure it's running.")
    except requests.exceptions.RequestException as e:
        print(f"HTTP Request failed: {e}")
    except AssertionError as e:
        print(f"Assertion failed: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    return False

def run_chat_verification_tests():
    """
    Runs a series of verification tests for the /chat endpoint.
    """
    print("Starting /chat endpoint verification tests for Module 2 content...")

    all_tests_passed = True

    # Test 1: Query for content within Module 2 (expect citation, no refusal)
    if not verify_chat_endpoint(
        query="What are the fundamental concepts of Gazebo?",
        expected_citation=True,
        expected_refusal=False
    ):
        all_tests_passed = False

    # Test 2: Query for out-of-scope content (expect no citation, refusal)
    if not verify_chat_endpoint(
        query="How do I design a custom hardware robot arm?",
        expected_citation=False,
        expected_refusal=True
    ):
        all_tests_passed = False
    
    # Test 3: Query using selected text mode for Module 2 content (expect citation, no refusal)
    if not verify_chat_endpoint(
        query="Explain URDF",
        expected_citation=True,
        expected_refusal=False,
        selected_text="URDF stands for Unified Robot Description Format."
    ):
        all_tests_passed = False

    if all_tests_passed:
        print("\nAll /chat endpoint verification tests passed!")
    else:
        print("\nSome /chat endpoint verification tests failed.")

if __name__ == "__main__":
    run_chat_verification_tests()
