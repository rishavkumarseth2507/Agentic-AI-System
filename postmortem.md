# 🧾 Postmortem Document

## Agentic AI System for Multi-Step Tasks

---

## 1. 🎯 Overview

This document reflects on the development of the Agentic AI System, focusing on:

* A key scaling issue encountered
* A design decision that could be improved
* Trade-offs made during development

The goal is to critically evaluate the system beyond implementation.

---

## 2. ⚠️ Scaling Issue Encountered

### ❌ Problem: Redis Pub/Sub does not support message replay

During testing, a major issue was observed:

* When the client connected **late** to the streaming endpoint
* It **missed all previously published events**
* Result: blank output or incomplete stream

### Why this happens:

Redis Pub/Sub is **real-time only**:

* It does not store messages
* It only delivers events to active subscribers

### Impact:

* Poor user experience
* Inconsistent streaming behavior
* Difficult debugging during development

---

### ✅ Solution Implemented

To fix this:

* Added a **history buffer using Redis Lists**
* Every event is:

  * Published via Pub/Sub (real-time)
  * Stored in Redis (`history:{task_id}`)

### Result:

* Late subscribers can replay previous events
* Streaming becomes consistent and reliable

---

## 3. 🔄 Design Decision to Change

### ❌ Current Design:

Planner Agent uses **rule-based logic**:

```text
if "analyze" in query → retrieve → analyze → write
```

### Limitation:

* Not flexible
* Cannot handle complex or ambiguous queries
* Hardcoded logic reduces system intelligence

---

### ✅ Proposed Improvement:

Replace rule-based planner with an **LLM-based planner**:

* Input: user query
* Output: dynamic execution plan

Example:

```text
["search", "summarize", "compare", "write"]
```

### Benefit:

* More intelligent task decomposition
* Handles diverse real-world queries
* Improves system adaptability

---

## 4. ⚖️ Trade-offs Made During Development

### Trade-off 1: Simulated Agents vs Real AI Models

* **Chosen:** Simulated outputs
* **Alternative:** Real LLM integration

#### Reason:

* Focus was on **system design and orchestration**
* Reduced dependency complexity
* Faster development and debugging

#### Impact:

* System is not truly AI-driven yet
* But architecture is **LLM-ready**

---

### Trade-off 2: Redis vs Advanced Message Queues

* **Chosen:** Redis
* **Alternative:** Kafka / RabbitMQ

#### Reason:

* Simpler setup
* Lightweight and fast
* Supports both queue and pub/sub

#### Impact:

* Limited scalability for very large systems
* Single point of failure

---

### Trade-off 3: Single-Process Workers

* **Chosen:** Workers run in same FastAPI process
* **Alternative:** Distributed worker services

#### Reason:

* Easier to implement and debug
* Suitable for prototype/demo

#### Impact:

* Not production scalable
* Limited fault isolation

---

### Trade-off 4: SSE vs WebSockets

* **Chosen:** Server-Sent Events (SSE)
* **Alternative:** WebSockets

#### Reason:

* Simpler implementation
* One-way streaming sufficient for this use case

#### Impact:

* No bidirectional communication
* Limited interactivity

---

## 5. 📊 Lessons Learned

* Real-time systems require **state persistence**
* Async systems need careful **event timing handling**
* Queue-based architectures improve modularity
* Streaming APIs behave differently from normal APIs
* Simple prototypes can still demonstrate complex system design

---

## 6. 🚀 Future Improvements

* Replace planner with LLM-based reasoning
* Add persistent task tracking (database)
* Use distributed workers (Celery / Kafka)
* Improve fault tolerance and monitoring
* Add frontend UI for better visualization

---

## 7. 🧠 Final Reflection

This project demonstrates that:

* Building an **Agentic AI system** is more about **orchestration than models**
* Proper system design enables scalability and flexibility
* Even a simulated pipeline can effectively represent real-world architectures

The system is designed to be **extensible**, allowing seamless integration of advanced AI models in future iterations.
