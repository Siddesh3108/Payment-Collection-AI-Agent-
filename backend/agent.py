import os
import json
import re
from groq import Groq
from dotenv import load_dotenv
import tools
import validators
import prompts

load_dotenv()

class Agent:
    def __init__(self):
        self.state = 0
        self.account_data = {}
        self.verified = False
        self.retry_count = 0
        self.payment_amount = 0.0
        self.card_data = {}
        self.session_ended = False
        # Initialize Groq client
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        # Using the fast, active Llama 3.1 model
        self.model = "llama-3.1-8b-instant" 
        
    def _call_llm_extract(self, user_input: str) -> dict:
        prompt = prompts.EXTRACTION_PROMPT.format(state=self.state)
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": user_input}
                ],
                response_format={"type": "json_object"},
                temperature=0.1
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            return {}

    def _call_llm_generate(self, system_outcome: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a helpful, conversational payment assistant. Rewrite the following instruction into a natural, friendly sentence addressing the user directly. Do not include quotes."
                    },
                    {
                        "role": "user", 
                        "content": system_outcome
                    }
                ],
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            # This will print the exact API error to your chat interface!
            return f"{system_outcome} [API Error: {str(e)}]"

    def next(self, user_input: str) -> dict:
        if self.session_ended:
            return {"message": "This session has ended. Please start a new session to make a payment."}
            
        if user_input.lower() in ["quit", "cancel", "exit"]:
            self.session_ended = True
            return {"message": self._call_llm_generate("User requested to quit. Acknowledge and cleanly close the session.")}

        # 1. Ask LLM to extract entities
        entities = self._call_llm_extract(user_input)
        outcome_message = ""
        raw_text = user_input.strip()

        # --- REGEX & LOGIC FALLBACKS (Safety Nets) ---
        # If LLM missed the Account ID, but it's clearly in the text
        if not entities.get("account_id"):
            match = re.search(r'(ACC\d+)', raw_text, re.IGNORECASE)
            if match:
                entities["account_id"] = match.group(1).upper()
                
        # If we are in State 2 (asking for Name) and LLM missed it, assume the input IS the name
        if self.state == 2 and not entities.get("full_name") and len(raw_text) > 0:
            entities["full_name"] = raw_text

        # If we are in State 6 (Card Details) and LLM missed them due to complex formatting
        if self.state == 6:
            clean_text = raw_text.replace(" ", "").replace("-", "")
            
            if not entities.get("card_number"):
                card_match = re.search(r'(\d{15,16})', clean_text)
                if card_match:
                    entities["card_number"] = card_match.group(1)
            
            if not entities.get("cvv"):
                # Find a standalone 3 or 4 digit number
                cvv_match = re.search(r'\b(\d{3,4})\b', raw_text)
                if cvv_match:
                    entities["cvv"] = cvv_match.group(1)

            if not entities.get("expiry_month") or not entities.get("expiry_year"):
                exp_match = re.search(r'\b(0?[1-9]|1[0-2])\s*[/\-]\s*(\d{2,4})\b', raw_text)
                if exp_match:
                    entities["expiry_month"] = int(exp_match.group(1))
                    year = int(exp_match.group(2))
                    # Handle 2-digit years natively
                    entities["expiry_year"] = year + 2000 if year < 100 else year

            if not entities.get("cardholder_name") and "," in raw_text:
                entities["cardholder_name"] = raw_text.split(",")[0].strip()
        # ---------------------------------------------

        # STATE 0 & 1: GREETING & ACCOUNT LOOKUP
        if self.state in [0, 1]:
            account_id = entities.get("account_id")
            if account_id:
                response = tools.lookup_account(account_id)
                if "error_code" in response and response["error_code"] == "account_not_found":
                    self.retry_count += 1
                    if self.retry_count >= 3:
                        self.session_ended = True
                        outcome_message = "Account not found after 3 attempts. Session locked."
                    else:
                        outcome_message = "Account not found. Ask the user to re-enter their Account ID."
                else:
                    self.account_data = response
                    self.state = 2
                    self.retry_count = 0
                    outcome_message = "Account found. Ask the user for their full name."
            else:
                self.state = 1
                outcome_message = "Greet the user and ask for their Account ID."

        # STATE 2: VERIFY NAME
        # STATE 2: VERIFY NAME
        if self.state == 2 and not outcome_message:
            expected_name = self.account_data.get("full_name", "")
            
            # Ignore LLM extraction here. Check if the exact case-sensitive 
            # string exists anywhere in the user's raw text.
            if expected_name in raw_text:
                self.state = 3
                outcome_message = "Name verified. Ask the user for ONE of the following: Date of Birth (YYYY-MM-DD), last 4 digits of Aadhaar, or 6-digit Pincode."
            else:
                self.retry_count += 1
                if self.retry_count >= 3:
                    self.session_ended = True
                    outcome_message = "Too many failed attempts. For security, this session has been locked. Please contact support."
                    self.state = 8
                else:
                    outcome_message = "Verification failed, please try again. Ask for full name again."

        # STATE 3: VERIFY SECONDARY
        if self.state == 3 and not outcome_message:
            match = False
            dob = entities.get("dob")
            aadhaar = entities.get("aadhaar_last4")
            pincode = entities.get("pincode")

            # Fallback for secondary factor
            if not dob and not aadhaar and not pincode:
                if validators.validate_date(raw_text): dob = raw_text
                elif validators.validate_aadhaar_last4(raw_text): aadhaar = raw_text
                elif validators.validate_pincode(raw_text): pincode = raw_text
                elif len(raw_text) == 4 and raw_text.isdigit(): aadhaar = raw_text 

            if dob and validators.validate_date(dob) and dob == self.account_data.get("dob"):
                match = True
            if aadhaar and validators.validate_aadhaar_last4(aadhaar) and aadhaar == self.account_data.get("aadhaar_last4"):
                match = True
            if pincode and validators.validate_pincode(pincode) and pincode == self.account_data.get("pincode"):
                match = True

            if match:
                self.verified = True
                self.state = 4
            else:
                self.retry_count += 1
                if self.retry_count >= 3:
                    self.session_ended = True
                    self.state = 8
                    outcome_message = "Too many failed attempts. For security, this session has been locked. Please contact support."
                else:
                    outcome_message = "Verification failed, please try again. Do not reveal what the real value is."

        # STATE 4: SHOW BALANCE
        if self.state == 4 and not outcome_message:
            balance = self.account_data.get("balance", 0.0)
            if balance <= 0.0:
                self.state = 8
                self.session_ended = True
                outcome_message = "Inform the user their outstanding balance is ₹0.00 and no payment is needed. Close conversation cleanly."
            else:
                self.state = 5
                outcome_message = f"Inform the user their outstanding balance is ₹{balance:.2f}. Ask how much they want to pay."

        # STATE 5: COLLECT AMOUNT
        if self.state == 5 and not outcome_message:
            amount_input = entities.get("amount") or raw_text
            balance = self.account_data.get("balance", 0.0)
            
            is_valid, amount, error_msg = validators.validate_amount(str(amount_input), balance)
            if is_valid:
                self.payment_amount = amount
                self.state = 6
                outcome_message = "Amount validated. Ask the user for their card details (Name on Card, Card Number, CVV, Expiry Month and Year)."
            else:
                outcome_message = f"Invalid amount: {error_msg}. Ask them to re-enter a valid amount."

        # STATE 6: COLLECT CARD
        if self.state == 6 and not outcome_message:
            self.card_data.update(entities)
            missing = []
            errors = []
            
            card_number = self.card_data.get("card_number")
            cvv = self.card_data.get("cvv")
            exp_month = self.card_data.get("expiry_month")
            exp_year = self.card_data.get("expiry_year")
            
            if not self.card_data.get("cardholder_name"): missing.append("Cardholder Name")
            if not card_number: missing.append("Card Number")
            elif not validators.luhn_check(str(card_number)): errors.append("Card number is invalid (failed Luhn check).")
            
            if not cvv: missing.append("CVV")
            elif card_number and not validators.validate_cvv(str(cvv), str(card_number)): errors.append("CVV is invalid for this card type.")
            
            if not exp_month: missing.append("Expiry Month")
            if not exp_year: missing.append("Expiry Year")
            if exp_month and exp_year:
                try:
                    if not validators.validate_expiry(int(exp_month), int(exp_year)):
                        errors.append("Card is expired or expiry date is invalid.")
                except ValueError:
                    errors.append("Expiry date format invalid.")

            if errors:
                self.card_data = {} 
                outcome_message = f"Errors found: {', '.join(errors)} Please re-enter your card details."
            elif missing:
                outcome_message = f"Missing card details: {', '.join(missing)}. Please provide them."
            else:
                self.state = 7

        # STATE 7: PROCESS PAYMENT
        if self.state == 7 and not outcome_message:
            card_payload = {
                "cardholder_name": self.card_data["cardholder_name"],
                "card_number": str(self.card_data["card_number"]).replace(" ", "").replace("-", ""),
                "cvv": str(self.card_data["cvv"]),
                "expiry_month": int(self.card_data["expiry_month"]),
                "expiry_year": int(self.card_data["expiry_year"])
            }
            
            result = tools.process_payment(self.account_data["account_id"], self.payment_amount, card_payload)
            self.card_data = {}
            
            if result.get("success"):
                self.state = 8
                self.session_ended = True
                outcome_message = f"Payment successful. Transaction ID: {result.get('transaction_id')}. Say goodbye and close."
            else:
                err = result.get("error_code")
                if err == "insufficient_balance":
                    self.state = 5
                    outcome_message = "Amount exceeds balance, please enter a lower amount."
                elif err == "invalid_card":
                    self.state = 6
                    outcome_message = "Card number is invalid, please re-enter card details."
                elif err == "invalid_cvv":
                    self.state = 6
                    outcome_message = "CVV is incorrect, please re-enter card details."
                elif err == "invalid_expiry":
                    self.state = 6
                    outcome_message = "Card is expired or expiry is invalid, please re-enter card details."
                elif err == "invalid_amount":
                    self.state = 5
                    outcome_message = "Amount is invalid, please re-enter."
                else:
                    self.state = 8
                    self.session_ended = True
                    outcome_message = "Payment could not be processed due to a system error. Please try again later. Session ended."

        # STATE 8: CLOSE
        if self.state == 8 and not outcome_message:
            self.session_ended = True
            outcome_message = "Summarize the session and say goodbye politely."

        final_response = self._call_llm_generate(outcome_message)
        return {"message": final_response}