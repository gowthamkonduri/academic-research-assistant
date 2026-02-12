# Clinical Research Assistant

A Retrieval-Augmented Generation (RAG) system built to efficiently query and extract insights from Multiple Sclerosis research papers. This system enables semantic search across academic literature, providing evidence based answers with source citations.


---

## Table of Contents

1. [Quick Setup](#quick-setup)
2. [Application Screenshots](#application-screenshots)
3. [Architecture Overview](#architecture-overview)
4. [Production Deployment Strategy](#production-deployment-strategy)
5. [AI-Assisted Development](#ai-assisted-development)
6. [Future Improvements](#future-improvements)
7. [Project Statistics](#project-statistics)
8. [References & Further Reading](#references--further-reading)

---

## Quick Setup

### Prerequisites

- **Python 3.12+** - [Download](https://www.python.org/downloads/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **OpenAI API Key** - [Get from OpenAI Platform](https://platform.openai.com/api-keys)
- **Pinecone API Key** - [Sign up for free tier](https://app.pinecone.io/)

---

### Setup Steps

#### 1. Configure Backend

```bash
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .
```

#### 2. Set Environment Variables

```bash
# Create .env file from template
cp .env.example .env
```

Edit `backend/.env` with your API keys:

```bash
OPENAI_API_KEY=sk-your-openai-key-here
PINECONE_API_KEY=pcsk-your-pinecone-key-here
PINECONE_INDEX_NAME=ai-assistant
PINECONE_ENV=us-east-1
```

#### 3. Add Research Documents

Place your PDF research papers in the `referenceDocuments/` folder:

```
rag-assistant/
├── referenceDocuments/
│   ├── paper1.pdf
│   ├── paper2.pdf
│   └── paper3.pdf
```

**Note:** PDFs are excluded from version control for copyright and size reasons.

#### 4. Ingest Documents (One-Time Setup)

```bash
# Backend venv must be activated
python -m ingestion.ingest_docs
```

**What this does:**
- Auto-creates Pinecone index (if needed, 60s wait)
- Extracts text from PDFs using PyMuPDF
- Splits into semantic chunks (1000 chars, 150 overlap)
- Generates embeddings in batches (10 chunks/API call)
- Uploads to Pinecone vector database

**Expected output:**

```
 Creating index 'ai-assistant'...
 Waiting 60 seconds for index initialization...
Index created and ready!
Scanning directory: /path/to/referenceDocuments
Found 14 PDFs. Starting text extraction.
Processing file: paper1.pdf (Pages: 12)
...
Extraction complete. Total chunks to ingest: 1051
Batch 1/106: Upserted 10 chunks.
...
Ingestion process finished. Total documents indexed: 14
```

**Time:** ~3-4 minutes for 14 PDFs (including index creation)

#### 5. Start Backend

```bash
# In backend/ with venv activated
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**Backend running:** http://localhost:8000

#### 6. Start Frontend

**Open a new terminal:**

```bash
cd frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

**Frontend running:** http://localhost:5173

---

### Verification

#### Test Backend Health

```bash
curl http://localhost:8000/health
# Expected: {"status":"ok","env":"local","version":"1.0"}
```

#### Access API Documentation

Visit: http://localhost:8000/docs (Swagger UI)

#### Open Application

Visit: http://localhost:5173

**Try a query:**
- "What is Multiple Sclerosis?"
- "What are the symptoms of MS?"
- "How does MS affect mobility?"

---

### Docker Alternative (Simplified Setup)

If you prefer using Docker instead of local setup:

#### Prerequisites

- **Docker Desktop** - [Install here](https://docs.docker.com/get-docker/)
- **OpenAI & Pinecone API Keys** (same as above)

#### Steps

**1. Configure environment:**

```bash
# From project root - Docker Compose reads .env from here
cp backend/.env.example .env
# Edit .env with your API keys
```

> **Important:** The `.env` file must be in the **project root** (same folder as `docker-compose.yml`) for Docker Compose to pick it up. The `backend/.env` is used for local development only.

**2. Add PDFs to `referenceDocuments/` folder**

**3. Ingest documents (one-time):**

```bash
# You still need to run ingestion locally before Docker
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python -m ingestion.ingest_docs
```

**4. Start application:**

```bash
# From project root
docker-compose up --build
```

**5. Access:**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/docs

**Stop:**

```bash
docker-compose down
```

---

### Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'fitz'` | Run `pip install -e .` in backend/ |
| `Pinecone connection failed` | Verify `PINECONE_API_KEY` in `.env` |
| `OpenAI API error: 401` | Check `OPENAI_API_KEY` is valid and has credits |
| `CORS error in browser` | Ensure backend runs on port 8000 |
| Frontend shows "Connection failed" | Verify backend: `curl http://localhost:8000/health` |
| `OpenAI embedding API: 400 (8192 tokens)` | Batch size is already optimized to 10. Check PDF content. |

---

### Stopping the Application

```bash
# Stop backend: Ctrl+C in backend terminal
# Stop frontend: Ctrl+C in frontend terminal

# Deactivate Python environment
deactivate
```

---

### Re-running After Initial Setup

```bash
# Terminal 1 - Backend
cd backend
source .venv/bin/activate
uvicorn api.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

**No need to re-ingest documents unless you add new PDFs!**

---

## Application Screenshots

### Landing Page
![Landing Page](screenshots/01-landing-page.png)
*Clean Material-UI chat interface ready for MS research queries*

### Successful Query with Citations
![Successful Query](screenshots/02-successful-query.png)
*Example: "What is MS?" - The system retrieves relevant chunks and provides a comprehensive answer with source citations including document name and page numbers*

### Refusal Mechanism
![Refusal Example](screenshots/03-refusal-example.png)
*Example: "Do you know about LLM's?" - The system correctly refuses to answer questions outside the MS research domain, demonstrating the two-layer filtering (threshold check + GPT content validation) with no citations displayed*

---

## Architecture Overview

### Technology Stack Choices

**Frontend: React + Material-UI**

I chose React with Material-UI for creating the chatbot appearance on the UI since we do not have major pages or navigations besides a single screen. Material-UI provided ready-to-use chat components that fit the conversational interface perfectly.

**Backend: Python + FastAPI**

I decided to go with Python and FastAPI for speed and ease of development when dealing with latest advanced RAG and LLM models. The community support is great, and FastAPI's automatic API documentation made testing much easier during development.

**Use Case: Multiple Sclerosis Research**

For the RAG implementation, I decided to create a chatbot which would take Multiple Sclerosis related documents and allow users to search on top of them. During my MSc dissertation I worked on MS analysis, so I considered these documents for my use case, choosing Option 1 from the given assignment.

---

### Development Journey & Key Decisions

**Initial Implementation (PyPDF + Fixed-Size Chunking)**

I initially started with PyPDF library using fixed-size chunking for processing PDFs. For this implementation, I decided to use **Pinecone as my Vector Database** and **OpenAI for querying**. I chose Pinecone because it has a free tier limit which is suitable for this use case, and it's a popular vector database with good documentation.

After implementing the initial version, I was not very happy with the output answers. I could see the quality of output was not that great when asking questions related to the documents - the similarity scores for relevant keywords from the docs were very low even for known terms.

**GPT Prompt Engineering**

During initial implementation, I initially did not mention any prompt for the GPT model, so when I entered "Hello", it used to reply with pre-trained generic answers. To confine the scope to the current documents, I added system instructions for OpenAI, and handled sending empty citations with `refused=True` flag to show/hide citations in the UI. I also set predefined text for "context not found" responses depending on the similarity threshold.

**Switching to Better Libraries (PyMuPDF + Semantic Chunking)**

After completing one full flow, I explored better libraries to improve the PDF processing and chunking. I switched from PyPDF to **PyMuPDF** for better text extraction quality. PyMuPDF handles complex PDF layouts and formatting much better, which was crucial for extracting clean text from academic papers.

I also explored better chunking algorithms and decided to move to **semantic chunking with LangChain's RecursiveCharacterTextSplitter**, which is proven to be the best approach for academic research papers. The advantage of semantic chunking over fixed-size is that it preserves sentence and paragraph boundaries, avoiding mid-sentence cuts that could break context. I configured it with:
- **1000 character chunks** - balancing context size with retrieval precision
- **150 character overlap** - ensuring context continuity between chunks so no information is lost at boundaries

**Embedding Model Selection**

For converting text to vectors, I chose OpenAI's **text-embedding-3-small** model considering cost effectiveness. This model provides 1536-dimensional embeddings which is sufficient for this use case, while being significantly cheaper than the larger text-embedding-3-large model (3072 dimensions). For an academic research assistant with limited budget, the small model offered the right balance between quality and cost.

**Batch Optimization**

Initially, I was making one OpenAI API call per chunk during ingestion, which was expensive and slow. I then realized I could batch 10 chunks together in a single embedding call. This reduced my API costs significantly and sped up the ingestion process (from 1000 API calls to just 100 calls for 1000 chunks).

I had to tune the batch size carefully - I started with 100 chunks per batch but hit OpenAI's token limit (8192 tokens). After testing, I settled on **10 chunks per batch** as a safe margin.

**Similarity Threshold Tuning**

Through testing different queries, I tuned the relevance threshold from the initial 0.4 to **0.45**. This prevented low-confidence answers from being presented to users. If the similarity score is below this threshold, the system returns a "context not found" message instead of hallucinating an answer. It's worth noting that the threshold was also influenced by PDF extraction limitations - the current text-only approach misses images and tables, which affects chunk quality and similarity scores.

**Retrieval Configuration**

I set the system to retrieve **top 4 chunks** for each query. This was a balance between providing enough context for GPT to answer comprehensively while avoiding token limit issues and keeping response times fast. Too many chunks would slow down generation and potentially confuse the model with irrelevant information.

**GPT Temperature Setting**

I configured GPT with **temperature=0.0** to ensure deterministic and factual responses. With temperature at 0, the model always picks the most likely next token, which reduces creativity but increases consistency and accuracy - critical for a research assistant where factual correctness matters more than varied phrasing.

**Pinecone Index Auto-Creation**

Initially, I was creating the Pinecone index manually through the Pinecone web console before running ingestion. This was inconvenient because it required extra manual steps and made the setup process less streamlined. I decided to implement auto-creation logic directly in the ingestion script itself.

Now the script checks if the index exists, and if not, automatically creates it with the correct configuration (1536 dimensions, cosine metric, serverless on AWS us-east-1) and waits 60 seconds for initialization. This made the setup process much smoother - users can just run the ingestion script without worrying about pre-creating infrastructure.

**Observability & Debugging**

To make debugging easier during development, I implemented **request ID tracking** using UUID. Each query gets a unique ID that's logged throughout the pipeline, making it easy to trace issues. I also added **Prometheus monitoring** to the FastAPI app for tracking metrics like response times and error rates, which would be useful for production deployments.

**Bug Fix: Citations Display Issue**

I discovered a bug where citations were showing even when GPT returned "I do not have enough information" responses. The issue was that vector similarity passed the threshold (≥0.45), but GPT internally refused based on content quality. I debugged this by implementing proper handling of the `refused` flag throughout the pipeline.

---

### System Architecture

The system follows a **three-stage pipeline**:

```
┌─────────────────────────────────────────────────────────────────────┐
│                    STAGE 1: INGESTION (One-time)                    │
└─────────────────────────────────────────────────────────────────────┘

PDFs → PyMuPDF Extraction → LangChain Semantic Chunking
  → OpenAI text-embedding-3-small (Batched: 10 chunks/call)
  → Pinecone Storage (1536-dim vectors, cosine similarity)


┌─────────────────────────────────────────────────────────────────────┐
│                    STAGE 2: RETRIEVAL (Real-time)                   │
└─────────────────────────────────────────────────────────────────────┘

User Query → OpenAI text-embedding-3-small (1536-dim vector)
  → Pinecone Similarity Search (cosine) → Top 4 Chunks
  → Threshold Check (≥0.45)


┌─────────────────────────────────────────────────────────────────────┐
│                    STAGE 3: GENERATION (Real-time)                  │
└─────────────────────────────────────────────────────────────────────┘

Retrieved Chunks + System Prompt → GPT-3.5-turbo (temp=0.0)
  → Answer + Citations
```

**Why These Choices:**

- **Pinecone:** Free tier (1 serverless index) suitable for this use case, popular vector database with good community support. I deployed on AWS us-east-1 region for lower latency.
- **GPT-3.5-turbo:** Considering cost constraints, I used GPT-3.5-turbo. Better output can be obtained if we go for higher models like GPT-4 when building enterprise large-scale applications, but for this academic research use case, GPT-3.5 provided sufficient quality at much lower cost.
- **Cosine Similarity:** Ideal for text analysis and semantic search. It captures the meaning and orientation of vectors rather than exact word matches, which is perfect for finding semantically similar content even when different terminology is used.
- **Docker:** Industry standard for deployments that provides ease of running the image while avoiding system dependencies. Makes it simple for anyone to run the application without worrying about Python versions or library conflicts.

---

### Core Components

**Backend Modules:**
- `api/main.py` - FastAPI endpoints, request orchestration with dependency injection
- `retrieval/pinecone_client.py` - Singleton pattern for Pinecone connections
- `retrieval/openai_embed.py` - Polymorphic embedding function (handles single/batch inputs)
- `generation/generate_answer.py` - GPT answer synthesis with temperature=0.0 for factual responses
- `common/settings.py` - Centralized configuration using Pydantic
- `ingestion/ingest_docs.py` - One-time pipeline with auto-index creation

**Frontend (React):**
- Chat-style interface with message bubbles
- Citation display with source deduplication
- Auto-scroll and loading states
- Error handling for refused queries

---

## Production Deployment Strategy

The current implementation works well for the assignment use case with Docker providing easy local deployment. However, if I were to deploy this to production at enterprise scale, here's what I would implement:

### **Current State**

The application currently uses:
- Docker Compose for local deployment
- Environment variables via `.env` files
- Basic logging and monitoring setup with Prometheus
- No authentication or rate limiting

This is sufficient for a personal research assistant or prototype, but production deployment would require significant enhancements.

---

### **Infrastructure & Scalability**

**Container Orchestration:**
I would move from Docker Compose to **Kubernetes (EKS or GKE)** for production. Kubernetes provides automatic scaling, self-healing, and rolling updates. I would configure:
- **Horizontal Pod Autoscaling** - automatically scale backend pods based on CPU/memory usage
- **Load Balancer** - distribute traffic across multiple backend instances
- **Service Mesh (Istio)** - for advanced traffic management and observability

**Caching Layer:**
To reduce OpenAI API costs and improve response times, I would add **Redis** for caching:
- Cache query embeddings for frequently asked questions
- Cache GPT responses for identical queries
- Set TTL (time-to-live) based on how often documents are updated

**CDN for Frontend:**
Deploy the React frontend to a CDN like **Cloudflare or AWS CloudFront** for faster global access and reduced server load.

---

### **Security Enhancements**

**API Authentication:**
Currently, the API is completely open. For production, I would implement:
- **JWT-based authentication** - users need to authenticate before querying
- **API keys** - for programmatic access
- **OAuth 2.0** - for integration with existing identity providers (Google, Microsoft)

**Rate Limiting:**
Implement rate limiting to prevent abuse and manage costs:
- Per-user limits (e.g., 100 queries/hour)
- Per-IP limits for unauthenticated requests
- Use Redis for distributed rate limiting across multiple instances

**Security Best Practices:**
- **HTTPS only** - enforce TLS encryption for all traffic
- **Secrets management** - use AWS Secrets Manager or HashiCorp Vault instead of `.env` files
- **Input validation** - sanitize all user inputs to prevent injection attacks
- **CORS policies** - restrict allowed origins to specific domains (currently set to "*")
- **API Gateway** - AWS API Gateway or Kong for centralized security policies

---

### **Monitoring & Observability**

**Centralized Logging:**
I would implement the **ELK Stack (Elasticsearch, Logstash, Kibana)** or **Loki + Grafana**:
- Aggregate logs from all backend instances
- Searchable logs with request IDs for debugging
- Log retention policies for compliance

**Metrics & Dashboards:**
Expand Prometheus monitoring with:
- **Grafana dashboards** - visualize response times, error rates, throughput
- **Custom metrics** - track embedding costs, cache hit rates, relevance scores
- **Business metrics** - queries per user, popular questions, refused query rates

**Alerting:**
Set up alerts using **PagerDuty** or **Opsgenie**:
- Alert on high error rates (>5% 5xx errors)
- Alert on slow response times (p95 > 5 seconds)
- Alert on OpenAI API failures
- Alert on Pinecone connection issues

**Application Performance Monitoring (APM):**
Use **DataDog** or **New Relic** to trace requests across the entire pipeline and identify bottlenecks.

---

### **Testing & Quality Assurance**

Given more time, I would implement comprehensive testing:

**Unit Tests:**
- Test individual functions (embed_text, generate_answer, query_pinecone_index)
- Mock external API calls (OpenAI, Pinecone)
- Aim for >80% code coverage

**Integration Tests:**
- Test the full ingestion pipeline
- Test the full query pipeline
- Verify error handling for API failures

**End-to-End Tests:**
- Automated tests using Playwright or Cypress
- Test user workflows from frontend to backend
- Verify citation accuracy and response quality

**Load Testing:**
- Use **Locust** or **k6** to simulate high traffic
- Identify breaking points and optimize accordingly
- Test auto-scaling behavior under load

---

### **CI/CD Pipeline**

I would set up **GitHub Actions** for automated deployments:

```yaml
Workflow:
1. On push to main:
   - Run linters (ruff, eslint)
   - Run unit tests
   - Run integration tests
   - Build Docker images
   - Push to container registry

2. On tag (e.g., v1.0.0):
   - Run full test suite
   - Deploy to staging environment
   - Run smoke tests
   - Deploy to production (with approval)
   - Monitor rollout
```

**Deployment Strategy:**
- **Blue-Green deployment** - maintain two identical environments, switch traffic after validation
- **Canary releases** - gradually roll out to 10% → 50% → 100% of users
- **Automatic rollback** - revert if error rates spike

---

### **Data Management & Reliability**

**Backup Strategy:**
- **Pinecone index backups** - periodic snapshots of vector data
- **Document versioning** - track which PDF versions were ingested
- **Disaster recovery plan** - procedures for data loss scenarios

**Database Considerations:**
For production, I might add a **PostgreSQL database** to store:
- User query history
- Feedback on answer quality (thumbs up/down)
- Analytics data
- User preferences and settings

**Graceful Degradation:**
Implement fallback mechanisms:
- If OpenAI is down, return cached responses for known queries
- If Pinecone is down, display a maintenance message
- Circuit breaker pattern to prevent cascading failures

---

### **Cost Optimization**

**OpenAI API Cost Management:**
- Implement query caching to reduce duplicate API calls
- Monitor daily spend and set budget alerts
- Consider switching to GPT-4-turbo or GPT-4o-mini for better cost/quality balance
- Batch similar queries when possible

**Infrastructure Costs:**
- Use spot instances for non-critical workloads
- Auto-scale down during off-peak hours
- Monitor Pinecone usage and optimize index size

---

### **Compliance & Legal**

For enterprise deployment, I would need to consider:
- **Data privacy** - GDPR/CCPA compliance for user queries
- **Content licensing** - ensure PDFs can legally be indexed and queried
- **Terms of Service** - clear usage policies for users
- **Audit logging** - track who accessed what data and when

---

### **Summary**

The current implementation is suitable for personal use and demonstration purposes. For production deployment, the key priorities would be:

1. **Security** - Authentication, rate limiting, secrets management
2. **Reliability** - Auto-scaling, load balancing, graceful degradation
3. **Observability** - Comprehensive logging, metrics, alerting
4. **Testing** - Automated test suite with >80% coverage
5. **CI/CD** - Automated deployments with rollback capabilities

These enhancements would transform the application from a prototype into a production-ready system capable of serving thousands of users reliably and securely.

---

## AI-Assisted Development

I used AI assistance to research design patterns, compare libraries, verify syntax, and debug errors. For example, AI helped me understand the trade-offs between chunking strategies and why PyMuPDF handles academic PDFs better than PyPDF.

All architectural decisions were based on my own testing and iteration, the relevance threshold of 0.45, the batch size of 10, and the switch from PyPDF to PyMuPDF all came from observing real results, not AI recommendations. I reviewed and understood every piece of code before using it, and added comments that reflect my own reasoning.

AI saved time on documentation and debugging, but the system design and problem-solving were my own.

---

## Future Improvements

Given more time and resources, here are enhancements I would implement:

### **Advanced RAG Techniques**

**Query Expansion:**
Currently, the system uses the user's query directly. I would implement query expansion where the system generates multiple variations of the query to improve retrieval. For example, "What causes MS?" could expand to "What are the causes of Multiple Sclerosis?" and "MS etiology and risk factors."

**Hypothetical Document Embeddings (HyDE):**
Instead of embedding the query directly, I would use GPT to generate a hypothetical answer first, then embed that answer to find similar content. This often retrieves more relevant chunks because it bridges the semantic gap between questions and answers.

**Reranking:**
After initial retrieval, I would add a reranking step using a cross-encoder model (like Cohere's rerank API) to reorder results based on actual relevance to the query, not just embedding similarity.

**Multi-Query Retrieval:**
Generate multiple sub-queries from the user's question and retrieve chunks for each, then combine results. This improves recall for complex questions.

**Conversational Memory:**
Currently, each query is independent with no memory of previous questions. I would implement conversation history tracking where the system remembers previous questions and answers within a session. This would allow users to ask natural follow-up questions like "What about the treatment options?" after asking "What are MS symptoms?" without repeating context. The implementation would:
- Store conversation history in the backend (or client-side for privacy)
- Include previous Q&A pairs in the GPT context window
- Use conversation summarization for long sessions to avoid token limits
- Add metadata to embeddings to include conversation context for better retrieval

This would make the interaction feel more natural and reduce the need for users to repeat information, significantly improving user experience for research sessions.

### **Better PDF Handling**

**Limitations of Current Text-Only Extraction:**

The current implementation uses PyMuPDF for text-only extraction, which misses important information in images, tables, and complex layouts. This affects the quality of chunks and their embeddings, which in turn impacts similarity scores during retrieval. The 0.45 threshold I settled on was partly influenced by these extraction limitations - with better PDF processing (OCR for images, proper table parsing), I would likely see higher similarity scores for relevant content and could potentially raise the threshold to 0.5 or higher for even better quality control.

**Table Extraction:**
Academic papers often have critical data in tables. I would add table detection and extraction using libraries like Camelot or pdfplumber, preserving table structure in the embeddings.

**Image & Figure OCR:**
Important information can be in figures, charts, and diagrams. I would use OCR (Tesseract or cloud services) to extract text from images within PDFs.

**Multi-Column Layout:**
Some PDFs have complex layouts that PyMuPDF doesn't handle perfectly. I would implement layout analysis to correctly order text from multi-column pages.

**Citation Parsing:**
Extract and preserve citation relationships between papers to provide "related papers" suggestions.

### **User Features**

**Query History:**
Store past queries and responses so users can review previous research sessions. Add search functionality to find past Q&A pairs.

**Document Upload via UI:**
Allow users to upload PDFs directly through the web interface instead of requiring terminal access. Add progress tracking for ingestion.

**Saved Searches & Collections:**
Let users save frequently asked questions or organize documents into topic-based collections.

**Feedback Loop:**
Add thumbs up/down buttons on responses. Use this feedback to:
- Track which responses are helpful
- Fine-tune the relevance threshold
- Identify areas where the system performs poorly

**Export Functionality:**
Allow users to export Q&A sessions as PDF reports with proper citations for use in research papers.

### **Performance Enhancements**

**Response Caching:**
Implement Redis caching for identical or very similar queries. This would significantly reduce OpenAI API costs and improve response times for common questions.

**Streaming Responses:**
Use OpenAI's streaming API to show the answer as it's generated rather than waiting for the complete response. This improves perceived performance.

**Async Processing:**
Convert the backend to fully async (async/await) to handle multiple concurrent requests more efficiently.

**Query Optimization:**
Implement semantic caching where similar (not just identical) queries retrieve cached responses.

### **Multi-Language Support**

**Language Detection:**
Automatically detect query language and respond accordingly.

**Multilingual Embeddings:**
Support papers in multiple languages using multilingual embedding models.

**Translation:**
Translate answers to the user's preferred language while keeping citations in the original language.

### **Evaluation & Metrics**

**RAG Evaluation (RAGAS):**
Implement RAGAS framework to automatically evaluate:
- **Faithfulness** - does the answer stick to retrieved context?
- **Answer relevance** - does it actually answer the question?
- **Context precision** - are retrieved chunks relevant?
- **Context recall** - did we retrieve all relevant chunks?

**A/B Testing:**
Test different configurations (embedding models, chunk sizes, retrieval strategies) and measure which performs better.

**Analytics Dashboard:**
Track metrics like:
- Most common queries
- Average confidence scores
- Refused query rate
- API costs per query
- Response time percentiles

### **Domain Specialization**

**Fine-Tuned Embeddings:**
Train a custom embedding model on medical/MS terminology to improve retrieval of domain-specific concepts.

**Medical Entity Recognition:**
Extract and index medical entities (diseases, treatments, symptoms) using models like BioBERT or SciSpacy.

**Custom Prompts per Topic:**
Detect query topics and use specialized system prompts (e.g., different prompts for symptoms vs. treatments).

### **UI/UX Enhancements**

**Dark Mode:**
Add theme switching for better accessibility.

**Mobile Responsive:**
Optimize the interface for mobile devices.

**Better Citation Formatting:**
Show citations in academic format (APA, MLA) with clickable page references.

**Visual Feedback:**
Show which chunks GPT is using in real-time, highlight relevant passages in the source PDFs.

---

## Project Statistics

**Cost Estimates (per 1000 queries):**
- OpenAI embeddings: ~$0.01 (text-embedding-3-small)
- OpenAI generation: ~$0.50-1.00 (GPT-3.5-turbo)
- Pinecone: Free tier (sufficient for demo)
- Total: ~$0.51-1.01 per 1000 queries

---

## References & Further Reading

Articles and resources I referenced while building this system:

- [Step-by-Step: Building a RAG Chatbot](https://coralogix.com/ai-blog/step-by-step-building-a-rag-chatbot-with-minor-hallucinations/) - Core RAG components, common hallucination pitfalls, and hybrid search strategies
- [RAG in Production: Deployment Strategies](https://coralogix.com/ai-blog/rag-in-production-deployment-strategies-and-practical-considerations/) - Practical considerations for scaling RAG systems to production
- [Essential Chunking Techniques for LLM Applications](https://machinelearningmastery.com/essential-chunking-techniques-for-building-better-llm-applications/) - Comparison of chunking strategies including fixed-size vs semantic chunking

---
