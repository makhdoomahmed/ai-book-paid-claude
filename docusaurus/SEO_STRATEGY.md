# SEO Strategy & Metadata Configuration

This document describes the Search Engine Optimization (SEO) approach for the ROS 2 Fundamentals documentation site.

## Overview

The site implements comprehensive SEO practices to improve discoverability and search ranking for ROS 2 educational content.

## Global Metadata Configuration

### Site-Level Metadata (docusaurus.config.ts)

**Basic Meta Tags**:
- `title`: "Module 1: ROS 2 Fundamentals"
- `tagline`: "A comprehensive guide to ROS 2 Humble for robotics education"
- `description`: Detailed description of site content
- `keywords`: ROS 2, Humble, robotics, education, middleware, DDS, Ubuntu, Linux, Python

**Open Graph (OG) Tags**:
```
og:type: website
og:title: Module 1: ROS 2 Fundamentals
og:description: A comprehensive guide to ROS 2 Humble for robotics education
og:image: Social card image
og:url: Site canonical URL
```

**Twitter Card**:
```
twitter:card: summary_large_image
twitter:title: Module 1: ROS 2 Fundamentals
twitter:description: A comprehensive guide to ROS 2 Humble for robotics education
```

**Site Configuration**:
- URL: `https://ai-book-paid-claude.pages.github.io`
- Base URL: `/ai-book-paid-claude/`
- Viewport: Responsive mobile-first design

## Document-Level SEO

### YAML Frontmatter Standards

Each document should include proper frontmatter for optimal SEO:

```yaml
---
id: chapter1-intro
title: "Chapter 1: Setup & Installation"
description: "Learn how to install and configure ROS 2 Humble on Ubuntu 22.04"
keywords: ["ROS 2", "installation", "Ubuntu", "setup"]
sidebar_position: 1
---
```

### Best Practices

1. **Titles**: Clear, concise, keyword-rich (50-60 characters)
   - ✓ Good: "Chapter 1: Setup & Installation"
   - ✗ Bad: "Chapter 1"

2. **Descriptions**: Unique, compelling, action-oriented (150-160 characters)
   - ✓ Good: "Learn how to install and configure ROS 2 Humble on Ubuntu 22.04 with step-by-step instructions"
   - ✗ Bad: "This page is about setup"

3. **Headings Hierarchy**: H1 (only one), H2-H5 properly nested
   - One H1 per page (matches document title)
   - Logical H2 → H3 → H4 hierarchy
   - Avoid skipping levels (H2 → H4)

4. **Internal Linking**: Link related docs naturally
   - Use descriptive anchor text
   - Link to related chapters and labs
   - Avoid over-linking (max 3-4 per 100 words)

5. **Keywords**: Strategic placement
   - In title and description (once naturally)
   - In first 100 words of content
   - As subheadings
   - In code comments/examples
   - Do NOT keyword stuff

## Versioning & Canonical URLs

### Version Management

Docusaurus automatically handles versioning with:
- **Current/Development**: `docs/next/` path (labeled v0.1)
- **Latest Stable**: Root `/docs/` path
- **Previous Versions**: `/docs/versioned_docs/version-x.x/`

### Canonical Tags

Each page includes automatic canonical tags:
```html
<link rel="canonical" href="https://ai-book-paid-claude.pages.github.io/ai-book-paid-claude/docs/" />
```

This prevents duplicate content issues across versions.

## Search Engine Crawlability

### robots.txt Configuration

```
User-agent: *
Allow: /

# Disallow slow/heavy operations
Disallow: /search
Disallow: /admin

# Sitemaps
Sitemap: https://ai-book-paid-claude.pages.github.io/ai-book-paid-claude/sitemap.xml
```

Auto-generated during build with Docusaurus plugins.

### Sitemap.xml

Automatically generated and includes:
- All documentation pages
- All versions
- All locales (en, ur)
- Proper lastmod dates
- Change frequency hints

