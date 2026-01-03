# Docusaurus Deployment Guide

## GitHub Pages Deployment

This Docusaurus site is automatically deployed to GitHub Pages when changes are pushed to the `001-ros2-fundamentals` branch.

### Deployment URL

The site is deployed to:
```
https://[username].github.io/ai-book-paid-claude/
```

Replace `[username]` with your GitHub username.

### How It Works

#### Automatic Deployment (On Push)

1. **Trigger**: Push to `001-ros2-fundamentals` branch
2. **Workflow**: `.github/workflows/deploy-docusaurus.yml` runs automatically
3. **Steps**:
   - Checkout code
   - Install Node.js (v18)
   - Install npm dependencies
   - Build Docusaurus (`npm run build`)
   - Upload build artifact to GitHub Pages
   - Deploy to GitHub Pages

4. **Result**: Site goes live at `https://[username].github.io/ai-book-paid-claude/` within 1 minute

#### Pull Request Validation

1. **Trigger**: Open PR to `001-ros2-fundamentals` branch
2. **Workflow**: `.github/workflows/validate-docusaurus.yml` runs automatically
3. **Checks**:
   - **Lint & Types**: TypeScript type checking
   - **Build & Links**: Full production build + dead link detection
   - **Accessibility**: Lighthouse CI audit (target: 90+ accessibility score)
   - **Build Time**: Performance benchmarking

4. **Result**: PR shows status checks; must pass before merging

### Manual Deployment

To trigger deployment manually:

1. Go to **Actions** tab in GitHub
2. Select **Deploy Docusaurus to GitHub Pages** workflow
3. Click **Run workflow** button
4. Wait for build to complete (~2–3 minutes)

### Build Time Benchmark

- **English (en) build**: ~1.95 seconds
- **Urdu (ur) build**: ~8.08 seconds
- **Total**: ~10 seconds (both locales)

### Local Build & Testing

```bash
# Install dependencies
npm install

# Development server (live reload)
npm start

# Production build
npm run build

# Test production build locally
npm run serve
```

### Environment Setup

No special environment variables needed for deployment. GitHub Actions automatically:
- Detects the `baseUrl: /ai-book-paid-claude/`
- Configures GitHub Pages settings
- Builds both `en` and `ur` locales

### Troubleshooting

#### Deployment Failed

1. Check workflow logs: **Actions** tab → **Deploy Docusaurus** → click failed run
2. Common issues:
   - `npm install` failure: Check `package-lock.json` is committed
   - Build failure: Check TypeScript errors in logs
   - Artifact upload: Check disk space in logs

#### Site Shows 404 After Deploy

1. Verify baseUrl in `docusaurus.config.ts`: `baseUrl: '/ai-book-paid-claude/'`
2. Check GitHub Pages settings: **Settings** → **Pages** → Should show "Source: Deploy from a branch"
3. Wait 2–3 minutes for DNS propagation

#### Locale Dropdown Not Working

1. Check that both `en` and `ur` locales are configured in `docusaurus.config.ts`
2. Verify i18n directories exist: `i18n/{en,ur}/docusaurus-plugin-content-docs/current/`
3. Rebuild: `npm run build`

### CI/CD Status Badge

To add deployment status to README:

```markdown
![Deploy Status](https://github.com/[username]/ai-book-paid-claude/actions/workflows/deploy-docusaurus.yml/badge.svg?branch=001-ros2-fundamentals)
```

### Next Steps

- **Enable GitHub Pages**: Settings → Pages → Branch: `001-ros2-fundamentals` / Folder: `/ (root)`
- **Add custom domain** (optional): Settings → Pages → Custom domain
- **Enable enforce HTTPS** (recommended): Settings → Pages → Enforce HTTPS

### Performance Monitoring

Lighthouse CI runs on every PR:
- **Target Accessibility Score**: 90+ (all pages)
- **Target Performance Score**: 80+ (main page)
- **Target Best Practices**: 90+

Reports are available in GitHub Actions artifacts.

---

**For questions or issues, refer to:**
- [Docusaurus Deployment Docs](https://docusaurus.io/docs/deployment)
- [GitHub Pages Docs](https://docs.github.com/en/pages)
