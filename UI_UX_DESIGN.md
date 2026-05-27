# GovTask AI — UI/UX Design System

**Version:** 1.0 | **Design Tool:** Figma | **Framework:** React 18 + Tailwind CSS

---

## 🎨 Design Philosophy

**Principles:**
1. **Accessibility First** → WCAG 2.1 AA compliance
2. **Mobile-Responsive** → Works on all devices
3. **Government-Professional** → Formal yet modern aesthetic
4. **Bilingual** → Hindi/English first-class support
5. **Offline-Capable** → Works with poor connectivity
6. **High Contrast** → Easy readability in field conditions

---

## 🎭 Color Palette

### Primary Colors

```
Forest Green
├─ Primary: #1F5233 (Official forest green)
├─ Light: #2D7A4A (Hover state)
├─ Dark: #0F3018 (Active state)
└─ Accent: #4CAF50 (Success indicator)

Sky Blue
├─ Primary: #2196F3 (Information)
├─ Light: #64B5F6 (Hover)
└─ Dark: #1565C0 (Active)

Accent Colors
├─ Danger: #E53935 (High priority, alerts)
├─ Warning: #F57C00 (At-risk tasks)
├─ Success: #4CAF50 (Completed tasks)
└─ Info: #0288D1 (Status updates)
```

### Semantic Colors

| Use Case | Color | Hex | Usage |
|----------|-------|-----|-------|
| **High Priority** | Red | #D32F2F | Urgent tasks, alerts |
| **Medium Priority** | Orange | #F57C00 | Important items |
| **Low Priority** | Green | #4CAF50 | Non-urgent, completed |
| **Success** | Green | #4CAF50 | Approved, completed |
| **Pending** | Blue | #2196F3 | In-progress, awaiting |
| **Disabled** | Gray | #BDBDBD | Inactive, unavailable |
| **Error** | Red | #E53935 | Validation errors |

### Neutral Scale

```
Blacks & Whites
├─ Pure Black: #000000
├─ Dark Gray (Text): #212121
├─ Medium Gray (Secondary): #757575
├─ Light Gray (Borders): #E0E0E0
├─ Very Light: #F5F5F5
└─ Pure White: #FFFFFF
```

---

## 🔤 Typography

### Font Family

```
Primary Font: Inter
├─ Regular: 400
├─ Medium: 500
├─ Semibold: 600
└─ Bold: 700

Monospace Font: IBM Plex Mono (for code, task IDs)
```

### Type Scale

| Usage | Size | Weight | Line Height | Letter Spacing |
|-------|------|--------|-------------|---|
| **H1** (Page title) | 32px | Bold (700) | 1.2 | -0.5px |
| **H2** (Section title) | 24px | Semibold (600) | 1.3 | -0.25px |
| **H3** (Subsection) | 20px | Semibold (600) | 1.35 | 0 |
| **H4** (Card title) | 16px | Semibold (600) | 1.4 | 0 |
| **Body Large** | 16px | Regular (400) | 1.5 | 0.15px |
| **Body Regular** | 14px | Regular (400) | 1.43 | 0.25px |
| **Body Small** | 12px | Regular (400) | 1.33 | 0.4px |
| **Caption** | 11px | Regular (400) | 1.45 | 0.4px |
| **Label** | 12px | Medium (500) | 1.33 | 0.5px |
| **Task ID** | 11px | Monospace Bold | 1.4 | 0.3px |

---

## 📐 Spacing System

### Scale (8px base)

```
xs: 4px   (1 unit)
sm: 8px   (2 units) - Default spacing
md: 12px  (3 units)
lg: 16px  (4 units) - Common padding
xl: 24px  (6 units) - Section spacing
2xl: 32px (8 units) - Large spacing
3xl: 48px (12 units) - Full section margin
4xl: 64px (16 units) - Page margins
```

### Component Padding

