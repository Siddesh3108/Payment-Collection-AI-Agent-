# Payment Collection AI Agent

An AI-powered payment collection assistant that uses a conversational interface to collect payment information from users. The agent guides users through a multi-step verification and payment process using natural language.

## Architecture

```
payment-collection-ai-agent/
├── backend/                 # FastAPI server
│   ├── agent.py            # AI agent with LLM integration
│   ├── main.py             # FastAPI app & endpoints
│   ├── prompts.py          # LLM prompts for extraction/generation
│   ├── tools.py            # External tool integrations
│   ├── validators.py       # Input validation logic
│   ├── requirements.txt    # Python dependencies
│   └── .env                # Environment variables (secrets)
│
└── frontend/               # React + Vite
    ├── src/
    │   ├── App.jsx         # Main chat interface
    │   └── App.css         # Styling
    ├── index.html
    └── package.json        # Node dependencies
```

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, Vite |
| Backend | FastAPI, Pydantic |
| AI | Groq (Llama 3.1 8B) |
| Language | Python 3.11+, JavaScript |

## Features

- **Conversational Interface**: Natural language payment collection
- **Multi-step Verification**: Collects account ID, personal details, payment info
- **State Machine**: 6-state flow (Account → Personal → Payment → Confirm → Process → Complete)
- **LLM-powered**: Uses Groq's Llama 3.1 for entity extraction and response generation
- **Input Validation**: Validates Aadhaar, card numbers, CVV, amounts

## Prerequisites

- Python 3.11+
- Node.js 18+
- Groq API key

## Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd payment-collection-ai-agent
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and add your GROQ_API_KEY
```

Get your free Groq API key at: https://console.groq.com/keys

### 3. Frontend Setup

```bash
cd frontend
npm install
```

## Running the Application

### Start Backend (Terminal 1)

```bash
cd backend
uvicorn main:app --reload --port 8000
```

### Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

Open http://localhost:5173 in your browser.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| POST | `/api/chat` | Send message to agent |
| POST | `/api/reset` | Reset session |

### Chat Request

```json
POST /api/chat
{
  "session_id": "uuid-string",
  "message": "My account is ACC1001"
}
```

### Chat Response

```json
{
  "message": "Thank you! Could you please provide your full name?",
  "session_ended": false
}
```

## Payment Flow States

1. **State 0**: Ask for Account ID
2. **State 1**: Collect personal details (name, DOB, Aadhaar, pincode)
3. **State 2**: Collect payment info (card details)
4. **State 3**: Confirm amount
5. **State 4**: Process payment
6. **State 5**: Session complete

## Security Notes

- **NEVER** commit `.env` or API keys to version control
- The `.gitignore` excludes `.env` files
- Use `.env.example` as a template for configuration
- Rotate API keys periodically

## License

MIT