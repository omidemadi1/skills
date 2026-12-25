---
name: approval-gate
description: The approval queue for anything that moves money or sends a message. Use whenever the user asks to pay, transfer, send, reply, or message someone, whenever a skill proposes a payment or outgoing message, or whenever the user asks what is waiting for approval. Nothing in this skill executes an action; it records proposals and the user's decisions.
---

# Approval gate

Every payment, transfer, and outgoing message goes through this queue. The user decides, and then the action happens outside the queue.

## Flow

1. Draft the thing. For a message, write the full text. For a payment or transfer, write who, how much, what for, and from which account, in plain words.
2. Propose it:
   `python scripts/approvals.py propose --kind message --summary "Reply to Sam about Friday" --payload '{"to": "Sam", "text": "..."}'`
   Kinds are `payment`, `transfer`, `message`, and `other`.
3. Show the user the summary and the full text. Ask for a tap: approve or deny.
4. On approve: `python scripts/approvals.py approve --id N`. It prints the next step.
   - Message: send it through Hermes, then run `approvals.py done --id N`.
   - Payment or transfer: tell the user it is theirs to make in their bank app, then run `done` once they confirm.
5. On deny: `python scripts/approvals.py deny --id N`. Nothing is sent or moved.

## Rules

- Never send, pay, or transfer without an approved item in this queue.
- An approval covers exactly the text or amount shown. If anything changes, propose again.
- Never describe a payment as made, or a message as sent, until the user has said so or `done` has been run.
- When the user says "just do it" about a payment, still propose it and ask for the tap.
- Keep the queue short. Deny or remove items the user has dropped.