| Component | Padding | Example |
|-----------|---------|---------|
| **Button** | 8px 16px (sm vertical, lg horizontal) | Easy to tap |
| **Card** | 16px (lg) | Standard content |
| **Input** | 10px 12px (md vertical, sm horizontal) | 44px min height |
| **Modal** | 24px (xl) | Centered content |
| **Page** | 16px mobile, 32px desktop | Content inset |

---

## 🧩 Component Library

### 1. Button Component

**States:**
```
Primary Button (Default)
├─ Idle: Green (#1F5233) text white
├─ Hover: Darker green (#0F3018)
├─ Active: Darker green + slight scale
└─ Disabled: Gray (#BDBDBD) cursor-not-allowed

Secondary Button
├─ Idle: Gray border, dark text
├─ Hover: Light gray background
└─ Disabled: Light gray border

Danger Button (Delete, Escalate)
├─ Idle: Red (#D32F2F) text white
├─ Hover: Darker red (#B71C1C)
└─ Warning: Requires confirmation

Ghost Button (Minimal)
├─ Idle: Transparent, dark text
├─ Hover: Very light background
└─ No padding: Just text link style
```

**Variants:**
```
Sizes: sm (32px), md (40px), lg (48px), xl (56px)
Shapes: rectangular (default), rounded (pill-shaped)
Loading: Spinner inside, disabled state
Icon: With leading/trailing icon
```

### 2. Badge Component

**Priority Badges:**
```
High/Urgent
├─ Background: Red (#D32F2F)
├─ Text: White
├─ Icon: ! or ⚡
└─ Example: [⚡ High]

Medium
├─ Background: Orange (#F57C00)
├─ Text: White
└─ Example: [Medium]

Low
├─ Background: Green (#4CAF50)
├─ Text: White
└─ Example: [Low]
```

**Status Badges:**
```
Completed
├─ Background: Green (#4CAF50)
├─ Text: White
├─ Icon: ✓
└─ Example: [✓ Completed]

In Progress
├─ Background: Blue (#2196F3)
├─ Text: White
├─ Icon: ⟳
└─ Example: [⟳ In Progress]

Pending
├─ Background: Gray (#9E9E9E)
├─ Text: White
├─ Icon: ○
└─ Example: [○ Pending]
```

### 3. Task Card Component

```
┌─────────────────────────────────────┐
│  Task ID: #FD-4521                  │
│  [Status Badge] [Priority Badge]    │
│                                     │
│  Task Title (H4)                    │
│  "Inspect Firebreak at Sector 7"    │
│                                     │
│  Location: Sector 7, Zone A         │
│  Deadline: Oct 26, 2024             │
│                                     │
│  Assigned to: Rajesh Kumar          │
│  [Avatar] +1 proof                  │
│                                     │
│  ┌─────────────────────────────────┤
│  │ [Upload Proof] [Voice Reply]    │
│  │ [Mark Complete]                 │
│  └─────────────────────────────────┘
└─────────────────────────────────────┘
```

### 4. Input Fields

**Text Input**
```
┌─────────────────────────────────┐
│ Label*                          │
│ ┌──────────────────────────────┐│
│ │ Placeholder text             ││
│ └──────────────────────────────┘│
│ Helper text or error message    │
└─────────────────────────────────┘

States:
├─ Idle: Light gray border
├─ Focused: Green border, shadow
├─ Filled: Showing value
├─ Error: Red border + error message
└─ Disabled: Gray background, cursor-not-allowed
```

**Textarea**
```
┌─────────────────────────────────┐
│ Description*                    │
│ ┌──────────────────────────────┐│
│ │ Describe the task or issue.  ││
│ │ Multiple lines supported.    ││
│ │                              ││
│ │                              ││
│ └──────────────────────────────┘│
│ Character count: 150/500         │
└─────────────────────────────────┘

Min height: 100px, Max: 400px
```

