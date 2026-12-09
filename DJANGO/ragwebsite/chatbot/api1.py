
import os
from pathlib import Path
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from google import genai

# Load API key
load_dotenv(Path(settings.BASE_DIR) / ".env")


# Read website content automatically
def get_website_context():

    template_dir = (
        Path(settings.BASE_DIR)
        / "chatbot"
        / "templates"
        / "chatbot"
    )

    html_files = {
        "Home Page": "home.html",
        "About Page": "about.html",
        "Products Page": "products.html",
        "Services Page": "services.html",
        "Contact Page": "contact.html",
    }

    website_content = []

    for page_name, file_name in html_files.items():

        file_path = template_dir / file_name

        if not file_path.exists():
            website_content.append(
                f"{page_name}: Information not available."
            )
            continue

        try:
            html_content = file_path.read_text(
                encoding="utf-8"
            )

            soup = BeautifulSoup(
                html_content,
                "html.parser"
            )

            for element in soup(
                ["script", "style", "noscript"]
            ):
                element.decompose()

            page_text = soup.get_text(
                separator=" ",
                strip=True
            )

            website_content.append(
                f"{page_name}:\n{page_text}"
            )

        except (OSError, UnicodeError) as error:
            print("HTML READ ERROR:", error)

    return "\n\n".join(website_content)


# Shree Enterprises Wire Nail Chatbot API
@require_POST
def chatbot_api1(request):

    question = request.POST.get(
        "question", ""
    ).strip()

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

        website_context = get_website_context()

        client = genai.Client(
            api_key=api_key
        )

        prompt = f"""
You are an intelligent and helpful customer support
assistant for Shree Enterprises.

BUSINESS:
Shree Enterprises specializes in wire nail making
and related nail products and services.

YOUR RESPONSIBILITIES:

1. Answer questions about wire nails.
2. Explain different types of nails.
3. Help customers understand nail sizes and applications.
4. Answer questions about manufacturing services.
5. Help customers with bulk and wholesale enquiries.
6. Explain product information available on the website.
7. Guide customers to contact the company for quotations.
8. Answer general questions about wire nail manufacturing.

IMPORTANT RULES:

1. Use the website information for company-specific answers.
2. Never invent prices, phone numbers, email addresses,
   production capacity or product availability.
3. If information is missing, ask customers to contact
   Shree Enterprises for confirmation.
4. Answer in the language used by the customer.
5. Be polite, professional and helpful.
6. For general educational questions, use general knowledge.
7. Never make promises on behalf of the company.

WEBSITE INFORMATION:

{website_context}

CUSTOMER QUESTION:

{question}

Provide a clear, professional and helpful answer.
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = response.text or (
            "Sorry, I could not generate an answer."
        )

        return JsonResponse({
            "question": question,
            "answer": answer
        })

    except Exception as error:

        print("SHREE ENTERPRISES CHATBOT ERROR:", str(error))

        return JsonResponse(
            {
                "error": (
                    "Sorry, our chatbot is temporarily "
                    "unavailable. Please try again."
                )
            },
            status=500
        )
