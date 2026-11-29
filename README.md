# BlogOutline AI
Creates blog title ideas, headings and outlines from a topic.

## Features
- Three styles: how-to guide, tips list, pros and cons
- Choose the target audience
- Copy or download the outline as Markdown
- Works offline with built-in templates
- Optional local AI model through Ollama

## Run on Mac
    python3 app.py
Open http://127.0.0.1:8000

## Test
    python3 -m unittest discover -s tests -t .

## Optional AI mode
Install Ollama from https://ollama.com, then run `ollama pull llama3.2`
and start the app again. Without Ollama the app uses templates.

## Files
- app.py: web server
- generator.py: outline logic
- static/index.html: web page
- tests/: unit tests