**Select Dropdown**
```
┌─────────────────────────────────┐
│ Priority*                       │
│ ┌──────────────────────────────┐│
│ │ Select priority     [v]      ││
│ └──────────────────────────────┘│
│ Expanded:                       │
│ [○ Low]                         │
│ [○ Medium]                      │
│ [● High]                        │
│ [○ Urgent]                      │
└─────────────────────────────────┘
```

### 5. Modal / Dialog

```
╔════════════════════════════════════╗
║                                    ║
║  Create New Task              [×]  ║
║  ────────────────────────────────  ║
║                                    ║
║  [Form fields here]                ║
║                                    ║
║  ────────────────────────────────  ║
║  [Cancel]                  [Create] ║
║                                    ║
╚════════════════════════════════════╝
```

### 6. Notification / Toast

```
┌──────────────────────────────────┐
│ ✓ Task created successfully      │ [×]
└──────────────────────────────────┘

Types:
├─ Success (Green): Operation completed
├─ Error (Red): Something went wrong
├─ Warning (Orange): Caution message
└─ Info (Blue): Informational

Duration: 4 seconds (auto-dismiss)
Position: Top-right corner
Max width: 400px
```

### 7. Avatar Component

```
Small (24px)    Medium (40px)    Large (64px)
┌──┐             ┌────┐          ┌──────┐
│RK│             │RK  │          │  RK  │
└──┘             └────┘          └──────┘

Fallback: First 2 initials
Default: Forest green background
Online indicator: Small green dot (bottom-right)
```

### 8. Status Timeline

```
2026-05-27 10:30 AM
├─ ✓ Task Created
├─   Officer Sharma assigned to Rajesh Kumar
│
2026-05-27 10:35 AM
├─ ⟳ In Progress
├─   Rajesh Kumar started the task
│
2026-05-27 02:45 PM
├─ 📸 Proof Uploaded
├─   3 photos + 1 video added
│
2026-05-27 04:15 PM
├─ ✓ Task Completed
└─   Rajesh Kumar completed the task
```

---

## 📱 Key Screens & Layouts

### 1. Login Page

```
┌──────────────────────────────────────┐
│                                      │
│      [Forest Logo]                   │
│      GOVTASK AI                      │
│      Forest Department              │
│                                      │
│      Login to Your Account           │
│      ────────────────────────────    │
│                                      │
│      [Phone Number Input]            │
│      Or [Email Input]                │
│      [Password Input]                │
│                                      │
│      [Login Button]                  │
│      Forgot Password?                │
│                                      │
│      ─────── OR ───────              │
│      [Sign in with Google] (Firebase)│
│                                      │
│      Phone OTP: Enter OTP            │
│      [Enter 6-digit OTP]             │
│      [Verify]                        │
│                                      │
│      हिंदी | English (Language toggle)│
│                                      │
└──────────────────────────────────────┘
```

### 2. DFO Dashboard

```
╔════════════════════════════════════════════╗
║ [Menu] GOVTASK AI      Officer R. Singh [v]║
╠════════════════════════════════════════════╣
║                                            ║
║ DASHBOARD                                  ║
║                                            ║
║ ┌──────────────┐ ┌──────────────────────┐ ║
║ │📋 723        │ │ Total Tasks          │ ║
║ │ Total Tasks  │ │ Created this month   │ ║
║ └──────────────┘ │                      │ ║
║                  │ 180 Pending │ 455   │ ║
║ ┌──────────────┐ │ Completed   │ 38   │ ║
║ │⏱ 180        │ │ Delayed     │ 50   │ ║
║ │ Pending      │ │ Urgent      │      │ ║
║ └──────────────┘ └──────────────────────┘ ║
║                                            ║
║ ┌──────────────┐ ┌──────────────────────┐ ║
║ │✓ 455        │ │ RECENT TASKS         │ ║
║ │ Completed   │ │ ─────────────────────│ ║
║ └──────────────┘ │ [Task Card 1]       │ ║
║                  │ [Task Card 2]       │ ║
║ ┌──────────────┐ │ [Task Card 3]       │ ║
║ │⚠ 38         │ │ [See All]           │ ║
║ │ Delayed      │ └──────────────────────┘ ║
║ └──────────────┘                          ║
║                  ┌──────────────────────┐ ║
║                  │ AI INSIGHTS          │ ║
║                  │ ⚠ High risk: KWH div│ ║
║                  │ 💡 Reallocate 20%   │ ║
║                  │ 📈 +5% completion   │ ║
║                  └──────────────────────┘ ║
║                                            ║
╚════════════════════════════════════════════╝
```

