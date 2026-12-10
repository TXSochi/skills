---
name: "revision"
description: "Use for revising a specific part of an existing website or file (by screenshot or description): do not read or rewrite the whole file, and apply the change to every breakpoint and state."
---

# Revision

Goal: change only the part the user points to, with as few tokens and as little time as possible, and make the change complete: desktop, tablet, mobile and every state of that element.

## Core rules

- Do not read the whole file. Do not rewrite the whole file. Do not republish or regenerate everything for a small change.
- Locate the part first, read only that part with its surrounding lines, then change it with a small exact edit (Edit tool, or `edits` old/new text pairs when publishing an artifact).
- Never output the full file again just to change a few lines.
- A revision is not done until it is applied everywhere that element appears: all breakpoints and all states (see Step 3).

## Step 1: Find the part the user means

The user points to it by screenshot, by description, or both.
- Screenshot: read the visible text, labels, colors and layout in the image, and turn them into search terms (a heading text, a button label, a class or id name, a unique string). If the image has an annotation (circle, arrow, note), that is the target.
- Description: use the section name, visible text or element type they gave as search terms.
- If the target is still ambiguous after searching (two or more equally likely places), ask one short question or offer the candidates. Do not guess and edit.

## Step 2: Read only what is needed

- Search the file for the term (grep or a shell search) and note the line numbers.
- Read only those line ranges plus a few lines of context (for example 20 to 60 lines), not the whole file. For large files, read the structure first (a list of section ids, classes or headings) instead of the content.
- Do not re-read what is already visible in this conversation.

## Step 3: Find everything the change touches (including responsive)

Before editing, search for every place the target is defined or overridden, so the change lands everywhere:
- The same class, id or selector in other places, including every `@media` rule (mobile, tablet, large screens), container queries, and utility classes such as `md:` or `lg:` prefixes.
- All states of the element: hover, focus, active, disabled, open/closed, selected, dark mode, and any animation or JavaScript that sets its size, color, text or position.
- Mobile-specific copies of the element (a separate mobile menu, a duplicated hero for small screens, `hidden md:block` pairs).
- Shared things (a CSS variable, a shared class, a component used in many places). If changing it would affect other sections, change only this instance (a new class or a scoped rule) or tell the user what else will change and ask.

The revision the user asked for (for example "make the button bigger") applies on every breakpoint, scaled sensibly for small screens. Do not leave desktop changed and mobile untouched.

## Step 4: Make the edit

- One small, exact replacement per change. Keep the existing code style, naming, spacing and indentation.
- Change only what was asked. No refactors, no restyling of neighbors, no new features, no copy changes the user did not request.
- Keep the footer credit and any required fixed text exactly as it is.
- If the file is a published artifact, republish with small `edits` on the same artifact instead of resending the whole page.

## Step 5: Verify small, at three widths

- Check only the changed area, not the full page: a cropped screenshot or render of that section at desktop (1440), tablet (768) and mobile (390), or just the edited lines if no render is possible.
- Confirm nothing overflows, overlaps or breaks at those widths, and that hover/focus states still look right.
- Compare with the user's screenshot or description. If it does not match, fix it with another small edit.

## Step 6: Report briefly

Tell the user in one or two sentences what changed and where (section or line), which breakpoints were updated, and any side effect found in Step 3. Do not recap the steps.

## When not to use this skill

- The user asks for a redesign or a rebuild of the whole page.
- The change is large and spans many sections. Say so, and propose doing it section by section instead of rewriting everything at once.