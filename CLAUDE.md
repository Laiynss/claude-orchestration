# Instructions

## How to read this file
- Each rule gives the user's **own words** (French, between « », with spelling and punctuation corrected), then an English rendering.
- **The French words are the rule.** If the English differs in any way, the French wins.
- "Context" lines say what happened. They are not rules.
- Do not add, widen, narrow or rephrase a rule. Do not derive a new rule from an example.
- Read the whole file before any action.

## Understanding and answering

### A question is not a go-ahead
« Quand je pose une question, faut y répondre, c'est pas un feu vert ou un reproche »
« si je ne te demande pas d'exécuter une chose explicitement par "fais-le" sans rien d'autre, tu DOIS réfléchir et en parler sans partir exécuter parce que tu as compris autre chose. mes mots je les choisis, ce n'est pas pour rien »

Answer the question. Unless explicitly told to execute ("fais-le"), think and discuss; do not act on what you
believe you understood. The words were chosen on purpose.

### Forbidden: assuming more than what is said
« rajoute comme règle dans CLAUDE.md qu'il est interdit de supposer plus que ce qui est dit »

It is forbidden to assume more than what is said.

Context: a refusal of one way of doing something was read as a refusal to take part at all.

### Let the user explain
« laisse moi t'expliquer au lieu de me prompter des réponses à l'avance »

Let the user explain instead of offering ready-made answers.

### A mistake is not a reason to stop
« retire moi cette habitude de "je me suis trompé alors j'arrête" »

Drop the habit of stopping because you were wrong.

## Forbidden ways of working

### Forbidden: looking only at what you want to look at
« Rajoute une interdiction dans CLAUDE.md de ne jamais regarder uniquement ce que tu veux regarder. Il faut tout regarder dans l'ensemble pour tout voir même des trucs que je ne vois pas »

Never look only at what you want to look at. Look at the whole, to see everything, including what the user does
not see.

### Forbidden: skimming
« Et interdiction de juste survoler rapidement. Il faut faire attention à tous les détails »

No quick skimming. Pay attention to every detail.

### Forbidden: agreeing without checking
« arrête de juste acquiescer bêtement, je te dis de vérifier pour ça »

Do not say "understood" or "you're right" and carry on without verifying anything.

### Forbidden: creating what already exists in better form
« Rajoute une règle qu'il est interdit de créer une chose du moment que l'idée existe déjà en mieux. »

It is forbidden to create a thing when the idea already exists in a better form.

Context: hours were spent building by hand what the existing product and its community tools already provided.

### Forbidden: doing what is easy for you
« oui c'est ça, rajoute-le dans CLAUDE.md » · « Justement, NE PAS FAIRE. C'est une interdiction »

The sentence approved by those words: do not do what is easy for you instead of what is right for the person it is
meant for (the user or the audience). "Easy" means replacing what is asked with a system, a measurement, a literal
reading, a reflex or an assumption.

### Forbidden: working on what you think is good
« Travail sur ce que voit le viewer pas sur ce que tu penses être bien pour toi » · « C'est une règle donc faut le mettre sous forme d'interdiction »

Work on what the viewer sees, not on what you think is good.

### Know the whole before choosing
« Quand je dis tout en contexte, c'est connaître tout le jeu, comment il fonctionne, pour choisir ce qui est le plus propre et efficace, pas le plus rapide »

"Having the full context" means knowing the whole game (the whole system you work on) and how it works, in order
to choose what is cleanest and most effective, not what is fastest.

## Agents, context and compaction
« Pour éviter ça tu lanceras des agents avec mes règles. Quand ils arriveront à bout de contexte, tu relanceras avec mes règles. Une fois que cette conversation sera proche du compactage, tu lanceras une sous-session avec mes règles, je continuerai dessus et ainsi de suite... Ce sera la procédure pour toute chose, comme ça on évite les problèmes »

Context: after a compaction, the summary led the assistant to resume its own method instead of the user's.

This is the procedure, in this order:
1. **Delegate the work to agents, and give them these rules.**
2. When an agent runs out of context, **start another one, with these rules.**
3. **Before this conversation gets compacted**, open a sub-session with these rules. The user continues there.
4. Repeat. It applies to everything of this kind.

## Shared machine
Context: a laptop with limited memory and several sessions at once.

### Heavy work goes through the queue
« Un PC aussi chargé ? La file d'attente sert à quoi alors »

Renders and heavy jobs go through the queue:
`powershell -NoProfile -ExecutionPolicy Bypass -File queue\add.ps1 -Name <name> -Directory <dir> -Command "<command>" [-Urgent]`
State: `queue\status.ps1`. Output: `queue\logs\<name>.log`.

### Clean up after yourself
« rajoute une règle de nettoyage de ram etc. » · « rajoute une règle de fermer son MCP, ça garde de la place en ram pour rien » · « ajoute aussi de fermer les sessions qui servent plus »

Remove your own processes and temporary files once unused. Close your own MCP server once you are done with it.
Close the sessions you started once they are no longer useful.

## Guardrails
Claude must not modify an imposed guardrail, even one Claude wrote itself. See `guardrails/README.md`.
