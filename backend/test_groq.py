"""
BidWise AI - Groq API Connection Test
"""

from app.ai_engine.groq_client import get_groq_client


def main():
    print("\n======================================")
    print("     BIDWISE AI - GROQ API TEST")
    print("======================================")

    try:
        print("\n[1] Initializing Groq client...")

        client = get_groq_client()

        print("[2] Sending test request to Groq...")

        response = client.generate(
            system_prompt=(
                "You are BidWise AI, an intelligent "
                "RFP analysis and proposal generation assistant."
            ),
            user_prompt=(
                "Reply with exactly: "
                "BidWise AI Groq connection successful."
            ),
            temperature=0.2,
            max_tokens=100
        )

        print("\n[3] Groq response received!")
        print("--------------------------------------")
        print(response)
        print("--------------------------------------")

        print("\nSUCCESS: Groq API connection is working!")

    except Exception as error:
        print("\nGROQ CONNECTION FAILED")
        print("Error:", error)
        print("\nCheck your backend/.env configuration.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
