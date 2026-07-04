# REST API

## Upload Document

POST /documents/upload

Input

multipart/form-data

Output

{
    "document_id": "...",
    "status": "indexed"
}

---

## List Documents

GET /documents

Returns all uploaded documents.

---

## Delete Document

DELETE /documents/{id}

Deletes metadata and vectors.

---

## Ask Question

POST /query

Input

{
    "question":"What is leave policy?"
}

Response

{
    "answer":"Employees receive 12 casual leaves.",
    "sources":[
        {
            "document":"Employee Handbook.pdf",
            "page":4
        }
    ]
}

---

## Health

GET /health

Returns

{
    "status":"healthy"
}