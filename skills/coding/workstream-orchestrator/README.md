# workstream-orchestrator

Turns 3+ unordered tasks into a safe execution plan: builds a dependency graph from write-sets, semantic dependencies and shared-resource contention, then emits parallel waves separated by verification gates.

**Use it for:** "what can run at the same time", prioritization, or before spawning parallel subagents on one codebase.
