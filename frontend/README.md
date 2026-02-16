# Frontend - React + TypeScript

## Quick Start

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure API URL

Create `.env` file (optional, defaults to localhost:8000):

```env
VITE_API_URL=http://localhost:8000/api/v1
```

### 3. Run Development Server

```bash
npm run dev
```

Frontend will start at: http://localhost:3000

## Available Scripts

```bash
# Development server with HMR
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Type checking
npm run type-check

# Linting
npm run lint
```

## Features

### 1. Query Analysis Page
- Monaco Editor for SQL with syntax highlighting
- Real-time query analysis
- AI-powered explanations (beginner/advanced)
- Interactive D3.js execution plan visualization
- Anti-pattern detection
- Index recommendations
- Query rewrite suggestions

### 2. Comparison Page
- Side-by-side query comparison
- Performance metrics dashboard
- Plan visualization comparison
- Improvement highlights

### 3. Learning Center
- Searchable concept glossary
- Simple and detailed explanations
- Related concepts navigation
- Learning tips

## Project Structure

```
frontend/
├── src/
│   ├── components/           # Reusable UI components
│   │   ├── Layout.tsx       # Main layout with nav
│   │   ├── SQLEditor.tsx    # Monaco SQL editor
│   │   └── ExecutionPlanVisualizer.tsx  # D3.js viz
│   ├── pages/               # Page components
│   │   ├── QueryAnalysisPage.tsx
│   │   ├── ComparisonPage.tsx
│   │   └── LearningPage.tsx
│   ├── services/
│   │   └── api.ts           # API client (Axios)
│   ├── types/
│   │   └── index.ts         # TypeScript interfaces
│   ├── context/
│   │   └── AppContext.tsx   # Global state
│   ├── lib/
│   │   └── utils.ts         # Utility functions
│   ├── App.tsx              # Main app with routing
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── public/                   # Static assets
├── index.html               # HTML template
├── package.json             # Dependencies
├── vite.config.ts           # Vite configuration
├── tailwind.config.js       # Tailwind configuration
└── tsconfig.json            # TypeScript configuration
```

## Technology Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool (fast HMR)
- **TailwindCSS** - Utility-first styling
- **D3.js** - Data visualization
- **Monaco Editor** - Code editor (VS Code editor)
- **Axios** - HTTP client
- **React Router** - Client-side routing
- **Lucide React** - Icon library

## Key Components

### SQLEditor
Monaco-based SQL editor with:
- Syntax highlighting
- Auto-completion
- Line numbers
- Responsive height

### ExecutionPlanVisualizer
D3.js-powered tree visualization:
- Interactive node exploration
- Hover tooltips with metrics
- Zoom and pan
- Color-coded by operation type
- Node size based on rows

### Layout
Responsive layout with:
- Top navigation
- Mobile-friendly menu
- Beginner/Advanced mode toggle
- Footer with version info

## State Management

Uses React Context for global state:

```typescript
const { beginnerMode, setBeginnerMode } = useApp();
```

## API Integration

All API calls through centralized service:

```typescript
import { apiService } from '@/services/api';

const result = await apiService.analyzeQuery({
  query: sqlQuery,
  analyze: true,
  beginner_mode: false
});
```

## Styling

TailwindCSS utility classes with custom components:

```typescript
// Custom button classes
className="btn-primary"
className="btn-secondary"

// Custom card
className="card"

// Custom input
className="input-field"
```

## Development Tips

### Hot Module Replacement (HMR)
Changes reflect instantly without full page reload.

### Type Safety
TypeScript provides autocomplete and error checking:

```typescript
import type { QueryAnalysisResponse } from '@/types';
```

### Path Aliases
Use `@/` for clean imports:

```typescript
import { apiService } from '@/services/api';
import SQLEditor from '@/components/SQLEditor';
```

## Building for Production

```bash
# Build optimized bundle
npm run build

# Output in dist/ folder
# Deploy dist/ to your hosting provider
```

### Deployment Options

- **Vercel**: `vercel deploy`
- **Netlify**: `netlify deploy --prod`
- **Static hosting**: Upload `dist/` folder

### Environment Variables for Production

Create `.env.production`:

```env
VITE_API_URL=https://your-api-domain.com/api/v1
```

## Troubleshooting

### Module not found
```bash
rm -rf node_modules package-lock.json
npm install
```

### TypeScript errors
```bash
npm run type-check
```

### API connection issues
- Check backend is running
- Verify CORS settings in backend
- Check API URL in `.env`

### Build errors
```bash
# Clear Vite cache
rm -rf node_modules/.vite
npm rum dev
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## Performance

- Code splitting by route
- Lazy loading for heavy components
- Optimized D3.js rendering
- Monaco Editor loaded on demand
