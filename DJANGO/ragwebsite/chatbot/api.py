import os
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import render
from .rag import get_relevant_context

from dotenv import load_dotenv
from google import genai

load_dotenv()


# Website ki information chatbot ko dene ke liye
WEBSITE_CONTEXT = """
Company: Shree Enterprises
Location: Nagpur, Maharashtra, India.

Services:
- Website design and web application development.
- E-commerce websites.
- Customized software solutions.
- IT training and workshops.

Training programs:
- Python Programming.
- Full Stack Web Development using HTML, CSS, Bootstrap and Django.
- Data Science, NumPy, pandas and data visualization.
- Machine Learning.
- Generative AI, prompt engineering, LLMs and AI APIs.
- Java Programming.

Contact Information:
Phone: +91 8605028128 , +91 9075315251
Email: admin@shreeenterprises.com


Company mission:
To provide useful technology solutions and practical training
that support digital growth and skill development.

Important:
Use the contact details provided above when users ask for them.
Never invent contact numbers, email addresses, course fees,
durations or company promises. If any information is missing,
clearly tell the user that it is not available.
"""


@require_POST
def chatbot_api(request):
    question = request.POST.get("question", "").strip()

    if not question:
        return JsonResponse(
            {"error": "Please enter a question."},
            status=400
        )

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return JsonResponse(
            {"error": "Gemini API key is not configured."},
            status=500
        )

    try:
        client = genai.Client(api_key=api_key)

        prompt = f"""
You are the helpful assistant for Shree Enterprises.

shree Enterprice is wire neil production company we provide 1 to 4 inch wire neil with good quality

Answer questions about the company using the website information below.
For general educational questions, use your general knowledge.

Rules:
1. Never invent company details, prices, contact numbers or course fees.
2. Use the actual contact information provided in WEBSITE_CONTEXT.
3. If any requested company information is missing, clearly say
   that it is not available in the provided website information.
4.  For general educational questions, use your general knowledge.

WEBSITE INFORMATION:
{WEBSITE_CONTEXT}

USER QUESTION:
{question}
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = response.text or "Sorry, I could not generate an answer."

        return JsonResponse({
            "question": question,
            "answer": answer
        })

    except Exception as error:
        print("CHATBOT ERROR:", str(error))

        return JsonResponse(
            {"error": "Sorry, chatbot is temporarily unavailable. Please try again."},
            status=500
        )