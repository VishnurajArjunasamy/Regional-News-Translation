# Daily Briefing — Frontend

A Streamlit web app that fetches live Indian news from RSS feeds, classifies articles
into topic categories, and translates them into regional Indian languages.

## Features

- Live RSS ingestion from The Hindu, NDTV, and Indian Express
- Lazy zero-shot category classification using `facebook/bart-large-mnli`
- Full article scraping via `newspaper3k`
- Regional language translation (Tamil, Telugu, Kannada, Marathi, Bengali) via Gemini API
- Session-scoped caching for articles, classifications, and translations
- Category filter, pagination, and retry on translation failure

## Run the App

- cd frontend
- streamlit run app.py

## Web Interface
![alt text](<Screenshot 2026-05-06 at 11.15.52 PM.png>)
![alt text](<Screenshot 2026-05-06 at 11.16.28 PM.png>)

[Demo](https://drive.google.com/file/d/1hlWXOcJMGKhbVHVo5Vk5w4rhV_B6rezA/view?usp=sharing)