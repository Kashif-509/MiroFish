"""Ep01 narration — Inside the AI Brain (24 scenes + 6 Short chapters)."""

SCENES = [
    {"id": "01", "say": "What if an intelligent machine could write an entire book, yet forget your name just seconds later?"},
    {"id": "02", "say": "Meet Byte, a large language model built to process and generate human language."},
    {"id": "03", "say": "Traditional software follows rules. Generative AI learns patterns from data and creates new content."},
    {"id": "04", "say": "Byte is only one piece. Behind every useful assistant lies memory, tools, and retrieval."},
    {"id": "05", "say": "When you type a sentence, Byte breaks it into tokens: words, fragments, and punctuation."},
    {"id": "06", "say": "Tokens become embeddings, where related ideas sit near each other in a vast space."},
    {"id": "07", "say": "Inside the transformer, attention links what matters across the sentence."},
    {"id": "08", "say": "Byte scores next tokens, picks one, and repeats until an answer appears."},
    {"id": "09", "say": "During pretraining, models learn patterns from enormous text collections."},
    {"id": "10", "say": "Billions of parameters adjust on GPUs to improve every prediction."},
    {"id": "11", "say": "Fine-tuning and RLHF align the model with useful, human-preferred responses."},
    {"id": "12", "say": "Training changes parameters. Inference uses them without rewriting the weights."},
    {"id": "13", "say": "Ask the same question twice and you may get different answers. That is nondeterminism."},
    {"id": "14", "say": "Without memory, earlier messages vanish when the context window fills."},
    {"id": "15", "say": "Byte can sound confident while inventing false facts. That is hallucination."},
    {"id": "16", "say": "Confidence is not correctness. Reliable evidence still matters."},
    {"id": "17", "say": "To remember a chat, the app stores history and sends the relevant parts back in."},
    {"id": "18", "say": "For fresh facts, retrieval searches documents and feeds the best chunks to the model."},
    {"id": "19", "say": "That pattern is RAG: ground answers without retraining the whole model."},
    {"id": "20", "say": "Fine-tuning specializes behavior. Retrieval updates knowledge that changes often."},
    {"id": "21", "say": "Prompt engineering gives clear instructions. Tools connect databases, APIs, and calculators."},
    {"id": "22", "say": "Agentic workflows let Byte choose tools, read results, and stay within limits."},
    {"id": "23", "say": "Smaller models can solve focused tasks while giant models handle complexity."},
    {"id": "24", "say": "The power is not only in the black box. It is in everything we engineer around it. Welcome to AI Unlocked."},
]

CHAPTERS = [
    {
        "id": "01",
        "title": "What Exactly Is an LLM",
        "say": "What if a machine could write a book yet forget your name? Meet Byte, an LLM. Rules-based software differs from generative AI. Byte is one part of a larger system with memory, tools, and retrieval. Langflow is not the topic here; the model is.",
    },
    {
        "id": "02",
        "title": "How AI Actually Thinks",
        "say": "Text becomes tokens, then embeddings. Attention in a transformer links meaning. Next-token prediction builds the answer one step at a time.",
    },
    {
        "id": "03",
        "title": "How ChatGPT Is Trained",
        "say": "Pretraining on huge corpora, billions of parameters on GPUs, then fine-tuning and RLHF for alignment. Training updates weights; inference does not.",
    },
    {
        "id": "04",
        "title": "Why AI Lies With Confidence",
        "say": "Nondeterminism, limited context, stale knowledge, and hallucination. Sounding sure is not the same as being right.",
    },
    {
        "id": "05",
        "title": "RAG Explained in 30 Seconds",
        "say": "Store chat history for memory. Search documents, retrieve chunks, answer with evidence. RAG grounds responses; fine-tuning is for behavior.",
    },
    {
        "id": "06",
        "title": "How AI Agents Work",
        "say": "Prompts, tools, and agent loops with guardrails. Small models for narrow jobs, large ones for hard tasks. Engineer the system around the model.",
    },
]

SCENE_BY_ID = {s["id"]: s for s in SCENES}