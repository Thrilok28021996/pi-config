---
name: isolate
description: Start every code change in its own branch cut from origin/main. Use before any repository edit. Never commit to main.
---

# Isolate

Give every editing task its own branch, cut from the latest `origin/main`
unless the user names a different base. Never build on `main`, never reuse
another task's branch.

## Steps

1. **Sync**: `git fetch origin`.
2. **Clean check**: `git status --short`. Uncommitted work? Ask the user
   before proceeding; never stash or discard it yourself.
3. **Name the task**: lowercase-with-hyphens plus a short unique suffix,
   e.g. `user-auth-0816a`. If the name exists, pick another — never force
   or reuse.
4. **Create the branch**:

   ```bash
   git switch -c agent/<task-name> origin/main
   ```

   Follow the repo's own branch conventions when it defines them.

5. **Verify**: `git branch --show-current` must print your new branch, not
   `main`.
6. **Runtime**: confirm the repo's required runtime version and install
   dependencies inside the branch when the task's checks need them.

## Parallel tasks only

When running multiple tasks at once, give each its own git worktree:

```bash
git worktree add <worktrees-dir>/<task-name> -b agent/<task-name> origin/main
```

Use a directory outside the checkout, or a gitignored one inside it, so
worktrees cannot be committed by accident.

## Remember

- Worktrees do not isolate dev-server ports or shared databases.
- The plan's file list bounds the edit; files outside it are out of scope —
  ask, do not touch.
