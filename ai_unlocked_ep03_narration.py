"""Ep03 narration — The Art of Prompt Engineering (~145 WPM scene lines)."""

SCENES = [
    {"id": "01", "say": "What if a useless AI answer and a brilliant one differed only in how you asked? Kai gives vague orders. Captain Circuit obeys literally and chaos erupts."},
    {"id": "02", "say": "Models cannot read minds. One tiny hint spawns conflicting guesses. Byte warns that vague instructions leave too much room for interpretation."},
    {"id": "03", "say": "Flooding the model with noise hides what matters. Important instructions vanish under unnecessary detail."},
    {"id": "04", "say": "Prompt engineering means clear instructions, relevant context, and enough detail to guide the model without drowning it."},
    {"id": "05", "say": "Byte reveals four pillars: role, task, features, and examples. Each shapes how the model should think and respond."},
    {"id": "06", "say": "Role defines perspective. Kai chooses storyteller instead of detective, and assigns an exact creative mission."},
    {"id": "07", "say": "Task says what to accomplish. Features set length, tone, audience, and format so output matches intent."},
    {"id": "08", "say": "Instead of write a story, Kai asks for a children's science-fiction adventure with simple language and a hopeful ending. Results improve immediately."},
    {"id": "09", "say": "Zero-shot prompting uses instructions alone, with no demonstration example."},
    {"id": "10", "say": "One-shot adds a single example so the model can mirror structure and style."},
    {"id": "11", "say": "Few-shot supplies several examples. The model spots the pattern and applies it to new inputs."},
    {"id": "12", "say": "Examples live in context. Weights stay fixed. The model adapts without retraining."},
    {"id": "13", "say": "Repeat critical instructions so the model prioritizes what you care about most."},
    {"id": "14", "say": "Give the model a way out. If data is missing, say so instead of inventing facts."},
    {"id": "15", "say": "Break complex jobs into steps. Smaller tasks are easier to verify and complete."},
    {"id": "16", "say": "Ask for structured reasoning and self-checks, then verify important results yourself. Better prompts reduce uncertainty; they do not eliminate it."},
    {"id": "17", "say": "Isolated requests forget your name. Without memory, every chat starts from zero."},
    {"id": "18", "say": "Dynamic templates use variables: current message and conversation history assembled before each model call."},
    {"id": "19", "say": "History and the latest message merge into one prompt. Captain Circuit finally recognizes Kai."},
    {"id": "20", "say": "Long chats overflow context. Summarize or compress history into the important memory you need."},
    {"id": "21", "say": "Kai invites Chef Zero to create an indulgent chocolate cake from a simple user request."},
    {"id": "22", "say": "Dr Vita reviews the recipe, suggesting healthier swaps while keeping the dish recognizable."},
    {"id": "23", "say": "That is prompt chaining: one model generates, the next refines, each with a focused role."},
    {"id": "24", "say": "The future is better instructions and better orchestration, not models alone. Welcome to AI Unlocked."},
]

CHAPTERS = [
    {"id": "01", "title": "You're Talking to AI Wrong", "say": "Brilliant or useless: often it is the prompt. Vague asks breed chaos; clarity, context, and right-sized detail are prompt engineering."},
    {"id": "02", "title": "Four Secrets of Better Prompts", "say": "Role, task, features, examples. Define who the AI acts as, what it must do, output constraints, and what good looks like."},
    {"id": "03", "title": "Zero-Shot vs Few-Shot", "say": "Zero, one, or many examples in the prompt teach patterns without changing model weights. In-context learning at work."},
    {"id": "04", "title": "Five Prompt Tricks", "say": "Emphasize key rules, allow honest I do not know, decompose tasks, explain reasoning, and self-check—then verify facts yourself."},
    {"id": "05", "title": "How AI Remembers Your Name", "say": "Memory is engineering: templates inject history and the current message before each call; summarize when threads grow long."},
    {"id": "06", "title": "When AI Reviews AI", "say": "Chef Zero creates; Dr Vita refines. Sequential LLM chains combine complementary perspectives—still verify the outcome."},
]

SCENE_BY_ID = {s["id"]: s for s in SCENES}