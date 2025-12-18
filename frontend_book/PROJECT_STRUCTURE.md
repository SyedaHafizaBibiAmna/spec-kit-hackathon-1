# Project Structure and Dependencies

## Directory Structure
```
frontend_book/
├── .docusaurus/          # Docusaurus build cache and temp files
├── blog/                 # Blog posts (if any)
├── docs/                 # Documentation content
├── src/                  # Source files
│   ├── components/       # React components
│   │   └── HomepageFeatures/  # Homepage features component
│   ├── css/              # CSS files
│   │   └── custom.css    # Custom styles (enhanced with UI upgrade)
│   └── pages/            # Page components
│       ├── index.module.css  # Homepage styles
│       ├── index.tsx     # Homepage component
│       └── markdown-page.md  # Example markdown page
├── static/               # Static assets
├── .gitignore           # Git ignore rules
├── docusaurus.config.ts # Docusaurus configuration
├── package.json         # Project dependencies and scripts
├── README.md            # Project README
├── sidebars.ts          # Sidebar navigation configuration
├── src/                 # Source directory
├── static/              # Static assets directory
├── tsconfig.json        # TypeScript configuration
├── verify-build.js      # Build verification script
├── THEME_VARIABLES.md   # Theme variables documentation
└── README_UPGRADE.md    # UI upgrade documentation
```

## Dependencies

### Core Dependencies
- `@docusaurus/core`: 3.9.2 - Core Docusaurus functionality
- `@docusaurus/preset-classic`: 3.9.2 - Classic Docusaurus preset
- `@mdx-js/react`: ^3.0.0 - MDX support for React
- `clsx`: ^2.0.0 - Utility for constructing class names
- `prism-react-renderer`: ^2.3.0 - Syntax highlighting
- `react`: ^19.0.0 - React library
- `react-dom`: ^19.0.0 - React DOM bindings

### Dev Dependencies
- `@docusaurus/module-type-aliases`: 3.9.2
- `@docusaurus/tsconfig`: 3.9.2
- `@docusaurus/types`: 3.9.2
- `typescript`: ~5.6.2

## Scripts
- `npm start` - Start development server
- `npm run build` - Build production site
- `npm run serve` - Serve built site locally
- `npm run verify-build` - Verify build integrity

## Custom Enhancements
- Modern color scheme with #2962ff primary color
- Typography system using Inter font family
- Responsive design with 8px-based spacing system
- Enhanced navigation with collapsible sections
- Accessibility improvements with proper focus states
- Custom homepage with dual-column layout