from judge import judge

BAD = [
    (
        "Failed NEFT transfers are refunded within 7 days.",
        "Failed transfers are credited back to the sender within 2 hours.",
    ),
    (
        "A bounced cheque is charged Rs 50.",
        "A bounced cheque is charged Rs 500 to the issuer, and the customer is informed by SMS.",
    ),
]

for answer, source in BAD:
    print(answer, "->", judge(answer, source))