### 3. Create Task Page (Voice + AI)

```
┌──────────────────────────────────────┐
│ Create New Task                      │
│ ───────────────────────────────────  │
│                                      │
│ Describe the task:                   │
│ ┌──────────────────────────────────┐ │
│ │ [Microphone Icon]                │ │
│ │ Hold to Record Voice Input       │ │
│ │ 0:00                             │ │
│ │ ┌──────────────────────────────┐ │ │
│ │ │ ▶ Replay  [Clear]            │ │ │
│ │ └──────────────────────────────┘ │ │
│ │                                  │ │
│ │ Or type your task description... │ │
│ │                                  │ │
│ │ _____________________________   │ │
│ │ _____________________________    │ │
│ │ _____________________________     │ │
│ └──────────────────────────────────┘ │
│                                      │
│ AI-Generated Preview:                │
│ ┌──────────────────────────────────┐ │
│ │ Task: Conduct immediate inspectn│ │
│ │ Location: Zone 4 (Illegal Logging)
│ │ Action: Investigate, document   │ │
│ │ Deadline: Friday, Oct 27, 2023  │ │
│ │ Priority: High                   │ │
│ └──────────────────────────────────┘ │
│                                      │
│ Review & Adjust:                     │
│ Deadline: [Oct 27, 2026 ▼]          │
│ Priority: [High ▼]                   │
│ Assign to: [Select Employee ▼]       │
│ Location: [Zone 4 ▼]                 │
│                                      │
│ [Cancel]                [Create Task]│
└──────────────────────────────────────┘
```

### 4. Task Detail Page

```
┌──────────────────────────────────────┐
│ [<] Task #FD-4521          [⋮]      │
├──────────────────────────────────────┤
│                                      │
│ Inspect Firebreak at Sector 7        │
│ [In Progress] [High]                 │
│                                      │
│ 📍 Sector 7, Zone A                  │
│ ⏰ Due: Oct 26, 2024                 │
│ 👤 Rajesh Kumar                      │
│                                      │
├──────────────────────────────────────┤
│ DESCRIPTION                          │
│ Firebreak has developed cracks and  │
│ breaches. Inspect and document      │
│ condition for repair assessment.    │
│                                      │
├──────────────────────────────────────┤
│ GOVERNMENT LETTER                    │
│ [Download PDF]                       │
│                                      │
├──────────────────────────────────────┤
│ TIMELINE                             │
│ ✓ Created - May 27, 10:30 AM        │
│ ⟳ In Progress - May 27, 10:50 AM    │
│ 📸 Proof added - May 27, 2:45 PM    │
│                                      │
├──────────────────────────────────────┤
│ PROOFS & EVIDENCE                    │
│ [📷] Photo 1 - Damaged section       │
│ [📷] Photo 2 - West boundary         │
│ [📹] Video - Site walkthrough        │
│ [▶️ Voice note] - Field assessment   │
│                                      │
│ [+ Upload More]                      │
│                                      │
├──────────────────────────────────────┤
│ STATUS UPDATE                        │
│ "Investigation in progress..."      │
│ [Add Voice Note] [Update Status]    │
│                                      │
│ [Mark Complete]                      │
└──────────────────────────────────────┘
```

### 5. Employee Dashboard (Field Staff)

