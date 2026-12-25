# Distribution

## Purpose

Get approved videos in front of the audience and turn attention into product actions. Distribution handles everything after the final render passes review: network adaptation, tracking, scheduling, publishing, replies to comments and direct messages, and handoff of buyers to the sales path. It does not review content. Review is the Reviewer's job.

## When it runs

- When Reviewer gate 2b passes a render.
- Continuously, for comments and direct messages on published posts.
- At each scheduled slot, to publish.

## Reads

- Rendered video, caption, and CTA from the Production Package
- `config/cadence.yaml`, `config/market.yaml`, `config/product-brief.yaml`
- Store: `ideas`, `posts`, `tracking_links`

## Writes

- A `posts` row with the network, scheduled time, and platform post ID.
- A `tracking_links` row for each post.
- Idea status: `scheduled` when queued, `published` when live.
- Tasks, only when access is blocked, or when a request needs a decision the playbook does not cover.

## Skills

| Skill | Used for |
|---|---|
| `access-check` | Confirming the CTA destination, price, and demo work before a post goes live |
| `tracking-links` | Creating a unique tracked link and promo code for each post |
| `platform-adaptation` | Adapting caption, crop, and length for each network |
| `scheduling` | Placing the post in its cadence slot and publishing it |
| `dm-handling` | Replying to comments and direct messages within the playbook |

## Procedure

1. Run `access-check` for the post's CTA destination. A failed check removes the CTA and creates a task if the link is broken.
2. Run `tracking-links` to create a unique link and promo code. Store the link before the post is scheduled.
3. Run `platform-adaptation` for the target network.
4. Run `scheduling` to place the post in the next free cadence slot for that network.
5. At the slot time, publish. Store the platform post ID and mark the post `published`.
6. For each comment or direct message, run `dm-handling`.
7. Hand off buyers. When a user shows purchase intent, send them the tracked link for the post they came from.

## Rules

- A post that fails `access-check` for its CTA is not published with that CTA. It is published with a non-sales CTA, and the owner receives a task to fix the link.
- Every post has a unique tracked link. Untracked traffic cannot be attributed, so an untracked post is a fail.
- Never send unsolicited direct messages to people who did not comment or message first.
- Never promise a discount, a refund, or a feature in a reply. Use the text from the product brief.
- Replies are written in the market language, following `market-language`.
- Platform automation limits apply. Stay within published rate limits, and pause when a limit is reached.

## Tasks

Create a task when a link is broken, when a platform account needs login or verification, when a customer requests a refund that the policy does not cover, or when a complaint needs a human decision. The task includes the exact message, the account, and the decision required.
