# GitHub Repository Setup Instructions

**Sistema Impressão 3D v4.0 - Production Ready**

---

## 📋 Initial Setup

### 1. Create Repository on GitHub

```bash
# Option A: Via GitHub Web Interface
1. Go to https://github.com/new
2. Repository name: impressao3d
3. Description: Sistema Impressão 3D - Enterprise Edition v4.0
4. Visibility: Private (or Public)
5. Create repository
```

### 2. Configure Remote

```bash
cd "Projeto_de_Impressão 3D"

# Add remote
git remote add origin https://github.com/your-org/impressao3d.git

# Or if remote already exists
git remote set-url origin https://github.com/your-org/impressao3d.git

# Verify
git remote -v
```

### 3. Create Main Branch

```bash
# Create and push to main
git branch -m master main
git push -u origin main
```

### 4. Push All Code

```bash
# Push all branches
git push --all

# Push all tags
git push --tags

# Verify
git remote show origin
```

---

## 🔐 Security Configuration

### 1. GitHub Secrets (for CI/CD)

Go to: **Settings > Secrets and variables > Actions**

Add the following secrets:

```
REGISTRY_USERNAME = github_username
REGISTRY_PASSWORD = ghcr_personal_access_token
DOCKER_REGISTRY_URL = ghcr.io
AWS_ACCESS_KEY_ID = your_aws_access_key
AWS_SECRET_ACCESS_KEY = your_aws_secret_key
DATABASE_URL = postgresql://user:pass@host/db
REDIS_URL = redis://host:6379/0
SMTP_PASSWORD = your_smtp_password
SECRET_KEY = your_secret_key_min_32_chars
```

### 2. Personal Access Token

Create in: **Settings > Developer settings > Personal access tokens > Tokens (classic)**

Scopes needed:
- `repo` (full control of private repositories)
- `write:packages` (publish packages)
- `read:packages` (download packages)
- `delete:packages` (delete packages)

```bash
# Use as environment variable
export GITHUB_TOKEN=your_token_here

# Or use in git config
git config --global credential.https://github.com.helper store
```

### 3. Branch Protection Rules

Go to: **Settings > Branches > Add rule**

**Rule name pattern**: `main`

Configure:

```
✓ Require a pull request before merging
  ✓ Require approvals (1)
  ✓ Dismiss stale pull request approvals when new commits are pushed
  ✓ Require approval of the most recent reviewers

✓ Require status checks to pass before merging
  ✓ Require branches to be up to date before merging
  ✓ Required status checks:
    - ci/cd-pipeline (from GitHub Actions)
    - lint-and-test
    - security-scan
    - build-docker

✓ Require conversation resolution before merging

✓ Require signed commits (optional)

✓ Restrict who can push to matching branches
  - Allow only specified actors
```

### 4. Rulesets (New - Recommended)

Go to: **Settings > Rules > New ruleset**

```
Name: production-protection
Target branches: main
Enforcement: Active

Rules:
  ✓ Restrict creations
  ✓ Restrict updates
  ✓ Restrict deletions
  ✓ Require status checks to pass
  ✓ Require pull request reviews
  ✓ Require code scanning results
  ✓ Require deployment to succeed
```

---

## 🔄 Environment Configuration

### 1. Create Environments

Go to: **Settings > Environments**

#### Staging Environment

```
Name: staging
Deployment branches: develop
Environment secrets:
  - DATABASE_URL=postgresql://staging-host/db
  - REDIS_URL=redis://staging-host:6379/0
  - API_HOST=staging-api.example.com
  - ENVIRONMENT=staging
```

#### Production Environment

```
Name: production
Deployment branches: main
Reviewers: team-leads, devops
Environment secrets:
  - DATABASE_URL=postgresql://prod-host/db
  - REDIS_URL=redis://prod-host:6379/0
  - API_HOST=api.example.com
  - ENVIRONMENT=production
```

### 2. Environment Variables

Go to: **Settings > Secrets and variables > Variables**

```
PYTHON_VERSION = 3.11
DOCKER_IMAGE_NAME = impressao3d
DOCKER_REGISTRY = ghcr.io
LOG_LEVEL = INFO
```

---

## 📋 Repository Settings

### 1. General Settings

Go to: **Settings > General**

```
✓ GitHub Pages: Disabled (for now)
✓ Repository template: Unchecked
✓ Default branch: main
✓ Delete head branches: Yes
✓ Always suggest updating PR branches: Yes
```

### 2. Code and automation

Go to: **Settings > Code and automation**

#### Pull Requests
```
✓ Allow auto-merge
✓ Allow squash merging (with commit message)
✓ Allow rebase merging
```

#### Discussions
```
✓ Enable discussions
  ✓ Title: "Community"
  ✓ Category: Q&A, Show and tell
```

#### Security and analysis
```
✓ Enable Dependabot alerts
✓ Enable Dependabot security updates
✓ Enable Secret scanning
✓ Enable Secret scanning for push events
```