## Structured Data (Schema.org)

### Future Enhancement

Consider adding JSON-LD structured data for:
- Course schema (educational content)
- BreadcrumbList (navigation)
- FAQPage (common questions)
- Organization (site metadata)

Example implementation:
```json
{
  "@context": "https://schema.org",
  "@type": "Course",
  "name": "ROS 2 Fundamentals",
  "description": "A comprehensive guide to ROS 2 Humble for robotics education",
  "url": "https://ai-book-paid-claude.pages.github.io/ai-book-paid-claude/",
  "author": {
    "@type": "Organization",
    "name": "AI Learning Platform"
  },
  "learningResourceType": "Online Course"
}
```

## Multilingual SEO (i18n)

### Language Hreflang Tags

Docusaurus automatically adds hreflang tags for i18n:
```html
<link rel="alternate" hreflang="en" href="...en/" />
<link rel="alternate" hreflang="ur" href="...ur/" />
<link rel="alternate" hreflang="x-default" href="...en/" />
```

### Per-Locale SEO

Each locale gets:
- Proper `lang` attribute (en-US, ur-PK)
- RTL/LTR CSS direction
- Locale-specific metadata (translated descriptions)

## Performance & Core Web Vitals

### Load Time Optimization

- KaTeX math rendering: Lazy-loaded CSS
- Code syntax highlighting: Prism with minimal theme
- Image optimization: Compressed social cards
- Build size: Tree-shaking unused CSS/JS

### Metrics Targets

- **Largest Contentful Paint (LCP)**: < 2.5s
- **First Input Delay (FID)**: < 100ms
- **Cumulative Layout Shift (CLS)**: < 0.1

## Social Media Optimization

### Social Card Images

- Dimensions: 1200x630px (OG recommended)
- Format: JPG with ~10% compression
- Include: Title, icon, branding
- Path: `static/img/docusaurus-social-card.jpg`

### Share Metadata

When shared on platforms:
- Title displays as: "Module 1: ROS 2 Fundamentals"
- Description: Tagline + keywords
- Image: Social card with logo
- URL: Canonical domain

## Monitoring & Iteration

### Tools to Monitor

1. **Google Search Console**
   - Submitted sitemap
   - Search performance metrics
   - Mobile usability
   - Core Web Vitals

2. **Google Analytics 4**
   - Page views and bounce rate
   - User engagement
   - Conversion tracking

3. **Lighthouse CI**
   - SEO score (target 90+)
   - Performance (target 80+)
   - Best practices (target 90+)

### Quarterly Review

- [ ] Check Search Console for indexing issues
- [ ] Review Core Web Vitals metrics
- [ ] Audit internal link coverage
- [ ] Update high-value pages for ranking keywords
- [ ] Refresh stale content

## Checklist for New Documentation

When adding new pages, ensure:

- [ ] Title is clear and keyword-rich (50-60 chars)
- [ ] Description provided and unique (150-160 chars)
- [ ] Keywords list includes 3-5 relevant terms
- [ ] H1 matches document title (only one)
- [ ] H2-H5 hierarchy is logical and nested
- [ ] Internal links to related docs (2-4 minimum)
- [ ] Images include alt text for accessibility
- [ ] Code examples are properly formatted
- [ ] Mobile preview looks good
- [ ] No broken links

## Future Enhancements

- [ ] JSON-LD structured data for courses
- [ ] Blog posts with author/date metadata
- [ ] FAQ schema for common questions
- [ ] Video transcript indexing
- [ ] Advanced analytics integration
- [ ] A/B testing for page titles/descriptions

## References

- [Google Search Central](https://developers.google.com/search)
- [Docusaurus SEO](https://docusaurus.io/docs/seo)
- [Schema.org](https://schema.org/)
- [Web.dev Core Web Vitals](https://web.dev/vitals/)
- [MDN SEO Guide](https://developer.mozilla.org/en-US/docs/Glossary/SEO)
