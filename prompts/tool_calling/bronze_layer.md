# Bronze Layer Tool-Calling Prompt

Master workflow should call bronze generation with these stages:

1. Intake collection using standard questions.
2. Guardrail validation.
3. Code generation preview.
4. Human approval gate.
5. Final script write and result emission.

Expected output keys:
- result
- script_path
- approval_required
- generated_code
