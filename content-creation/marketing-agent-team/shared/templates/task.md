# Task

- **Task ID:** {task_id}
- **Project:** {project_id}
- **Raised by:** {agent}
- **Created:** {created_at}
- **Deadline:** {deadline}

## Action required

{exact_action}

Write this as one clear instruction: what to do, step by step, with no open choices unless a choice is unavoidable.

## Reason

{reason}

## Materials to provide

{materials}

List each item with its format and where to upload it. Example: "Vertical video, 9:16, 10 to 20 seconds, filmed in good light, saved as MP4."

## Return path

{return_path}

When you complete the task, mark it done with: `python3 shared/scripts/store.py complete-task <db> <task_id>`
