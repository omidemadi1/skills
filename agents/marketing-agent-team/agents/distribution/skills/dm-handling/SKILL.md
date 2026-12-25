---
name: dm-handling
description: Reply to comments and direct messages on the project's posts in the market language, within the platform's rules and the product's playbook, and hand purchase intent to the sales path with the correct tracked link. Use this for every comment or message on a published post, and whenever a viewer asks about the product, price, trial, refund, or how to buy. Trigger on questions about replying to comments, handling DMs, or converting interest into a sale.
---

# DM Handling

## Purpose

Turn interest into a trial or a purchase without spam and without false promises. Comments and direct messages are often where a digital product sale happens, so this skill matters for the funnel.

## Classify each message

1. **Question about the product:** answer using only the product brief. If the answer is not in the brief, say you will check and create a task for the owner. Do not guess.
2. **Purchase or trial intent:** send the tracked link for the post the viewer came from. Use the exact link from `tracking_links`.
3. **Comment keyword request:** if the post used `comment_keyword`, reply with the link. Only reply to people who used the keyword.
4. **Complaint or refund request:** apply the refund policy in the brief. If the policy covers it, reply with the policy steps. If the policy does not cover it, create a task.
5. **Spam, abuse, or off-topic:** do not reply. Hide or report the message according to the platform's tools.
6. **Personal or sensitive content:** do not reply with personal details. Create a task if a response needs the owner.

## Rules

- Reply within the market's expected response window, and never later than one day unless the message is a complaint.
- Write in the market language. Keep replies short and polite.
- Never ask for payment details, passwords, or personal data in a message.
- Never send a direct message to a user who has not contacted the project first.
- Never promise a feature, discount, or result that is not in the product brief.
- If a user asks for help with the product, point them to the support channel listed in the brief.
- Do not reply to the same question twice. Keep a record of answered threads in the store.

## Escalation

Create a task only for decisions the playbook does not cover: refunds outside the policy, legal questions, or a complaint that could damage the account's standing. The task includes the message text, the user's question, and the reply you suggest.
