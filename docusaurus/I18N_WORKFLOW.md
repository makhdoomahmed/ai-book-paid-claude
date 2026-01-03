# Internationalization (i18n) Workflow

This document describes how to manage English-to-Urdu translations for the ROS 2 Fundamentals documentation.

## Overview

The project uses Docusaurus 3.x native i18n support with:
- **English (en)**: Default locale, LTR text direction
- **Urdu (ur)**: Secondary locale, RTL text direction

### Directory Structure

```
docusaurus/
├── docs/                          # English source documentation (primary)
│   ├── chapter1/
│   ├── chapter2/
│   └── ...
├── i18n/
│   ├── en/
│   │   ├── docusaurus-plugin-content-docs/current/   # English doc overrides (if needed)
│   │   └── docusaurus-theme-classic/                  # English UI strings
│   │       ├── navbar.json
│   │       ├── footer.json
│   │       └── common.json
│   ├── ur/
│   │   ├── docusaurus-plugin-content-docs/current/   # Urdu translated docs
│   │   └── docusaurus-theme-classic/                  # Urdu UI strings
│   │       ├── navbar.json
│   │       ├── footer.json
│   │       └── common.json
└── scripts/
    └── manage-translations.sh      # Translation management utility
```

## Translation Workflow

### Step 1: Initialize Urdu Translation Structure

For new projects or to reset Urdu content:

```bash
cd docusaurus
bash scripts/manage-translations.sh init-urdu
```

This creates Urdu versions of all English docs with a `.ur.md` suffix, ready for translation.

### Step 2: Translate Documentation

1. Open a `.ur.md` file from `i18n/ur/docusaurus-plugin-content-docs/current/`
2. Translate the content from English to Urdu
3. Preserve:
   - YAML frontmatter (id, title, sidebar_position)
   - Code blocks and examples
   - Links and references
   - Markdown formatting

Example translation:

**English (docs/chapter1/intro.md)**:
```markdown
---
id: chapter1-intro
title: "Chapter 1: Setup & Installation"
sidebar_position: 1
---

# Chapter 1: Setup & Installation

Welcome to Module 1 (ROS 2 Fundamentals).
```

**Urdu (i18n/ur/docusaurus-plugin-content-docs/current/chapter1/intro.ur.md)**:
```markdown
---
id: chapter1-intro
title: "فصل 1: سیٹ اپ اور انسٹالیشن"
sidebar_position: 1
---

# فصل 1: سیٹ اپ اور انسٹالیشن

ماڈیول 1 (ROS 2 بنیادی) میں خوش آمدید۔
```

### Step 3: Sync New Docs

When new English documentation is added:

```bash
cd docusaurus
bash scripts/manage-translations.sh sync-docs
```

This automatically creates Urdu templates for any newly added English docs.

### Step 4: Validate Translation Completeness

Check coverage before building:

```bash
cd docusaurus
bash scripts/manage-translations.sh validate
```

Expected output:
```
✅ All English docs have Urdu versions
```

### Step 5: Monitor Translation Status

Track overall progress:

```bash
cd docusaurus
bash scripts/manage-translations.sh status
```

Example output:
```
Translation Status Report
================================
English documentation files: 44
Urdu translation files: 22
Translation completion: 50%

Missing Urdu translations:
  ✗ chapter2/nodes-topics-services.md
  ✗ chapter3/qos-matching.md
  ...
```

## Building for Multiple Locales

### Build English Only

```bash
cd docusaurus
npm run build -- --locale en
```

### Build Urdu Only

```bash
cd docusaurus
npm run build -- --locale ur
```

### Build All Locales

```bash
cd docusaurus
npm run build  # Builds both en and ur automatically
```

## UI String Translations

Theme UI elements (navbar, footer, buttons) are translated in:
- `i18n/en/docusaurus-theme-classic/*.json`
- `i18n/ur/docusaurus-theme-classic/*.json`

Format is JSON with message catalogs:

```json
{
  "navbar.item.label": {
    "message": "Label in native language",
    "description": "Context for translators"
  }
}
```

## Testing Urdu Locale

### Local Development

```bash
cd docusaurus
npm run start -- --locale ur
```

This serves the Urdu version locally with RTL support.

### Verification Checklist

- [ ] Page loads with Urdu text (right-to-left)
- [ ] Navigation items in Urdu
- [ ] Footer text in Urdu
- [ ] Code examples readable (LTR preserved)
- [ ] All links functional
- [ ] Images render correctly

## Best Practices

### 1. Preserve Technical Terms
Some terms may remain in English for clarity:
- ROS 2, Humble, Ubuntu, Python, etc.
- Use transliteration where helpful: "ROS 2 بنیادی"

### 2. Maintain Formatting
- Keep YAML frontmatter unchanged
- Preserve code block syntax highlighting
- Keep internal link paths identical
- Preserve table structures

### 3. Keep Translations Up-to-Date
- When English docs are updated, update corresponding Urdu versions
- Use `sync-docs` to catch newly added docs
- Run validation before each build

### 4. Use Consistent Terminology
- Create a glossary for technical ROS 2 terms in Urdu
- Keep translations consistent across all docs

## Troubleshooting

### Missing Urdu Content

**Problem**: Build succeeds but Urdu locale shows English content

**Solution**:
1. Verify files exist: `i18n/ur/docusaurus-plugin-content-docs/current/`
2. Check file naming: should use same structure as English
3. Run: `npm run build` and check for warnings

### Broken Links in Urdu

**Problem**: Internal links don't work in Urdu

**Solution**:
1. Verify link paths match doc file paths
2. Use relative links carefully; prefer slug-based links
3. Test with `npm run start -- --locale ur`

### RTL Content Not Displaying

**Problem**: Text still appears left-to-right

**Solution**:
1. Verify browser supports RTL (Chrome, Firefox, Safari do)
2. Check `docusaurus.config.ts` has `direction: 'rtl'` for Urdu locale
3. Clear browser cache and rebuild

### Translation Scripts Not Running

**Problem**: `bash scripts/manage-translations.sh` fails on Windows

**Solution**:
1. Use WSL (Windows Subsystem for Linux)
2. Or use PowerShell: `bash scripts/manage-translations.sh [command]`
3. Or use Git Bash

## Future Enhancements

- [ ] Automated translation using APIs (Google Translate, DeepL)
- [ ] Translation memory for consistent terminology
- [ ] Crowdsourced translation workflow
- [ ] RTL-specific CSS adjustments for better layout
- [ ] Bilingual search capabilities

## References

- [Docusaurus i18n Documentation](https://docusaurus.io/docs/i18n/introduction)
- [Urdu Language Standards](https://en.wikipedia.org/wiki/Urdu_alphabet)
- [RTL Text Direction CSS](https://developer.mozilla.org/en-US/docs/Web/CSS/direction)
