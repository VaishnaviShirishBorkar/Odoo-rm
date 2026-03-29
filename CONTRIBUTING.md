# Contributing

Thanks for contributing to the Reimbursement Management System.

## Development Workflow

1. Fork or branch from the default branch.
2. Keep changes scoped to a single feature or bug fix.
3. Use clear commit messages describing intent and impact.

## Local Validation

Before opening a pull request:

1. Start backend and verify `http://localhost:8000/api/health` returns healthy.
2. Run frontend checks:

```bash
cd frontend
npm ci
npm run build
```

3. Validate affected role flows (employee, manager, admin) if your change touches auth, approvals, or dashboards.

## Pull Request Checklist

1. Include a concise summary of what changed and why.
2. Link related issue(s), if applicable.
3. Add UI screenshots for frontend changes.
4. Note manual and/or automated test coverage.

## Security

- Do not commit real secrets (database URLs, API keys, SMTP credentials).
- Prefer environment variables for all sensitive configuration.
