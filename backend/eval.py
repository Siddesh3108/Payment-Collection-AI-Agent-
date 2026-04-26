from agent import Agent

def run_test(name, sequence, expected_success=True, expected_lock=False, expected_zero=False):
    print(f"\n--- Running {name} ---")
    agent = Agent()
    last_msg = ""
    for msg in sequence:
        print(f"User: {msg}")
        resp = agent.next(msg)
        last_msg = resp["message"]
        print(f"Agent: {last_msg}")
    
    passed = True
    if expected_success and not "Transaction ID" in last_msg and not agent.session_ended:
        passed = False
    if expected_lock and ("locked" not in last_msg.lower()):
        passed = False
    if expected_zero and ("₹0" not in last_msg and "0.00" not in last_msg):
        passed = False
        
    print(f"Result: {'PASS' if passed else 'FAIL'}")
    return passed

def main():
    tests = [
        ("TEST 1: Happy Path", ["Hi", "ACC1001", "Nithin Jain", "1990-05-14", "500", "Nithin Jain", "4532015112830366", "123", "12", "2027"]),
        ("TEST 2: Locked (Wrong Case Name)", ["ACC1001", "nithin jain", "nithin jain", "nithin jain"], False, True, False),
        ("TEST 3: Locked (Secondary Fails)", ["ACC1001", "Nithin Jain", "1111", "1111", "1111"], False, True, False),
        ("TEST 4: Zero Balance", ["ACC1003", "Priya Agarwal", "[Aadhaar Redacted]"], False, False, True),
        ("TEST 5: Invalid Card (Luhn)", ["ACC1001", "Nithin Jain", "[Aadhaar Redacted]", "500", "Nithin", "1234567890123456", "123", "12", "2027"], False, False, False), # Should loop/ask again
        ("TEST 6: Expired Card", ["ACC1001", "Nithin Jain", "400001", "500", "Nithin", "4532015112830366", "123", "01", "2020"], False, False, False),
        ("TEST 7: Partial Payment", ["ACC1001", "Nithin Jain", "400001", "10", "N", "4532015112830366", "123", "12", "2030"], True, False, False),
        ("TEST 8a: Leap Year Pass", ["ACC1004", "Rahul Mehta", "1988-02-29", "1", "N", "4532015112830366", "123", "12", "2030"], True, False, False),
        ("TEST 8b: Leap Year Fail", ["ACC1004", "Rahul Mehta", "1989-02-29"], False, False, False),
        ("TEST 9: Not Found", ["ACC9999", "ACC9999", "ACC9999"], False, True, False),
        ("TEST 10: Out of Order", ["My name is Nithin Jain and account is ACC1001", "1990-05-14", "500", "Nithin Jain", "4532015112830366", "123", "12", "2027"], True, False, False)
    ]
    
    score = 0
    for t in tests:
        if run_test(t[0], t[1], *t[2:]):
            score += 1
            
    print(f"\nFinal Score: {score}/{len(tests)}")

if __name__ == "__main__":
    main()