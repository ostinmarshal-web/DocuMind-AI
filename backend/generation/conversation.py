
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()


class ConversationManager:

    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0
        )

        self.chat_history = []

    def rewrite_question(self, question: str):

        if not self.chat_history:
            return question

        history = ""

        for message in self.chat_history:
            history += f"{message['role']}: {message['content']}\n"

        prompt = f"""
You are a question-rewriting assistant.

Rewrite the user's latest question into a standalone search query
using the previous conversation for context.

Rules:
1. Preserve the original meaning.
2. Resolve references such as "it", "that project", and "the first one".
3. Do not answer the question.
4. If the question is already standalone, keep its meaning unchanged.
5. Return only the rewritten question.

Previous Conversation:
{history}

Latest Question:
{question}

Standalone Search Query:
"""

        response = self.llm.invoke(prompt)

        return response.content.strip()

    def generate_response(self, question: str, context: str):

        history = ""

        for message in self.chat_history:
            history += f"{message['role']}: {message['content']}\n"

        prompt = f"""
You are DocuMind AI, a document-based conversational assistant.

Answer using only the information in the retrieved document context
and relevant previous conversation.

If the answer is unavailable, say:
"I couldn't find this information in the uploaded documents."

Previous Conversation:
{history}

Retrieved Context:
{context}

Current Question:
{question}

Answer:
"""

        response = self.llm.invoke(prompt)
        answer = response.content

        self.chat_history.append({
            "role": "user",
            "content": question
        })

        self.chat_history.append({
            "role": "assistant",
            "content": answer
        })

        return answer

    def clear_history(self):
        self.chat_history = []
