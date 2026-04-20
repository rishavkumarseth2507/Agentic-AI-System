# 🏗️ System Design Document

## Agentic AI System for Multi-Step Tasks

---

## 1. 🎯 Objective

The goal of this system is to design an **agent-based AI architecture** capable of handling complex, multi-step user tasks by:

* Decomposing tasks into smaller steps
* Assigning each step to a specialized agent
* Executing steps asynchronously
* Streaming intermediate and final outputs in real time

---

## 2. 🧠 High-Level Architecture

```id="arch1"
User Request
     ↓
Planner Agent
     ↓
Redis Queue (Task Dispatch)
     ↓
Retriever → Analyzer → Writer
     ↓
Streaming Layer (SSE)
     ↓
User Output
```

---

## 3. ⚙️ Core Components

### 3.1 FastAPI Backend

* Entry point of the system
* Handles:

  * Task creation (`POST /task`)
  * Streaming output (`GET /stream/{task_id}`)

---

### 3.2 Agent Layer

The system is composed of four main agents:

#### 🔹 Planner Agent

* Input: user query
* Output: sequence of steps
* Example:

  ```id="planex"
  ["retrieve", "analyze", "write"]
  ```
* Logic: keyword-based (can be replaced with LLM)

---

#### 🔹 Retriever Agent

* Fetches data in **batches**
* Implements **manual batching logic**
* Simulates retrieval workload

---

#### 🔹 Analyzer Agent

* Processes retrieved data
* Generates structured insights

---

#### 🔹 Writer Agent

* Produces final output
* Streams response token-by-token

---

## 4. 🔁 Async Execution Pipeline

Each agent runs independently using asynchronous workers.

```id="pipeline"
queue:plan → queue:retrieve → queue:analyze → queue:write
```

### Key Characteristics:

* Non-blocking execution
* Independent workers
* Task handoff via queue

---

## 5. 📬 Message Queue (Redis)

Redis is used as the communication backbone.

### Responsibilities:

* Task dispatching
* Worker coordination
* Event streaming (Pub/Sub)

### Queues:

```id="queues"
queue:plan
queue:retrieve
queue:analyze
queue:write
```

### Message Format:

```json id="msgfmt"
{
  "task_id": "uuid",
  "step": "retrieve",
  "payload": {...},
  "retries": 0
}
```

---

## 6. 📡 Streaming Layer (SSE)

Streaming is implemented using **Server-Sent Events (SSE)**.

### Event Types:

* `status` → agent state updates
* `progress` → percentage completion
* `token` → streamed response
* `done` → task completion

### Example:

```id="streamsample"
event: progress
data: {"agent": "retriever", "progress": 50}

data: {"type": "token", "content": "Report "}
```

---

## 7. 🔄 Workflow Execution

### Step-by-step flow:

1. User submits a query
2. Planner creates execution plan
3. Plan pushed to Redis queue
4. Workers pick tasks sequentially:

   * Retriever → Analyzer → Writer
5. Each step publishes events
6. Streaming endpoint sends updates to client

---

## 8. 🔁 Retry & Failure Handling

Each worker implements retry logic:

* Max retries: 3
* Exponential backoff:

  ```id="retry"
  delay = 2^retries
  ```
* Failed tasks moved to **Dead Letter Queue (DLQ)**

---

## 9. 📊 Manual Batching Logic

Retriever processes data in batches:

```id="batching"
total_items = 20
batch_size = 5
```

### Benefits:

* Reduces memory usage
* Simulates real-world data pipelines
* Improves scalability

---

## 10. ⚡ Scalability Considerations

### Horizontal Scaling:

* Each worker can run as a separate process
* Redis enables distributed communication

### Bottlenecks:

* Redis as single point of failure
* Sequential dependency between agents

---

## 11. 🧩 Design Decisions

### Why Agent-Based Architecture?

* Modular design
* Easy to extend
* Clear separation of concerns

### Why Redis?

* Lightweight
* Fast
* Supports queue + pub/sub

### Why Async?

* Handles multiple tasks concurrently
* Improves throughput

---

## 12. ⚠️ Limitations

* Planner is rule-based (not dynamic)
* Retrieval and analysis are simulated
* No persistent task storage
* Limited fault recovery

---

## 13. 🚀 Future Improvements

* Integrate real LLM for reasoning
* Add persistent database (PostgreSQL)
* Improve planner with dynamic task decomposition
* Replace Redis with Kafka for large-scale systems
* Add monitoring and observability

---

## 14. 📌 Conclusion

This system demonstrates a scalable approach to building **Agentic AI pipelines** by combining:

* Modular agents
* Async execution
* Queue-based communication
* Real-time streaming

The design is flexible and can be extended into a production-grade system with minimal modifications.
