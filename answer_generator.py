import requests
import re


LLM_URL = "http://127.0.0.1:8080/v1/chat/completions"


def extract_direct_answer(question, context):
    """
    Handles simple factual questions directly.
    This gives faster and more reliable answers for
    phone numbers, emails, CGPA, and percentages.
    """

    q = question.lower()

    # Phone number
    if any(word in q for word in [
        "phone",
        "mobile number",
        "contact number",
        "telephone"
    ]):
        patterns = [
            r"(?:phone|mobile|contact|telephone)"
            r"\s*(?:number|no|#)?"
            r"\s*[:\-]?\s*"
            r"(\+?\d[\d\s().-]{8,}\d)",

            r"(\+91[\s-]?\d{10})",

            r"\b([6-9]\d{9})\b"
        ]

        for pattern in patterns:
            match = re.search(
                pattern,
                context,
                flags=re.IGNORECASE
            )

            if match:
                return match.group(1).strip()

    # Email
    if "email" in q:
        match = re.search(
            r"\b[A-Za-z0-9._%+-]+"
            r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            context
        )

        if match:
            return match.group(0)

    # CGPA
    if "cgpa" in q:
        match = re.search(
            r"(?:CGPA|C\.G\.P\.A)"
            r"\s*[:\-]?\s*"
            r"(\d+(?:\.\d+)?)",
            context,
            flags=re.IGNORECASE
        )

        if match:
            return match.group(1)

    # Percentage
    if "percentage" in q or "percent" in q:
        match = re.search(
            r"(?:percentage|percent|score)"
            r"\s*[:\-]?\s*"
            r"(\d+(?:\.\d+)?)\s*%?",
            context,
            flags=re.IGNORECASE
        )

        if match:
            return match.group(1) + "%"

    return None


def generate_answer(question, chunks):

    if not chunks:
        return (
            "I couldn't find relevant information "
            "in the uploaded documents."
        )

    # Combine retrieved chunks
    context = "\n\n".join(chunks)

    # -----------------------------------------
    # Try simple factual extraction first
    # -----------------------------------------

    direct_answer = extract_direct_answer(
        question,
        context
    )

    if direct_answer:
        return direct_answer

    # -----------------------------------------
    # Send question + context to Qwen
    # -----------------------------------------

    prompt = f"""
You are a document question-answering assistant.

Answer the user's question using ONLY the information
provided in the document context.

Do not use outside knowledge.

Do not repeat the entire document.

Give a short, direct answer.

If the answer cannot be found in the context,
say exactly:

I couldn't find the answer in the uploaded document.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    payload = {
        "messages": [
            {
                "role": "system",
                "content": (
                    "You answer questions using only "
                    "the supplied document context."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1,
        "max_tokens": 200
    }

    try:

        response = requests.post(
            LLM_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        answer = data["choices"][0]["message"]["content"]

        answer = answer.strip()

        if not answer:
            return (
                "I couldn't find the answer "
                "in the uploaded document."
            )

        return answer

    except requests.exceptions.ConnectionError:

        return (
            "The local AI model is not running. "
            "Please start the Qwen server first."
        )

    except Exception as e:

        return f"Error generating answer: {e}"