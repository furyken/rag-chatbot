# Git Workflow

## Branching
Create a short-lived feature branch from main for each change. Name branches after the work, such as feature/login-form. Merge through a pull request so the team can review the code.

## Undoing Changes
To undo a commit that is already pushed, use git revert, which creates a new commit that reverses the change and keeps shared history intact. Use git reset only on local commits that nobody else has pulled, because it rewrites history.

## Merge versus Rebase
Merge preserves the exact history by adding a merge commit. Rebase replays your commits on top of another branch to produce a linear history. Never rebase commits that have been pushed to a shared branch.

## Commit Messages
Write a short imperative summary line under 72 characters, followed by a body that explains why the change was made.
