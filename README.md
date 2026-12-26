# Deskmate

**Live demo: https://deskmate-ihvv.onrender.com** (free hosting, so the first visit can take a minute)

**Agent assist for a support desk: finds the policy that answers a customer's message, drafts a reply with its source, and says when a person should take over.**

![Deskmate suggesting a sourced reply about a double charge](docs/deskmate.png)

## How it works

1. **Protect.** Emails, phone numbers, card numbers and passwords are masked before anything else happens (`assist.py`).
2. **Screen.** Messages about legal action, fraud or safety always go to a person, with no suggestion.
3. **Search** (`search.py`). BM25 over word stems plus character-level similarity, written from scratch.
4. **Suggest or hand over.** Above the cutoff, the agent gets an approved reply to edit, the policy line behind it and the next steps. Below it, Deskmate says the help centre does not cover the question.

Replies are pre-approved text, not generated, so a suggestion cannot invent a policy.

## Results

36 questions the articles answer and 12 they do not. The cutoff was chosen on 24 separate questions.

| Search | Right article first | Suggested replies that were right | Unanswerable, handed over |
|---|---|---|---|
| Words only | 32/36 | 29/33 | 10/12 |
| Characters only | 31/36 | 30/37 | 8/12 |
| **Both** | **32/36** | **30/32** | **12/12** |

A test fails the build if these results drop.

**Limits.** The company is invented. I wrote the articles, the questions and the list of everyday words customers use, so scores with real customers would be lower. English only.

## Run it

```bash
pip install -r requirements-dev.txt
python -m pytest
uvicorn deskmate.api:create_app --factory    # http://127.0.0.1:8000, API docs at /api/docs
```
