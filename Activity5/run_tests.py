"""Run the three required Activity 5 chatbot tests and save reproducible output."""
from pathlib import Path
from rag_chatbot import AsterRAG

TESTS = [
    ("T1 General information", "What is the Display recovery runbook document about?"),
    ("T2 Recommendation", "What related documents exist for the command display reconnect freeze?"),
    ("T3 Free-form query", "After a network reconnect, the command display froze. What does the Display recovery runbook say I should review?"),
]

bot=AsterRAG()
for name, question in TESTS:
    answer, sources = bot.answer(question)
    print("=" * 84)
    print(name)
    print("QUESTION:", question)
    print("ANSWER:", answer)
    print("SOURCES:")
    for source in sources:
        print(f"  {source.id:<5} score={source.score:.4f}  {source.title}")
print("=" * 84)
