"""Creates blog titles, headings and an outline for a topic.

Uses a local AI model through Ollama if one is running,
otherwise falls back to built-in templates (works offline).
"""
import json
import os
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")

STYLES = {
    "guide": {
        "titles": ["{t}: A Complete Guide for {a}",
                   "Understanding {t}: What {a} Need to Know",
                   "Getting Started with {t}"],
        "sections": [
            ("What Is {t}?", ["Simple definition", "Where it is used"]),
            ("Why {t} Matters for {a}", ["Main benefits", "A real-world example"]),
            ("Key Concepts of {t}", ["Basic terms", "How the parts fit together"]),
            ("How to Get Started with {t}", ["What you need", "First steps"]),
            ("Common Mistakes and How to Avoid Them", ["Frequent errors", "Practical fixes"]),
            ("Best Practices", ["Useful habits", "Tools and resources"]),
        ],
    },
    "listicle": {
        "titles": ["Top Tips on {t} for {a}",
                   "{t}: Ideas Every Reader Should Try",
                   "A Practical Checklist for {t}"],
        "sections": [
            ("Tip: Learn the Basics of {t}", ["Core idea", "Quick example"]),
            ("Tip: Set a Clear Goal", ["What to achieve", "How to measure it"]),
            ("Tip: Choose the Right Tools", ["Free options", "How to compare them"]),
            ("Tip: Practise with a Small Project", ["Project idea", "Expected result"]),
            ("Tip: Avoid Common Pitfalls", ["Warning signs", "Better approach"]),
            ("Tip: Keep Improving", ["Get feedback", "Next skills to learn"]),
        ],
    },
    "comparison": {
        "titles": ["{t}: Pros, Cons and Alternatives",
                   "Is {t} Right for You? A Guide for {a}",
                   "Comparing Your Options in {t}"],
        "sections": [
            ("Overview of {t}", ["Background", "Who uses it"]),
            ("Advantages", ["Main strengths", "Best use cases"]),
            ("Limitations", ["Main weaknesses", "Risks and costs"]),
            ("Alternatives to {t}", ["Other options", "Key differences"]),
            ("How to Choose", ["Questions to ask", "Decision checklist"]),
        ],
    },
}


def template_outline(topic, audience, style):
    data = STYLES[style]

    def fill(text):
        return text.replace("{t}", topic).replace("{a}", audience)

    sections = [{"heading": "Introduction",
                 "points": [fill("Hook: why readers should care about {t}"),
                            "What this post covers"]}]
    sections += [{"heading": fill(h), "points": list(p)} for h, p in data["sections"]]
    sections.append({"heading": "Conclusion",
                     "points": ["Summary of key points",
                                "Call to action for the reader"]})
    return {"titles": [fill(x) for x in data["titles"]], "sections": sections}


def is_valid(result):
    """True only if the model returned the shape the web page expects."""
    def strings(value):
        return (isinstance(value, list) and bool(value)
                and all(isinstance(x, str) for x in value))

    if not isinstance(result, dict) or not strings(result.get("titles")):
        return False
    sections = result.get("sections")
    return (isinstance(sections, list) and bool(sections)
            and all(isinstance(s, dict) and isinstance(s.get("heading"), str)
                    and strings(s.get("points")) for s in sections))


def ollama_outline(topic, audience, style):
    prompt = (
        f"Create a blog outline about '{topic}' for {audience}, in {style} style. "
        'Reply only with JSON: {"titles": [3 strings], "sections": '
        '[{"heading": string, "points": [strings]}]}. '
        "Include an introduction and a conclusion."
    )
    body = json.dumps({"model": OLLAMA_MODEL, "prompt": prompt,
                       "stream": False, "format": "json"}).encode()
    request = urllib.request.Request(
        OLLAMA_URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(json.load(response)["response"])
    if not is_valid(result):
        raise ValueError("Model returned an unexpected format")
    return result


def generate(topic, audience="Beginners", style="guide", use_ai=True):
    topic = " ".join(str(topic).split())
    audience = " ".join(str(audience).split()) or "Beginners"
    if not topic:
        raise ValueError("Please enter a topic.")
    if len(topic) > 100 or len(audience) > 60:
        raise ValueError("Topic or audience is too long.")
    if style not in STYLES:
        raise ValueError("Unknown style.")
    if use_ai:
        try:
            result = ollama_outline(topic, audience, style)
            result["source"] = "AI model: " + OLLAMA_MODEL
            return result
        except Exception as error:  # Ollama missing, slow or bad output
            print("Using templates:", error)
    result = template_outline(topic, audience, style)
    result["source"] = "Built-in templates"
    return result
