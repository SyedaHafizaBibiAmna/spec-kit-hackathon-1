# Quickstart: ROS 2 Education Module

## Setup Instructions

### Prerequisites
- Node.js 18+ installed
- npm or yarn package manager
- Git for version control

### Installation Steps

1. **Clone or initialize the repository**
   ```bash
   git clone <your-repo-url>
   cd <your-repo-name>
   ```

2. **Install Docusaurus dependencies**
   ```bash
   npm install
   # or
   yarn install
   ```

3. **Start the development server**
   ```bash
   npm run start
   # or
   yarn start
   ```
   This will start a local development server at `http://localhost:3000`

4. **Verify setup**
   - Navigate to `http://localhost:3000` in your browser
   - You should see the documentation site with the ROS 2 Education Module

## Content Creation Workflow

### Adding the ROS 2 Education Module

1. **Create module directory and files**
   ```bash
   mkdir docs/ros2-education
   touch docs/ros2-education/index.md
   touch docs/ros2-education/chapter-1-fundamentals.md
   touch docs/ros2-education/chapter-2-python-agents.md
   touch docs/ros2-education/chapter-3-urdf-modeling.md
   ```

2. **Add content to each file using Markdown format**

3. **Update sidebar configuration** in `sidebar.js` or `sidebars.js`:
   ```javascript
   module.exports = {
     docs: [
       // other docs...
       {
         type: 'category',
         label: 'ROS 2 Education Module',
         items: [
           'ros2-education/index',
           'ros2-education/chapter-1-fundamentals',
           'ros2-education/chapter-2-python-agents',
           'ros2-education/chapter-3-urdf-modeling',
         ],
       },
     ],
   };
   ```

### Content Guidelines

- Write in Markdown format (.md files)
- Use proper headings hierarchy (#, ##, ###)
- Include code examples with appropriate language tags
- Add diagrams or images as needed
- Maintain consistent terminology
- Ensure content is accessible to students with basic Python knowledge

## Building for Production

```bash
npm run build
# or
yarn build
```

This will generate a static site in the `build/` directory that can be deployed to GitHub Pages or other static hosting services.

## Deployment

The site can be deployed to GitHub Pages by configuring the repository settings or using the deployment workflow in your CI/CD pipeline.