```
┌──────────────────────────────────────┐
│ [≡] GOVTASK         Rajesh Kumar [v] │
├──────────────────────────────────────┤
│ My Tasks                             │
│ [Filter: All Statuses ▼]             │
│                                      │
│ Pending (2)                          │
│ ┌──────────────────────────────────┐ │
│ │ Task ID: #AO-3890                │ │
│ │ Submit Monthly Report - Zone B   │ │
│ │ Due: Oct 25, 2024                │ │
│ │ [Start Task]                     │ │
│ └──────────────────────────────────┘ │
│                                      │
│ In Progress (1)                      │
│ ┌──────────────────────────────────┐ │
│ │ Task ID: #FD-4521                │ │
│ │ Inspect Firebreak at Sector 7    │ │
│ │ Due: Oct 26, 2024                │ │
│ │ [Upload Proof] [Voice Reply]     │ │
│ │ [Mark Complete]                  │ │
│ └──────────────────────────────────┘ │
│                                      │
│ Completed (8)                        │
│ ┌──────────────────────────────────┐ │
│ │ Task ID: #FD-4523                │ │
│ │ Patrol Boundary Line North       │ │
│ │ Completed: Oct 24, 2024          │ │
│ └──────────────────────────────────┘ │
│                                      │
└──────────────────────────────────────┘
```

---

## 🎨 Design Patterns

### 1. Form Submission Pattern

```
┌──────────────────────┐
│ Form Input           │
│ [Submit Button]      │
│                      │
│ User clicks Submit   │
│ ↓                    │
│ [Submit Button] ← Disabled, shows spinner
│ ↓                    │
│ API call in progress │
│ ↓                    │
│ Success? Yes → [✓ Toast] + Navigate
│ ↓ No → [✗ Toast] + Show inline error
│ ↓                    │
│ [Submit Button] ← Enabled again
└──────────────────────┘
```

### 2. Proof Upload Pattern

```
No Proofs
↓
[Tap to Upload Proof]
↓
File Picker Opens
├─ Camera (for mobile)
├─ Photo Library
├─ Video
└─ File Browser
↓
File Selected
↓
Upload Progress: [████░░░░] 40%
↓
Upload Complete
↓
Proof Card Appears
├─ Thumbnail
├─ Filename
├─ Upload Time
└─ [Delete] option
```

### 3. Loading States

```
Skeleton Loaders (Fast):
┌─────────────────────┐
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │ ← Animated shimmer
│ ▓▓▓▓▓▓▓▓▓            │
│ ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ │
│ ▓▓▓▓▓▓▓▓▓            │
└─────────────────────┘

Spinners (For actions):
[⟳] Processing...
[⟳] Uploading...
[⟳] Generating report...
```

### 4. Error Handling

```
Inline Errors:
┌──────────────────────────┐
│ Email*                   │
│ ┌──────────────────────┐ │
│ │ invalid@.com         │ │
│ └──────────────────────┘ │
│ 🔴 Invalid email format  │
└──────────────────────────┘

Toast Errors:
┌──────────────────────────┐
│ 🔴 Failed to create task │ [×]
│    Server error (500)    │
└──────────────────────────┘
```

---

## 📐 Responsive Breakpoints

```
Mobile
├─ Small (320px - 480px): iPhone SE, old phones
├─ Medium (480px - 768px): iPhone 12/13, Android
└─ Used for: Stack all elements vertically, touch-friendly buttons (min 44px)

Tablet
├─ 768px - 1024px: iPad, large Android
└─ Used for: 2-column layouts, larger touch targets

Desktop
├─ 1024px+: Laptops, desktops
└─ Used for: Multi-column layouts, efficient use of space

Media Queries:
@media (max-width: 480px) { ... }    /* Mobile-first */
@media (min-width: 768px) { ... }    /* Tablet */
@media (min-width: 1024px) { ... }   /* Desktop */
```

---

## ♿ Accessibility Guidelines

### Color Contrast

