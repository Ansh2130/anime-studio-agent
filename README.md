# 🎌 Anime Studio Agent

Turn a single idea into a complete anime universe using a team of AI agents.

**Live Demo:** [https://anime-studio-agent.vercel.app](https://anime-studio-agent.vercel.app)

**GitHub:** [https://github.com/Ansh2130/anime-studio-agent](https://github.com/Ansh2130/anime-studio-agent)

---

## 🌟 Overview

Anime Studio Agent is a multi-agent AI application that transforms a simple story idea into a fully developed anime project.

Starting from a single prompt, the system generates:

* 📖 Story and Season Outline
* 🎭 Characters and Cast
* 🌍 World Building
* 🎬 Episode Planning
* ✍️ Full Episode Scripts
* 🎯 AI Critic Review

The application allows users to review and edit every stage before moving to the next step, creating an interactive anime production workflow.

---

## 🚀 Features

### 📖 Story Agent

Generates:

* Title
* Genre
* Premise
* Story Summary
* Protagonist Description
* World Description
* Themes
* Episode Outlines

### 🎭 Character Agent

Creates:

* Protagonist
* Antagonist
* Mentor Characters
* Supporting Cast

For each character:

* Appearance
* Personality
* Goals
* Backstory
* Abilities
* Weaknesses

### 🌍 World Builder Agent

Builds:

* Magic System
* Kingdoms
* Factions
* Historical Events
* Important Locations
* Social Structure
* Political Structure

### 🎬 Episode Writer Agent

Generates complete anime episodes containing:

* Cold Open
* Multiple Scenes
* Character Dialogues
* Stage Directions
* Cliffhangers

### 🎯 Critic Agent

Reviews the entire anime and provides:

* Overall Score
* Strengths
* Plot Holes
* Character Issues
* World-Building Issues
* Power Scaling Analysis
* Suggestions for Improvement

---

## 🏗️ Architecture

```text
User Idea
    │
    ▼
Story Agent
    │
    ▼
Character Agent
    │
    ▼
World Builder Agent
    │
    ▼
Episode Writer Agent
    │
    ▼
Critic Agent
```

Each agent receives structured outputs from previous agents and builds upon them.

---

## 🛠️ Tech Stack

### Backend

* Python
* FastAPI
* LangChain
* LangGraph
* Pydantic
* Neo4j
* Groq LLM

### Frontend

* Next.js
* TypeScript
* Tailwind CSS
* Axios

### Deployment

* Vercel (Frontend)
* Render/Railway/VPS (Backend)

---

## 📸 Screenshots

### Story Generation

Generate a complete anime season from a single idea.

### Character Generation

Automatically create protagonists, villains, mentors, and supporting characters.

### World Building

Generate kingdoms, factions, locations, history, and power systems.

### Episode Writing

Convert episode outlines into full anime scripts with dialogues and scenes.

### Critic Review

Receive AI-powered feedback and improvement suggestions.

---

## ⚡ Getting Started

### Clone Repository

```bash
git clone https://github.com/Ansh2130/anime-studio-agent.git

cd anime-studio-agent
```

---

### Backend Setup

```bash
cd backend

python -m venv venv

source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env`

```env
GROQ_API_KEY=your_key_here
NEO4J_URI=your_neo4j_uri
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
```

Run server:

```bash
uvicorn main:app --reload
```

---

### Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

Create `.env.local`

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

---

## 🔮 Future Improvements

* Character Images Generation
* Anime Scene Generation
* Voice Generation
* Manga Panel Generation
* Story Consistency Memory
* Multi-Season Planning
* Export to PDF
* Export to Novel Format
* Export to Screenplay Format

---

## 🤝 Contributions

Contributions, suggestions, and feedback are welcome.

Feel free to open issues or submit pull requests.

---

## 👨‍💻 Author

**Ansh Khajuria**

AI Engineer | Python Developer | Multi-Agent Systems Enthusiast

GitHub: [https://github.com/Ansh2130](https://github.com/Ansh2130)

LinkedIn: [https://www.linkedin.com/in/ansh-khajuria/](https://www.linkedin.com/in/ansh-khajuria/)

---

⭐ If you found this project interesting, consider giving it a star on GitHub.
