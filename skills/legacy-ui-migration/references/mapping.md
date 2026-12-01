# Legacy → PrimeVue 4 + Tailwind v4 + Lucide Mapping Reference

Starting point for replacing legacy UI libraries. **The design / Figma frame always decides the final look**; use these mappings to choose the right component primitive, then verify props and `pt` sections in the session's PrimeVue MCP and icon names on `lucide.dev`.

## Bootstrap Components & JS → PrimeVue 4

| Bootstrap | PrimeVue 4 / Vue Stack | Notes |
|---|---|---|
| `.btn`, `.btn-primary`, `.btn-outline-*`, `.btn-link`, `.btn-sm/lg` | `Button` (`severity`, `variant="outlined" \| "text" \| "link"`, `size`) | Pass Lucide icon via `#icon` slot |
| `.modal` + `data-bs-toggle="modal"` / `new bootstrap.Modal()` | `Dialog` (`v-model:visible`) | Open/close state owned by Vue |
| `.dropdown`, `.dropdown-menu` | `Menu` (popup) / `TieredMenu` / `Select` (value picker) | |
| `.collapse`, `.accordion` | `Accordion` / `Panel toggleable` / `v-show` + state | |
| `.nav-tabs`, `.nav-pills`, `.tab-pane` | `Tabs` (`TabList`, `Tab`, `TabPanels`, `TabPanel`) | |
| `data-bs-toggle="tooltip"` / `"popover"` | `v-tooltip` directive / `Popover` | Confirm directive registration in app entry |
| `.toast` | Project toast composable / `Toast` | Match existing app toast plugin |
| `.alert`, `.alert-danger`... | `Message` (`severity`) | API errors: `<Message severity="error">` |
| `.badge` | `Tag` or `Badge` | Pill label vs. numeric counter |
| `.spinner-border` | `ProgressSpinner`, or Lucide `LoaderCircle` + `animate-spin` | |
| `.progress` | `ProgressBar` | |
| `.table`, `.table-striped/hover` | `DataTable` (project lazy/server-paged wrapper) | Never client-side paging on domain tables |
| `.pagination` | `Paginator` / `DataTable` paginator | |
| `.breadcrumb` | `Breadcrumb` | |
| `.card`, `.card-header/body/footer` | `Card` (with `pt`) or token-styled container (`bg-surface-0 dark:bg-surface-900 border border-surface-200 dark:border-surface-700`) | Match existing project convention |
| `.list-group` | `Listbox` (selectable) or token-styled list | |
| `.form-control` | `InputText` / `Textarea` / `InputNumber` / `InputMask` | Use `IconField` + `InputIcon` for inline icons |
| `.form-select` | `Select` / `MultiSelect` | |
| `.form-check`, `.form-switch` | `Checkbox` / `RadioButton` / `ToggleSwitch` | |
| `.input-group` | `InputGroup` + `InputGroupAddon` or `IconField` | |
| `.form-label`, `.form-text` | `<label :for>` + `text-muted-color` | |
| `.is-invalid`, `.invalid-feedback`, `.was-validated` | `invalid` prop + `<Message size="small" severity="error">` | |
| Datepicker plugins | `DatePicker` | |
| `.navbar`, `.offcanvas` | Project shell navigation or `Drawer` | Usually shared / outside screen scope |

## Bootstrap Layout & Utilities → Tailwind CSS v4

