---
name: product-design
description: Guide digital product design conceptualization and early-stage ideation with opinionated, contemporary best practices. Use this skill whenever users are brainstorming interfaces, thinking through user journeys, starting new features, designing flows, or need design guidance on accessibility, usability, and visual hierarchy. Trigger on any request mentioning "design thinking," "user experience," "interface concept," "design approach," "should we design," or similar early-stage design activities. Do NOT use this for detailed pixel-perfect mockups or production design specs — use design tools for those. DO use this for conceptual guidance, design direction, and foundational thinking.
---

# Digital Product Design: Early-Stage Conceptualization Guide

This skill helps you brainstorm and conceptualize digital products with opinionated, modern design best practices rooted in **accessibility**, **usability**, and **visual hierarchy**.

## Core Principles

### 1. Accessibility First, Always
- **Color contrast**: Minimum WCAG AA (4.5:1 for text). Never rely on color alone.
- **Keyboard navigation**: Every interaction must be keyboard-accessible. Tab order should be logical.
- **Screen reader support**: Semantic HTML, clear labels, alt text mentality — even in conceptual sketches.
- **Motion**: Avoid auto-playing animations or quick flashing. Respect `prefers-reduced-motion`.
- **Text size**: Base font should be legible (16px+). Allow scaling without breaking layout.

### 2. Usability & Task Flow
- **Task-centric design**: Start with the core user task, not the aesthetic. What is the user trying to do?
- **Reduce cognitive load**: Limit choices on a screen. Follow progressive disclosure — show what's relevant now.
- **Consistency**: Similar actions should look and feel the same. Learn from platform conventions (iOS, Material Design, web standards) but don't blindly copy.
- **Error prevention > error recovery**: Make it hard to do the wrong thing. When errors happen, be specific and helpful.
- **Feedback loops**: Users need to know if their action worked. Instant visual feedback matters.

### 3. Visual Hierarchy & Information Architecture
- **Dominant focal point**: One primary action per screen. Everything else supports it.
- **Size, color, contrast, proximity**: Use these strategically to guide the eye.
- **Whitespace is not wasted space**: It reduces cognitive load and helps group related content.
- **Typography matters**: Clear hierarchy in font sizes, weights, and colors. Usually 2-3 typefaces max.
- **Functional color**: Colors should signal meaning (red = error, green = success). Avoid purely decorative color.

---

## Design Process: Early Stage

### Phase 1: Understand the Problem
Before designing anything:
1. **Define the user need** — Who are we designing for? What's their goal?
2. **Identify constraints** — Platform (web/mobile/responsive), accessibility requirements, technical limitations?
3. **Success criteria** — How will you know the design works? (E.g., "New users complete signup in <2 min")

### Phase 2: Conceptualize the Flow
- **Map the happy path** — Draw out the main user journey in steps.
- **Consider edge cases** — What happens on error? Empty state? First time?
- **Identify decision points** — Where does the user need to make a choice?
- **Think about states** — Loading, disabled, active, selected, error — how does the UI reflect these?

### Phase 3: Sketch Information Architecture
- **Group related content** — What goes together?
- **Define sections** — Header, body, footer, sidebar? Where does each piece live?
- **Plan the focal point** — What's the primary action? Make it obvious.
- **Consider mental models** — Does the structure match how users think about this task?

### Phase 4: Apply Design Principles
Once structure is in place, layer on:
- **Hierarchy** — Emphasize what matters most.
- **Accessibility** — Semantic grouping, contrast, keyboard nav.
- **Consistency** — Use familiar patterns. Don't reinvent wheels.
- **Feedback** — Show state changes. Confirm actions.

---

## Modern Design Patterns & Approaches

### Micro-interactions
- **Hover states**: Desktop users need visual feedback that something is clickable.
- **Loading indicators**: Show progress for delays >1s. Skeleton screens > spinners for perceived performance.
- **Transitions**: Smooth 200-400ms transitions can feel faster, but avoid overdoing it.
- **Validation feedback**: Real-time is better than post-submit (e.g., "Email already in use" as user types).

### Information Patterns
- **Cards**: Useful for grouping related content, but avoid "card soup" — not everything needs a card.
- **Lists**: Simple, familiar. Use smart sorting/filtering to keep relevant items visible.
- **Empty states**: Design these! They're opportunities to help or delight, not just blank screens.
- **Modals/Dialogs**: Only for critical decisions or self-contained tasks. Don't modal-spam.

### Mobile-First Thinking
- **Touch targets**: 44x44px minimum. Spacing matters on small screens.
- **Thumbreach zones**: Easier to tap bottom-center on mobile.
- **Responsive patterns**: Content stacking, sidebar collapse, bottom sheets — think mobile first, scale up.
- **Input methods**: Mobile users expect tap, not hover. Single-column forms > multi-column.

---

## Questions to Ask Yourself

When conceptualizing, constantly check:

1. **What's the core task?** Can I explain it in one sentence?
2. **Who's using this?** Can they easily understand the interface without training?
3. **What could go wrong?** How do errors surface and how are they fixed?
4. **Is it accessible?** Can someone use this with a keyboard only? With a screen reader?
5. **Is it consistent?** Does it follow conventions or break them for good reason?
6. **Can I remove anything?** Every element should earn its space.
7. **How will it look on mobile?** Does the layout make sense at 375px wide?

---

## Red Flags (Watch Out For)

- 🚩 **Too many choices on one screen** — Reduce to 2-3 primary actions.
- 🚩 **Hierarchy unclear** — If the most important thing isn't obvious, restructure.
- 🚩 **Relying on color alone** — Always add icons, text, or patterns. Color blindness is real.
- 🚩 **No error handling** — What if the network fails? The form is invalid? Design for it.
- 🚩 **Keyboard nav forgotten** — If you can't tab through it, it's not accessible.
- 🚩 **Inconsistent language** — "Delete" vs. "Remove" vs. "Trash" — pick one.
- 🚩 **No feedback loops** — Users shouldn't wonder if their action worked.
- 🚩 **Decoration over function** — Save the "cool animations" for when it adds clarity.

---

## When to Use This Skill

**Perfect for:**
- "How should we approach the redesign of the onboarding flow?"
- "I'm starting a new feature. What's the best way to think about the UX?"
- "What are some modern patterns for this kind of interaction?"
- "Does this design have accessibility issues? How should we fix them?"
- "Help me brainstorm the information architecture for a dashboard."

**Not ideal for:**
- Pixel-perfect mockups (use Figma, Adobe XD, etc.)
- Production specs & handoff documentation (use design systems, component libraries)
- Detailed visual design (colors, typography fine-tuning, brand consistency)
- Interaction details that need animation specs

---

## Output Examples

When you use this skill, you'll get:
- **Conceptual flow diagrams** (text-based or simple ASCII sketches)
- **Information architecture breakdowns** (how to organize screens/sections)
- **Design direction** (actionable guidance on patterns, accessibility, usability)
- **Edge case scenarios** (error states, empty states, success confirmations)
- **Questions to validate** your thinking with stakeholders

---

## References & Further Reading

- **WCAG 2.1** (Web Content Accessibility Guidelines): The gold standard for digital accessibility.
- **Nielsen Norman Group**: Authoritative on usability research and patterns.
- **Material Design** and **Human Interface Guidelines** (Apple): Modern, opinionated systems worth learning.
- **Don Norman, "Design of Everyday Things"**: Foundational mental models for usable design.
