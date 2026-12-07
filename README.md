# HR Policy Assistant

## 1. Project Overview

The HR Policy Assistant is a Python-based question-answering system developed for the AZ4C Campus Level 4 internship assignment.

It helps employees find information from the generated Tarangini Softworks HR handbook. Employees can ask questions about company policies, leave, attendance, working hours, learning requirements and other HR-related topics.

The assistant retrieves information only from the handbook and provides the corresponding policy section. If the handbook does not contain the requested information, it responds with:

"The handbook does not cover this. Please ask HR."

## 2. Features

- Answers employee questions using the generated HR handbook.
- Provides the corresponding policy section with each answer.
- Uses keyword-based retrieval to identify relevant policy sections.
- Supports basic keyword normalization and selected aliases.
- Extracts relevant information from paragraphs and Markdown tables.
- Excludes outdated policies from Appendix A.
- Handles unsupported questions by returning `section: None`.
- Reads the handbook dynamically instead of hardcoding policy values.
- Includes automated tests for supported and unsupported questions.

## 3. Technologies Used

- Python
- Regular Expressions
- Pytest
- Markdown
- Git and GitHub

## 4. Project Structure

```text
AZ4C-CAMPUS-L4-hr-assistant-starter/
│
├── assistant/
│   ├── __init__.py
│   ├── qa.py
│   └── llm.py
│
├── data/
│   ├── generate.py
│   ├── handbook.md
│   └── sample_qa.json
│
├── tests/
│   ├── test_sample.py
│   └── test_extra.py