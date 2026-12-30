# Maintainer workflow

The repository is public but write and merge authority are intentionally restricted to the Convui maintainer, currently @josewfontana.

## First publication (one-time)

After verifying the remote is empty, initialize/push the local project:

```sh
git init -b main
git add .
git commit -m "Initial Convui Organic v0.2.0"
git remote add origin https://github.com/convui/organic.git
git push -u origin main
```

If the remote already contains a commit, fetch and inspect it instead of force-pushing or overwriting its history.

## Protect main

After main exists in each repository, open:

- https://github.com/convui/organic/settings/branches
- https://github.com/convui/convui/settings/branches

Add a branch protection rule for `main`:

- Require a pull request before merging, with one approval and review from Code Owners.
- Dismiss stale approvals after new code changes.
- Require conversation resolution.
- Restrict who can push to this branch: @josewfontana only.
- Disable force pushes and branch deletion; enforce administrator rules as well.
- The maintainer must have a narrowly scoped exemption from PR approval requirements for their own changes, because a PR author cannot approve their own PR. Classic branch-protection bypass may also permit direct pushes by that specific maintainer; use it only when intentionally needed. Continue using feature branches and PRs as normal practice.
- Add required status checks only after the CI jobs are visible and passing. Do not select a non-existent job in advance.

Ensure the organization's base repository permissions are Read and no other person/team has Write, Maintain, Admin or Triage privileges unless explicitly trusted. Outsiders can submit PRs, comments and issues; formal approval, merging, triage and moderation authority stays with the maintainer. Issue creators can manage their own issues within GitHub's normal rules.

Both repositories should contain the same `.github/CODEOWNERS` entry:

```
* @josewfontana
```

This file alone does not protect a branch; the corresponding protection rule must be enabled in GitHub settings. Documentation: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule
