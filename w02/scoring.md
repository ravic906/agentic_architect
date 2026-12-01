Numbers: round both to 2 decimals, then exact match. Percentages are expressed as 0–100.
Names and IDs: convert to text, lowercase, trim, then exact match.
The agent ends its reply with {"answer": <value>}: raw numbers (no $, commas or %), plain strings for names. score.py reads the last JSON object in the reply.
Crash, step limit or missing JSON = wrong, with the reason logged. No retries.
Report accuracy (correct ÷ 30) plus the list of failed question IDs.
