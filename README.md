\# Slide Orchestra 🎼



A desktop AI-powered tool to scan, index, and search across PowerPoint presentations using natural language.



\## Features

\- 🔍 Natural language search across all your PowerPoint files

\- 🤖 AI-powered auto-summary of presentations using Groq API

\- 📌 Source attribution — know exactly which slide the answer came from

\- ⚡ Fast indexing using FAISS vector search



\## Tech Stack

\- Python, Tkinter

\- Groq API (LLM inference)

\- FAISS (semantic search)

\- python-pptx



\## Setup

1\. Clone the repo

2\. Run `SETUP` to install dependencies

3\. Add your Groq API key in `utils/config.py`

4\. Run `RUN` to start the app



\## Usage

1\. Add your `.pptx` files to the `sample\_ppts` folder

2\. Click \*\*Index\*\* to scan all files

3\. Type any natural language query to search across slides

