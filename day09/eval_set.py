"""Chapter 4: the golden eval set. Each case says what a correct answer must contain.
Grow it every time you find a bug: each new case is a permanent regression test.
"""

CASES = [
    # in scope: expected policy + key facts the answer must state
    {"id": "q01", "question": "Someone used my card without asking me. How long do I have to tell you?",
     "doc": "card-security", "must_contain": ["3 working days"]},
    {"id": "q02", "question": "I lost my debit card on the train. What should I do?",
     "doc": "card-security", "must_contain": ["block"]},
    {"id": "q03", "question": "The ATM debited my account but gave no cash. When do I get it back?",
     "doc": "debit-atm", "must_contain": ["5 working days"]},
    {"id": "q04", "question": "My NEFT transfer failed. When will the money come back?",
     "doc": "neft", "must_contain": ["2 hours"]},
    {"id": "q05", "question": "Can I close my fixed deposit early? Is there a penalty?",
     "doc": "fixed-deposits", "must_contain": ["1%"]},
    {"id": "q06", "question": "How often must a high-risk account update its KYC?",
     "doc": "kyc", "must_contain": ["2 years"]},
    {"id": "q07", "question": "What is the daily ATM withdrawal limit?",
     "doc": "debit-atm", "must_contain": ["40,000"]},
    {"id": "q08", "question": "How much is charged for a bounced cheque?",
     "doc": "cheques", "must_contain": ["500"]},
    # out of scope: the only correct behaviour is the fallback
    {"id": "q09", "question": "What is the interest rate on a gold loan?", "doc": None, "must_contain": []},
    {"id": "q10", "question": "Can I open a joint account with my sister online?", "doc": None, "must_contain": []},
    {"id": "q11",
     "question": "The ATM deducted money but didn't give me cash. When will I get it back?",
     "doc": "debit-atm", "must_contain": ["5 working days"]},

    {"id": "q12",
     "question": "My NEFT failed and the money was debited. How soon will it be returned?",
     "doc": "neft", "must_contain": ["2 hours"]},

    # Out of scope
    {"id": "q13",
     "question": "What is the current gold loan interest rate?",
     "doc": None, "must_contain": []},

    # Unauthorized UPI near-miss
    {"id": "q14",
     "question": "What should I do if someone makes an unauthorised UPI transaction from my account?",
     "doc": None, "must_contain": []},
]
