---
commit_ref: 5f13bec3c4389da8655b246b03fb4c0c659bab01
title: "sale_project_report-exclude-non-confirmed-SO"
author: "laurens kooijman <laurenskooijman@gmail.com>"
session_id: 01a27e1a-0a3a-7594-a0c5-ad473744a4f4
action: implement
state: completed
date_completed: 2026-12-16
harness: pi
provider: mistral
model: deepseek-v4-1-flash-1017
sandbox: none
input_tokens: 27593
output_tokens: 10071
---

# sale_project_report-exclude-non-confirmed-SO

Note: @Clanker refers to the "ai agent" (you) who is working on this prompt file.

@Clanker when working on this prompt file, make sure to:

- Read the `AGENTS.md` to get an understanding of the project
- Read task section and prepare a list of todos
- Update the todo list while working on task

@Clanker When task is completed set frontmatter state to review. If you have access to session info add token count and session id. Prompt the author to verify the results.

## Task

In the Module `sale_project_report` add to the report sql query, the clause that the sale order should be confirmed ("state" == "sale").

## Worklog

@Clanker Add a summary here once the task has been completed.

- Added `AND so.state = 'sale'` to the `planned`, `allocated` and `timesheet`
  CTEs of the `project.report` SQL query in
  `sale_project_report/report/project_report.py`, next to the existing `active` clause.
- Verified on database `17.0`: the report query runs, a draft sale order
  contributes `0.0` planned hours and the same order contributes `10.0` planned
  hours after confirmation. Test data was removed afterwards.
- Module updated without errors (`./task update-module 17.0 addons/sale_workflow/sale_project_report`).
  The module has no test files, so `./task test-module` reports 0 tests.

@Clanker If author confirms results set frontmatter state to completed, otherwise to aborted. Update date, harness, sandbox, provider and model. If you have access to session info update token count. Finally, update the changelog with the most important changes.
