# Design diagrams

The planning pack includes four views of the implementation:

- `use_case_diagram.png` — visitor, buyer, and vendor capabilities.
- `sequence_diagram.png` — checkout, stock validation, order persistence, session clearing, and invoice email.
- `class_diagram.png` — the principal models and their relationships.
- `api_sequence_diagram.png` — Part 2 API authentication, model permissions, ownership checks, persistence, and JSON/XML responses.

The diagrams are design aids; `marketplace/models.py`, `marketplace/views.py`, and `marketplace/urls.py` are the authoritative implementation.
