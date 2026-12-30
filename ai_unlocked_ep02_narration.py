"""Per-scene narration for AI Unlocked Ep02 (~7.5s each at ~145 WPM)."""

SCENES = [
    {
        "id": "01",
        "say": "What if you could build an intelligent application without writing hundreds of lines of code?",
    },
    {
        "id": "02",
        "say": "Kai enters the workshop as Byte shows how programming evolved from processor instructions to high-level languages.",
    },
    {
        "id": "03",
        "say": "Today, low-code platforms let you connect software components visually instead of wiring every detail by hand.",
    },
    {
        "id": "04",
        "say": "Langflow is an open-source environment for designing generative AI apps. You assemble intelligence, not reinvent it.",
    },
    {
        "id": "05",
        "say": "Imagine intelligent building blocks: one receives messages, another talks to a model, others handle memory or tools.",
    },
    {
        "id": "06",
        "say": "Each component has input and output ports. Information travels through those ports when you connect them.",
    },
    {
        "id": "07",
        "say": "Link the blocks and you get a workflow. Coordinating them is orchestration.",
    },
    {
        "id": "08",
        "say": "With Langflow you design visually, customize behavior, and experiment fast. Kai wonders what to build first.",
    },
    {
        "id": "09",
        "say": "Kai chooses a pirate assistant with three parts: Chat Input, a language model, and Chat Output.",
    },
    {
        "id": "10",
        "say": "The first module receives the message. The model generates a response. The third displays the answer.",
    },
    {
        "id": "11",
        "say": "Kai adds a system message telling the model to always speak like a pirate. That guides behavior without retraining.",
    },
    {
        "id": "12",
        "say": "Captain Circuit awakens. Ahoy, matey! Welcome aboard! Instructions shaped the personality.",
    },
    {
        "id": "13",
        "say": "How does Langflow reach a model in the cloud? Through an application programming interface, an API.",
    },
    {
        "id": "14",
        "say": "The app sends a request to an endpoint with the data needed. The service processes it and returns a response.",
    },
    {
        "id": "15",
        "say": "An API key often authenticates the call. Kai stores his key as a secure credential, never in public code.",
    },
    {
        "id": "16",
        "say": "Local models can run on your own machine through tools like Ollama, without sending every message to the cloud.",
    },
    {
        "id": "17",
        "say": "Captain Circuit keeps introducing himself. Kai realizes the simple flow has no conversation memory yet.",
    },
    {
        "id": "18",
        "say": "In the Playground, Kai tests inputs, tweaks instructions, and watches responses. Build, test, improve.",
    },
    {
        "id": "19",
        "say": "He traces the workflow, finds where context disappears, and adjusts the prototype while Byte monitors results.",
    },
    {
        "id": "20",
        "say": "Later, memory, retrieval, vector storage, and tools can extend the pirate. The design decides how smart he feels.",
    },
    {
        "id": "21",
        "say": "The visual workflow has a code twin. Frameworks like LangChain express the same idea in Python.",
    },
    {
        "id": "22",
        "say": "Components become code objects, but the pipeline stays familiar: message in, model, pirate reply out.",
    },
    {
        "id": "23",
        "say": "When it is ready, Langflow can expose an API so websites and apps talk to the assistant.",
    },
    {
        "id": "24",
        "say": "From three connected blocks, Kai built his first generative AI app. Welcome back to AI Unlocked.",
    },
]

CHAPTERS = [
    {
        "id": "01",
        "title": "Build AI Apps Without Writing Code",
        "say": (
            "What if you could build an intelligent application without writing hundreds of lines of code? "
            "Programming evolved from raw instructions to high-level languages, and now low-code platforms "
            "let you connect components visually. Langflow is an open-source studio for generative AI. "
            "Instead of building every piece from scratch, you assemble the intelligence you need."
        ),
    },
    {
        "id": "02",
        "title": "AI Applications Are Basically LEGO Blocks",
        "say": (
            "AI apps are built from modular components with inputs and outputs. Connect them and information flows. "
            "That graph is a workflow, and running it smoothly is orchestration. Langflow lets you design, "
            "customize, and prototype complex systems on a visual canvas."
        ),
    },
    {
        "id": "03",
        "title": "I Built an AI Chatbot With Just 3 Blocks",
        "say": (
            "Kai wires Chat Input, a language model, and Chat Output. A system message makes the bot speak like a pirate. "
            "Captain Circuit wakes up without retraining, only guided instructions. Three blocks, one personality."
        ),
    },
    {
        "id": "04",
        "title": "What Actually Happens When You Call an API",
        "say": (
            "Remote models are reached through APIs: requests to an endpoint, often authenticated with a key stored "
            "as a credential. Process, respond, return. Local stacks like Ollama can run models on your own hardware."
        ),
    },
    {
        "id": "05",
        "title": "Why My AI Chatbot Keeps Forgetting Me",
        "say": (
            "Captain Circuit forgets because this prototype has no memory. The Playground helps you test, debug, and iterate. "
            "Memory, retrieval, vectors, and tools can come later as the application matures."
        ),
    },
    {
        "id": "06",
        "title": "Langflow vs Python: What's the Difference",
        "say": (
            "The same workflow can live in Langflow or in Python with LangChain. Then deploy through an API for real products. "
            "The secret is not more code. It is connecting the right components. Welcome back to AI Unlocked."
        ),
    },
]

SCENE_BY_ID = {s["id"]: s for s in SCENES}