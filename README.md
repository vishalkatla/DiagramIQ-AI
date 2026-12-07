# DiagramIQ AI — Smart Technical Diagram Explainer

> **"Upload a Diagram. Understand Every Connection."**

DiagramIQ AI is a multimodal AI learning platform built with **HTML5, CSS3, JavaScript, Python Flask, and Google DeepMind's Gemma** (via the official Google Gen AI SDK). It helps engineering and computer science students understand complex technical diagrams in simple, teacher-style language.

---

## Problem Statement

Engineering and CS students regularly encounter complex flowcharts, block diagrams, UML diagrams, ER diagrams, network topologies, and circuit diagrams. Traditional textbooks often give brief summaries, forcing students to search multiple resources to understand how individual components and arrows work together. DiagramIQ AI acts like a patient personal tutor that breaks down any uploaded diagram step by step.

---

## Key Features

- **Drag-and-Drop Image Upload:** Supports JPG, JPEG, and PNG diagrams up to 15 MB with file-type checks, Pillow image validation, auto-rotation fix, and safe resizing.
- **9-Part Teacher-Style Lesson:**
  1. What Is This Diagram About?
  2. Understanding the Diagram (How to Read It)
  3. Detailed Explanation of Each Component (What, Why, How, Connections)
  4. Connections Between Components
  5. Step-by-Step Working Process
  6. Relatable Real-World Example
  7. Important Terms and Simple Meanings
  8. Important Points to Remember
  9. Conclusion
- **Three Study Modes:**
  - **Beginner Mode:** Very simple English, everyday examples, zero assumed knowledge.
  - **Engineering Student Mode:** Deeper technical concepts and signal/data flow.
  - **Viva Preparation Mode:** Exam-ready summary plus 10 viva questions and answers.
- **Ask DiagramIQ (Interactive Chat):** Follow-up chat that keeps the uploaded diagram and conversation context in memory.
- **Smart Study Notes & PDF Export:** Generates formatted offline study notes PDFs using ReportLab.
- **Honest Uncertainty Awareness:** Flags blurry text or unclear arrow directions instead of guessing.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Backend | Python 3, Flask |
| AI Model | Google DeepMind Gemma (Multimodal via Gemini API) |
| AI SDK | Official `google-genai` Python SDK |
| Image Processing | Pillow |
| PDF Generation | ReportLab |
| Configuration | `python-dotenv` |

---

## Project Folder Structure

```text
DiagramIQ-AI/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── templates/
│   └── index.html
├── static/
│   ├── css/style.css
│   ├── js/script.js
│   └── images/logo.png
├── services/
│   ├── __init__.py
│   └── gemma_service.py
├── utils/
│   ├── __init__.py
│   ├── image_handler.py
│   ├── response_parser.py
│   └── pdf_generator.py
├── prompts/
│   └── diagram_prompts.py
├── uploads/
└── generated_notes/