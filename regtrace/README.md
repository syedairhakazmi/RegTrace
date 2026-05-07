# RegTrace — Multi-Agent Regulatory Compliance Platform

A 4-agent LangGraph pipeline that analyses regulatory PDFs and generates compliance memos.

## Agents
1. **Planning Agent** — breaks user query into tasks (Groq / LLaMA 3, free)
2. **Tool-Calling Agent** — runs PDF parser, RAG search, web search, obligation extractor, coverage scorer
3. **Memory Agent** — stores and retrieves context from past runs (ChromaDB, free)
4. **Execution Agent** — writes the final compliance memo (Groq / LLaMA 3, free)

## Setup
```
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

Add your free API keys to `.env`:
- GROQ_API_KEY → console.groq.com (free, no card)
- TAVILY_API_KEY → app.tavily.com (free, no card)

## Run
```
python main.py
```

## Total cost: $0
