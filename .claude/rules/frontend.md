---
paths:
  - "apps/web/**/*.ts"
  - "apps/web/**/*.tsx"
---

# Frontend Conventions (Next.js + TypeScript)

## 1. Components & State

### File Structure
```
apps/web/src/
├── app/                  # App Router (Server Components default)
├── components/
│   ├── ui/               # Primitive (Button, Input)
│   └── features/         # Feature-specific
├── lib/
│   ├── api/              # API client (generated từ OpenAPI)
│   ├── auth/             # Auth client (token storage, refresh)
│   ├── hooks/            # Custom hooks
│   └── utils/            # Pure utility
├── domain/               # Business logic (pure)
└── types/api.ts          # Generated types (camelCase)
```

### Component Rules
- Functional component only
- Server Component default, `"use client"` chỉ khi cần (interactivity, hooks, browser API)
- Custom hook prefix `use*`, return object hoặc tuple consistent
- Pure function cho logic, tách khỏi component
- Props interface đặt cùng file component
- 1 component = 1 file (trừ small private subcomponent)

```tsx
// Server Component (default)
export default async function OrdersPage() {
  const orders = await apiClient.GET('/orders');
  return <OrderList orders={orders.data ?? []} />;
}

// Client Component (chỉ khi cần)
'use client';
interface OrderFormProps {
  onSubmit: (data: OrderInput) => Promise<void>;
}
export function OrderForm({ onSubmit }: OrderFormProps) {
  const [items, setItems] = useState<OrderItem[]>([]);
}
```

### Loading & Error States
- Mọi data fetch phải handle 4 state: idle, loading, success, error
- Server Component: dùng `loading.tsx` + `error.tsx` + Suspense boundary
- Client Component: TanStack Query + discriminated union state

### State Management
| Type | Tool |
|---|---|
| Local UI state | `useState`, `useReducer` |
| Server state | TanStack Query |
| Global UI state | Zustand |
| Form state | React Hook Form + Zod |
| URL state | `useSearchParams`, `nuqs` |
| Auth state | Custom store + httpOnly cookie cho refresh token |

### Forbidden
- ❌ Class components
- ❌ `"use client"` khi không cần (kill perf)
- ❌ React Context cho frequently-changing state
- ❌ Logic phức tạp trong JSX (extract sang hook)
- ❌ Direct `fetch()` (dùng generated API client)
- ❌ Mutate state/props trực tiếp
- ❌ `dangerouslySetInnerHTML` không sanitize
- ❌ Inline `style` (dùng Tailwind)
- ❌ Lưu access token vào `localStorage` (XSS risk)

---

## 2. Type Safety

### TypeScript Config
```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "noFallthroughCasesInSwitch": true,
    "exactOptionalPropertyTypes": true
  }
}
```

### Patterns
```typescript
// Discriminated union cho state machine
type FetchState<T> =
  | { status: 'idle' }
  | { status: 'loading' }
  | { status: 'success'; data: T }
  | { status: 'error'; error: Error };

// Branded type cho ID
type UserId = string & { __brand: 'UserId' };
type OrderId = string & { __brand: 'OrderId' };

// Exhaustive matching với ts-pattern
import { match } from 'ts-pattern';
const message = match(state)
  .with({ status: 'idle' }, () => 'Ready')
  .with({ status: 'loading' }, () => 'Loading...')
  .with({ status: 'success' }, ({ data }) => `Got ${data.length}`)
  .with({ status: 'error' }, ({ error }) => `Error: ${error.message}`)
  .exhaustive();
```

### Validation (Zod)
```typescript
import { z } from 'zod';

export const createOrderSchema = z.object({
  customerId: z.string().uuid(),    // ← match camelCase từ BE
  items: z.array(orderItemSchema).min(1).max(100),
  notes: z.string().max(500).optional(),
});

export type CreateOrderInput = z.infer<typeof createOrderSchema>;
```

### Rules
- API type: generate từ OpenAPI (`pnpm generate:types`), KHÔNG viết tay
- Validate ở boundary với `zod` (FE) / Pydantic (BE)
- Discriminated union > optional field
- Branded type cho ID quan trọng

### Forbidden
- ❌ `any` không có comment giải thích
- ❌ `as Type` cast bừa (validate với zod thay vì cast)
- ❌ `// @ts-ignore` (dùng `// @ts-expect-error` với reason)

---

## 3. Accessibility (WCAG 2.1 AA)

### Baseline
- Semantic HTML: `<button>` cho clickable, `<a>` cho navigation
- Alt text cho mọi image (`alt=""` cho decorative)
- Form label đầy đủ, `aria-label` cho icon button
- Keyboard navigation: tab order logic, focus visible
- Color contrast ≥4.5:1 (text), ≥3:1 (UI element)
- Heading hierarchy đúng (`<h1>` → `<h2>` → `<h3>`)
- Loading state có `aria-busy`, `role="status"`
- Error message có `role="alert"`

### Tools
- ESLint plugin: `eslint-plugin-jsx-a11y`
- Test: `axe-core` trong Playwright
- Manual: keyboard-only navigation, screen reader

### Forbidden
- ❌ `<div onClick={...}>` cho clickable (dùng `<button>`)
- ❌ Click target <44x44px
- ❌ Color-only information (thêm icon, text)
- ❌ Auto-play audio/video không có pause control
