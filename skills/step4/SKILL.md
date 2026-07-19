---
name: step4-jira-closeout
description: Transition the Jira tracking task to a completed state after the PR is created.
---

## Skill
Use this skill when the automated workflow is ready to finalize the original tracking issue.

### Responsibilities
- Determine the appropriate done or completed transition.
- Execute the transition request.
- Send final status notifications.
- Clean up the workflow state after closure.

### Constraints
- Require a valid issue key and PR URL.
- Never force a transition unsupported by the board.
- Preserve closeout evidence in notifications and logs.
