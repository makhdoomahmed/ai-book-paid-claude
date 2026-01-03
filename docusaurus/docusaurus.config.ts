import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

// This runs in Node.js - Don't use client-side code here (browser APIs, JSX...)

const config: Config = {
  title: 'Module 1: ROS 2 Fundamentals',
  tagline: 'A comprehensive guide to ROS 2 Humble for robotics education',
  favicon: 'img/favicon.ico',

  // Future flags, see https://docusaurus.io/docs/api/docusaurus-config#future
  future: {
    v4: true, // Improve compatibility with the upcoming Docusaurus v4
  },

  // Set the production url of your site here
  url: 'https://ai-book-paid-claude.pages.github.io',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployment, it is often '/<projectName>/'
  baseUrl: '/ai-book-paid-claude/',

  // GitHub pages deployment config.
  // If you aren't using GitHub pages, you don't need these.
  organizationName: 'user', // Usually your GitHub org/user name.
  projectName: 'ai-book-paid-claude', // Usually your repo name.

  onBrokenLinks: 'warn', // Warn during development, will be enforced in CI

  // SEO Meta Tags (global head tags)
  headTags: [
    {
      tagName: 'meta',
      attributes: {
        name: 'description',
        content: 'A comprehensive guide to ROS 2 Humble for robotics education. Learn ROS 2 fundamentals, architecture, publisher-subscriber patterns, services, actions, and advanced topics.',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        name: 'keywords',
        content: 'ROS 2, Humble, robotics, education, middleware, DDS, Ubuntu, Linux, Python, tutorial, guide',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        name: 'author',
        content: 'AI Learning Platform',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        property: 'og:type',
        content: 'website',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        property: 'og:title',
        content: 'Module 1: ROS 2 Fundamentals',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        property: 'og:description',
        content: 'A comprehensive guide to ROS 2 Humble for robotics education',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        property: 'og:image',
        content: 'https://ai-book-paid-claude.pages.github.io/ai-book-paid-claude/img/docusaurus-social-card.jpg',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        property: 'og:url',
        content: 'https://ai-book-paid-claude.pages.github.io/ai-book-paid-claude/',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        name: 'twitter:card',
        content: 'summary_large_image',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        name: 'twitter:title',
        content: 'Module 1: ROS 2 Fundamentals',
      },
    },
    {
      tagName: 'meta',
      attributes: {
        name: 'twitter:description',
        content: 'A comprehensive guide to ROS 2 Humble for robotics education',
      },
    },
  ],

  // Internationalization configuration
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'ur'],
    path: 'i18n',
    localeConfigs: {
      en: {
        label: 'English',
        direction: 'ltr',
        htmlLang: 'en-US',
      },
      ur: {
        label: 'اردو',
        direction: 'rtl',
        htmlLang: 'ur-PK',
      },
    },
  },

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          // Edit this page links point to the GitHub repo
          editUrl:
            'https://github.com/user/ai-book-paid-claude/tree/001-ros2-fundamentals/docusaurus/',
          // Enable math rendering with KaTeX
          remarkPlugins: [remarkMath],
          rehypePlugins: [rehypeKatex],
          // Versioning configuration
          versions: {
            current: {
              label: 'Development (v0.1)',
              path: 'next',
              badge: true,
            },
          },
          // SEO for docs
          lastVersion: undefined, // Use default versioning
        },
        blog: {
          showReadingTime: true,
          feedOptions: {
            type: ['rss', 'atom'],
            xslt: true,
          },
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          editUrl:
            'https://github.com/facebook/docusaurus/tree/main/packages/create-docusaurus/templates/shared/',
          // Useful options to enforce blogging best practices
          onInlineTags: 'warn',
          onInlineAuthors: 'warn',
          onUntruncatedBlogPosts: 'warn',
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  stylesheets: [
    {
      href: 'https://cdn.jsdelivr.net/npm/katex@0.13.24/dist/katex.min.css',
      type: 'text/css',
      integrity: 'sha384-odtaoIwhvCNBFJheKq5/xodP4yMZxgub85cZG7vVyn2XJkCCAZMbjWQwtHmySucqL',
      crossorigin: 'anonymous',
    },
  ],

  themeConfig: {
    // Replace with your project's social card
    image: 'img/docusaurus-social-card.jpg',
    colorMode: {
      respectPrefersColorScheme: true,
    },
    // Announcement bar
    announcementBar: {
      id: 'v0-1-release',
      content: 'ROS 2 Fundamentals Module 1 v0.1 - Early Access Release',
      backgroundColor: '#0066cc',
      textColor: '#ffffff',
      isCloseable: true,
    },
    // Search configuration
    docs: {
      sidebar: {
        hideable: true,
        autoCollapseCategories: false,
      },
    },
    // Table of contents depth
    tableOfContents: {
      minHeadingLevel: 2,
      maxHeadingLevel: 5,
    },
    navbar: {
      title: 'ROS 2 Fundamentals',
      logo: {
        alt: 'ROS 2 Logo',
        src: 'img/logo.svg',
      },
      items: [
        {
          type: 'docSidebar',
          sidebarId: 'ros2Sidebar',
          position: 'left',
          label: 'Chapters',
        },
        {
          type: 'localeDropdown',
          position: 'right',
        },
        {
          href: 'https://github.com/user/ai-book-paid-claude',
          label: 'GitHub',
          position: 'right',
        },
      ],
    },
    footer: {
      style: 'dark',
      links: [
        {
          title: 'Docs',
          items: [
            {
              label: 'Tutorial',
              to: '/docs/intro',
            },
          ],
        },
        {
          title: 'Community',
          items: [
            {
              label: 'Stack Overflow',
              href: 'https://stackoverflow.com/questions/tagged/docusaurus',
            },
            {
              label: 'Discord',
              href: 'https://discordapp.com/invite/docusaurus',
            },
            {
              label: 'X',
              href: 'https://x.com/docusaurus',
            },
          ],
        },
        {
          title: 'More',
          items: [
            {
              label: 'Blog',
              to: '/blog',
            },
            {
              label: 'GitHub',
              href: 'https://github.com/facebook/docusaurus',
            },
          ],
        },
      ],
      copyright: `Copyright © ${new Date().getFullYear()} ROS 2 Fundamentals (Module 1). Built with Docusaurus.`,
    },
    prism: {
      theme: prismThemes.github,
      darkTheme: prismThemes.dracula,
    },
  } satisfies Preset.ThemeConfig,
};

export default config;
