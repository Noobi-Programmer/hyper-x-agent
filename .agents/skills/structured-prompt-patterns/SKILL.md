---
name: structured-prompt-patterns
description: Applies 4 high-leverage prompting patterns (Role, Iterative Refinement, Chain-of-Thought, and Adversarial Review) for research, architecture, and code critique.
---

# Structured Prompting Patterns

## 1. Role Prompting
Assign domain authority, track record, and an explicit output contract:
- Include: persona expertise + task + required sections (`Recommendation`, `Reasoning`, `Strengths`, `Limitations`).

## 2. Iterative Refinement (Multi-Turn)
Start with a broad first-pass draft, then run targeted critique turns:
- Reduce bias / ambiguity, add edge-case handling or skip logic, reorder general-to-specific, and strip unnecessary jargon.

## 3. Chain-of-Thought (Stage-by-Stage)
Force explicit reasoning before conclusions:
- Instruct: *"Walk through the analysis step by step. For each step, state what you are checking and why before showing the result."*

## 4. Adversarial Review
Assign a skeptical peer-reviewer persona before shipping:
- Instruct: *"Act as a harsh but fair reviewer. Identify weaknesses, threats to validity, edge-case failures, security gaps, and limitations."*
