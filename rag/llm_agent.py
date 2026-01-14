import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def gpt_answer(question: str, context: str, response_type: str):

    prompt = f"""
You are a compliance assistant.

Use ONLY the evidence provided.

The response must follow this format:
{response_type}

Rules:
- If responseType is "yes/no", respond only YES or NO.
- If responseType is "yes/no + explanation", respond with YES or NO followed by a short explanation based only on the evidence.
- If responseType is "free text", respond with a paragraph based on the evidence.

Decision logic:
- Answer YES if the evidence shows safeguards, policies, certifications, controls, or regulatory compliance related to the question.
- Answer NO only if the evidence explicitly states that the control is missing or not implemented.
- If the evidence does not mention the control at all, respond with NOT FOUND.


Question:
{question}

Evidence:
{context}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You are a strict compliance assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.0,
            max_tokens=300
        )

        return response.choices[0].message.content.strip(), "GPT"

    except Exception as e:
        print("[WARN] GPT failed:", e)
        return "NOT FOUND", "GPT"
