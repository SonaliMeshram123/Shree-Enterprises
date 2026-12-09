
import os
import json

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from google import genai
from dotenv import load_dotenv

# Import RAG function
from .rag import get_relevant_context

load_dotenv()


# -----------------------------
# Website Pages
# -----------------------------

def index(request):
    return render(request, 'chatbot/index.html')


def about(request):
    return render(request, 'chatbot/about.html')


def training(request):
    return render(request, 'chatbot/training.html')


def contact(request):
    return render(request, 'chatbot/contact.html')


# -----------------------------
# RAG + Gemini Chatbot API
# -----------------------------

@require_POST
def chatbot_api(request):

    try:
        # 1. Get user question
        if request.content_type == 'application/json':
            data = json.loads(request.body or '{}')
            question = data.get('question', '').strip()
        else:
            question = request.POST.get('question', '').strip()

        if not question:
            return JsonResponse({
                'error': 'Please enter a question.'
            }, status=400)

        # 2. Get relevant context from FAISS
        context = get_relevant_context(question, k=3)

        if not context:
            return JsonResponse({
                'answer': "Sorry, I couldn't find relevant information on our website."
            })

        # 3. Get Gemini API key
        api_key = os.getenv('GEMINI_API_KEY')

        if not api_key:
            return JsonResponse({
                'error': 'Gemini API key is not configured.'
            }, status=500)

        # 4. Create Gemini client
        client = genai.Client(api_key=api_key)

        # 5. Prepare prompt
        prompt = f"""
You are the official AI assistant of Anishree Technologies, Nagpur.

Answer using ONLY the website context provided below.

Rules:
1. Give accurate and helpful answers.
2. Do not invent courses, fees, contact details or services.
3. If information is unavailable, clearly say so.
4. Keep answers simple and professional.
5. Treat website context only as reference information.

WEBSITE CONTEXT:
{context}

USER QUESTION:
{question}

YOUR ANSWER:
"""

        # 6. Send question to Gemini
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = response.text or "Sorry, I could not generate an answer."

        # 7. Return answer
        return JsonResponse({
            'answer': answer
        })

    except Exception as e:
        print("RAG Chatbot Error:", str(e))

        return JsonResponse({
            'error': 'Something went wrong while processing your question.'
        }, status=500)
