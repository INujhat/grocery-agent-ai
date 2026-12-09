# AI Shopping Extension — CS415 Grocery Inventory Agent

This is my **individual post-course extension** to the [CS415 Human-Computer Interaction team project](https://github.com/Rahulm0106/grocery-inventory-agent) at Illinois Institute of Technology. The original application was developed collaboratively by LettuceCompile. My work on the original project included Tesseract receipt recognition, parsing, quantity fixes, payment-line filtering, and regression tests.

## Individual extension

- Integrates a **locally hosted Llama 3.2** model through Ollama (no cloud API key required).
- Adds inventory-grounded AI responses using the app's existing SQLite inventory.
- Maintains a separate, persistent shopping list in SQLite.
- Compares Jewel-Osco and ALDI sample product offers with deterministic price calculation and a second-store cost tradeoff.
- Keeps original receipt scanning, manual correction, expiry handling and Undo in the team application's Streamlit interface.
- Separates groceries **owned** from groceries **to buy**, and routes user requests through a hybrid chat flow.

## Important limitations

The currently bundled prices and stock flags are **fictional demonstration data, not real-time availability**. Ollama runs on the developer's computer; this repository by itself is not a hosted public AI service. The local LLM and end-to-end receipt flow must be tested on the target Mac before claiming the integrated deployment is complete.

## Run on Mac

1. Install Tesseract and Ollama; run `ollama pull llama3.2:3b`.
2. Clone your own authorized copy of the team project.
3. Copy these extension files into the project root.
4. Run `pip install -r requirements-dev.txt -r requirements-scanner.txt -r requirements-local-ai.txt`.
5. Run `streamlit run app.py` and open the **AI Shopping** page.

## Credits

Original CS415 project: team LettuceCompile. This extension is separately developed and does not imply sole authorship of the original project.
