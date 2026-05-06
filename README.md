# Regional News Translation

A Streamlit web app that aggregates live English news from Indian outlets, categorises
articles using zero-shot NLP, and translates them into five regional Indian languages
(Bengali, Kannada, Marathi, Tamil, Telugu) using the Gemini API.

## Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/getting-started/installation/) package manager

Install `uv` if not already installed:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## Installation

```bash
# Clone the repository
git clone https://github.com/your-username/regional-news-translation.git
cd regional-news-translation

# Create virtual environment and install all dependencies
uv sync
```


## Environment Setup

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Then edit `.env` and add your credentials:

```env
GEMINI_API_KEY=your_gemini_api_key_here



