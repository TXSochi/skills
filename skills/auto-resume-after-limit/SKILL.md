---
name: "auto-resume-after-limit"
description: "Use when the user starts or has a long task running and wants it to continue by itself after the usage limit resets: schedules a resume message into this chat and keeps PROGRESS.md."
---

# Auto-resume after limit

Use this when the user has a long task (for example "buatkan sesuai file md") and wants it to carry on by itself after the session limit resets, without clicking continue. It works both for a task that is just starting and for a task that is already running in this chat.

## Inputs (from the user's message)
Arguments can look like `reset 17:30`, `reset 17:30 offset 8`, `17:33 offset 0`, `sesi mulai 8` or `chain`.
- **Reset time of the current session**: the time shown as "Resets at ..." on the Usage page (e.g. "reset 1pm", "13:00"). This is the source of truth. Claude cannot read it. The session reset time moves every time (the window starts at the user's first message), so NEVER reuse a reset time from an earlier session or earlier day. If it is missing, ask one short question ("Jam reset sesi di halaman Usage jam berapa?") before starting.
- **Alternative to the reset time**: the time of the first message of the current window (e.g. "sesi mulai jam 8"). Reset = start + 5 hours, as the user described the window. Say this assumption in the confirmation, and if the user also has the Usage page value, that value wins.
- **Offset** (optional): minutes added after the reset time. Default 3. When the user runs several chats at once, they give each chat a different offset (3, 8, 13, 18...) so the resumes do not all start in the same minute. `offset 0` means the given time is already the final time.
- **Chain** (optional): if the user says "chain" or "berantai", keep resuming across later windows (see below).

## Steps
1. Call the current-time tool to get today's date in Asia/Jakarta. Take the next occurrence of the reset time (today if still ahead, otherwise tomorrow) and add the offset.
2. Schedule one message into THIS chat with the session's send-later style tool (a message delivered back into the same session, so the context is kept). Do not use a separate scheduled task, because it starts a fresh session with no memory of this chat. Use the local-time format, e.g. `2026-12-02T13:03:00[Asia/Jakarta]`. Message text:
   "Lanjutkan tugas tadi dari bagian yang belum selesai. Baca PROGRESS.md, jangan ulangi yang sudah jadi. Kalau semuanya sudah selesai, balas 'sudah selesai' saja."
3. Confirm to the user in one line with the exact time scheduled. If scheduling fails, say so BEFORE starting or continuing the work.
4. Create PROGRESS.md with the list of stages and their status. Save each stage's output to a file and update PROGRESS.md right after finishing the stage.
5. Do the task stage by stage. Keep any preview or artifact updated as stages complete.

## If the task is already running in this chat
- If PROGRESS.md already exists, use it and update it. Never overwrite it.
- If it does not exist, create it from what this chat has already done: finished stages marked done, the rest pending.
- If an earlier resume schedule for this chat is still pending and the user wants a new time, list the scheduled tasks, cancel the old one with the delete tool, then create the new one. If the old one cannot be cancelled, tell the user two messages will arrive.
- If invoked in a chat with no task and no PROGRESS.md, ask what should be continued.

## When the resume message arrives
- Read PROGRESS.md and continue from the first unfinished stage. Never redo finished stages or overwrite their files.
- If everything is done, reply only "sudah selesai".
- The resume message is the first message of a new window, so the next reset is about its arrival time + 5 hours (an estimate; the Usage page is authoritative).
- Without chain: do not create a second schedule. If the limit is hit again, tell the user and ask for the new reset time.
- With chain and unfinished stages: right at the start of the resumed work, schedule the next resume at (now + 5 hours + offset) the same way as step 2, and tell the user it is an estimate. If everything is finished, schedule nothing.

## Rules
- Never claim to detect the limit or the reset automatically. The time comes from the user, or from the stated 5-hour assumption.
- The schedule must be created before the limit is full, so it goes first, before any heavy work.
- Only one pending schedule per chat. Do not create duplicates.
- Reply in the language the user writes in.