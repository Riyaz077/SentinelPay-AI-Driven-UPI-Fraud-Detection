# Sample data dictionary

All rows are synthetic. `fraud_label=1` marks an injected suspicious pattern for demonstration only.

| Column | Meaning |
|---|---|
| transaction_id | Synthetic transaction reference |
| sender_id | Synthetic payer identifier |
| beneficiary_id | Synthetic payee identifier |
| amount | Amount in INR |
| timestamp | Synthetic event time |
| transaction_type | P2P, P2M or BILL |
| transaction_status | SUCCESS or FAILED |
| device_id | Synthetic device identifier |
| latitude / longitude | Synthetic Chennai-area coordinates |
| fraud_label | Synthetic binary label |
