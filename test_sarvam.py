import os
import time
from dotenv import load_dotenv
from sarvamai import SarvamAI


def main() -> None:
    load_dotenv()
    api_key = os.getenv("SARVAM_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is missing. Set it in .env before running test_sarvam.py.")

    client = SarvamAI(api_subscription_key=api_key, timeout=60.0)
    messages = [
        {
            "role": "system",
            "content": (
                "You are BhashaGuru, a friendly tutor who explains tech concepts simply "
                "in English mixed with natural Telugu (using Telugu script for Telugu words)."
            ),
        },
        {
            "role": "user",
            "content": "Explain Python decorators in 2 simple sentences with one everyday example.",
        },
    ]

    for attempt in range(3):
        try:
            response = client.chat.completions(
                model="sarvam-105b",
                messages=messages,
                temperature=0.6,
                max_tokens=500,
                reasoning_effort=None,
            )
            print(response.choices[0].message.content)
            return
        except Exception as exc:
            print(f"Attempt {attempt + 1} failed ({type(exc).__name__}).")
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


if __name__ == "__main__":
    main()
