# 📄 Paper Reader

Take a photo of a paper. Hear it explained in simple Urdu.

## The problem

Many Urdu speakers in Saudi Arabia find English or Arabic papers hard to read: bills, school notices, pharmacy slips and messages. They may miss a date or a payment, or have to ask someone else for help.

## What it does

Send a photo or the text. You get a short answer in Urdu, in writing and in voice:

1. What is this paper?
2. What do I have to do?
3. By when?
4. How much money?

It also gives a warning when one is needed.

## Try it

- **Web page:** https://paper-reader-gevkoxcn6xfxmbmf44tufa.streamlit.app
- **Telegram bot:** https://t.me/zee_paper_reader_bot

## How it works

- **Telegram bot:** Telegram → Make.com → Google Gemini → Urdu text and voice
- **Web page:** Streamlit (Python) → Google Gemini → Urdu text and voice

## Testing

The prompt (the instructions given to the AI) was improved by hand from version 1 to version 10. It was tried on phone messages (SMS), a school notice, a bank message, a hospital survey and a shop receipt. A restaurant bill and a handwritten school notebook page were also tried on the finished tool.

### Some recorded results

| Prompt | Paper | Result |
|---|---|---|
| v5 | Arabic weather SMS | About 9/10 |
| v9 | Hospital survey SMS | About 9/10 |
| v10 | Restaurant bill | Bill date treated as a deadline; fixed with a new rule |
| v10 + new rule | Restaurant bill | Deadline line correct |
| v10 + new rule | Handwritten school notebook | Correct |

Scores were given by hand. The full early score table is not included.

Testing with 5 users is the next step.

## Please note

- It only explains papers. It does not give medical or legal advice.
- AI can make mistakes. Check important dates and amounts.
- Cover ID numbers, bank details and passwords before sending a photo.

## Built with help

The code was written with help from an AI assistant (Claude).
