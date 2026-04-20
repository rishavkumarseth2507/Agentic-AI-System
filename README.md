# 🧠 Agentic AI System for Multi-Step Tasks

An asynchronous, agent-based AI system that processes complex user tasks by decomposing them into multiple steps and coordinating specialized agents through a queue-driven pipeline

---
## 🚀 Overview

This project demonstrates an Agentic AI architecture where a single user query is:

1. Accepted as input
2. Broken down into multiple steps
3. Assigned to specialized agents
4. Processed asynchronously using a queue
5. Streamed back to the user in real time

The system focuses on orchestration, scalability, and real-time feedback, rather than relying on a single monolithic model.

----
## ⚙️ System Architecture

The system follows a modular agent-based pipeline:

User → Planner → Retriever → Analyzer → Writer → Stream Output
🔹 Agents
- Planner Agent
    - Breaks user query into steps
    - Example: retrieve → analyze → write
- Retriever Agent
    - Fetches data in batches
    - Demonstrates manual batching logic
- Analyzer Agent
    - Processes retrieved data
    - Generates structured insights
- Writer Agent
    - Produces final response
    - Streams output token-by-token

----
## 🔁 Async Pipeline & Queue
- Uses Redis as a message queue
- Each step is executed by a separate worker
- Workers communicate via queues:
    - queue:plan
    - queue:retrieve
    - queue:analyze
    - queue:write

----
## 📡 Streaming (Real-Time Output)
- Implemented using Server-Sent Events (SSE)
- Output is streamed as:
    - status updates
    - progress updates
    - token-level response

---
## 🧩 Features

    ✔ Agent-based architecture
    ✔ Async execution pipeline
    ✔ Queue-based communication (Redis)
    ✔ Manual batching logic
    ✔ Retry & failure handling
    ✔ Real-time streaming responses
    ✔ Multi-step task execution

----
## 🛠️ Tech Stack
Backend: FastAPI
Queue: Redis
Async: asyncio
Streaming: SSE (StreamingResponse)
Language: Python

---
## 📦 Project Structure
```bash
agentic-ai-system/
│
├── app/
│   ├── main.py
│   ├── agents.py
│   ├── queue_manager.py
│   └── workers.py
│
├── requirements.txt
├── README.md
├── system_design.md
├── postmortem.md
```

-----
## ▶️ How to Run
1. Install dependencies
```bash
pip install -r requirements.txt
```

2. Start Redis
```bash
cd C:\redis
.\redis-server.exe
```

3. Run FastAPI server
```bash
uvicorn app.main:app --reload
```

4. Open API Docs
```bash
http://127.0.0.1:8000/docs
```

----
## 🧪 Example Usage
Create Task
```bash
POST /task
{
  "query": "Analyze electric vehicle market trends"
}
```
Stream Output
```bash
GET /stream/{task_id}
```
----
## 📌 Sample Output
event: status → planner building plan  
event: progress → retriever batching  
event: progress → analyzer complete  
data: token → streamed response  
event: done → task completed  

----
## ⚠️ Note on LLM Usage

This implementation focuses on agent orchestration and system design.

- Output generation is currently simulated
- The architecture is LLM-ready
- Can easily integrate:
    - OpenAI GPT
    - Groq LLaMA
    - Google Gemini

-----
## 📊 Evaluation Highlights
- Clear agent boundaries
- Async orchestration
- Queue-based communication
- Streaming responses
- Fault tolerance with retries

----
## 🧠 Future Improvements
- Integrate real LLM for response generation
- Add persistent task tracking
- Improve planner with dynamic reasoning
- Replace mock retrieval with real data sources

-----

## 👨‍💻 Author

Rishav Kumar
MSc Mathematics & Scientific Computing, MNNIT Allahabad
Aspiring AI/ML & LLM Engineer


⭐ If you found this useful
Give a ⭐ to the repository!
