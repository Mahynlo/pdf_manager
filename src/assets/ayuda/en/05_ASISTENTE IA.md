# :sparkles: AI Assistant

Ask the open document: summaries, key data, sensitive data and any question about its content.

## What it does

Open the **AI Assistant** panel (the star in the side panel). It answers questions about the PDF you're viewing, summarizes it, extracts its key data and detects sensitive data you can send to **Redaction**.

![The assistant panel](/ayuda_img/panel-ia.png)

Without any setup it works in **basic mode**: it searches words, reads the metadata and recognizes patterns of personal data, without sending anything off your device. For real answers, set up a provider (see below).

The assistant answers in the language of the application.

## Chatting

The panel works like a chat:

* **At the start** it suggests four actions: executive summary, key data, sensitive data and “What is it about?”.
* **Quick actions:** once the conversation has started, the **Summary**, **Key data** and **Sensitive data** buttons stay above the text box. **Sensitive data** first asks what sensitivity to look for (low, medium or high).
* **Typing:** `Enter` sends the question and `Shift+Enter` adds a new line. While it answers you see three dots and the seconds it has taken (local models can be slow).
* **Answers:** the copy button appears when you hover over them. If the provider fails, the error offers **Retry**. If you scroll up in the conversation, an arrow takes you to the latest message.

> **Tip:** Select a paragraph on the page and choose **Explain with AI Agent** in the bar that appears.

## Setting up a provider

Click the panel's **gear** (**AI provider**):

* **Google Gemini or OpenAI:** type your API key. It's stored encrypted on this device and only sent to the provider's server.
* **Local AI:** a model that runs on your device or your network with [Ollama](https://ollama.com) or LM Studio; the document doesn't leave it.
    * **Server address:** Ollama uses `http://localhost:11434/v1` and LM Studio `http://localhost:1234/v1`. A server outside your device or your local network must use `https://`.
    * **API key:** optional; only if your server asks for one.
    * **Model context:** the same as the server's (in Ollama, `num_ctx`; in LM Studio, *Context Length*). If the document doesn't fit whole, the model gets the passages most related to the question.
* **Model:** click **Search** to see the server's models and choose one. It's required for local AI.

> **Important:** With Gemini or OpenAI, the document's text is sent to their servers to answer. For confidential documents, use **local AI** or basic mode.

> **Note:** The API key only accepts the visible keyboard characters (no spaces, accents or emoji). If pasting it gives an error, check that a space didn't slip in.
