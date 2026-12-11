# Pantry & Co.

A student-built grocery notebook, grown out of a grocery-inventory class prototype. It started with the practical question: *what's actually in my kitchen, and what do I still need to buy?*

Live website: https://pantry-co-grocery-agent.vercel.app

## What it currently does

- Saves a pantry and a shopping list in this browser.
- Reviews receipt text before adding groceries to the pantry.
- Generates a sample 15-day recipe plan and combined ingredient list.
- Subtracts matching pantry quantities from the shopping list.
- Compares **illustrative** store totals across six stores.
- Sends natural-language questions and relevant pantry data to a server-side Google Gemini endpoint.

## What it doesn't do (yet)

It doesn't synchronize pantry records across devices or access live retailer prices, promotions, shelf dates, or stock. The meal plan uses a limited recipe set; it doesn't guarantee a budget or nutritional outcome. Receipt extraction can need manual correction.

## Implementation

The website under `web/` is a browser-side JavaScript app plus a Vercel serverless handler at `web/api/chat.js`. The original Streamlit/Python prototype remains at the repository root.

Configure `GEMINI_API_KEY` privately in Vercel; optionally choose the model with `GEMINI_MODEL`. Never commit credentials. Run a separate Vercel project with its root directory set to `web` to deploy this version. The current production deployment was originally created separately from GitHub, so a Git push does not automatically publish changes.

The process involved independent development, experiments, documentation, and occasional help from coding assistants for learning and debugging. This is an evolving student project, not a commercial retail data service.