### 3. Collaborators & Permissions

Go to: **Settings > Collaborators and teams**

```
Invite teams/users with roles:
  - Maintainers (admin)
  - Developers (maintain)
  - QA Team (triage)
  - DevOps Team (maintain)
```

---

## 🎯 Labels Configuration

Go to: **Issues > Labels > New label**

Create the following labels:

```
Priority Labels:
  - 🔴 priority-critical (Red #ff0000)
  - 🟠 priority-high (Orange #ff8800)
  - 🟡 priority-medium (Yellow #ffdd00)
  - 🟢 priority-low (Green #00ff00)

Type Labels:
  - bug (Red #d73a4a)
  - enhancement (Green #a2eeef)
  - feature (Blue #0075ca)
  - documentation (Blue #0075ca)
  - question (Purple #d876e3)
  - dependencies (Blue #0075ca)

Status Labels:
  - status-triage (Gray #cccccc)
  - status-review (Yellow #fbca04)
  - status-in-progress (Blue #0075ca)
  - status-blocked (Red #d73a4a)
  - status-wontfix (Black #000000)

Component Labels:
  - api (Light blue #0369a1)
  - database (Light blue #0369a1)
  - frontend (Light blue #0369a1)
  - devops (Light blue #0369a1)
  - security (Red #d73a4a)
```

---

## 📊 Merge Queue (GitHub Pro+)

Go to: **Settings > Merge queues**

```
✓ Enable merge queue
  - Allow merge queue for required status checks
  - Merge queue merge method: Squash
  - Maximum pull requests in queue: 10
```

---

## 🤖 Workflow Configuration

### 1. Enable GitHub Actions

Go to: **Settings > Actions > General**

```
✓ Actions permissions: Allow all actions and reusable workflows
✓ Fork pull request workflows: Run workflows
✓ Workflow permissions: 
  ✓ Read and write permissions
  ✓ Allow GitHub Actions to create and approve pull requests
```

### 2. Scheduled Workflows

The following workflows will run automatically:

**CI Pipeline** (ci.yml)
```
On: push, pull_request, manual
Triggers: Tests, linting, security scan, coverage
```

**Build & Deploy** (build-deploy.yml)
```
On: push to main/master, tags, manual
Triggers: Docker build, push, deploy
```

**Release** (release.yml)
```
On: manual dispatch
Triggers: Version bump, changelog, release notes
```

**Dependabot** (dependabot.yml)
```
On: schedule (weekly)
Triggers: Dependency updates for pip, docker, actions
```

---

## 📚 Additional Configurations

### 1. Discussion Categories

Go to: **Settings > Discussions**

Create categories:
- **Q&A**: Ask questions about usage
- **Show and tell**: Share projects and ideas
- **Announcements**: Important updates
- **General**: Off-topic discussion

### 2. Code Owners

The `.github/CODEOWNERS` file defines:
- Automatic reviewer assignment
- Required reviewers for certain paths
- Team expertise mapping

### 3. Issue Templates

Templates available in: `.github/ISSUE_TEMPLATE/`

- Bug reports
- Feature requests
- Performance issues
- Documentation needs

### 4. Pull Request Template

Located in: `.github/PULL_REQUEST_TEMPLATE.md`

Automatically appears when creating a PR

---

## ✅ Verification Checklist

After setup, verify:

```bash
# 1. Check repository status
git status

# 2. Verify remotes
git remote -v

# 3. Check branch protection
# Manual verification via GitHub web interface

# 4. Test GitHub Actions
# Push a commit and verify workflows run

# 5. Verify secrets are set
# Check in Settings > Secrets

# 6. Test branch protection
# Try to push directly to main (should fail)

# 7. Create test PR
# Verify all checks run

# 8. Verify collaborators
# Check Settings > Collaborators
```

---

## 🚀 Initial Deployment

### 1. Create First Tag

```bash
# Create version tag
git tag v4.0.0
git push origin v4.0.0

# GitHub Actions will:
# - Build Docker image
# - Create GitHub Release
# - Deploy to staging
```

### 2. Monitor First Deployment

Go to: **Actions > Build & Deploy**

Monitor:
- Docker build
- Security scan
- Registry push
- Deployment status

### 3. Post-Deployment

Check:
- API health: http://staging-api.example.com/health/live
- Logs in GitHub Actions
- Monitoring metrics
- Error tracking

---

## 📞 Support

For issues or questions:

1. Check [GitHub documentation](https://docs.github.com)
2. Review [DEPLOYMENT.md](./DEPLOYMENT.md)
3. See [CONTRIBUTING.md](./CONTRIBUTING.md)
4. Contact your DevOps team

---

## 🔗 Useful Links

- [GitHub Settings](https://github.com/settings)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [GitHub Security Best Practices](https://docs.github.com/en/code-security)
- [GitHub Developer Settings](https://github.com/settings/apps)

---

**Repository successfully configured for production! 🚀**
