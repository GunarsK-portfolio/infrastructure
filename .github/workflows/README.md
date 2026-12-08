# GitHub Actions CI/CD

## Workflows

### CI Pipeline (`ci.yml`)

Runs on:

- Pull requests to `main` or `develop`
- Pushes to `main` or `develop`
- Manual workflow dispatch

**Jobs:**

1. **Shell Script Lint** - Lint the shell scripts with ShellCheck
2. **Python Lint** - Check Python scripts with flake8
3. **Terraform Lint** - `terraform fmt`, `terraform validate` and TFLint
4. **Repo checks** - YAML lint, Docker Compose validation, secret scanning
   (TruffleHog), Markdown lint and workflow lint (actionlint), from the shared
   workflows in [GunarsK-portfolio/workflows][workflows]
5. **CI Success** - Fails if any job failed or was cancelled

[workflows]: https://github.com/GunarsK-portfolio/workflows
