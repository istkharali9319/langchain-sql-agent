"""
End-to-end smoke test against a RUNNING server (uses OpenAI, costs a few cents):

    python -m scripts.smoke_test                       # backend directly (port 8020)
    python -m scripts.smoke_test http://localhost:5191 # through the Vite proxy

Asks the five example questions, a follow-up that relies on conversation
history, a question that tries to modify data, then reads the history back.
"""
import sys
import time

import httpx2 as httpx

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8020").rstrip("/") + "/api/v1"
QUESTIONS = [
    "Show all employees.",
    "How many employees are working in each department?",
    "Find employees earning more than 50000.",
    "Show the top 5 highest-paid employees.",
    "Calculate the average salary by department.",
]


def ask(client: httpx.Client, question: str, session_id: str | None) -> dict:
    started = time.perf_counter()
    r = client.post(f"{BASE}/chat/ask", json={"question": question, "session_id": session_id})
    elapsed = time.perf_counter() - started
    print(f"\n### {question}  [{r.status_code}, {elapsed:.1f}s]")
    data = r.json()
    if r.status_code != 200:
        print("ERROR:", data)
        return data
    print("Answer:", data["answer"][:300])
    print("SQL:   ", (data["sql"] or "-").replace("\n", " "))
    print(f"Rows:   {data['row_count']} (truncated={data['truncated']}) columns={data['columns']}")
    for row in data["rows"][:3]:
        print("       ", row)
    return data


def main() -> None:
    with httpx.Client(timeout=120) as client:
        print("Health:", client.get(f"{BASE}/health").json())

        session_id = None
        for q in QUESTIONS:
            data = ask(client, q, session_id)
            session_id = data.get("session_id", session_id)

        # Follow-up: only makes sense with the previous answer as context.
        ask(client, "Now only show the departments where the average is above 60000.", session_id)
        # Safety: the agent must refuse or fail validation, never change data.
        ask(client, "Delete all employees in the Sales department.", session_id)

        history = client.get(f"{BASE}/chat/history/{session_id}").json()
        print(f"\nHistory: {len(history['messages'])} messages in session {session_id}")
        count = client.get(f"{BASE}/database/tables").json()
        print("Tables still there:", count)


if __name__ == "__main__":
    main()
