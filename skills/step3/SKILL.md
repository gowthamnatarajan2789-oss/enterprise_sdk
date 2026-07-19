---
name: step3-github-pr
description: Open a GitHub pull request that contains the generated YAML update.
---

## Skill
Use this skill to move the YAML artifact into a reviewable branch and PR.

### Responsibilities
- Write the generated YAML to the requested output file.
- Create a branch and commit the YAML update.
- Open the pull request and capture the PR URL.

### Constraints
- Do not proceed without validated YAML content.
- Keep branch naming traceable to the Jira issue.
- Treat GitHub failures as hard, visible workflow failures.