| Bootstrap | Tailwind CSS v4 | Notes |
|---|---|---|
| `.container`, `.container-fluid` | `mx-auto max-w-…` / `w-full` | |
| `.row` + `.col-*`, `.col-md-6` | `grid grid-cols-12 gap-…` + `col-span-*`, `md:col-span-6` (or `flex`) | Gutters `g-*` → `gap-*` |
| `.d-flex`, `.d-none`, `.d-md-block` | `flex`, `hidden`, `md:block` | |
| `.justify-content-between`, `.align-items-center` | `justify-between`, `items-center` | |
| `.flex-column` | `flex-col` | |
| `.m*-N`, `.p*-N` (`mb-3`, `px-4`) | Re-derive spacing from design | **Scale differs:** Bootstrap `mb-3` = 1rem; Tailwind `mb-3` = 0.75rem |
| `.ms-*`, `.me-*` | `ms-*`, `me-*` | Logical properties; verify spacing scale |
| `.fw-bold`, `.fw-semibold` | `font-bold`, `font-semibold` | |
| `.fs-1…6`, `.h1…h6`, `.lead`, `.small` | Typography classes (`text-*`, `font-*`, `leading-*`) | Match design tokens |
| `.text-muted` | `text-muted-color` | Auto-flips in dark mode |
| `.text-truncate` | `truncate` | |
| `.text-primary`, `.bg-light`, `.bg-white`, `.border` | `text-primary`, `bg-surface-50`, `bg-surface-0`, `border border-surface-200` | Add `dark:` pairs for non-semantic `surface-*` |
| `.rounded`, `.shadow-sm` | `rounded-*`, `shadow-*` | Match design |
| `.w-100`, `.h-100` | `w-full`, `h-full` | |
| `.visually-hidden` | `sr-only` | |
| `.text-start` / `.text-end` / `.text-center` | `text-start` / `text-end` / `text-center` | |

## Webpixels (Bootstrap 5 Theme) → Tokens & Tailwind

All Bootstrap rows above apply, plus:

| Webpixels | PrimeVue / Tailwind v4 Stack |
|---|---|
| `bg-surface-primary` / `secondary` / `tertiary` | Surface tokens (`bg-surface-0`, `bg-surface-50`, `bg-surface-100` + `dark:` pairs) |
| `text-heading` | `text-color` + heading typography classes |
| `icon-shape` (+ `bg-*-subtle`, `rounded-circle`) | `inline-flex items-center justify-center size-* rounded-full` wrapping a Lucide icon |
| `avatar`, `avatar-sm/lg` | PrimeVue `Avatar` (`size`, `shape="circle"`) |
| `shadow-soft-*`, `shadow-1…6` | `shadow-*` matching design |
| `h-rem-*`, `w-rem-*` | `h-*`, `w-*` (arbitrary values if off-scale) |

## PrimeIcons → Lucide (`@lucide/vue`)

| PrimeIcons | Lucide | PrimeIcons | Lucide |
|---|---|---|---|
| `pi-plus` | `Plus` | `pi-search` | `Search` |
| `pi-pencil` | `Pencil` | `pi-trash` | `Trash2` |
| `pi-times` | `X` | `pi-check` | `Check` |
| `pi-chevron-down/up/left/right` | `ChevronDown/Up/Left/Right` | `pi-angle-*` | `ChevronDown/Up/Left/Right` |
| `pi-arrow-left/right` | `ArrowLeft/Right` | `pi-sort-alt` | `ArrowUpDown` |
| `pi-filter` | `Funnel` | `pi-filter-slash` | `FunnelX` |
| `pi-user` | `User` | `pi-users` | `Users` |
| `pi-cog` | `Settings` | `pi-home` | `House` |
| `pi-bars` | `Menu` | `pi-ellipsis-v` / `pi-ellipsis-h` | `EllipsisVertical` / `Ellipsis` |
| `pi-info-circle` | `Info` | `pi-exclamation-triangle` | `TriangleAlert` |
| `pi-check-circle` | `CircleCheck` | `pi-times-circle` | `CircleX` |
| `pi-download` / `pi-upload` | `Download` / `Upload` | `pi-refresh` | `RefreshCw` |
| `pi-eye` / `pi-eye-slash` | `Eye` / `EyeOff` | `pi-lock` / `pi-unlock` | `Lock` / `LockOpen` |
| `pi-calendar` | `Calendar` | `pi-clock` | `Clock` |
| `pi-envelope` | `Mail` | `pi-bell` | `Bell` |
| `pi-sign-out` | `LogOut` | `pi-external-link` | `ExternalLink` |
| `pi-copy` | `Copy` | `pi-save` | `Save` |
| `pi-print` | `Printer` | `pi-file` / `pi-file-pdf` | `File` / `FileText` |
| `pi-spinner` + `pi-spin` | `LoaderCircle` + `animate-spin` | `pi-question-circle` | `CircleHelp` |

Always preserve accessible labels (`aria-label` / PrimeVue `ariaLabel`) on icon-only controls.
