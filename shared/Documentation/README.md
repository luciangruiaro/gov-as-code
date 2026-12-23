# Documentation

The client's own documents about their world. People and agents come here before they ask the
client a question that is already answered.

| | |
|---|---|
| **Holds** | System and integration documents, data dictionaries, API specifications, process descriptions, onboarding guides, and instructions for getting access (never the credentials) |
| **File names** | The client's own, so that both sides can find them. Group them by source system, in `<System>/`, once there are more than a handful |
| **Written by** | The client and the team |
| **Read by** | People and agents who research the client's systems |

When a decision rests on a fact from here, the decision cites the document in Git. Whatever
isn't confirmed yet gets a question (`q…`) or an assumption (`a…`) in
`architecture/questions.md`.

## Rules

- A document that contains personal or customer data stays in the client's systems. Keep a
  pointer to it here instead: its name, its owner's role and where to ask for it.
- Never edit a client's document. If it is wrong, tell them, and log the question.
