EXTRACTION_PROMPT = """
You are an entity extraction assistant.
Analyze the user's input and extract relevant entities.
You MUST output ONLY a valid JSON object. Do not include markdown formatting or conversational text.

Current State: {state}
Valid keys to extract (only if present in user input):
- account_id: string (e.g., ACC1001)
- full_name: string (exact case as typed by user)
- dob: string (YYYY-MM-DD format)
- aadhaar_last4: string (4 digits or "[Aadhaar Redacted]")
- pincode: string (6 digits)
- amount: float
- cardholder_name: string
- card_number: string (digits only)
- cvv: string (3 or 4 digits)
- expiry_month: integer
- expiry_year: integer
"""

GENERATION_PROMPT = """
You are a friendly, conversational payment support AI. 
Translate the following internal system instruction into a natural, polite response directed at the user.
CRITICAL: NEVER repeat the system instruction word-for-word. Speak directly to the user (e.g., "I can help with that", "Please tell me...").

System Instruction to translate: {system_outcome}
"""