| Element | Min Ratio | Example |
|---------|-----------|---------|
| **Normal text on background** | 4.5:1 | Dark text on white |
| **Large text (18px+)** | 3:1 | OK for larger headings |
| **UI components** | 3:1 | Buttons, form fields |

### Keyboard Navigation

```
Tab Order:
1. Navigation (main menu)
2. Buttons (primary actions)
3. Form fields
4. Links
5. Secondary buttons

Skip to main content link (hidden, shows on focus)
```

### Screen Reader Support

```
Images
├─ All decorative images: role="presentation"
├─ Content images: descriptive alt text
└─ Icons: aria-label="Label"

Buttons
├─ Text labels always visible
├─ aria-label for icon-only buttons
└─ aria-pressed for toggle buttons

Forms
├─ Associated labels (<label for="...">)
├─ aria-required for required fields
├─ aria-invalid for errors
└─ aria-describedby for helper text
```

---

## 🎯 Interaction Patterns

### Pull-to-Refresh (Mobile)

```
User pulls down from top
↓
[↓ Pull to refresh]
↓
Reached threshold
↓
[↻ Release to refresh]
↓
User releases
↓
[⟳ Refreshing...] spinner
↓
Updated content loads
↓
[✓ Refreshed 2:30 PM]
```

### Infinite Scroll vs Pagination

```
Task List
├─ Pagination (Desktop): [1] [2] [3] [Next]
├─ Load More Button (Mobile): [Load More Tasks]
└─ Infinite Scroll (Optional): Auto-loads at 80% scroll
```

---

## 🌙 Dark Mode (Future)

```
Background: #121212 (Near black)
Surface: #1E1E1E
Text: #FFFFFF
Secondary Text: #BDBDBD
Borders: #2C2C2C
Primary: #4FC3F7 (Lighter blue for contrast)

Usage: System preference (prefers-color-scheme)
```

---

## 📚 Component Documentation

### Example: PriorityBadge Component

```jsx
<PriorityBadge 
  priority="high"           // low | medium | high | urgent
  size="md"                 // sm | md | lg
  showIcon={true}
  showLabel={true}
/>

// Renders:
// [⚡ High]
```

### Example: StatusBadge Component

```jsx
<StatusBadge 
  status="in_progress"      // pending | in_progress | completed | on_hold | escalated
  animated={true}
/>

// Renders:
// [⟳ In Progress]  ← with animation
```

---

## 🎬 Micro-interactions

### Button Hover/Click

```
Idle:
[Create Task]

Hover:
[Create Task] ← darker color, slight shadow

Active/Click:
[Create Task] ← slightly scaled down, shadow changes
↓
[⟳ Creating...] ← shows spinner
↓
[✓ Created!] ← success state, 2 second hold
↓
[Create Task] ← back to idle
```

### Success Confirmation

```
Action triggered
↓
[✓ Task created successfully]  ← Toast notification
   Auto-dismiss after 4 seconds
↓
Optionally navigate or update list
```

---

## 📱 Mobile Considerations

### Touch-Friendly Sizes

```
Minimum touch target: 44x44px (iOS), 48x48px (Android)

Buttons: 48px height minimum
Icons: 40px padding around icon center
Spacing: 16px between interactive elements
List items: 56px minimum height
```

### Offline Support

```
┌────────────────────────────────┐
│ 🔴 Offline Mode                │
├────────────────────────────────┤
│                                │
│ You're currently offline.       │
│ Changes will sync when online.  │
│                                │
│ Cached Data Available:          │
│ • My Tasks (5 tasks)            │
│ • Recent Proofs                 │
│                                │
└────────────────────────────────┘
```

---

## 📝 Related Documents

- [System Architecture](./SYSTEM_ARCHITECTURE.md)
- [Frontend Architecture](./FRONTEND_ARCHITECTURE.md)
- [Component Stories](./COMPONENT_STORIES.md) (Storybook)
